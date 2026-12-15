"""Typed, validated loader for the versioned SFU rulebook data.

**Rulebook as data** (CLAUDE.md non-negotiable #2): every gate threshold, word
list, verb list, KSA modifier, lexicon entry, restricted title and scoring
constant lives in the YAML files shipped beside this module — never hardcoded in
Python logic. This module is the *only* thing that reads them.

What it does, and deliberately does not do:

* **Does** parse + validate the shipped YAML into frozen pydantic v2 models,
  precompile every regex exactly once, cross-check that all files carry the same
  ``version``, and fail loudly (:class:`RulesError`) on anything malformed —
  a missing file, bad YAML, an unknown key, out-of-order grade bands, a severity
  key that is not a :data:`~src.jd_core.models.quality.JDIssueSeverity`.
* **Does not** implement any validator or gate logic. Phase 2.2 (section
  validators) and 2.3 (gate runner) consume :func:`get_rules`; the rules
  themselves stay inert data here.

Resource loading goes through :mod:`importlib.resources`, so the package works
wherever it is importable — notably inside the ``gates`` container, which mounts
only ``./core``. Nothing outside the package is ever read.

**Two rule files are on the register but NOT in the content hash**
(:data:`_UNHASHED_FILES`): ``decision_register.yaml``, which *describes* the rules, and
``segmentation.yaml``, which decides which **files** an archive-baseline number is
computed over. Neither can change what the validator computes about a JD, so neither
belongs in ``rules_version``. They are otherwise ordinary rule files — loaded,
validated, version-checked, on the decision surface, drift-checked against the register.
That is the whole mechanism: there is no second config subsystem, and ``jd_core``
depends on nothing above it.

Provenance for each table is in the header comment of its YAML file; the SFU
source extract is ``docs/rulebook/sfu-reference.md``, the rulebook itself is
``docs/rulebook/sfu-jd-standards.txt``, and the tables were ported from hris
``packages/pipeline/src/pipeline/quality/jd_rules.py`` (``RULES_VERSION =
"jd_rules_sfu_v3"``).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.resources
import itertools
import json
import re
from collections.abc import Iterable, Mapping, Sequence, Set
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, Any, Final, Literal, NamedTuple, TypeVar, cast, get_args
from uuid import UUID

import yaml
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PlainValidator,
    ValidationError,
    field_validator,
    model_validator,
    with_config,
)
from typing_extensions import TypedDict

from src.jd_core.models.bank import (
    HayFactorSignal,
    HaySignalLevel,
    TitleFamily,
    TitleFunction,
)
from src.jd_core.models.parsed_jd import (
    QualificationKind,
    SFUDuty,
    SFUEmployeeGroup,
    SFUJobDescription,
    SFUQualification,
    WJQForm,
)
from src.jd_core.models.quality import (
    DEFAULT_TEMPLATE,
    JDGrade,
    JDIssueCategory,
    JDIssueSeverity,
    JDTemplate,
    SFUSection,
)
from src.jd_core.textnorm import fold

_PACKAGE: Final = __package__ or "src.jd_core.rules"

_SEVERITIES: Final[frozenset[str]] = frozenset(get_args(JDIssueSeverity))
_CATEGORIES: Final[frozenset[str]] = frozenset(get_args(JDIssueCategory))
_SECTIONS: Final[frozenset[str]] = frozenset(get_args(SFUSection))
_GRADES: Final[frozenset[str]] = frozenset(get_args(JDGrade))
_QUALIFICATION_KINDS: Final[frozenset[str]] = frozenset(get_args(QualificationKind))

#: The explicit "no keyword matched" state of BOTH title dimensions. It is a
#: member of the :data:`TitleFamily` / :data:`TitleFunction` vocabularies but
#: never a *rung* of the ladder or a *row* of the Application Table — it is what
#: you get when none of them matched, so it is labelled but has no keywords.
UNMAPPED: Final[Literal["unmapped"]] = "unmapped"

#: The Hay level a factor sits at when it clears no cutoff. Every OTHER level in
#: :data:`~src.jd_core.models.bank.HaySignalLevel` must carry a score cutoff in
#: ``hay_signals.yaml`` (``*_levels``); this one is the floor and must not.
HAY_BASE_LEVEL: Final[HaySignalLevel] = "low"

#: The levels that need a cutoff — derived, so adding a level to the vocabulary
#: makes the rulebook demand a cutoff for it rather than silently ignoring it.
_HAY_CUTOFF_LEVELS: Final[frozenset[str]] = frozenset(get_args(HaySignalLevel)) - {
    HAY_BASE_LEVEL
}

#: Who raises a rule: a deterministic gate here, or the (Phase 5) LLM pass.
RuleOwner = Literal["deterministic", "llm"]

#: The cross-cutting checklist bucket — labelled, but not a template section.
GENERAL_SECTION: Final[SFUSection] = "general"

#: The HR decision register — a rule file that describes the *other* rule files.
REGISTER_FILE: Final[str] = "decision_register.yaml"

#: The archive baseline's segmentation policy — a rule file that decides which JDs a
#: baseline number is computed OVER, never what any of them scores.
SEGMENTATION_FILE: Final[str] = "segmentation.yaml"

#: How a parsed JD becomes embeddings (Phase 3.2b) — a rule file that decides what
#: text is SENT to the embedding model, never what the validator computes about a JD.
EMBEDDINGS_FILE: Final[str] = "embeddings.yaml"

#: Tier-2 near-duplicate detection (Phase 3.3) — a rule file that decides which
#: DOCUMENTS are similar to each other, never what the validator computes about a JD.
DEDUP_FILE: Final[str] = "dedup.yaml"

#: The CUPE/WJQ template map (Phase 3.4). UNLIKE the four unhashed files, this one
#: DOES change what the validator computes about a JD — it decides which text becomes a
#: WJQ JD's summary/duties/qualifications — so it is HASHED (part of ``rules_version``).
WJQ_FILE: Final[str] = "wjq.yaml"

#: How a cluster's members are merged into a canonical DRAFT (Phase 4.1). It decides
#: HOW JDs are harmonized, never how a JD is SCORED/APPROVED — so, like the other three
#: measured files, it is registered and on the surface but NOT hashed into
#: ``rules_version`` (:data:`_UNHASHED_FILES`).
HARMONIZATION_FILE: Final[str] = "harmonization.yaml"

#: How the LLM harmonize REWRITE pass (Phase 4.2a) rewrites a 4.1 merge draft into
#: cleaner, template-faithful prose. Like ``harmonization.yaml`` it decides how a draft
#: is *worded*, not how a JD is *scored* — registered and on the surface but NOT hashed
#: into ``rules_version`` (:data:`_UNHASHED_FILES`).
REWRITE_FILE: Final[str] = "rewrite.yaml"

#: How the LLM nuanced quality-AUDIT pass (Phase 4.2b) audits a JD for the three
#: nuanced dimensions a regex validator cannot judge. Like ``rewrite.yaml`` it decides
#: how a JD is *audited* (advisory), not how a JD is *scored/approved* — registered and
#: on the surface but NOT hashed into ``rules_version`` (:data:`_UNHASHED_FILES`).
QUALITY_FILE: Final[str] = "quality.yaml"

#: Which harmonized roles are gathered into a named FUNCTION (Phase A2) — a rule file
#: that decides what a BROWSE/COLLECTION surface shows, never what the validator
#: computes about a JD. Registered and on the surface but NOT hashed into
#: ``rules_version`` (:data:`_UNHASHED_FILES`).
FUNCTIONAL_FAMILIES_FILE: Final[str] = "functional_families.yaml"

#: Which harmonized roles roll up into a named ORG UNIT (Track E) — the same class of
# : BROWSE-surface decision as the functional families, resolved on `department` because
# a
#: vice-presidency has no classification code. Registered, on the surface, NOT hashed.
ORG_UNITS_FILE: Final[str] = "org_units.yaml"

#: How a position's PAY GRADE is read off a JD (Track P, P3f). No validator reads
#: ``SFUJobDescription.classification``, so retuning a matcher here cannot move a JD's
#: score — registered and on the surface but NOT hashed into ``rules_version``
#: (:data:`_UNHASHED_FILES`). ⚠ It moves ``PARSER_VERSION`` instead, which is the
#: STRONGER obligation: a change here changes what the parser WRITES and so requires an
#: archive re-parse in the same change.
CLASSIFICATION_FILE: Final[str] = "classification.yaml"

#: HR's CUPE "WJQ Custom — Part 1" form as EXPORTED (Track J, PR J1): the fixed wording
#: a CUPE ``.docx`` prints and where the model's fields land on it. No validator reads
#: it and the parser never sees it — registered and on the surface but NOT hashed
#: (:data:`_UNHASHED_FILES`), and it does NOT move ``PARSER_VERSION``.
CUPE_FORM_FILE: Final[str] = "cupe_form.yaml"

#: SFU's APSA/APEX/Poly form as EXPORTED (Track J, PR J4): the page-header
#: identification table, the typed list bullet, the footer heading, and the
#: criminal-record-check sentence the Builder inserts. No validator reads it and the
#: parser never sees it — registered and on the surface but NOT hashed
#: (:data:`_UNHASHED_FILES`), and it does NOT move ``PARSER_VERSION``.
APSA_FORM_FILE: Final[str] = "apsa_form.yaml"

#: What the Bank SUGGESTS onto SFU's Compensation Requisition Form beyond the facts
#: it reads off the role (Track K, PR K3): source fallback, the request-type and
#: based-on boxes, the requester as contact. No validator reads it and the parser
#: never sees it — registered and on the surface but NOT hashed
#: (:data:`_UNHASHED_FILES`), and it does NOT move ``PARSER_VERSION``.
COMP_REQUISITION_FILE: Final[str] = "comp_requisition.yaml"

#: The optional LLM read of a search query in front of both search boxes (Track I,
#: PR I3): off/on, model, budget. No validator reads it and the parser never sees
#: it — registered and on the surface but NOT hashed (:data:`_UNHASHED_FILES`),
#: and it does NOT move ``PARSER_VERSION``.
SEARCH_FILE: Final[str] = "search.yaml"

#: The content-bearing SFU sections an embedding may be built from — the subset of
#: :data:`~src.jd_core.models.quality.SFUSection` that carries free text at all.
#: ``identification`` is structured columns, not prose; ``about_sfu`` /
#: ``edi_footer`` are presence booleans with no text to serialize; ``general`` is a
#: cross-cutting finding bucket, not a template section. Both
#: ``embeddings.document_sections`` and ``embeddings.section_vectors`` are
#: restricted to this set, so the rulebook cannot name a section
#: :mod:`src.jd_core.bank.embed_text` has no producer for — the same "a gate that can
#: never fire" failure, applied to a section that could never serialize anything.
_CONTENT_SECTIONS: Final[frozenset[str]] = frozenset(
    {
        "position_summary",
        "duties",
        "decision_making",
        "problem_solving",
        "relationships",
        "qualifications",
        "additional_context",
    }
)

#: How a bundled multi-position filename is attributed to positions (HR-116).
PositionIdGrouping = Literal["first", "all"]

#: Where ``SFU-QUAL-BANNED-PHRASE`` looks for the phrases SFU bans from Qualifications
#: (HR-120). ``qualifications`` = the parsed Qualifications only, which is what the
#: rule says; ``document`` = the whole JD, which is what it used to do — and which made
#: a duty merely mentioning "capital assets" raise a QUALIFICATIONS gate and block it.
BannedPhraseScope = Literal["qualifications", "document"]

#: What Tier-2 shingles: the incumbent-scrubbed RAW extracted text (re-read from
#: ``storage_ref``, since Postgres holds no text column) or the PARSED JD serialized
#: exactly as Phase 3.2b embeds it. See ``dedup.yaml`` header for the measured
#: coverage gap between the two (raw: 14,452 documents; serialized: 9,517).
DedupTextSource = Literal["raw_clean", "serialized"]

#: Tier-2 runs over DISTINCT CONTENTS (one unit per Tier-1 sha256 group, ``content``)
#: or over every individual FILE (``file``). See ``dedup.yaml`` header.
DedupEdgeScope = Literal["content", "file"]

#: How the harmonization engine picks the canonical TITLE (Phase 4.1, HR-167).
#: ``modal_normalized`` = the representative of the modal ``normalize_title`` group;
#: ``first_raw`` = the lexicographically-first raw title, modality ignored.
TitlePolicy = Literal["modal_normalized", "first_raw"]

#: How the engine picks the POSITION SUMMARY representative (HR-168).
SummaryPolicy = Literal["within_target_then_central", "most_central"]

#: What the engine does with ADDITIONAL CONTEXT across members (HR-169).
AdditionalContextPolicy = Literal["drop", "longest"]

#: What the engine does with a MEMBER-LEVEL SECTION that 4.1 merges as of 2026-08-20 —
#: ``decision_making`` / ``problem_solving`` / ``relationships`` (HR-210…HR-212).
#:
#: ``drop`` = leave the section at its model default (what shipped until HR-210; the
#: content is lost and ``sections_not_merged`` says so). ``longest`` = carry the single
#: richest member's section VERBATIM, the representative-member shape ``summary_policy``
#: and HR-207 already use — nothing pooled, nothing synthesized. ``union`` = pool across
#: the members that state the section, folding near-identical statements at
#: ``duty_dedup_jaccard_min`` (HR-171 — one Jaccard, one home).
SectionMergePolicy = Literal["drop", "longest", "union"]

#: How the engine sets the boilerplate presence booleans (HR-170).
BoilerplatePresencePolicy = Literal["or_across_members", "all_present"]

#: How SECURITY qualifications are combined in the KSA rebuild (HR-174).
SecurityPolicy = Literal["union", "core_only"]

#: How the EDUCATION / EXPERIENCE bar is chosen across members (HR-175).
SeniorityBarPolicy = Literal["max", "modal"]

#: How the LLM-rewrite anti-fabrication guard decides a rewritten qualification is
#: GROUNDED in the merge draft's vocabulary (Phase 4.2a, HR-182). ``token_overlap``:
#: grounded iff the fraction of its content tokens present in the draft vocabulary
#: reaches ``skill_grounding_threshold``. ``all_grounded``: grounded only if EVERY
#: content token is in the vocabulary — the strict setting, under which the threshold
#: is inert (documented coupling, like ``security_policy``/``core_skill_min_fraction``).
SkillGroundingPolicy = Literal["token_overlap", "all_grounded"]

#: How much the reasoning model "thinks" before answering, per LLM pass (HR-191 rewrite,
#: HR-192 quality/audit). A reasoning model (gpt-oss) emits a separate reasoning stream
#: whose length dominates latency; ``low`` cuts it sharply, ``high`` deepens it.
#: ``null`` (the field default) sends NOTHING — the model's own default, i.e. today's
#: behaviour. The three levels are the subset of the OpenAI/Ollama ``reasoning_effort``
#: vocabulary the rulebook exposes; the audit defaults to ``low`` (disciplined, far
#: cheaper), the rewrite leaves it unset (prose quality benefits from full reasoning).
ReasoningEffortLevel = Literal["low", "medium", "high"]

#: The 14 sections of SFU's CUPE/WJQ Custom template (Phase 3.4). These KEYS are
#: structural (like :class:`~src.jd_core.parser.headings.SectionKey`); the heading
#: PHRASES that signal each are data in ``wjq.yaml``.
WjqSection = Literal[
    "position_identification",
    "position_summary",
    "major_functions",
    "minor_functions",
    "level_of_independence",
    "training_exercised",
    "direction_exercised",
    "internal_external_contacts",
    "impact_of_errors",
    "effort",
    "working_conditions",
    "continuing_education",
    "qualifications",
    "approval_review",
]

#: WJQ POSITION IDENTIFICATION fields the segmenter maps to the SFU contract.
WjqIdField = Literal["title", "department", "position_number", "grade"]

#: WJQ Qualifications kinds (a subset of :data:`~src.jd_core.models.parsed_jd.
#: QualificationKind`) the segmenter assigns from the section's block cues.
WjqQualKind = Literal["education", "experience", "skill", "ability"]

#: The complete set of WJQ section keys — derived from the Literal, so a new section
#: added to the vocabulary makes the loader demand its heading vocabulary rather than
#: silently never locating it.
_WJQ_SECTIONS: Final[frozenset[str]] = frozenset(get_args(WjqSection))
_WJQ_ID_FIELDS: Final[frozenset[str]] = frozenset(get_args(WjqIdField))
_WJQ_QUAL_KINDS: Final[frozenset[str]] = frozenset(get_args(WjqQualKind))


class RulesError(RuntimeError):
    """The rulebook data is missing, malformed, or internally inconsistent.

    Always fatal: a JD Bank process with unloadable rules has no oracle, so it
    must not start rather than silently validate against nothing.
    """


# --- reusable field types ----------------------------------------------------

_K = TypeVar("_K")
_V = TypeVar("_V")


def _freeze(mapping: Mapping[_K, _V]) -> Mapping[_K, _V]:
    """Return a read-only view, so loaded rule tables cannot be mutated."""
    return MappingProxyType(dict(mapping))


def _compile_regex(value: Any) -> re.Pattern[str]:
    """Compile a ``{pattern, ignore_case}`` YAML mapping into a regex, once. An already
    compiled pattern (a loaded rule file re-validated from its own dump) passes."""
    if isinstance(value, re.Pattern):
        return value
    if not isinstance(value, Mapping):
        raise ValueError("expected a mapping with keys 'pattern' and 'ignore_case'")
    unknown = set(value) - {"pattern", "ignore_case"}
    if unknown:
        raise ValueError(f"unknown regex-rule key(s): {sorted(unknown)}")
    missing = {"pattern", "ignore_case"} - set(value)
    if missing:
        raise ValueError(f"missing regex-rule key(s): {sorted(missing)}")
    pattern = value["pattern"]
    if not isinstance(pattern, str) or not pattern.strip():
        raise ValueError("'pattern' must be a non-empty string")
    ignore_case = value["ignore_case"]
    if not isinstance(ignore_case, bool):
        raise ValueError("'ignore_case' must be a boolean")
    try:
        return re.compile(pattern, re.IGNORECASE if ignore_case else 0)
    except re.error as exc:
        raise ValueError(f"invalid regex {pattern!r}: {exc}") from exc


FrozenStrMap = Annotated[Mapping[str, str], AfterValidator(_freeze)]
FrozenRankMap = Annotated[Mapping[str, int], AfterValidator(_freeze)]
FrozenPenaltyMap = Annotated[Mapping[JDIssueSeverity, float], AfterValidator(_freeze)]
FrozenLabelMap = Annotated[Mapping[SFUSection, str], AfterValidator(_freeze)]
FrozenFallbackMap = Annotated[
    Mapping[JDIssueCategory, SFUSection], AfterValidator(_freeze)
]
Regex = Annotated[re.Pattern[str], PlainValidator(_compile_regex)]


def _scannable(label: str, values: Iterable[str]) -> None:
    """Every string a validator matches against a JD must survive the fold.

    The scanners read a JD through :mod:`src.jd_core.textnorm` (zero-width characters
    dropped, whitespace collapsed, typographic punctuation folded), so a rule datum
    made *only* of characters the fold removes — a lone zero-width space, a soft
    hyphen — carries nothing to match. It passes ``str.strip()``, it looks like real
    rule data in the YAML, and it is either a term that can never fire or (in an
    unguarded matcher) a term that matches at every index of every JD.

    "A gate that can never fire is a false safety guarantee" is this rulebook's
    standing rule, so it is a LOAD error, not a silent one.
    """
    for value in values:
        # A rule term is one line, so HR-108 (may a term match across a paragraph
        # break?) cannot change whether it folds to nothing. The value is immaterial
        # here, and is passed explicitly rather than defaulted so that it stays that
        # way if the policy moves.
        if not fold(value, join_paragraphs=True):
            raise ValueError(
                f"{label} {value!r} has nothing left to match once invisible "
                f"characters are folded away"
            )


def _check_terms(terms: Mapping[str, str]) -> Mapping[str, str]:
    for term, replacement in terms.items():
        if not term.strip():
            raise ValueError("term keys must be non-empty")
        if term != term.strip().lower():
            raise ValueError(f"term {term!r} must be lowercase and stripped")
        if not replacement.strip():
            raise ValueError(f"term {term!r} has an empty replacement")
    _scannable("coded term", terms)
    return terms


# --- one model per YAML file -------------------------------------------------


class _RuleFile(BaseModel):
    """Base for every rules YAML: frozen, closed, and version-stamped."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version: str = Field(min_length=1)


class TemplateThresholds(BaseModel):
    """The FORM-DEPENDENT thresholds, for one document template (CUPE Phase C).

    Only the knobs a form can actually change live here. ``max_listed`` and
    ``evidence_context_window`` are presentation, and the duty-allocation trio is
    already withheld from the WJQ by ``applies_to`` — none of them is a property of the
    form, so none is duplicated per template.

    **Required, with no default**, and a nested block on purpose: every field lands on
    the decision surface as ``thresholds.wjq.<field>`` via :func:`_flat_file_paths`
    (the ``dedup.authoring_guard`` shape), so a knob added here breaks the build until
    someone says whether HR must ratify it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    duties_min: int = Field(gt=0)
    duties_max: int = Field(gt=0)
    summary_min_words: int = Field(gt=0)
    summary_max_words: int = Field(gt=0)

    @model_validator(mode="after")
    def _ranges_are_ordered(self) -> TemplateThresholds:
        # The shared block refuses an inverted range; a per-template profile that did
        # not would hold the invariant in one form and not the other.
        if self.duties_min > self.duties_max:
            raise ValueError("duties_min must not exceed duties_max")
        if self.summary_min_words > self.summary_max_words:
            raise ValueError("summary_min_words must not exceed summary_max_words")
        return self


class Thresholds(_RuleFile):
    """Numeric gate thresholds (``thresholds.yaml``).

    The top-level values ARE the JDFN profile — deliberately, so that the register
    entries HR already holds keep pointing at the paths they name
    (``thresholds.duties_max``). A second form declares only what differs, under its
    own block (:attr:`wjq`); resolve with :meth:`Rules.thresholds_for`.
    """

    #: The CUPE 3338 WJQ profile. Required: a form's numbers must not be filed by
    #: omission, which is exactly how one form's calibration came to be applied to two.
    wjq: TemplateThresholds

    duties_min: int = Field(gt=0)
    duties_max: int = Field(gt=0)
    summary_min_words: int = Field(gt=0)
    summary_max_words: int = Field(gt=0)
    max_listed: int = Field(gt=0)
    evidence_context_window: int = Field(gt=0)
    duty_allocation_min_count: int = Field(gt=0)
    duty_allocation_total_min: int = Field(ge=0)
    duty_allocation_total_max: int = Field(ge=0)

    @model_validator(mode="after")
    def _ranges_are_ordered(self) -> Thresholds:
        if self.duties_min > self.duties_max:
            raise ValueError("duties_min must not exceed duties_max")
        if self.summary_min_words > self.summary_max_words:
            raise ValueError("summary_min_words must not exceed summary_max_words")
        if self.duty_allocation_total_min > self.duty_allocation_total_max:
            raise ValueError(
                "duty_allocation_total_min must not exceed duty_allocation_total_max"
            )
        return self


class ActionVerbs(_RuleFile):
    """The SFU action-verb glossary (``action_verbs.yaml``)."""

    approved: frozenset[str] = Field(min_length=1)

    @field_validator("approved")
    @classmethod
    def _are_lowercase(cls, verbs: frozenset[str]) -> frozenset[str]:
        for verb in sorted(verbs):
            if not verb.strip():
                raise ValueError("action verbs must be non-empty")
            if verb != verb.strip().lower():
                raise ValueError(f"action verb {verb!r} must be lowercase and stripped")
        return verbs


class CodedTerms(_RuleFile):
    """The gender-coded lexicon, by severity tier (``coded_terms.yaml``)."""

    medium: FrozenStrMap
    low: FrozenStrMap

    @field_validator("medium", "low")
    @classmethod
    def _terms_are_well_formed(cls, terms: Mapping[str, str]) -> Mapping[str, str]:
        return _check_terms(terms)

    @model_validator(mode="after")
    def _tiers_are_disjoint(self) -> CodedTerms:
        overlap = sorted(set(self.medium) & set(self.low))
        if overlap:
            raise ValueError(f"coded term(s) {overlap} appear in both severity tiers")
        return self

    @property
    def tiers(self) -> tuple[tuple[JDIssueSeverity, Mapping[str, str]], ...]:
        """The lexicon's tiers, most severe first, as ``(severity, terms)`` pairs.

        Each tier's *name is its severity*: a validator never names a severity,
        it reads the one the YAML filed the term under (CLAUDE.md §2). Tier
        fields are declared worst-first, which is the order findings are emitted
        in.
        """
        return tuple(
            (cast(JDIssueSeverity, name), cast(Mapping[str, str], getattr(self, name)))
            for name in type(self).model_fields
            if name in _SEVERITIES
        )


class Qualifications(_RuleFile):
    """Qualification / KSA rules (``qualifications.yaml``)."""

    knowledge_modifiers: frozenset[str] = Field(min_length=1)
    skill_modifiers: frozenset[str] = Field(min_length=1)
    ksa_rank: FrozenRankMap
    banned_phrases: tuple[str, ...] = Field(min_length=1)
    #: WHERE those phrases are banned (HR-120). The rule's own catalog text says the
    #: Toolkit bans them *from Qualifications*; until Phase 2.6 the scan ran over the
    #: whole document, and the 2.5 baseline measured what that cost: the rule drove
    #: **all 104** ``SFU-APPROVE-QUAL-MINIMUM`` blocks on the current-practice cohort —
    #: the #2 operative gate in the entire approval bar — because "responsibilities may
    #: include…" and "capital assets" live in DUTIES prose. So the scope is a decision,
    #: and it is data: set it back to ``document`` and the old behaviour returns.
    banned_phrase_scope: BannedPhraseScope
    equivalent_combination: str = Field(min_length=1)
    ability_prefixes: tuple[str, ...] = Field(min_length=1)

    @field_validator("banned_phrases", "ability_prefixes", "equivalent_combination")
    @classmethod
    def _are_scannable(cls, values: tuple[str, ...] | str) -> tuple[str, ...] | str:
        _scannable(
            "qualification phrase", [values] if isinstance(values, str) else values
        )
        return values

    @field_validator("ksa_rank")
    @classmethod
    def _ranks_are_contiguous(cls, ranks: Mapping[str, int]) -> Mapping[str, int]:
        if not ranks:
            raise ValueError("ksa_rank must not be empty")
        if sorted(ranks.values()) != list(range(len(ranks))):
            raise ValueError(
                f"ksa_rank values must be distinct and contiguous from 0, "
                f"got {sorted(ranks.values())}"
            )
        return ranks


class Markers(_RuleFile):
    """Literal (non-regex) text markers (``markers.yaml``)."""

    placeholder: tuple[str, ...] = Field(min_length=1)
    working_conditions: tuple[str, ...] = Field(min_length=1)
    relationships_header: str = Field(min_length=1)

    @field_validator("placeholder", "working_conditions", "relationships_header")
    @classmethod
    def _are_scannable(cls, values: tuple[str, ...] | str) -> tuple[str, ...] | str:
        _scannable("marker", [values] if isinstance(values, str) else values)
        return values


#: ``boilerplate.yaml`` fields that are NOT a mandated block. Everything else in
#: the file is one — so adding a fourth mandated block is a data edit, and it
#: lands on the decision surface (and in ``blocks``) with no code change.
_NON_BLOCK_FIELDS: Final[frozenset[str]] = frozenset(
    {"version", "coded_term_scan_exempt"}
)


class Boilerplate(_RuleFile):
    """SFU's mandated, do-not-edit text — and what the scanners may not mark down
    inside it (``boilerplate.yaml``).

    The rulebook pre-populates the About-SFU paragraph (Part 1.5) and mandates the
    territorial acknowledgement + Employment Equity statements (Part 1.6) on *every*
    JD. Our own coded-term lexicon then fires inside SFU's own words:
    ``compassionate`` sits in the About-SFU block at ``medium``, so a JD that obeys
    SFU loses 10 points and a grade, and a JD that drops the paragraph to dodge that
    trips ``SFU-COMP-ABOUT`` instead. It cannot win (HR-058).

    So the mandated text lives here as data, and :attr:`coded_term_scan_exempt` says
    — in the rulebook, not in a validator — which blocks the coded-term scan does not
    look inside. Presence is untouched: ``SFU-COMP-ABOUT`` / ``-TERRITORIAL`` / ``-EDI``
    still fire when a block is genuinely absent.

    **The unit of exemption is a passage, not a section.** A span of a JD is skipped
    only when it is one of SFU's mandated sentences verbatim (modulo whitespace, case
    and typographic punctuation — see :mod:`src.jd_core.quality.boilerplate`). Coded
    language cannot be smuggled past the scan by wrapping it in something that *looks
    like* the boilerplate: an "About SFU" heading exempts nothing, a fragment of a
    mandated sentence exempts nothing, and words spliced into a mandated sentence make
    it a different sentence, which exempts nothing.
    """

    about_sfu: tuple[str, ...] = Field(min_length=1)
    territorial_acknowledgement: tuple[str, ...] = Field(min_length=1)
    employment_equity: tuple[str, ...] = Field(min_length=1)
    #: The blocks ``SFU-LANG-CODED`` does not scan inside. THE decision (HR-107) —
    #: empty it and HR-058's false positive comes straight back.
    coded_term_scan_exempt: tuple[str, ...] = Field(default=())

    @field_validator("about_sfu", "territorial_acknowledgement", "employment_equity")
    @classmethod
    def _passages_are_real_text(cls, passages: tuple[str, ...]) -> tuple[str, ...]:
        for passage in passages:
            # `fold`, not `strip`: a passage of nothing but zero-width spaces survives
            # `strip()` yet normalizes to "", which is "found" at every index of every
            # JD — one stray YAML line would redact the whole document and turn the
            # coded-term scan off university-wide.
            if not fold(passage, join_paragraphs=True):
                raise ValueError("a mandated passage must not be blank")
        if len(set(passages)) != len(passages):
            raise ValueError("a mandated block must not repeat a passage")
        return passages

    @field_validator("coded_term_scan_exempt")
    @classmethod
    def _exemption_is_a_set(cls, names: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(names)) != len(names):
            raise ValueError("coded_term_scan_exempt must not repeat a block")
        return names

    @model_validator(mode="after")
    def _the_exemption_names_blocks_that_exist(self) -> Boilerplate:
        """An exemption for a block that is not in this file would silently exempt
        nothing — the same "a gate that can never fire" failure as an uncatalogued
        blocking rule_id, so it is a load error, not a quiet no-op."""
        unknown = sorted(set(self.coded_term_scan_exempt) - set(self.block_names))
        if unknown:
            raise ValueError(
                f"coded_term_scan_exempt names block(s) {unknown} that this file does "
                f"not define; known blocks: {list(self.block_names)}"
            )
        return self

    @property
    def block_names(self) -> tuple[str, ...]:
        """The mandated blocks, in file order — derived, never written down twice."""
        return tuple(
            name for name in type(self).model_fields if name not in _NON_BLOCK_FIELDS
        )

    @property
    def blocks(self) -> Mapping[str, tuple[str, ...]]:
        """block name -> its mandated passages."""
        return _freeze(
            {
                name: cast(tuple[str, ...], getattr(self, name))
                for name in self.block_names
            }
        )

    @property
    def coded_term_exempt_passages(self) -> tuple[str, ...]:
        """Every passage the coded-term scan must not look inside."""
        blocks = self.blocks
        return tuple(
            passage for name in self.coded_term_scan_exempt for passage in blocks[name]
        )


class TextNorm(_RuleFile):
    """How the scanners READ a JD's text (``textnorm.yaml``).

    Almost all of :mod:`src.jd_core.textnorm` is mechanical and is deliberately NOT
    here (CLAUDE.md §2 makes *decisions* configurable, and "a zero-width space is
    invisible" is not a decision anyone can hold a different opinion about). This file
    holds the one part of the fold that is a policy call — and, measured on the real
    archive, the one part that actually moves findings.
    """

    #: THE decision (HR-108). May a term match across a paragraph break?
    #: ``false`` collapses a line WRAP (the ``antiword`` artefact that made ~9.5% of
    #: legacy JDs look like they were missing the equivalency path) but leaves a blank
    #: line standing as a boundary — because joining two unrelated paragraphs INVENTS
    #: findings, including a trip of the NON-OVERRIDABLE no-placeholders gate.
    collapse_across_paragraph_break: bool


def _field_max_length(model: type[BaseModel], field_name: str) -> int:
    """The ``max_length`` a pydantic field declares — read off the model, never
    restated, so a rulebook cap and the contract it must fit cannot drift apart."""
    for meta in model.model_fields[field_name].metadata:
        limit = getattr(meta, "max_length", None)
        if limit is not None:
            return int(limit)
    raise LookupError(f"{model.__name__}.{field_name} declares no max_length")


def _optional_field_max_length(model: type[BaseModel], field_name: str) -> int | None:
    """:func:`_field_max_length` for a field the contract leaves UNBOUNDED on purpose
    (``SFUQualification.text`` since HR-308 was ruled null): ``None`` then."""
    try:
        return _field_max_length(model, field_name)
    except LookupError:
        return None


#: Which surfaces read a position off a filename with the FULL filename reader
#: (``jd_bank/positions``, HR-331) rather than the padded pattern alone. A closed set of
#: the surfaces actually wired: a name here that nothing reads would be a switch that
#: does nothing. `crf` = the Compensation Requisition Form's position list;
#: `source_page` = the source JD page's "Position # (from the file name)" row.
#: `search` = a position-number search in the Library or Builder (HR-339). The
#: archive baseline and near-dedup are deliberately NOT in the vocabulary — they stay
#: on ``position_id_pattern`` so their registered numbers hold.
FilenamePositionConsumer = Literal["crf", "source_page", "search"]


@with_config(ConfigDict(extra="forbid"))
class FilenameCorroboration(TypedDict):
    """When a short or oddly padded number in a filename needs a second witness
    (HR-328). One register entry because it is one decision with two edges."""

    #: A token with fewer significant digits than this counts only if the same id
    #: appears zero-padded in some filename.
    unvouched_min_digits: Annotated[int, Field(ge=0)]
    #: A 7-digit token starting ``00`` (one zero short of the padded form) likewise.
    seven_digit_00_requires_corroboration: bool


class FilenamePositions(BaseModel):
    """How the FULL filename reader finds positions (``segmentation.yaml:
    filename_positions``, HR-325 … HR-331).

    A SEPARATE reader from :attr:`Segmentation.position_id_pattern`, on purpose: that
    pattern is the archive baseline's join key (HR-114) and near-dedup's
    ``_same_position``, and widening it would move registered numbers. This reader is a
    SUPERSET of it — every padded id is still read — that also reads the unpadded
    leading list (``20200601_61,_30785,_208,_975_JDFN_…``) and labelled ids
    (``Pos.__1433``). Read on demand from ``source_documents.filename``; nothing is
    stored, so changing a knob here needs no migration and no re-parse.

    A NESTED block (the ``dedup.authoring_guard`` shape): every leaf lands on the
    decision surface as ``segmentation.filename_positions.<field>``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The run of numbers right after the leading date (HR-325). Group 1 is the run.
    leading_list_pattern: Regex
    #: A ``Pos`` / ``Posn`` / ``Position`` label and its list (HR-326). Group 1.
    labelled_position_pattern: Regex
    #: The largest number that can be a position (HR-327). Above it, never an id.
    max_position_id: int = Field(gt=0)
    corroboration: Annotated[FilenameCorroboration, AfterValidator(_freeze)]
    #: A number after ``^`` shorter than this is a suffix, not a position (HR-329).
    caret_tail_min_digits: int = Field(ge=1)
    #: Read bare numbers elsewhere in the name (HR-330). Measured, NOT implemented:
    #: refused when true, so the switch cannot claim a behaviour the code lacks.
    bare_trailing_ids: bool
    #: Which surfaces use this reader (HR-331).
    consumers: frozenset[FilenamePositionConsumer]
    #: When a source JD's parse found no title, the source page shows the title its
    #: FILE NAME gives (`20180720_00001049_Clerk.doc` -> "Clerk"), flagged as such
    #: (HR-338). The page reads the file name's title from ``jd_bank/positions``.
    title_when_untitled: bool

    @field_validator("leading_list_pattern", "labelled_position_pattern")
    @classmethod
    def _captures_the_list(cls, value: re.Pattern[str]) -> re.Pattern[str]:
        if value.groups < 1:
            raise ValueError(
                f"{value.pattern!r} must capture the list of numbers as group 1"
            )
        return value

    @model_validator(mode="after")
    def _bare_tier_is_not_built(self) -> FilenamePositions:
        if self.bare_trailing_ids:
            raise ValueError(
                "bare_trailing_ids: the bare-number tier was measured but is not "
                "implemented; it must stay false"
            )
        return self


class Segmentation(_RuleFile):
    """How the archive baseline SEGMENTS the corpus (``segmentation.yaml``).

    Nothing here changes what the validator computes about any JD. It decides something
    arguably more consequential: **which population the approval bar is ratified
    against.** Phase 2.5 is the trial of a bar that is entirely ``our_invention`` — the
    score floor of 60, the grade floor of C, the severity floor, the 14-rule blocking
    set, the 2 non-overridable gates, none of them ratified by SFU — and the number that
    trial produces depends on which files are counted.

    It has to, because the archive fails by ERA, not by quality:
    ``SFU-COMP-TERRITORIAL``
    / ``-ABOUT`` / ``-EDI`` fire on nearly every pre-2019 JD because those sections *did
    not exist in the template those JDs were authored under*, and
    ``SFU-APPROVE-EDI-FOOTER`` **blocks**. A blended, whole-corpus approval rate would
    report the archive as catastrophically non-compliant when much of it is simply old.
    So the segmentation IS the finding, and every knob that draws its boundaries is a
    decision SFU HR must make (HR-109 … HR-118).

    **On the register, but NOT in the hash** (:data:`_UNHASHED_FILES`).
    ``Rules.version``
    means exactly one thing — *"the rules that produced this report"* (PR #16) — and
    re-banding an era cannot move a single JD's score, so folding it into the digest
    would make every previously stamped report look stale on a change that changed no
    rule. ``decision_register.yaml`` is exempted from the digest for precisely the same
    reason and by the same mechanism; this is the second file in that category, not a
    new
    idea. It carries its own content identity instead (:attr:`stamp`), which every
    baseline artifact records alongside ``rules_version``.

    Shaped **flat** on purpose, so it qualifies for :data:`_FLAT_SURFACE_FILES`: a knob
    added here tomorrow lands on the decision surface the moment it is declared, and
    :func:`check_register` breaks the build until someone says whether HR must ratify
    it.
    """

    #: The filename token marking SFU's CURRENT job-description form. It PROMOTES a
    #: pre-2019 file to ``new`` (HR-109) — census §4b found body headings unusable as
    #: an era signal across the 2008-2021 middle band. It does not *cap* a later file:
    #: every JD SFU writes today carries the token, so a token that "wins" outright
    #: would collapse ``current`` back into ``new`` and re-create the bug it fixes.
    era_template_token: str = Field(min_length=1)
    era_old_max_year: int = Field(gt=1900)
    era_transition_max_year: int = Field(gt=1900)
    #: Where ``new`` ends and ``current`` begins (HR-122). SFU made **two** transitions,
    #: four years apart — the JDFN *template* in 2019, and the territorial/EDI *footer*
    #: in 2023-24 — and the three-band model only had a rung for the first, then judged
    #: the whole ``new`` era with a blocking gate only the second satisfies. 2024 is the
    #: year footer adoption crosses 50% (measured: 11% in 2023 -> 63% in 2024), so
    #: ``new`` ends in 2023. Above this year is ``current``; there is deliberately no
    #: fourth bound, so a file dated 2030 cannot fall off the end of the ladder.
    era_new_max_year: int = Field(gt=1900)

    file_date_pattern: Regex
    position_id_pattern: Regex
    revision_date_pattern: Regex
    employee_group_pattern: Regex
    #: Groups a BARE MENTION may never establish — they need the explicit
    #: "Employee Group:" label. `cupe` is here because it is set by ROUTING, not by
    #: reading, and a passing mention ("supervises CUPE staff") was labelling APSA
    #: managers CUPE and scoring them on the wrong instrument. HR-226.
    employee_group_label_only: frozenset[str] = Field(default=frozenset())
    #: The FULL filename position reader (HR-325 … HR-331) — a superset of
    #: :attr:`position_id_pattern` for the surfaces named in its ``consumers``. The
    #: baseline and near-dedup never read it.
    filename_positions: FilenamePositions

    #: A JDFN filename carries two dates. ``true`` = the trailing REVISION date decides
    #: which file is a position's current version (HR-112).
    prefer_revision_date_for_version: bool
    #: Are files with no readable position id in the current-JD population (HR-113)?
    keep_files_without_position_id: bool
    #: How a bundled multi-position filename is attributed (HR-116).
    position_id_grouping: PositionIdGrouping
    #: Are CUPE/WJQ-template JDs excluded from the JDFN approval-bar cohort (HR-143,
    #: Phase 3.4)? Applied by ``baseline/aggregate.py :: current_practice_cohort``. Like
    #: every other knob here it decides which population a number describes, never what
    #: the validator computes about a JD — so it belongs in this UNHASHED file.
    wjq_excluded_from_current_practice: bool

    #: The bargaining units the JDFN template + its approval bar apply to, and therefore
    #: the ONLY groups the Builder (Phase 5) will author (HR-194). CUPE uses the WJQ
    #: instrument and has NO ratified quality bar, so it is deliberately absent: the
    #: validator cannot score a CUPE JD (on the JDFN bar that is the category error
    #: HR-143 keeps out of the cohort), and the Builder must not offer to author one it
    #: cannot check. ``excluded``/exempt executives likewise use a different process.
    #: Serving a new group requires HR to first define its bar — do not add a token here
    #: before that exists. Read by ``api/routes/compose_ui.py`` (the group dropdown), so
    #: it is data, not a hardcoded tuple (CLAUDE.md §2). Decides scope, never a score —
    #: this UNHASHED file's charter.
    jdfn_employee_groups: tuple[str, ...] = Field(min_length=1)

    #: The bargaining unit(s) written on the WJQ instrument — the Builder's clone-search
    #: scope for the CUPE form. ⚠ Used as an INCLUDE list for WJQ and as an EXCLUDE list
    #: for JDFN, deliberately not symmetrically: ``employee_group`` is recorded on only
    #: ~48% of the archive, so scoping JDFN to :attr:`jdfn_employee_groups` would drop
    #: every document whose group was never parsed. HR-225.
    wjq_employee_groups: tuple[str, ...] = Field(min_length=1)

    #: Presentation only — neither can move a score, a grade, a gate or a segment.
    score_histogram_bin: float = Field(gt=0.0, le=100.0)
    evidence_max_chars: int = Field(gt=0)

    #: How many characters of ``additional_context`` the parser keeps (HR-200).
    #: **Not presentation** — for a WJQ/CUPE document this field holds the seven
    #: point-factor sections verbatim, so the cap decides how much of a CUPE JD
    #: survives parsing at all. Must stay ``<=`` the model's ``max_length`` ceiling, or
    #: a document over the cap would raise a ValidationError instead of being trimmed
    #: (pinned by ``test_wjq_context_not_truncated.py``).
    additional_context_max_chars: int = Field(gt=0)

    #: Parser v9 (HR-261 … HR-263). How many characters of ONE duty statement the parser
    #: keeps — was the code constant 400, unregistered, and 25,095 of 96,784 stored
    #: statements sat exactly at it — and how many duties it keeps per document, per
    #: template (was 12 for both: the WJQ form's 12 major + 12 minor slots lost every
    #: minor function past the twelfth). Not presentation: each decides how much of a
    #: source document the Bank retains. Each must stay ``<=`` the model's own ceiling
    #: (checked below), or an over-cap document becomes a parse FAILURE, not a trim.
    duty_statement_max_chars: int = Field(gt=0)
    duty_max_count: int = Field(gt=0)
    wjq_duty_max_count: int = Field(gt=0)

    #: Parser v9, owner ruling 2026-10-20 (Q1, HR-264 … HR-266). The line shape that is
    #: a DUTY HEADLINE — SFU's "ACTION VERB … WHAT by:" — whose following items become
    #: its ``how_why``; and how many how/why clauses per duty, and characters per
    #: clause, the parser keeps (APSA/APEX/POLY reader only).
    duty_headline_pattern: Regex
    duty_how_why_max_count: int = Field(gt=0)
    duty_how_why_max_chars: int = Field(gt=0)
    #: Parser v9 review (HR-268): how many Decision Making / Problem Solving items the
    #: parser keeps per section — the code constant 20 (``_MAX_BULLETS``) until v9.
    bullet_max_count: int = Field(gt=0)
    #: Parser v11 (HR-340): how many characters of ONE Decision Making / Problem
    #: Solving item or contact the parser keeps, in both readers — the code constant
    #: ``_MAX_BULLET`` (400, unregistered) until v11; ``null`` keeps every item whole
    #: (owner ruling 2026-11-20). The model declares no per-item ceiling, on purpose.
    bullet_max_chars: int | None = Field(default=None, gt=0)
    #: Parser v10 wrap guard (HR-298, HR-299). antiword hard-wraps a legacy ``.doc``, so
    #: a sentence's last word can sit alone on a line — and "duties" / "relationships"
    #: / "education and experience" alone on a line ``fullmatch`` a heading. When the
    #: guard is on, a heading match that is ALL LOWER CASE, carries no ``1.`` / ``c)``
    #: enumeration, and directly follows (no blank line) a line that does not end in
    #: one of ``wrapped_heading_line_closers`` is read as content of the section above
    #: (JDFN/legacy reader only; the WJQ reader numbers its headings).
    wrapped_heading_guard: bool
    wrapped_heading_line_closers: str = Field(min_length=1)
    #: Parser v10, owner ruling 2026-10-27 (HR-300, 301, 305 … 307). The old APSA
    #: form's lettered tail — ``G. Unusual Working Conditions`` / ``H. Entrance
    #: Qualifications`` / ``I. Organizational Relationships`` / ``J. Approvals`` —
    #: matched no heading, so everything after ``F. Supervision Received`` ran into
    #: Relationships
    #: and was cut at 600 characters. Each is ``fullmatch``-ed against the normalised
    #: heading line (letter prefix and trailing colon gone), JDFN/legacy reader only.
    #: H opens Qualifications and I opens Relationships; G and J are SET ASIDE —
    #: recorded on the parse (``SFUJobDescription.set_aside``), never JD content.
    legacy_qualifications_heading_pattern: Regex
    legacy_relationships_heading_pattern: Regex
    legacy_working_conditions_heading_pattern: Regex
    form_approvals_heading_pattern: Regex
    #: HR-307: the form's printed question at the head of "H. Entrance Qualifications"
    #: — searched in that section's text (whitespace, line breaks included), removed,
    #: and recorded as a ``form_prompt`` set-aside block.
    form_prompt_pattern: Regex
    #: HR-308: how many characters of ONE qualification the parser keeps — the code
    #: constant ``_MAX_QUAL`` (400, unregistered) until v10; ``null`` keeps every item
    #: whole (owner ruling 2026-10-29). The model declares no ceiling, on purpose.
    qualification_max_chars: int | None = Field(default=None, gt=0)
    #: The supervisory text's cap (HR-324); ``null`` keeps the whole text (owner
    #: ruling 2026-10-29). The model declares no ceiling for it, on purpose.
    supervisory_max_chars: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _the_duty_caps_fit_the_model(self) -> Segmentation:
        """A cap above the contract ceiling turns a lossy parse into a ValidationError
        — every long document would fail to parse at all. Refuse at load instead."""
        stmt_ceiling = _field_max_length(SFUDuty, "statement")
        count_ceiling = _field_max_length(SFUJobDescription, "duties")
        how_why_ceiling = _field_max_length(SFUDuty, "how_why")
        if self.duty_statement_max_chars > stmt_ceiling:
            raise ValueError(
                f"duty_statement_max_chars ({self.duty_statement_max_chars}) exceeds "
                f"SFUDuty.statement's max_length ({stmt_ceiling})"
            )
        if self.duty_how_why_max_count > how_why_ceiling:
            raise ValueError(
                f"duty_how_why_max_count ({self.duty_how_why_max_count}) exceeds "
                f"SFUDuty.how_why's max_length ({how_why_ceiling})"
            )
        if self.duty_how_why_max_chars > stmt_ceiling:
            raise ValueError(
                f"duty_how_why_max_chars ({self.duty_how_why_max_chars}) exceeds the "
                f"statement ceiling ({stmt_ceiling}) a clause is held to"
            )
        for name in ("duty_max_count", "wjq_duty_max_count"):
            if getattr(self, name) > count_ceiling:
                raise ValueError(
                    f"{name} ({getattr(self, name)}) exceeds "
                    f"SFUJobDescription.duties' max_length ({count_ceiling})"
                )
        for field_name in ("decision_making", "problem_solving"):
            ceiling = _field_max_length(SFUJobDescription, field_name)
            if self.bullet_max_count > ceiling:
                raise ValueError(
                    f"bullet_max_count ({self.bullet_max_count}) exceeds "
                    f"SFUJobDescription.{field_name}'s max_length ({ceiling})"
                )
        qual_ceiling = _optional_field_max_length(SFUQualification, "text")
        if (
            self.qualification_max_chars is not None
            and qual_ceiling is not None
            and self.qualification_max_chars > qual_ceiling
        ):
            raise ValueError(
                f"qualification_max_chars ({self.qualification_max_chars}) exceeds "
                f"SFUQualification.text's max_length ({qual_ceiling})"
            )
        return self

    @model_validator(mode="after")
    def _the_era_bands_are_ordered(self) -> Segmentation:
        """An unreachable segment is this rulebook's "a gate that can never fire"
        failure, applied to segmentation: if the transition band ended before the old
        band did, no file could ever be classified ``transition`` and the summary would
        silently show an empty segment rather than refusing to load.

        Three boundaries since 2.6, and the ladder is checked rung by rung, so adding a
        band cannot leave a hole between two of them.
        """
        ladder = (
            ("era_old_max_year", self.era_old_max_year, "old"),
            ("era_transition_max_year", self.era_transition_max_year, "transition"),
            ("era_new_max_year", self.era_new_max_year, "new"),
        )
        for (lower_name, lower, _), (upper_name, upper, band) in itertools.pairwise(
            ladder
        ):
            if lower >= upper:
                raise ValueError(
                    f"{lower_name} ({lower}) must sit below {upper_name} ({upper}) — "
                    f"otherwise no file can ever be classified {band!r}"
                )
        return self

    @property
    def digest(self) -> str:
        """SHA-256 over this file's canonicalised content — its own identity.

        Same contract as :meth:`Rules.content_hash`, and recomputed on access for the
        same reason: a ``model_copy`` that retunes a knob must not carry a stale
        identity
        into an artifact it stamps.
        """
        return _content_hash({"segmentation": self})

    @property
    def stamp(self) -> str:
        """What a baseline artifact records: ``<version>+<short digest>``.

        Distinct from :attr:`Rules.version` by construction — same declared version, a
        digest over *this file only* — so an artifact can say both which rules scored it
        and which population it describes, and neither answer can drift into the other.
        """
        return f"{self.version}{VERSION_SEPARATOR}{self.digest[:CONTENT_HASH_LENGTH]}"


#: Fields of ``embeddings.yaml`` that provably cannot change a stored vector, and are
#: therefore EXCLUDED from :attr:`Embeddings.digest` (and so from ``embed_stamp``).
#: The stamp's only job is to answer "must the archive be re-embedded?"; a per-request
#: wait budget produces the identical vector whether it is granted 10 seconds or 30, so
#: including it would demand a full re-embed of ~14,500 documents for a change no
#: vector can observe. **Adding to this set is a claim that needs proving** — anything
#: touching WHAT is sent to the model, or WHICH model sees it, does not belong here.
_NON_VECTOR_EMBEDDING_FIELDS: Final[frozenset[str]] = frozenset(
    {
        "interactive_timeout_seconds",
        "library_vector_k",
        # Track I2: a Postgres trigram floor and a smoke latency bar — neither is
        # sent to, or produced by, the embedding model.
        "title_typo_min_similarity",
        "builder_search_p95_budget_seconds",
    }
)


class Embeddings(_RuleFile):
    """How a parsed JD becomes something an embedding model sees (``embeddings.yaml``,
    Phase 3.2b).

    Every value here is ``our_invention`` — SFU publishes no embedding policy, and
    hris had none (JD Bank's dedup Tier-3 and search are new work). All seven are
    MEASURED against the real archive (see the YAML header + HR-124…HR-130):
    ``model``/``dimensions`` are verified live against ``aria-gb10-2`` (ADR-003) and
    hardcoded a second time in ``core/db/migrations/002_jd_vectors.cypher``;
    ``max_chars`` sits between the archive's true maximum (8,987 chars, zero of
    14,522 parsed JDs exceed 10,000) and the server's hard 400 (~12,000 chars);
    ``min_section_chars`` is a guard-rail measured to exclude only 7 of 14,522
    parsed JDs; ``include_title_in_document`` protects :mod:`~src.jd_core.bank.
    similarity`'s "title-agnostic by construction" guarantee; ``document_sections``
    /``section_vectors`` are restricted to :data:`_CONTENT_SECTIONS`.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    third file in that category, after ``decision_register.yaml`` and
    ``segmentation.yaml``, and for the identical reason: changing what model embeds a
    JD, or how much of it, cannot change what the VALIDATOR computes about that JD.
    ``Rules.version`` means one thing — "the rules that produced this
    ``ValidationReport``" — and folding embedding config into it would make every
    previously-stamped report look stale whenever HR retunes ``max_chars``, though no
    rule moved. Nothing is lost: :attr:`stamp` carries this file's own content
    identity (the same mechanism as :attr:`Segmentation.stamp`), and it is *this*
    stamp — not ``Rules.version`` — that a Neo4j node is written with
    (``embed_stamp``), because it is what actually needs to change to force a
    re-embed: flip any field here and :attr:`stamp` moves, the store's skip-first
    comparison sees a mismatch on every existing node, and the whole archive
    re-embeds — MERGEd in place, no orphans, exactly as a real model change should
    behave.

    Shaped **flat**, like ``segmentation.yaml`` and for the same reason
    (:data:`_FLAT_SURFACE_FILES`): a knob added here tomorrow is on the decision
    surface the moment it is declared.
    """

    model: str = Field(min_length=1)
    #: MUST equal the Neo4j vector index's `vector.dimensions` (both
    #: ``jd_document_embeddings`` and ``jd_section_embeddings`` in
    #: ``002_jd_vectors.cypher``) and what ``model`` actually returns. The loader
    #: cannot see Neo4j, so this equality is enforced only by the live golden test
    #: (``tests/live``) and by measurement at authoring time — not at load.
    dimensions: int = Field(gt=0)
    #: The embedding server's hard ceiling is ~12,000 chars (8,192 tokens at this
    #: corpus's measured ~1.5 chars/token) and it 400s rather than truncating. This
    #: sits below that with margin — but the v2 (post-WJQ) corpus has 1,400 docs
    #: (~9.6%) longer than 10,000, so it DOES truncate (whole-unit) today; see HR-126
    #: and ``docs/embeddings/max-chars-decision.md``.
    max_chars: int = Field(gt=0)
    #: Fallback char caps the runner re-cuts an over-long text to, in order, when
    #: :attr:`max_chars` itself still 400s (dense WJQ text whose serialization exceeds
    #: the model's 8,192-token window even after :attr:`max_chars` truncation — ~11
    #: docs). Each rung is tried until one embeds; the node then carries a best-effort
    #: backed-off vector rather than none, and the whole-document identity stays keyed
    #: on the ``max_chars`` text so skip-first idempotency holds (HR-193,
    #: ``docs/embeddings/max-chars-decision.md``). Empty = the pre-HR-193 behavior:
    #: an over-long text is written off (counted ``bad_requests``), no vector at all.
    #: Strictly descending and positive (loader-enforced); NOT coupled to
    #: ``max_chars`` — the two are independent knobs, and a rung that happens to be ≥
    #: ``max_chars`` is harmlessly skipped at runtime, never rejected at load.
    max_chars_fallback: tuple[int, ...] = Field(default=())
    #: A section shorter than this is not embedded at all (no unit, no node) — a
    #: guard-rail against a near-empty section producing an unreliable vector, not a
    #: filter that trims real content. May be 0 to disable it outright.
    min_section_chars: int = Field(ge=0)
    #: `false` keeps the document vector title-agnostic, protecting
    #: ``similarity.py``'s "title-agnostic by construction" guarantee. See the class
    #: docstring; pinned by mutation in ``test_embed_text.py``.
    include_title_in_document: bool
    #: The whole-document text, in template order. Every member must be one of
    #: :data:`_CONTENT_SECTIONS` — a name outside that set has no producer in
    #: :mod:`~src.jd_core.bank.embed_text` and would silently serialize to nothing.
    document_sections: tuple[SFUSection, ...] = Field(min_length=1)
    #: Which sections ALSO get their own, separate embedding (a ``JDSection`` node).
    #: Must be a subset of :attr:`document_sections` — a section vector for content
    #: the document text itself does not include would embed something the document
    #: vector cannot be compared against.
    section_vectors: tuple[SFUSection, ...] = Field(min_length=1)
    #: How long ONE INTERACTIVE request may wait on the embedding host before giving
    #: up. Bounds the accept-then-stall failure a ``try``/``except`` cannot catch —
    #: NOT the batch budget, which is deliberately left long. HR-198.
    interactive_timeout_seconds: float = Field(gt=0.0)
    #: How deep the library search reads the role vector index before paging (Track I1,
    #: HR-237). Order only, never a threshold. Non-vector: outside the embed stamp.
    library_vector_k: int = Field(ge=1)
    #: The per-word ``strict_word_similarity`` floor of the title-search TYPO fallback
    #: (Track I2, HR-241). A ranking floor, never displayed. Postgres-side: outside the
    #: embed stamp. ``0`` would admit every title, ``> 1`` none.
    title_typo_min_similarity: float = Field(gt=0.0, le=1.0)
    #: The Builder search p95 budget ``make smoke`` asserts (Track I2, HR-242). An
    #: acceptance bar, not a runtime timeout (that is HR-198). Outside the embed stamp.
    builder_search_p95_budget_seconds: float = Field(gt=0.0)

    @field_validator("document_sections", "section_vectors")
    @classmethod
    def _sections_are_known_and_unique(
        cls, sections: tuple[SFUSection, ...]
    ) -> tuple[SFUSection, ...]:
        _no_repeats("embeddings section list", sections)
        unknown = sorted(set(sections) - _CONTENT_SECTIONS)
        if unknown:
            raise ValueError(
                f"embeddings.yaml names section(s) {unknown} that carry no "
                f"embeddable content (no producer in jd_core.bank.embed_text); "
                f"known: {sorted(_CONTENT_SECTIONS)}"
            )
        return sections

    @model_validator(mode="after")
    def _section_vectors_are_part_of_the_document(self) -> Embeddings:
        missing = sorted(set(self.section_vectors) - set(self.document_sections))
        if missing:
            raise ValueError(
                f"embeddings.section_vectors names section(s) {missing} that are "
                f"not in embeddings.document_sections — a section embedding must "
                f"come from content the document text itself includes"
            )
        return self

    @model_validator(mode="after")
    def _fallback_ladder_strictly_descends(self) -> Embeddings:
        # Positive and strictly descending AMONG THEMSELVES — but deliberately NOT
        # coupled to `max_chars`: `max_chars` (HR-126) and this ladder (HR-193) are
        # independent knobs, and tuning one must not force the other. A rung that
        # happens to be ≥ `max_chars` is harmless — the runner re-cuts the already-
        # `max_chars`-length text to it, gets the same text back, and its
        # `shorter == attempted` guard skips it — so only an out-of-order or
        # non-positive rung (a typo, never a real ladder) is worth rejecting here.
        prev: int | None = None
        for rung in self.max_chars_fallback:
            if rung <= 0:
                raise ValueError(
                    f"embeddings.max_chars_fallback has a non-positive rung {rung} — "
                    f"a fallback cap is a character budget, not a flag"
                )
            if prev is not None and rung >= prev:
                raise ValueError(
                    f"embeddings.max_chars_fallback must strictly descend; rung "
                    f"{rung} is not below the previous cap {prev} — a rung ≥ its "
                    f"predecessor re-cuts to the same-or-longer text, buying nothing"
                )
            prev = rung
        return self

    @property
    def digest(self) -> str:
        """SHA-256 over the VECTOR-AFFECTING content of this file — its own identity.

        Same contract as :meth:`Segmentation.digest`: recomputed on access so a
        ``model_copy`` that retunes a knob (how every mutation test in
        ``test_embed_text.py`` proves a knob is pinned) cannot carry a stale
        identity into a node it stamps.

        ⚠ **Not every field counts, and the exclusion is the point.** This digest is
        what ``embed_stamp`` is built from, and ``embed_stamp`` answers exactly one
        question: *would this configuration produce a DIFFERENT vector for the same
        JD?* If it moves, ~14,500 stored vectors are stale and the archive must be
        re-embedded. :data:`_NON_VECTOR_EMBEDDING_FIELDS` names the fields that
        provably cannot change a vector — a per-request wait budget is the same
        embedding whether it is granted 10 seconds or 30 — so including them would
        demand a full re-embed for a change no vector can observe. Anything that
        touches WHAT is sent to the model, or WHICH model sees it, must stay in.
        """
        canonical = _canonical(self)
        for field in _NON_VECTOR_EMBEDDING_FIELDS:
            canonical.pop(field, None)
        return _hash_payload({"embeddings": canonical})

    @property
    def stamp(self) -> str:
        """What a Neo4j node is written with (``embed_stamp``): ``<version>+<short
        digest>``. Distinct from :attr:`Rules.version` by construction, exactly as
        :attr:`Segmentation.stamp` is — see the class docstring for why this, and
        not ``Rules.version``, is the identity that forces a re-embed."""
        return f"{self.version}{VERSION_SEPARATOR}{self.digest[:CONTENT_HASH_LENGTH]}"


class AuthoringGuard(BaseModel):
    """The JD Builder's near-duplicate AUTHORING guard
    (``dedup.yaml: authoring_guard``, Phase 5.9).

    Advisory only (NN #1): it shows an author which existing harmonized roles look
    like the role they are typing, so they clone one instead of authoring SFU's 10th
    "Academic Advisor". It never blocks submission and never publishes.

    **There is deliberately no threshold knob**, and that is the measured finding —
    see the YAML header: on the live role index a role's nearest *unrelated*
    neighbour medians a HIGHER cosine (0.9604) than a genuine same-title twin
    (0.9335), so any cutoff is a constant dressed as a measurement. Ranking is good,
    the absolute number is meaningless, and the guard therefore renders a ranked list
    and no score at all. Do not add ``cosine_min`` here.

    A NESTED block inside an otherwise flat rule file, so it is the one place
    :func:`decision_surface` has to walk down into (it enumerates the LEAVES —
    ``dedup.authoring_guard.max_matches`` — never the block itself, because a
    register entry must name the parameter that is decided, not the object that
    contains it).

    Every field validates HERE and nowhere else, so a fixture built through
    ``tests/unit/retuned_rules.py`` is rejected exactly as the loader would reject
    it — that fixture's whole promise.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: How many semantically-related roles the panel offers at most (HR-195). A panel
    #: that offers nothing is the "gate that can never fire" failure applied to a
    #: shortlist, so zero is refused outright.
    max_matches: int = Field(gt=0)
    #: How long the SERIALIZED draft must be before the guard embeds it at all
    #: (HR-196). A length FLOOR, never the empty-text guard — an empty serialization
    #: is refused unconditionally and FIRST, whatever this is set to, so the two
    #: refusals stay independently provable.
    min_draft_chars: int = Field(gt=0)
    #: How long the whole guard may take before the Builder gives up on it (HR-197).
    #: The degrade path can only catch a RAISE; a self-hosted inference host that
    #: accepts a connection and then stalls (a wedged GPU, a firewall DROP after
    #: accept) would otherwise hold the request — and its checked-out DB session —
    #: for as long as the client's own read timeout allows. This is the bound.
    timeout_seconds: float = Field(gt=0.0)


class Dedup(_RuleFile):
    """Tier-2 near-duplicate detection (``dedup.yaml``, Phase 3.3).

    Every value here is ``our_invention`` and MEASURED against the real archive — see
    the YAML header + register entries HR-131…HR-140. It decides which DOCUMENTS are
    similar to each other; it can never change what the validator computes about any
    one JD.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    fourth file in that category, after ``decision_register.yaml``,
    ``segmentation.yaml`` and ``embeddings.yaml``, and for the identical reason:
    retuning ``jaccard_min`` cannot move a single JD's score, so folding it into
    ``rules_version`` would make every previously-stamped ``ValidationReport`` look
    stale on a change that moved no rule. This file carries its own content identity
    instead (:attr:`stamp`), and it is THAT stamp — not ``rules_version`` — that rides
    in ``DedupEdge.method`` (``f"minhash+jaccard@{stamp[-12:]}"``), so a stale edge is
    visible in the row itself and the Tier-2 reconcile pass has something to key on.

    Shaped **flat**, like ``segmentation.yaml`` / ``embeddings.yaml`` and for the same
    reason (:data:`_FLAT_SURFACE_FILES`): a knob added here tomorrow is on the
    decision surface the moment it is declared.
    """

    #: What Tier-2 shingles. See :data:`DedupTextSource`.
    text_source: DedupTextSource
    #: Word-gram width. MEASURED sweet spot: k=5 (see YAML header).
    shingle_size: int = Field(gt=0)
    #: Cut SFU's mandated boilerplate (``boilerplate.yaml``) before shingling — reuses
    #: HR-058's ``redact_passages`` mechanism, never a second redactor.
    redact_boilerplate: bool
    #: A document shingling to fewer than this many grams gets NO signature at all —
    #: counted (``documents_below_min_shingles``), never silently dropped or scored.
    min_shingles: int = Field(ge=0)
    #: MinHash signature length. NEVER the score — see ``jd_core.bank.minhash``.
    num_perm: int = Field(gt=0)
    #: LSH bands. ``bands * rows`` MUST equal ``num_perm`` — enforced below.
    bands: int = Field(gt=0)
    #: LSH rows per band.
    rows: int = Field(gt=0)
    #: The EXACT-Jaccard score an LSH candidate must clear to become a ``DedupEdge``.
    #: REGISTERED `open` (HR-138) — a human must ultimately rule on this number.
    #: (HR-136 is `bands`; the YAML and the register always said HR-138.)
    jaccard_min: float = Field(ge=0.0, le=1.0)
    #: Veto a Jaccard-qualifying candidate whose document cosine sits below this.
    #: ``null`` = OFF. MEASURED: shipping this ON today would filter almost nothing —
    #: see YAML header.
    cosine_confirm_min: float | None = Field(default=None, ge=0.0, le=1.0)
    #: ``content`` (Tier-1 sha256 groups) or ``file`` (every individual file). See
    #: :data:`DedupEdgeScope` and the YAML header.
    edge_scope: DedupEdgeScope
    #: A safety valve, not a policy lever: the pass RAISES rather than silently
    #: truncating the LSH candidate list if this is exceeded. Registered TRIVIAL, not
    #: an HR decision — see ``decision_register.yaml``.
    max_candidate_pairs: int = Field(gt=0)
    #: The JD Builder's advisory near-duplicate AUTHORING guard (Phase 5.9). The one
    #: NESTED block in this otherwise flat file — see :class:`AuthoringGuard`. It sits
    #: here rather than in a file of its own because it is the same subject (which JDs
    #: are the same role) under the same charter: it can never move a JD's score, so it
    #: inherits this file's unhashed-but-registered treatment for free, and its knobs
    #: ride in :attr:`stamp` like every other one.
    authoring_guard: AuthoringGuard

    @model_validator(mode="after")
    def _bands_times_rows_equals_num_perm(self) -> Dedup:
        """The rulebook FAILS TO LOAD if the banding does not partition the whole
        signature — the ``_hay_modifiers_exist_on_the_rulebooks_own_scales`` pattern,
        applied to a numeric identity instead of a vocabulary subset. A banding that
        does not exactly cover ``num_perm`` would silently drop the signature's tail
        (too few) or read past its end (too many) the moment
        :func:`~src.jd_core.bank.minhash.band_keys` is called."""
        if self.bands * self.rows != self.num_perm:
            raise ValueError(
                f"dedup.yaml: bands ({self.bands}) * rows ({self.rows}) = "
                f"{self.bands * self.rows} must equal num_perm ({self.num_perm})"
            )
        return self

    @property
    def s_curve_threshold(self) -> float:
        """The Jaccard value at which the LSH banding's candidate-probability S-curve
        crosses 50% — ``(1/bands)^(1/rows)``. DERIVED, never a stored key: a third
        number holding the same fact as ``bands``/``rows`` is the ``max_listed``
        duplicate-knob landmine.

        Computed inline rather than via ``jd_core.bank.minhash.s_curve_threshold``
        (the same formula, pinned equal by
        ``test_dedup_rules.py::test_the_rules_s_curve_threshold_matches_minhashs``):
        ``jd_core.bank`` imports ``jd_core.rules`` at package-init time
        (``bank/__init__.py`` -> ``embed_text.py`` -> ``Embeddings``), so importing
        ``jd_core.bank`` from here — even lazily inside a property — would invert that
        dependency into a cycle the moment this property is touched before ``jd_core.
        rules`` has finished its own first import.
        """
        return float((1 / self.bands) ** (1 / self.rows))

    @property
    def digest(self) -> str:
        """SHA-256 over this file's canonicalised content — its own identity. Same
        contract as :attr:`Embeddings.digest` / :attr:`Segmentation.digest`."""
        return _content_hash({"dedup": self})

    @property
    def stamp(self) -> str:
        """What a ``DedupEdge.method`` embeds: ``<version>+<short digest>``. Distinct
        from :attr:`Rules.version` by construction — see the class docstring."""
        return f"{self.version}{VERSION_SEPARATOR}{self.digest[:CONTENT_HASH_LENGTH]}"


class Wjq(_RuleFile):
    """The CUPE/WJQ Custom template map (``wjq.yaml``, Phase 3.4).

    Rulebook-as-data for a SECOND document template. The base segmenter
    (:mod:`src.jd_core.parser.headings`) knows only the APSA/APEX/POLY "JDFN" template;
    this file teaches :mod:`src.jd_core.parser.wjq` SFU's Weighted Job Questionnaire —
    the 14 section headings, the POSITION IDENTIFICATION field labels, the
    ``(D)/(W)/(M)/(S)`` frequency markers, and the template-instruction cruft to ignore
    (~29% of the archive routes here under the shipped two-tier detection; see the YAML
    header for the measured counts).

    **HASHED — part of ``rules_version``** (NOT in :data:`_UNHASHED_FILES`). This is the
    one thing that sets it apart from ``segmentation.yaml`` / ``embeddings.yaml`` /
    ``dedup.yaml``: those decide which files a baseline covers, or what an embedding /
    near-dup pass sees, and can never move a JD's score. ``wjq.yaml`` decides *which
    text becomes a WJQ JD's summary / duties / qualifications* — editing a heading
    changes what the validator computes about that JD, so it must churn the content hash
    exactly as ``patterns.yaml`` or ``qualifications.yaml`` does.

    Shaped **flat**, like the other measured files and for the same reason
    (:data:`_FLAT_SURFACE_FILES`): every field lands on the decision surface the moment
    it is declared, and :func:`check_register` breaks the build until it is registered.
    """

    #: The DEFINITIVE detection phrase(s): any ONE present routes to the WJQ path
    #: (whole-document, case-insensitive). The form's title phrase — a JDFN JD would
    #: never carry it. See :meth:`~src.jd_core.parser.wjq.is_wjq`.
    marker_primary: tuple[str, ...] = Field(min_length=1)
    #: CORROBORATING markers: on their own each is too loose (``LOCAL 3338`` /
    #: ``C.U.P.E`` also appear when a JDFN JD merely CITES the union in a duty), so at
    #: least :attr:`corroborating_min` of them must co-occur to route a JD with no
    #: primary phrase. MEASURED: a bare ``LOCAL 3338`` alone misrouted 69 real JDFN JDs.
    marker_corroborating: tuple[str, ...] = Field(min_length=1)
    #: How many corroborating markers must co-occur when no primary phrase is present.
    corroborating_min: int = Field(gt=0)
    #: The employee group the marker implies (validated against ``SFUEmployeeGroup``).
    employee_group: str = Field(min_length=1)
    #: WJQ section key -> uppercase heading-phrase variants. Must cover all 14 sections.
    section_headings: Annotated[
        Mapping[WjqSection, tuple[str, ...]], AfterValidator(_freeze)
    ]
    #: The ``(CONTINUED)`` recurrence suffix, stripped before a heading is matched.
    continued_marker: str = Field(min_length=1)
    #: POSITION IDENTIFICATION field -> inline label variants.
    id_labels: Annotated[Mapping[WjqIdField, tuple[str, ...]], AfterValidator(_freeze)]
    #: ``(D)/(W)/(M)/(S)`` letter -> frequency meaning (per-duty parenthetical marker).
    frequency_markers: FrozenStrMap
    #: Bare frequency HEADING word -> meaning (a group heading over a block of duties).
    frequency_headings: FrozenStrMap
    #: Qualification kind -> the block-cue fragments that switch the current kind.
    qualification_cues: Annotated[
        Mapping[WjqQualKind, tuple[str, ...]], AfterValidator(_freeze)
    ]
    #: The Hay-factor sections stored verbatim in ``additional_context`` (subset of the
    #: 14 keys — loader-enforced).
    context_sections: tuple[WjqSection, ...] = Field(min_length=1)
    #: Verbatim template-instruction fragments to drop before structuring.
    instruction_markers: tuple[str, ...] = Field(min_length=1)

    @field_validator("marker_primary", "marker_corroborating", "instruction_markers")
    @classmethod
    def _fragments_are_scannable(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        _scannable("wjq fragment", values)
        _no_repeats("wjq fragment list", values)
        return values

    @model_validator(mode="after")
    def _corroboration_can_actually_fire(self) -> Wjq:
        """``corroborating_min`` must be reachable — needing more corroborating markers
        than exist is the "gate that can never fire" failure (the corroboration path
        would be dead, and every non-primary WJQ file silently misses)."""
        if self.corroborating_min > len(self.marker_corroborating):
            raise ValueError(
                f"wjq.corroborating_min ({self.corroborating_min}) exceeds the number "
                f"of corroborating markers ({len(self.marker_corroborating)}) — the "
                f"corroboration path could never fire"
            )
        return self

    @field_validator("employee_group")
    @classmethod
    def _group_is_known(cls, group: str) -> str:
        known = set(get_args(SFUEmployeeGroup))
        if group not in known:
            raise ValueError(
                f"wjq.employee_group {group!r} is not a known SFUEmployeeGroup "
                f"({sorted(known)})"
            )
        return group

    @model_validator(mode="after")
    def _section_headings_cover_all_sections(self) -> Wjq:
        """Every WJQ section has heading vocabulary, and every ``context_sections`` /
        heading key is a real section. A section with no heading could never be located
        (the "gate that can never fire" failure); a ``context_sections`` member naming a
        non-section would silently route nothing."""
        got = set(self.section_headings)
        if got != _WJQ_SECTIONS:
            missing = sorted(_WJQ_SECTIONS - got)
            unknown = sorted(got - _WJQ_SECTIONS)
            raise ValueError(
                f"wjq.section_headings must name exactly the 14 WJQ sections; "
                f"missing {missing}, unknown {unknown}"
            )
        for section, phrases in self.section_headings.items():
            if not phrases:
                raise ValueError(
                    f"wjq.section_headings[{section}] has no heading phrase"
                )
            _scannable(f"wjq heading ({section})", phrases)
        _no_repeats("wjq.context_sections", self.context_sections)
        stray = sorted(set(self.context_sections) - _WJQ_SECTIONS)
        if stray:  # pragma: no cover - Literal already constrains membership
            raise ValueError(f"wjq.context_sections names non-section(s) {stray}")
        return self

    @model_validator(mode="after")
    def _label_and_cue_tables_are_complete(self) -> Wjq:
        if set(self.id_labels) != _WJQ_ID_FIELDS:
            raise ValueError(
                f"wjq.id_labels must name exactly {sorted(_WJQ_ID_FIELDS)}; "
                f"got {sorted(self.id_labels)}"
            )
        if set(self.qualification_cues) != _WJQ_QUAL_KINDS:
            raise ValueError(
                f"wjq.qualification_cues must name exactly {sorted(_WJQ_QUAL_KINDS)}; "
                f"got {sorted(self.qualification_cues)}"
            )
        for field_name, table in (
            ("id_labels", self.id_labels),
            ("qualification_cues", self.qualification_cues),
        ):
            for key, values in table.items():
                if not values:
                    raise ValueError(f"wjq.{field_name}[{key}] has no entries")
                _scannable(f"wjq.{field_name} ({key})", values)
        for field_name, freq in (
            ("frequency_markers", self.frequency_markers),
            ("frequency_headings", self.frequency_headings),
        ):
            if not freq:
                raise ValueError(f"wjq.{field_name} must not be empty")
        return self

    @property
    def digest(self) -> str:
        """SHA-256 over this file's canonicalised content — its own identity, for
        symmetry with the other measured files (though ``wjq.yaml`` also rides in
        ``rules_version`` because it IS hashed)."""
        return _content_hash({"wjq": self})

    @property
    def stamp(self) -> str:
        """``<version>+<short digest>`` — this file's own content stamp."""
        return f"{self.version}{VERSION_SEPARATOR}{self.digest[:CONTENT_HASH_LENGTH]}"


class TemplateHarmonization(BaseModel):
    """The FORM-DEPENDENT merge policy, for one document template (CUPE Phase E).

    Only what a form can actually change lives here. The duty-dedup Jaccard, the core
    skill fraction and the seniority bar are properties of how CLUSTERS are merged, not
    of which form their members are on, so none is duplicated per template.

    **Required, with no default**, and nested on purpose — the ``thresholds.wjq`` shape,
    for the same reason: every field lands on the decision surface as
    ``harmonization.wjq.<field>``, so a knob added here breaks the build until someone
    says whether HR must ratify it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: What to do with ADDITIONAL CONTEXT across members, for this form (HR-207).
    additional_context_policy: AdditionalContextPolicy


class Harmonization(_RuleFile):
    """How a cluster's members are merged into a canonical DRAFT
    (``harmonization.yaml``, Phase 4.1).

    Every value here is ``our_invention`` and PROVISIONAL — SFU publishes no
    harmonization policy and hris harmonized via an LLM prompt (no deterministic merge
    policy to inherit). The defaults are starting values to be calibrated by a post-run
    measurement pass over the real JDFN clusters; see the YAML header + HR-167…HR-175.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    fifth file in that category, after ``decision_register.yaml`` /
    ``segmentation.yaml`` / ``embeddings.yaml`` / ``dedup.yaml``, and for the identical
    reason: it decides HOW JDs are merged into a draft, never how a JD is SCORED or
    APPROVED, so re-tuning a
    merge knob cannot make a single JD's ``ValidationReport`` look stale. Unlike those
    three it carries NO ``stamp``: Phase 4.1 is pure in-memory functions and nothing
    persists a merge-config identity (the runner that would is a later task).

    Shaped **flat**, like the other measured files and for the same reason
    (:data:`_FLAT_SURFACE_FILES`): every knob lands on the decision surface the moment
    it is declared, and :func:`check_register` breaks the build until it is registered.
    """

    #: The document templates the canonical-draft producer authors, in PRIORITY order:
    #: a cluster's draft is built on the FIRST listed template present in it, and
    #: members on any other template are dropped + counted (HR-206). Required with no
    #: default (the `tier` / `applies_to` move) — which forms the Bank drafts is too
    #: consequential to arrive by omission.
    templates_harmonized: tuple[JDTemplate, ...] = Field(min_length=1)
    #: How the canonical title is chosen (HR-167).
    title_policy: TitlePolicy
    #: How the position-summary representative is picked (HR-168).
    summary_policy: SummaryPolicy
    #: What to do with additional_context across members (HR-169). The top-level value
    #: IS the JDFN policy, exactly as the top-level thresholds are the JDFN profile —
    #: so HR's existing entry keeps pointing at the path it names.
    additional_context_policy: AdditionalContextPolicy
    #: What the WJQ does instead (CUPE Phase E). Resolve with
    #: :meth:`Rules.harmonization_for`.
    wjq: TemplateHarmonization
    #: How the DECISION MAKING section is merged across members (HR-210). 97.0% of
    #: JDFN source documents carry it and the merge dropped every one until
    #: 2026-08-20 — see ``docs/baseline/jdfn-remeasure-2026-08-19.md``.
    decision_making_policy: SectionMergePolicy
    #: How the PROBLEM SOLVING section is merged across members (HR-211). The
    #: interesting one at 44.9% source presence: a cluster where half the members
    #: carry the section is a real question about what the harmonized role should say.
    problem_solving_policy: SectionMergePolicy
    #: Items that start a run of decisions REFERRED to the supervisor in a member's
    #: Decision Making (HR-282), matched on the word sequence; the run's decisions are
    #: prefixed with :attr:`referred_decision_label` (HR-283) before pooling.
    referred_decision_markers: tuple[str, ...] = ()
    referred_decision_label: str = Field(default="", max_length=60)
    #: A Decision Making item matching this is a template LEAD-IN ("Makes decisions
    #: regarding:") and ends a referred run (HR-289). ``None``: only a questionnaire
    #: prompt ends one.
    referred_decision_run_end_pattern: Regex | None = None
    #: How the RELATIONSHIPS object is merged across members (HR-212). 97.4% source
    #: presence. Structured rather than a statement list, so its ``union`` still takes
    #: ``supervisory`` from ONE member verbatim.
    relationships_policy: SectionMergePolicy
    #: How the boilerplate presence booleans are set (HR-170).
    boilerplate_presence_policy: BoilerplatePresencePolicy
    #: Token-Jaccard at/above which two duty (or qualification) statements collapse
    #: onto one representative (HR-171).
    duty_dedup_jaccard_min: float = Field(ge=0.0, le=1.0)
    #: Max deduped duties carried into the draft; above it -> keep top-by-coverage and
    #: flag ``duties_over_max``. Bounded by the model's own 12-duty cap (HR-172).
    max_duties: int = Field(gt=0, le=12)
    #: Fraction of members that must require a skill token for it to be CORE (HR-173).
    core_skill_min_fraction: float = Field(ge=0.0, le=1.0)
    #: How security qualifications are combined (HR-174).
    security_policy: SecurityPolicy
    #: How the education / experience bar is chosen across members (HR-175).
    seniority_bar_policy: SeniorityBarPolicy

    @model_validator(mode="after")
    def _each_template_is_listed_once(self) -> Harmonization:
        """A repeated template is an authoring error, not a stronger preference.

        ``templates_harmonized`` is read as a priority order, so a duplicate is
        unreachable by construction — and an unreachable entry in a policy list reads
        like a decision that was made when it was not.
        """
        seen = sorted(
            t
            for t in set(self.templates_harmonized)
            if self.templates_harmonized.count(t) > 1
        )
        if seen:
            raise ValueError(
                "harmonization.templates_harmonized is a priority order; "
                f"template(s) {seen} are listed more than once"
            )
        return self


class Rewrite(_RuleFile):
    """How the LLM harmonize REWRITE pass rewrites a 4.1 merge draft into cleaner,
    template-faithful prose (``rewrite.yaml``, Phase 4.2a).

    The rewrite takes the deterministic 4.1 :class:`~src.jd_core.models.bank.MergedRole`
    draft — already a valid ``SFUJobDescription`` — and has a self-hosted LLM reword it,
    WITHOUT inventing skills/duties the draft did not contain. The output is an explicit
    DRAFT scored by the validator (nothing auto-publishes — non-negotiable #1).

    Every value here is ``our_invention`` and PROVISIONAL — SFU publishes no rewrite
    policy, and hris used an LLM prompt only (no anti-fabrication or grounding policy to
    inherit). These are STARTING values, to be calibrated at the 4.5 pilot; see the YAML
    header + HR-176…HR-184. We do NOT claim measured evidence we do not have.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    sixth file in that category. A rewrite-policy change decides how a draft is *worded*
    (and how aggressively fabricated content is scrubbed), never how a JD is *scored* or
    *approved*: the same class as ``harmonization.yaml``, so re-tuning a rewrite knob
    cannot make a single JD's ``ValidationReport`` look stale. Like harmonization it
    carries NO ``stamp`` — Phase 4.2a is an in-memory pass and nothing persists a
    rewrite-config identity yet.

    Shaped **flat**, like the other measured files and for the same reason
    (:data:`_FLAT_SURFACE_FILES`): every knob lands on the decision surface when it is
    declared, and :func:`check_register` breaks the build until it is registered.
    """

    #: The chat model that rewrites the draft (HR-176). A rulebook decision — NEVER
    #: ``settings.agent_model`` (the harness's own coder-agent model). Available on the
    #: host today: gpt-oss:120b, gpt-oss:20b, qwen3.5:latest, gemma4:26b, llama4:latest.
    model: str = Field(min_length=1)
    #: Sampling temperature passed to the chat API (HR-177). ``0.0`` -> deterministic
    #: (a rewrite is a transform, not a brainstorm; determinism is what makes a re-run
    #: reproducible).
    temperature: float = Field(ge=0.0, le=2.0)
    #: How hard the reasoning model thinks before answering (HR-191). ``null`` (unset,
    #: the default) sends the parameter NOWHERE — the model's own default, i.e. today's
    #: behaviour. The rewrite ships ``null`` on purpose: unlike the audit it produces
    #: PROSE, which full reasoning improves, so we do NOT blanket-drop it. Same
    #: per-pass, unhashed knob shape as ``model`` / ``temperature``.
    reasoning_effort: ReasoningEffortLevel | None = None
    #: Token budget for one rewrite completion (HR-178).
    max_tokens: int = Field(gt=0)
    #: The smallest context window the inference host must give the chat model before a
    #: producer pass runs (HR-341). Checked by a probe, never assumed: on 2026-11-21 the
    #: host silently cut every prompt at 4,096.
    min_context_tokens: int = Field(gt=0)
    #: How long ONE producer-pass chat request (rewrite or audit) may wait for the reply
    #: before it counts as failed (HR-342). Read, write and pool; the connect timeout
    #: stays the client's own 5 s. NOT the interactive limit (HR-199), which is shorter.
    request_timeout_seconds: float = Field(gt=0.0)
    #: The smallest share of the chat model (``size_vram / size`` from Ollama's
    #: ``/api/ps``) that must be in GPU memory before a producer pass runs (HR-343).
    min_vram_fraction: float = Field(gt=0.0, le=1.0)
    #: How many times an INVALID-JSON / schema-mismatch response is re-requested with a
    #: terse repair nudge before :class:`LLMOutputInvalidError` (HR-179). Transient
    #: network/5xx retries are separate and fixed in the client.
    max_retries: int = Field(ge=0)
    #: Which prompt template the rewrite loads (HR-180). Names the versioned template
    #: pair under ``jd_bank/llm/templates/`` (``<name>.system.j2`` + ``.user.j2``); the
    #: loaded template's own version is what stamps ``RewrittenDraft.prompt_version``.
    prompt_version: str = Field(min_length=1)
    #: Whether the anti-fabrication guard runs at all (HR-181). ``false`` ships the
    #: model's output UNSCRUBBED — the escape hatch, registered so flipping it cannot be
    #: quiet.
    anti_fabrication_enabled: bool
    #: How a rewritten qualification's grounding is decided (HR-182). See
    #: :data:`SkillGroundingPolicy`.
    skill_grounding_policy: SkillGroundingPolicy
    #: The fraction of a rewritten qualification's content tokens that must appear in
    #: the merge draft's vocabulary for it to be kept (HR-183). Below it the
    #: qualification is SCRUBBED (dropped) and recorded. Inert under ``all_grounded``.
    skill_grounding_threshold: float = Field(ge=0.0, le=1.0)
    #: Parser v9 review M2 (HR-267): the fraction of a rewritten how/why clause's
    #: content tokens that must appear in its SOURCE duty's text (statement + how/why)
    #: for the clause to be kept. Below it the clause is dropped and recorded.
    how_why_grounding_threshold: float = Field(gt=0.0, le=1.0)
    #: The minimum token-Jaccard a rewritten DUTY must share with a draft duty (HR-184).
    #: Below it the duty is FLAGGED (recorded, never dropped — a duty may legitimately
    #: rephrase, so a low-overlap duty is an HR eyeball, not a scrub). Read in the other
    #: direction it also decides whether a MERGE duty still has a counterpart at all:
    #: below it, that duty was REMOVED by the rewrite and is recorded as such; at or
    #: above it, the rewritten duty carries its merge duty's ``frequency`` back.
    duty_flag_threshold: float = Field(ge=0.0, le=1.0)
    #: Whether a rewrite handed a draft with NO duties may return any (HR-213).
    #: ``True`` (shipped) -> it may not: every duty it returns is dropped and recorded
    #: as ``invented_duties``, and the draft honestly fails the too-few-duties rule.
    #: MEASURED 2026-08-22: 1,219 duties across 153 drafts had no source at all.
    duties_never_invented: bool = True
    #: Whether a SECTION the 4.1 merge grounded may come back EMPTY from the rewrite
    #: (HR-214). ``True`` (shipped) -> it may not: the merge's own section is restored
    #: and recorded as ``restored_sections``. The exact mirror of the guard that already
    #: stops the model INVENTING a section — that one fired only on empty -> non-empty
    #: and claimed the other direction dropped nothing, which was never measured.
    #: MEASURED 2026-08-23: the merge grounded ``relationships`` for 43 of 50 processed
    #: clusters and 11 drafts came back without it (25.6%), with zero sections created.
    sections_never_emptied: bool = True
    #: What DUTY FLOOR the rewrite prompt states (HR-209). ``grounded`` -> the number of
    #: duties THIS merge produced, capped by the form's ``duties_max``; ``form_minimum``
    #: -> the drafted form's own ``duties_min``. Measured: the form floor of 3 licensed
    #: the model to compress twelve grounded WJQ duties into seven, and nothing
    #: objected. A rewrite is a rewording pass — handed twelve, it rewords twelve.
    duty_floor_policy: Literal["grounded", "form_minimum"] = "grounded"
    #: Which qualification KINDS the rewrite may author (HR-208). Everything else the
    #: model returns is discarded and the merge draft's own qualifications of that kind
    #: are restored verbatim. knowledge/skill/ability are free-text competencies the
    #: grounding guard polices; education/experience/security are structural BARS the
    #: 4.1 merge derives from member signals, which the model has no source for.
    rewritable_qualification_kinds: tuple[QualificationKind, ...] = Field(min_length=1)
    #: How long ONE INTERACTIVE assist request may wait on the chat model before giving
    #: up and returning the author's page. NOT the batch rewrite budget, which may
    #: legitimately take far longer. HR-199.
    interactive_timeout_seconds: float = Field(gt=0.0)
    # --- rewrite fidelity (owner ruling 2026-10-20; HR-269…HR-276) -----------------
    #: What happens to source duty content no rewritten duty covers (HR-271):
    #: ``fold_back`` appends each uncovered sentence verbatim as a how/why clause of the
    #: closest rewritten duty; ``record_only`` leaves the draft as
    #: returned and lists it.
    duty_coverage_policy: Literal["fold_back", "record_only"] = "fold_back"
    #: The least share of a source duty's content tokens the rewritten duty it is
    #: folded under must already hold (HR-279). Below it the source duty's lost content
    #: is not filed under an unrelated duty: it comes back as its own duty when the form
    #: has room (``thresholds.duties_max``), and is otherwise listed for the reviewer.
    #: ``0.0`` folds under the best match whatever it is (the 2026-10-20 behaviour).
    fold_back_relevance_min: float = Field(default=0.0, ge=0.0, le=1.0)
    #: The most source sentences folded under ONE rewritten duty (HR-280). A duty that
    #: has taken this many passes the next one to the next-best duty above the
    #: HR-279 floor. ``0`` means no limit beyond the how/why cap.
    fold_back_max_per_duty: int = Field(default=0, ge=0)
    #: The sections where a sentence matching SFU boilerplate (HR-273/274) is shown to
    #: the reviewer as "check it is not part of the role" rather than as standard
    #: wording set aside (HR-281). Display only: the strip itself is unchanged.
    boilerplate_review_sections: tuple[
        Literal[
            "position_summary",
            "duties",
            "decision_making",
            "problem_solving",
            "relationships",
            "qualifications",
            "additional_context",
        ],
        ...,
    ] = ()
    #: Per-item grounding of Decision Making / Problem Solving / Relationships against
    #: ONE item of the merge's SAME section, and — read the other way — what counts as a
    #: source item the rewrite lost (HR-269).
    section_item_grounding_threshold: float = Field(gt=0.0, le=1.0)
    #: The sections whose uncovered source items are put back verbatim (HR-270). A
    #: section not listed still has its losses recorded.
    restore_uncovered_items_in: tuple[
        Literal[
            "decision_making", "problem_solving", "relationships", "qualifications"
        ],
        ...,
    ] = ()
    #: Whether an acronym / mid-sentence capitalized word in a rewritten item must
    #: itself appear in the source it is grounded in (HR-272).
    named_terms_must_be_grounded: bool = True
    #: Whether every NUMBER in a rewritten item must appear in the text it is grounded
    #: in (HR-278; review round 1).
    numbers_must_be_grounded: bool = True
    #: Words added to ``comparison.skill_stopwords`` for every rewrite-grounding test
    #: only (HR-277; review round 1). Lowercase single words.
    grounding_stopwords: frozenset[str] = Field(default_factory=frozenset)
    #: A source sentence is boilerplate (and cannot ground anything) when at least this
    #: fraction of its content tokens belongs to ONE boilerplate passage (HR-273).
    grounding_boilerplate_threshold: float = Field(gt=0.0, le=1.0)
    #: Boilerplate wordings beyond ``boilerplate.yaml`` (which is hashed) (HR-274).
    grounding_extra_boilerplate: tuple[str, ...] = ()
    #: The old questionnaire's own instructions, removed from the rewrite's input
    #: (HR-275). Matched on the word sequence.
    form_instructions: tuple[str, ...] = ()
    #: A run of list items each a piece of one instruction is that instruction when it
    #: holds at least this many words (HR-276).
    form_instruction_fragment_min_tokens: int = Field(ge=1)
    # --- round 3 (pilot round 2, 2026-10-21; HR-284…HR-288) -----------------------
    #: A model piece that holds at least this share of a source duty sentence's words
    #: (and has HR-267's fraction of its own words in it) REWORDED that sentence, so
    #: fold-back does not put it back (HR-284).
    reworded_unit_min_share: float = Field(default=0.25, gt=0.0, le=1.0)
    #: Suffixes the coverage tests' light stemmer strips (HR-285). Coverage only.
    coverage_stem_suffixes: tuple[str, ...] = ()
    #: Abbreviations after which the sentence splitter does not end a sentence (HR-286).
    sentence_abbreviations: tuple[str, ...] = ()
    #: A source item or sentence matching this is a fragment, never restored on its own
    #: (HR-287).
    fragment_pattern: Regex
    #: How many consecutive contact items one model contact is grounded in (HR-288).
    relationships_row_window: int = Field(default=1, ge=1)
    # --- post-pass fixes (the v9 Bank's full pass, 2026-10-27; HR-290…295, 302…304) -
    #: What happens when the model returns more duties than the draft's FORM holds
    #: (HR-290): ``merge`` folds the closest pair together until it fits (nothing is
    #: dropped; what cannot fit is listed), ``keep`` leaves the draft over its limit.
    duties_over_form_limit: Literal["merge", "keep"] = "merge"
    #: A source document's own page header or footer — its position number, page number
    #: and "(Continued)" — that the parser read into role text (HR-291). Removed from
    #: the rewrite's input like a questionnaire instruction; ``None`` strips nothing.
    page_header_pattern: Regex | None = None
    #: The share of ONE source duty's sentences a FLAGGED rewritten duty must cover by
    #: itself for it to carry that source duty's frequency (HR-292). ``0`` never carries
    #: a frequency to a flagged duty (the behaviour before 2026-10-27).
    flagged_duty_frequency_min_coverage: float = Field(default=0.0, ge=0.0, le=1.0)
    #: The order of the rewritten qualifications (HR-293): ``form`` — the bars where
    #: the merge has them, then the competencies by ``qualifications.ksa_rank``;
    #: ``model`` — the model's order, restored lines and bars appended (before
    #: 2026-10-27).
    qualification_order: Literal["form", "model"] = "model"
    #: The FORMS on which a kept rewritten competency takes the kind of the source line
    #: it rewords (HR-294) rather than the kind the model gave it. Empty: none.
    qualification_kind_from_source: tuple[JDTemplate, ...] = ()
    #: The least share of a rewritten line's words the source line must hold for its
    #: kind to be taken (HR-302).
    qualification_kind_min_overlap: float = Field(default=0.0, ge=0.0, le=1.0)
    #: Per FORM, the lead words that NAME a kind (HR-303): a line opening with one
    #: keeps that kind unless the source line it rewords opens with the same word. A
    #: form not listed (the WJQ, where the kind is the form section) has no such guard.
    qualification_kind_lead_words: Annotated[
        Mapping[JDTemplate, Mapping[QualificationKind, tuple[str, ...]]],
        AfterValidator(_freeze),
    ] = Field(default_factory=dict)
    #: The least token-Jaccard two rewritten duties need to be MERGED to fit the form
    #: (HR-304); below it the surplus duty is listed instead.
    duty_merge_min_similarity: float = Field(default=0.0, ge=0.0, le=1.0)
    #: Whether a rewritten Position Summary may name a working condition its source
    #: summary does not (HR-295): ``True`` drops such a sentence.
    summary_conditions_must_be_grounded: bool = False

    @field_validator("grounding_stopwords")
    @classmethod
    def _stopwords_are_words(cls, tokens: frozenset[str]) -> frozenset[str]:
        for token in sorted(tokens):
            if not token.isalnum() or token != token.lower():
                raise ValueError(
                    f"grounding stopword {token!r} must be one lowercase word"
                )
        return tokens

    @field_validator("form_instructions", "grounding_extra_boilerplate")
    @classmethod
    def _no_blank_text(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if any(not re.search(r"[A-Za-z0-9]", text) for text in value):
            raise ValueError("an entry has no words to match")
        return value


class QualityAuditRules(_RuleFile):
    """How the LLM nuanced quality-AUDIT pass audits a JD (``quality.yaml``, Phase
    4.2b).

    Named ``QualityAuditRules`` (not ``QualityAudit``) to avoid colliding with the
    :class:`~src.jd_core.models.bank.QualityAudit` value object the pass PRODUCES. The
    audit takes an already-parsed ``SFUJobDescription`` and has a self-hosted LLM report
    only the three NUANCED dimensions a regex validator cannot judge —
    inclusive_language / clarity / seniority_mismatch — each backed by a verbatim JD
    quote. It is ADVISORY: it computes NO score and no grade (the deterministic
    validator remains the oracle, non-negotiable #3), and nothing auto-publishes
    (non-negotiable #1).

    Every value here is ``our_invention`` and PROVISIONAL — SFU publishes no audit
    policy, and hris merged+scored rule and LLM findings (no advisory-only audit policy
    to inherit). These are STARTING values, to be calibrated at the 4.5 pilot; see the
    YAML header + HR-185…HR-190. We do NOT claim measured evidence we do not have.
    SEPARATE from ``rewrite.yaml``: the audit model is its own decision, so a
    rewrite-policy change cannot silently move it.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    seventh file in that category. A quality-AUDIT-policy change decides how a JD is
    *audited* (advisory), never how a JD is *scored* or *approved*: the same class as
    ``rewrite.yaml`` / ``harmonization.yaml``, so re-tuning an audit knob cannot make a
    single JD's ``ValidationReport`` look stale. Like those it carries NO ``stamp`` —
    Phase 4.2b is an in-memory pass and nothing persists an audit-config identity yet.

    Shaped **flat**, like the other measured files and for the same reason
    (:data:`_FLAT_SURFACE_FILES`): every knob lands on the decision surface when it is
    declared, and :func:`check_register` breaks the build until it is registered.
    """

    #: The chat model that audits the JD (HR-185). A rulebook decision — NEVER
    #: ``settings.agent_model`` — and SEPARATE from ``rewrite.model``. Available on the
    #: host today: gpt-oss:120b, gpt-oss:20b, qwen3.5:latest, gemma4:26b, llama4:latest.
    model: str = Field(min_length=1)
    #: Sampling temperature passed to the chat API (HR-186). ``0.0`` -> deterministic
    #: (an audit should be reproducible, not a brainstorm).
    temperature: float = Field(ge=0.0, le=2.0)
    #: How hard the reasoning model thinks before answering (HR-192). Defaults to
    #: ``low``: the audit does NOT need deep reasoning (it reports nuanced findings,
    #: each quoted verbatim from the JD), and a reasoning model's reasoning stream
    #: dominates latency — measured ~6x the output tokens, and ``low`` cuts it ~5x.
    #: ``null`` sends nothing (the model default). Same per-pass, unhashed knob shape
    #: as the rewrite's.
    reasoning_effort: ReasoningEffortLevel | None = None
    #: Token budget for one audit completion (HR-187). 1024 mirrors hris for this pass.
    max_tokens: int = Field(gt=0)
    #: How many times an INVALID-JSON / schema-mismatch response is re-requested with a
    #: terse repair nudge before :class:`LLMOutputInvalidError` (HR-188). Transient
    #: network/5xx retries are separate and fixed in the client.
    max_retries: int = Field(ge=0)
    #: Which prompt template the audit loads (HR-190). Names the versioned template
    #: pair under ``jd_bank/llm/templates/`` (``<name>.system.j2`` + ``.user.j2``); the
    #: loaded template's own version is what stamps ``QualityAudit.prompt_version``.
    prompt_version: str = Field(min_length=1)
    #: Whether the anti-fabrication (verbatim-evidence) guard runs at all (HR-189).
    #: ``false`` keeps every finding UNSCRUBBED — the escape hatch, registered so
    #: flipping it cannot be quiet.
    anti_fabrication_enabled: bool


class FunctionalFamily(BaseModel):
    """One functional job family — what people DO, not where they sit (Phase A2).

    **Membership is resolved, never frozen.** The authority is
    :attr:`classification_families` (SFU's own job family, carried in the source
    filename) plus the human :attr:`include` / :attr:`exclude` overrides. Freezing a
    list of cluster ids here would rot the moment the Bank is re-clustered, and a
    rulebook that silently points at nothing is worse than one pointing at the wrong
    thing.

    :attr:`duty_terms` and :attr:`title_terms` **order a review queue and nothing
    else.** That is measured, not cautious: scored against the 45-role ITP seed, 98%
    recall costs 1,141 candidates (46% of the archive) and the ~166 candidates the
    plan assumed carry 48.9% recall — more than half of the roles we already know are
    IT. No cut point is both precise and complete, so the terms cannot decide
    membership. See ``docs/FINDINGS.md §4a``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Display name. Pure copy — deliberately NOT on the decision surface.
    label: str = Field(min_length=1)
    #: URL token for the collection page (``?collection=it``). An identifier, not a
    #: policy call: the family's *identity* is its key in :attr:`FunctionalFamilies
    #: .families`.
    slug: str = Field(min_length=1, pattern=r"^[a-z0-9-]+$")
    #: The AUTHORITATIVE membership signal: SFU classification families (``ITP``)
    #: matched against a role's source filenames. Measured as the only signal that
    #: finds the IT *analysts*, whose duty text carries no technology vocabulary —
    #: which is why the signals are UNIONED and never intersected.
    classification_families: tuple[str, ...] = ()
    #: Reviewed additions: cluster ids a human confirmed the signals missed.
    include: tuple[UUID, ...] = ()
    #: Reviewed removals: cluster ids a human rejected. A rejection is evidence too.
    exclude: tuple[UUID, ...] = ()
    #: Duty-text terms, word-boundary matched. **Ordering only** — see the class note.
    duty_terms: tuple[str, ...] = ()
    #: Title terms, word-boundary matched. **Ordering only.**
    title_terms: tuple[str, ...] = ()
    #: DEPARTMENT strings that raise a role as a CANDIDATE — never as a member.
    #:
    #: Measured before this existed: 47 roles carried an ITS department without the ITP
    #: classification and 45 of them were surfaced nowhere at all, including *Systems
    #: Administrator* and *PeopleSoft Developer*. The duty sweep could not see them.
    #:
    #: ⚠ It cannot confer membership, for the reason the department taxonomy was
    #: demoted:
    #: a unit's own name matches a fraction of its portfolio (VPFA: 2 against ~55+), and
    #: ``School of Computing Science`` looks exactly like ITS to any matcher.
    department_terms: tuple[str, ...] = ()
    #: What this family must publish about its own recall. Pure copy, and NOT on the
    #: decision surface — but required, because a family that does not state how it
    #: under-recalls is the failure this whole file exists to stop recurring.
    recall_note: str = Field(min_length=1)


class FunctionalFamilies(_RuleFile):
    """Functional role families (``functional_families.yaml``, Phase A2).

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    eighth file in that category. Gathering roles into "the IT roles" decides what a
    BROWSE surface shows; it can never change a JD's score, grade, gate or findings, so
    retuning a term list must not make every previously stamped report look stale.

    Keyed by family, so :func:`resolve_config_path` addresses a family by its stable
    name — ``functional_families.information_technology.duty_terms`` — exactly as
    ``gates.yaml`` is addressed by gate id, rather than by a list position the YAML
    could reorder. Every family's decision knobs are enumerated onto the surface by
    :func:`decision_surface`, so a family added tomorrow breaks the build until someone
    says whether HR must ratify it.
    """

    #: How far down the ranked candidate list a reviewer is offered — **the length of a
    #: review queue, and nothing else** (HR-215). The resolver does not read it.
    #:
    #: ⚠ It is NOT a membership test and must never become one. At the shipped value
    #: the sweep's recall against the known-IT seed is 17.8%: were this ever used to
    #: decide the family, it would discard three of every four roles SFU's own
    #: classification calls IT.
    review_queue_min_score: int = Field(ge=0)
    families: Mapping[str, FunctionalFamily]

    @property
    def by_id(self) -> Mapping[str, FunctionalFamily]:
        """Families by key — the route :func:`resolve_config_path` walks."""
        return self.families

    def by_slug(self, slug: str) -> FunctionalFamily | None:
        """The family a collection URL names, or ``None``."""
        return next((f for f in self.families.values() if f.slug == slug), None)


class OrgUnit(BaseModel):
    """One organizational unit and the departments that roll up into it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    label: str = Field(min_length=1)
    slug: str = Field(min_length=1)
    #: The NORMALISED department strings whose roles belong to this unit — an exact
    #: list, never a pattern. See ``org_units.yaml`` for why: a phrase match on
    #: ``IT Services`` claims ``Science - IT Services`` whether or not it is a faculty's
    #: own IT, which is the term-list failure this repo has had four times.
    departments: tuple[str, ...] = ()
    #: Units that roll UP into this one; their members are members of this one too.
    children: tuple[str, ...] = ()


class OrgUnits(_RuleFile):
    """The org-unit rollup (``org_units.yaml``, Track E / MVP-2).

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`) — the
    ninth file in that category, for the same reason as ``functional_families.yaml``:
    gathering roles into "the VPFA roles" decides what a BROWSE surface shows and can
    never change a JD's score, grade, gate or findings.

    A unit is NOT a family. ``functional_families`` resolves from SFU's classification
    codes in source filenames; a vice-presidency has no code, so this resolves on
    ``department`` instead — measured: VPFA's own name matches 2 roles against a ~55+
    portfolio, because a vice-presidency is never the string written on a JD.
    """

    units: Mapping[str, OrgUnit]

    @property
    def by_id(self) -> Mapping[str, OrgUnit]:
        """Units by key — the route :func:`resolve_config_path` walks."""
        return self.units

    def by_slug(self, slug: str) -> OrgUnit | None:
        """The unit a URL names, or ``None``."""
        return next((u for u in self.units.values() if u.slug == slug), None)

    @model_validator(mode="after")
    def _children_exist_and_do_not_cycle(self) -> OrgUnits:
        """Every child names a real unit, and the tree is a tree.

        A child key with no unit is a rollup that silently contributes nothing — the
        exact shape of "a confident wrong number about a portfolio". A cycle would hang
        the resolver, and a rulebook that can hang a page is a rulebook that fails to
        load instead.
        """
        for key, unit in self.units.items():
            for child in unit.children:
                if child not in self.units:
                    raise ValueError(
                        f"org_units.{key}.children names {child!r}, which is not a unit"
                    )
                if child == key:
                    raise ValueError(f"org_units.{key} lists itself as a child")

        def walk(key: str, seen: tuple[str, ...]) -> None:
            if key in seen:
                path = " -> ".join((*seen, key))
                raise ValueError(f"org_units has a cycle: {path}")
            for child in self.units[key].children:
                walk(child, (*seen, key))

        for key in self.units:
            walk(key, ())
        return self


class Patterns(_RuleFile):
    """Regex rules, precompiled once at load (``patterns.yaml``)."""

    incumbent: Regex
    duty_allocation: Regex
    degree_mention: Regex
    related_discipline: Regex
    senior_title: Regex


class Classification(_RuleFile):
    """How a position's PAY GRADE is read off a JD (``classification.yaml``, P3f).

    The mirror image of :class:`Wjq`: that file is hashed because a heading decides what
    a JD's duties ARE. Nothing reads ``SFUJobDescription.classification`` to score, gate
    or approve, so retuning a matcher here cannot move a single JD's score and this file
    is **unhashed**. What it can do is make the parser write a grade the document never
    stated — and grade is already measured as missing or unreliable across the archive,
    so a manufactured one is strictly worse than an absent one.

    ⚠ Unhashed is not unimportant. A change here moves ``PARSER_VERSION`` and owes an
    archive re-parse in the same change, which is a heavier obligation than a hash bump.
    """

    #: The inline CUPE pay grade ("Secretary, grade 8"). Known loose — HR-233.
    cupe_grade_pattern: Regex
    #: The older JDFN "Classification & Grade Approved:" field.
    jdfn_grade_approved_pattern: Regex
    #: The modern JDFN identification-block ``Grade:`` field. Line-anchored.
    jdfn_grade_field_pattern: Regex
    #: The employee groups whose grade is recorded under the group's OWN scheme name;
    #: any other group's grade is recorded as ``unknown`` rather than mis-attributed.
    jdfn_schemes: tuple[str, ...]

    @field_validator(
        "cupe_grade_pattern", "jdfn_grade_approved_pattern", "jdfn_grade_field_pattern"
    )
    @classmethod
    def _captures_the_grade(cls, pattern: re.Pattern[str]) -> re.Pattern[str]:
        """Every matcher here is read via ``group(1)``, so it MUST capture.

        A pattern edited down to no capturing group still compiles, still matches, and
        then raises ``IndexError`` inside a parser that is contractually total — on
        whichever archive document happens to state a grade first. That is a load error,
        not a runtime surprise.
        """
        if pattern.groups < 1:
            raise ValueError(
                f"grade pattern {pattern.pattern!r} has no capturing group; the grade "
                f"is read from group 1"
            )
        return pattern

    @field_validator("jdfn_schemes")
    @classmethod
    def _are_real_employee_groups(cls, schemes: tuple[str, ...]) -> tuple[str, ...]:
        """A scheme nobody can be parsed into is a table that silently does nothing."""
        if not schemes:
            raise ValueError("jdfn_schemes must name at least one employee group")
        _no_repeats("jdfn_schemes", schemes)
        known = set(get_args(SFUEmployeeGroup))
        unknown = sorted(set(schemes) - known)
        if unknown:
            raise ValueError(
                f"jdfn_schemes names {unknown}, which are not SFU employee groups "
                f"({sorted(known)})"
            )
        return schemes


#: The CUPE form's identification fields the export prints a label for. Title,
#: department and position number are top-level model fields (the parser reads them);
#: since J2 the other three are an authored draft's ``wjq_form`` (blank when parsed).
CupeIdField = Literal[
    "department",
    "position_number",
    "current_classification",
    "title",
    "supervisor_title",
    "date_completed",
]
#: The four sections HR's form renders as a column of tick boxes.
CupeCheckboxSection = Literal[
    "level_of_independence",
    "training_exercised",
    "direction_exercised",
    "continuing_education",
]
#: The point-factor sections a model field with no slot of its own may be printed in.
CupePointFactorSection = Literal[
    "level_of_independence",
    "training_exercised",
    "direction_exercised",
    "impact_of_errors",
    "effort",
    "working_conditions",
    "continuing_education",
]
#: The four blocks of section 13 a qualification can be printed in.
CupeQualificationBlock = Literal["education", "experience", "skills", "requirements"]


def _max_length(model: type[BaseModel], field: str) -> int:
    """A list field's ``max_length``, read off the model rather than restated — so a
    rulebook limit is checked against the ceiling the model actually enforces."""
    return next(
        int(meta.max_length)
        for meta in model.model_fields[field].metadata
        if getattr(meta, "max_length", None) is not None
    )


def check_cupe_frequencies_are_parser_readable(cupe_form: CupeForm, wjq: Wjq) -> None:
    """Every function frequency the Builder offers (HR-247) must be one the Bank's WJQ
    parser has a ``(X)`` letter for (``wjq.frequency_markers``, HR-142). A frequency
    with no letter would be authored, exported as a bare word and read back as
    ``None`` — a value that silently disappears on the first re-ingest. Raises
    ``ValueError``; called from :class:`Rules` so a bad edit fails at load."""
    readable = set(wjq.frequency_markers.values())
    unreadable = sorted(set(cupe_form.function_frequencies) - readable)
    if unreadable:
        raise ValueError(
            f"cupe_form.function_frequencies offers {unreadable}, which the WJQ parser "
            f"has no marker for (wjq.frequency_markers: {sorted(readable)}); a new "
            "one is a parser change (hashed wjq.yaml, PARSER_VERSION, re-parse)"
        )


#: The two function sections the Builder limits (J2, HR-246).
CupeFunctionSection = Literal["major_functions", "minor_functions"]
#: The older qualification kinds a CUPE "Occupational Skills" lead phrase stands for
#: (J2, HR-251 — Q9 option C). A skill line takes no phrase.
CupeSkillHelperKind = Literal["knowledge", "ability"]
#: The form's tables that offer a fixed number of empty rows.
CupeTable = Literal[
    "contacts",
    "effort",
    "working_conditions_location",
    "working_conditions_uncomfortable",
    "working_conditions_hazards",
]


class CupeForm(_RuleFile):
    """HR's CUPE "WJQ Custom — Part 1: Job Description" form, as EXPORTED
    (``cupe_form.yaml``, Track J PR J1).

    Every fixed string the CUPE export prints — banner, labels, instructions, checkbox
    options, table headings, the Approval and Review lines — transcribed from SFU HR's
    current template (vendored in ``fixtures/hr/cupe/``), plus the two placement tables
    that say where the model's fields land on the form.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`): no
    validator reads it and the parser never sees it, so it cannot move a JD's score —
    and, unlike ``classification.yaml``, it does not move ``PARSER_VERSION`` either. It
    decides only what an exported ``.docx`` looks like.

    The 14 section HEADINGS are deliberately absent: the export reads them from
    ``wjq.section_headings`` so that the form it writes is one the Bank's own WJQ parser
    can read back.

    Shaped **flat** (:data:`_FLAT_SURFACE_FILES`), so every field is on the decision
    surface the moment it is declared.
    """

    font_name: str = Field(min_length=1)
    font_size_pt: float = Field(gt=0)
    banner: tuple[str, ...] = Field(min_length=1)
    id_labels: Annotated[Mapping[CupeIdField, str], AfterValidator(_freeze)]
    completed_by_label: str = Field(min_length=1)
    completed_by_options: tuple[str, ...] = Field(min_length=1)
    hr_box_heading: str = Field(min_length=1)
    hr_box_labels: tuple[str, ...] = Field(min_length=1)
    instructions: Annotated[
        Mapping[WjqSection, tuple[str, ...]], AfterValidator(_freeze)
    ]
    checkbox_glyph: str = Field(min_length=1)
    checkbox_options: Annotated[
        Mapping[CupeCheckboxSection, tuple[str, ...]], AfterValidator(_freeze)
    ]
    contacts_columns: tuple[str, ...] = Field(min_length=1)
    effort_columns: tuple[str, ...] = Field(min_length=1)
    working_conditions_location_prompt: str = Field(min_length=1)
    working_conditions_location_columns: tuple[str, ...] = Field(min_length=1)
    working_conditions_uncomfortable_prompt: str = Field(min_length=1)
    working_conditions_uncomfortable_columns: tuple[str, ...] = Field(min_length=1)
    working_conditions_hazards_prompt: str = Field(min_length=1)
    working_conditions_hazards_columns: tuple[str, ...] = Field(min_length=1)
    blank_rows: Annotated[Mapping[CupeTable, int], AfterValidator(_freeze)]
    impact_of_errors_common_prompt: str = Field(min_length=1)
    impact_of_errors_uncommon_prompt: str = Field(min_length=1)
    qualifications_education_prompt: str = Field(min_length=1)
    qualifications_certification_prompt: str = Field(min_length=1)
    qualifications_experience_prompt: str = Field(min_length=1)
    qualifications_experience_unit: str = Field(min_length=1)
    qualifications_equivalency_heading: str = Field(min_length=1)
    qualifications_equivalency_options: tuple[str, ...] = Field(min_length=1)
    qualifications_skills_prompt: str = Field(min_length=1)
    qualifications_requirements_prompt: str = Field(min_length=1)
    #: Which block of section 13 each model qualification kind is printed in (HR-239).
    qualification_blocks: Annotated[
        Mapping[QualificationKind, CupeQualificationBlock], AfterValidator(_freeze)
    ]
    #: Where the model's fields with no slot of their own on the form are printed.
    supervisory_section: CupePointFactorSection
    decision_making_section: CupePointFactorSection
    problem_solving_section: CupePointFactorSection
    approval_supervisor_statement: str = Field(min_length=1)
    approval_supervisor_labels: tuple[str, ...] = Field(min_length=1)
    approval_employee_statement: str = Field(min_length=1)
    approval_employee_labels: tuple[str, ...] = Field(min_length=1)
    # ── J2: what the Builder offers a CUPE author (HR-246 … HR-252) ──
    #: The glyph a TICKED level prints with (an authored draft's stored choice).
    checkbox_ticked_glyph: str = Field(min_length=1)
    #: The checkbox sections HR's form says to tick ONE box in.
    single_choice_sections: tuple[CupeCheckboxSection, ...]
    #: How many functions sections 3 and 4 accept (HR-246).
    function_limits: Annotated[
        Mapping[CupeFunctionSection, int], AfterValidator(_freeze)
    ]
    #: The frequency meanings a major function may carry (HR-247).
    function_frequencies: tuple[str, ...] = Field(min_length=1)
    #: The duration / frequency scales of the 8, 10, 11 tables (HR-248, HR-249).
    table_durations: tuple[str, ...] = Field(min_length=1)
    table_frequencies: tuple[str, ...] = Field(min_length=1)
    #: The Occupational Skills lead phrases, by the older kind each stands for (HR-251).
    occupational_skills_helpers: Annotated[
        Mapping[CupeSkillHelperKind, str], AfterValidator(_freeze)
    ]
    #: A folded knowledge line matching this already reads as a phrase and gets no
    #: lead phrase (HR-253).
    occupational_skills_full_phrase_pattern: Regex
    #: Refuse "not acceptable" equivalency without its rationale (HR-252).
    equivalency_rationale_required: bool

    def level_letters(self, section: CupeCheckboxSection) -> tuple[str, ...]:
        """The letters of ``section``'s options, A first, in HR's printed order."""
        return tuple(
            chr(ord("A") + i) for i in range(len(self.checkbox_options[section]))
        )

    @model_validator(mode="after")
    def _builder_structure_is_sound(self) -> CupeForm:
        """J2's lists must be usable as closed choices, and a function limit may not
        promise more than the model can hold — the model would refuse the draft with a
        raw validation error instead of the limit's own message."""
        ceilings = {
            "major_functions": _max_length(SFUJobDescription, "duties"),
            "minor_functions": _max_length(WJQForm, "minor_functions"),
        }
        if set(self.function_limits) != set(get_args(CupeFunctionSection)):
            raise ValueError(
                "cupe_form.function_limits must name exactly "
                f"{sorted(get_args(CupeFunctionSection))}"
            )
        for section, limit in self.function_limits.items():
            if not 1 <= limit <= ceilings[section]:
                raise ValueError(
                    f"cupe_form.function_limits.{section} = {limit} is outside 1.."
                    f"{ceilings[section]} — the model holds at most "
                    f"{ceilings[section]}, so a higher limit would promise the author "
                    "room the draft cannot store"
                )
        for label, values in (
            ("function_frequencies", self.function_frequencies),
            ("table_durations", self.table_durations),
            ("table_frequencies", self.table_frequencies),
            (
                "occupational_skills_helpers",
                tuple(self.occupational_skills_helpers.values()),
            ),
        ):
            if any(not v.strip() for v in values) or len(set(values)) != len(values):
                raise ValueError(f"cupe_form.{label} needs distinct, non-blank values")
        if len(set(self.single_choice_sections)) != len(self.single_choice_sections):
            raise ValueError("cupe_form.single_choice_sections must not repeat")
        return self

    @model_validator(mode="after")
    def _tables_are_complete(self) -> CupeForm:
        """Every closed table names every member it must. A qualification kind with no
        block would be silently left off the export — the one failure this file exists
        to prevent — and a checkbox section with no options would print a bare heading.
        """
        for label, table, wanted in (
            ("id_labels", self.id_labels, get_args(CupeIdField)),
            ("checkbox_options", self.checkbox_options, get_args(CupeCheckboxSection)),
            ("blank_rows", self.blank_rows, get_args(CupeTable)),
            (
                "qualification_blocks",
                self.qualification_blocks,
                get_args(QualificationKind),
            ),
        ):
            if set(table) != set(wanted):
                raise ValueError(
                    f"cupe_form.{label} must name exactly {sorted(wanted)}; "
                    f"got {sorted(table)}"
                )
        for section, options in self.checkbox_options.items():
            if not options or any(not o.strip() for o in options):
                raise ValueError(
                    f"cupe_form.checkbox_options[{section}] needs non-blank options"
                )
        if any(n < 0 for n in self.blank_rows.values()):
            raise ValueError("cupe_form.blank_rows must not be negative")
        return self


#: The identification fields the APSA export's page header prints, one row each.
ApsaIdField = Literal[
    "title",
    "position_number",
    "employee_group",
    "initial_effective_date",
    "latest_revision_date",
    "supervisor_title",
    "supervisor_position_number",
]


class CompRequisition(_RuleFile):
    """The Compensation Requisition Form PREFILL POLICY (``comp_requisition.yaml``,
    Track K PR K3): which facts the Bank suggests onto SFU's own CRF beyond those it
    reads straight off the harmonized role.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`): no
    validator reads it and the parser never sees it, so it cannot move a JD's score,
    and it does not move ``PARSER_VERSION``. It decides only what a downloaded form
    has typed in before the requester finishes it.

    The PDF field map is NOT here: which AcroForm field carries which value is
    dictated by the form and lives beside the template
    (``jd_export/templates/comp_requisition.yaml``).

    Shaped **flat** (:data:`_FLAT_SURFACE_FILES`), so every knob is on the decision
    surface the moment it is declared.
    """

    #: Facts read from the member source files' current parse when the harmonized
    #: role lacks them. Only facts the prefill knows how to read are allowed.
    fill_from_sources_when_role_lacks: tuple[
        Literal["department", "employee_group"], ...
    ]
    #: A source-read fact is used only when every source stating it agrees.
    sources_must_agree: bool
    #: Tick the A–E box the requester chose.
    tick_request_type: bool
    #: Tick "based off of an existing position? Yes" when that section's list is
    #: written.
    tick_based_on_existing: bool
    #: Fill the contact name/email with the signed-in requester.
    contact_from_requester: bool
    #: Show the sources' grades on the choices page (never written to the form).
    show_source_grades_for_reference: bool
    #: With a position picked, read the department from that position's own source
    #: files (when they agree) rather than the role's (HR-337).
    department_follows_chosen_position: bool


class Search(_RuleFile):
    """Query understanding for the Library and Builder search boxes
    (``search.yaml``, Track I PR I3): whether a self-hosted chat model reads the query
    first, and with what model and budget.

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`): it
    decides what a search PAGE offers, never what a JD is or how it scores, and it
    does not move ``PARSER_VERSION``. The GUARD (group only when typed, unit only
    from the rulebook, words-as-typed always searched) is code, not a knob — see
    ``jd_bank/query_plan.py``.

    Shaped **flat** (:data:`_FLAT_SURFACE_FILES`), so every knob is on the decision
    surface the moment it is declared.
    """

    #: Ships OFF (HR-315). Off means no client is built and no call is made.
    query_understanding_enabled: bool
    #: The chat model that reads the query (HR-316) — never ``settings.agent_model``.
    query_model: str = Field(min_length=1)
    query_temperature: float = Field(ge=0.0, le=2.0)
    query_reasoning_effort: ReasoningEffortLevel | None = None
    query_max_tokens: int = Field(gt=0)
    query_max_retries: int = Field(ge=0)
    #: Wall-clock budget for the whole plan call; past it the page renders without.
    query_timeout_seconds: float = Field(gt=0.0)
    query_prompt_version: str = Field(min_length=1)
    #: Title keywords per search INCLUDING the words as typed, so ``1`` means none.
    query_max_title_keywords: int = Field(ge=1)
    #: Leave unpublished Builder-written roles out of the default Library (HR-332).
    hide_unpublished_builder_drafts: bool
    #: A query that is only a position number (HR-339). Group 1 is the number; read
    #: only when `segmentation.filename_positions.consumers` lists `search`.
    position_query_pattern: Regex

    @field_validator("position_query_pattern")
    @classmethod
    def _captures_the_number(cls, value: re.Pattern[str]) -> re.Pattern[str]:
        if value.groups < 1:
            raise ValueError(
                f"{value.pattern!r} must capture the position number as group 1"
            )
        return value


class ApsaForm(_RuleFile):
    """SFU's APSA/APEX/Poly job-description form, as EXPORTED — plus the one sentence
    the Builder inserts for a criminal record check (``apsa_form.yaml``, Track J PR J4).

    The page-header identification table (HR-258), the bullet typed in front of every
    list item so the Bank's parser can see it (HR-259), the heading over the mandated
    footer that HR's template does not have (HR-256), and the criminal-record-check
    sentence (HR-257).

    **On the register, but NOT in the content hash** (:data:`_UNHASHED_FILES`): no
    validator reads it and the parser never sees it, so it cannot move a JD's score,
    and it does not move ``PARSER_VERSION``. The section HEADINGS are deliberately
    absent — the export prints ``parser.headings.CANONICAL_HEADING`` so the Bank can
    read its own export back; and the boilerplate TEXT is ``boilerplate.yaml``'s.

    Shaped **flat** (:data:`_FLAT_SURFACE_FILES`).
    """

    banner: tuple[str, ...] = Field(min_length=1)
    id_labels: Annotated[Mapping[ApsaIdField, str], AfterValidator(_freeze)]
    bullet_glyph: str = Field(min_length=1, max_length=3)
    footer_heading: str = Field(min_length=1)
    security_check_sentence: str = Field(min_length=1)

    @model_validator(mode="after")
    def _labels_are_complete(self) -> ApsaForm:
        """Every header row names a label: a field with no label would be silently
        left off the export (the failure this file exists to prevent)."""
        wanted = set(get_args(ApsaIdField))
        if set(self.id_labels) != wanted:
            raise ValueError(
                f"apsa_form.id_labels must name exactly {sorted(wanted)}; "
                f"got {sorted(self.id_labels)}"
            )
        if any(not label.strip() for label in self.id_labels.values()):
            raise ValueError("apsa_form.id_labels needs non-blank labels")
        if self.bullet_glyph.strip() != self.bullet_glyph or not self.bullet_glyph:
            raise ValueError("apsa_form.bullet_glyph must be a visible mark, no spaces")
        return self


class RestrictedTitle(BaseModel):
    """One SFU-reserved title phrase."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(min_length=1)
    # The catalogued gate a match raises (cross-checked against the catalog).
    rule_id: str = Field(min_length=1)
    phrase: str = Field(min_length=1)
    # Non-null only when the restriction is checkable from the JD alone.
    reserved_for_employee_group: str | None = None
    # The severity a validator raises this restriction at (advisory -> "info").
    severity: JDIssueSeverity
    note: str = ""

    @field_validator("phrase")
    @classmethod
    def _is_scannable(cls, phrase: str) -> str:
        _scannable("restricted title phrase", [phrase])
        return phrase


class _TitleDimension(NamedTuple):
    """One title dimension's four tables, for the cross-consistency validator.

    The two mappings arrive as their KEY SETS: the validator asks only "do these
    four tables describe the same set of names?", and ``Mapping`` is invariant in
    its key type, so passing the mappings themselves would force both dimensions'
    Literal keys down to ``str`` and lose the very typing this file just gained.
    """

    label: str
    vocabulary: Sequence[str]
    match_order: Sequence[str]
    keyword_names: Set[str]
    label_names: Set[str]


def _no_repeats(label: str, names: Sequence[str]) -> None:
    if len(set(names)) != len(names):
        raise ValueError(f"{label} must not repeat a name; got {list(names)}")


def _keywords_are_well_formed(
    keywords: Mapping[str, tuple[str, ...]],
) -> Mapping[str, tuple[str, ...]]:
    """Every match keyword is a non-empty, lower-case cue.

    Leading/trailing spaces are *deliberately* significant (``" vp "`` matches a
    whole token in a space-padded title, ``"vp"`` would also match "development"),
    so they are NOT stripped here — only an all-whitespace keyword is rejected.
    """
    for name, cues in keywords.items():
        if not cues:
            raise ValueError(f"{name!r} has no match keywords")
        if len(set(cues)) != len(cues):
            raise ValueError(f"{name!r} repeats a match keyword")
        for cue in cues:
            if not cue.strip():
                raise ValueError(f"{name!r} has an empty match keyword")
            if cue != cue.lower():
                raise ValueError(f"match keyword {cue!r} ({name}) must be lowercase")
    return keywords


class Titles(_RuleFile):
    """Job-title rules (``titles.yaml``): the restricted phrases SFU reserves, and
    the two independent dimensions a title is classified onto.

    * **Seniority** — the ``families`` ladder, the ``family_match_order`` the
      keywords are tried in, and the ``family_keywords`` themselves. **Not**
      rulebook-sourced (see the warning in the YAML and HR-059): inherited hris
      calibration, held here as data so it can be changed without touching code,
      and pinned by the register so it cannot be changed without telling HR.
    * **Function** — SFU's Job-Title Application Table (Part 3.3). This one *is*
      rulebook-sourced.

    Both dimensions carry a ``*_match_order`` that is deliberately **not** the
    vocabulary order: first match wins, so trying ``manager`` before ``director``
    is what makes "Associate Director" a manager. Order is policy, so it is data,
    and it is registered.
    """

    restricted: tuple[RestrictedTitle, ...] = Field(min_length=1)
    #: Seniority ladder, senior -> junior. The vocabulary of
    #: :data:`~src.jd_core.models.bank.TitleFamily` (minus ``"unmapped"``).
    families: tuple[TitleFamily, ...] = Field(min_length=1)
    #: The families' keywords, in the order they are TRIED. Semantic — see above.
    family_match_order: tuple[TitleFamily, ...] = Field(min_length=1)
    #: family -> the title keywords that signal it (lower-cased substrings).
    family_keywords: Annotated[
        Mapping[TitleFamily, tuple[str, ...]], AfterValidator(_freeze)
    ]
    #: family -> human label. Copy, not a decision. Covers ``"unmapped"`` too.
    family_labels: Annotated[Mapping[TitleFamily, str], AfterValidator(_freeze)]
    #: Normalized substrings after which a title stops describing the ROLE and starts
    #: describing its CONTEXT — whose office it sits in, who it reports to. The
    #: seniority family is read from the text BEFORE the first one. Empty tuple
    #: restores the old whole-title match. HR-224.
    family_context_markers: tuple[str, ...] = Field(default=())
    #: The families for which the "Role, Descriptor" comma format (Part 3.4)
    #: signals supervision.
    comma_supervisory_families: frozenset[TitleFamily] = Field(min_length=1)

    #: The functional Application Table's vocabulary, in table order. The
    #: vocabulary of :data:`~src.jd_core.models.bank.TitleFunction` (minus
    #: ``"unmapped"``).
    functions: tuple[TitleFunction, ...] = Field(min_length=1)
    #: The functions' keywords, in the order they are TRIED. Semantic.
    function_match_order: tuple[TitleFunction, ...] = Field(min_length=1)
    function_keywords: Annotated[
        Mapping[TitleFunction, tuple[str, ...]], AfterValidator(_freeze)
    ]
    #: function -> the Application Table's gloss. Copy. Covers ``"unmapped"``.
    function_labels: Annotated[Mapping[TitleFunction, str], AfterValidator(_freeze)]

    @field_validator("restricted")
    @classmethod
    def _keys_are_unique(
        cls, titles: tuple[RestrictedTitle, ...]
    ) -> tuple[RestrictedTitle, ...]:
        keys = [t.key for t in titles]
        if len(set(keys)) != len(keys):
            raise ValueError("restricted title keys must be unique")
        return titles

    @field_validator("family_keywords", "function_keywords")
    @classmethod
    def _cues_are_well_formed(
        cls, keywords: Mapping[str, tuple[str, ...]]
    ) -> Mapping[str, tuple[str, ...]]:
        return _keywords_are_well_formed(keywords)

    @model_validator(mode="after")
    def _dimensions_are_internally_consistent(self) -> Titles:
        """Vocabulary, match order, keywords and labels describe the SAME set.

        This is what stops the ladder and the classifier drifting apart: a rung
        with no keywords could never be matched, a keyword list for a rung that is
        not on the ladder would classify a title into a family the type does not
        have, and a missing label would crash the classifier mid-JD. All three are
        load errors, not runtime surprises.
        """
        dimensions: tuple[_TitleDimension, ...] = (
            _TitleDimension(
                "family",
                self.families,
                self.family_match_order,
                set(self.family_keywords),
                set(self.family_labels),
            ),
            _TitleDimension(
                "function",
                self.functions,
                self.function_match_order,
                set(self.function_keywords),
                set(self.function_labels),
            ),
        )
        for label, vocabulary, match_order, keyword_names, label_names in dimensions:
            _no_repeats(f"{label} vocabulary", vocabulary)
            _no_repeats(f"{label}_match_order", match_order)
            if UNMAPPED in vocabulary:
                raise ValueError(
                    f"{UNMAPPED!r} is the explicit no-match state, not a {label} — "
                    f"it must not appear in the {label} vocabulary"
                )
            names = set(vocabulary)
            if set(match_order) != names:
                raise ValueError(
                    f"{label}_match_order must try every {label} exactly once; "
                    f"got {sorted(set(match_order))} for {sorted(names)}"
                )
            if set(keyword_names) != names:
                raise ValueError(
                    f"{label}_keywords must give keywords for every {label} and no "
                    f"other; got {sorted(keyword_names)} for {sorted(names)}"
                )
            if set(label_names) != names | {UNMAPPED}:
                raise ValueError(
                    f"{label}_labels must label every {label} plus {UNMAPPED!r}; "
                    f"got {sorted(label_names)}"
                )

        unknown = sorted(self.comma_supervisory_families - set(self.families))
        if unknown:
            raise ValueError(
                f"comma_supervisory_families names non-existent famil(ies) {unknown}"
            )
        return self

    @property
    def by_id(self) -> Mapping[str, RestrictedTitle]:
        """Every restricted title, keyed by its stable ``key``."""
        return _freeze({title.key: title for title in self.restricted})


# --- advisory Hay-factor signals (hay_signals.yaml) ---------------------------

FrozenPointsMap = Annotated[Mapping[str, float], AfterValidator(_freeze)]
FrozenCountsMap = Annotated[Mapping[str, int], AfterValidator(_freeze)]
FrozenLevelMap = Annotated[Mapping[HaySignalLevel, float], AfterValidator(_freeze)]

#: The contribution each factor's score is built from. These key sets are the
#: *schema* of the points tables — the estimator indexes them by these names, so a
#: missing or unknown key is a load error rather than a ``KeyError`` mid-JD. The
#: NUMBERS behind them are the calibration, and they are what HR decides.
_KNOW_HOW_POINTS: Final[frozenset[str]] = frozenset(
    {
        "education_graduate",
        "education_undergraduate",
        "many_advanced_skills",
        "some_advanced_skills",
        "excellent_knowledge",
        "supervisory_scope",
        "broad_qualifications",
    }
)
_KNOW_HOW_COUNTS: Final[frozenset[str]] = frozenset(
    {"advanced_skills_for_many", "qualification_kinds_for_broad"}
)
_PROBLEM_SOLVING_POINTS: Final[frozenset[str]] = frozenset(
    {"section_item", "challenge_hit", "routine_hit"}
)
_PROBLEM_SOLVING_COUNTS: Final[frozenset[str]] = frozenset({"section_items_scored"})
_ACCOUNTABILITY_POINTS: Final[frozenset[str]] = frozenset(
    {"section_item", "autonomy_hit", "supervisory_scope", "external_breadth"}
)
_ACCOUNTABILITY_COUNTS: Final[frozenset[str]] = frozenset(
    {"section_items_scored", "external_for_breadth"}
)


def _exactly(name: str, keys: Set[str], required: Set[str]) -> None:
    if set(keys) != set(required):
        missing = sorted(set(required) - set(keys))
        unknown = sorted(set(keys) - set(required))
        raise ValueError(
            f"{name} must define exactly {sorted(required)}; "
            f"missing {missing}, unknown {unknown}"
        )


class HaySignalRules(_RuleFile):
    """Calibration for the advisory Hay-factor signals (``hay_signals.yaml``).

    Every table and every number here is ``prior_calibration`` — invented in hris,
    never published by SFU (HR-066 … HR-081). They decide whether a JD reads as a
    low / moderate / high signal on each Hay factor, so they are on the decision
    surface, all of them.

    What is **not** here, and cannot be: a Hay grade or point score. The charts are
    proprietary and SFU publishes none; :class:`~src.jd_core.models.bank.HaySignals`
    has no field to hold one. Adding a "grade" key to this file would configure
    nothing.
    """

    #: How many evidence phrases one factor may cite. Presentation: the score is
    #: computed *before* evidence is capped, so this cannot move a level.
    evidence_cap: int = Field(gt=0)

    advanced_skill_modifiers: frozenset[str] = Field(min_length=1)
    excellent_knowledge_modifiers: frozenset[str] = Field(min_length=1)

    edu_high: tuple[str, ...] = Field(min_length=1)
    edu_mid: tuple[str, ...] = Field(min_length=1)
    ps_challenge: tuple[str, ...] = Field(min_length=1)
    ps_routine: tuple[str, ...] = Field(min_length=1)
    acc_autonomy: tuple[str, ...] = Field(min_length=1)

    know_how_points: FrozenPointsMap
    know_how_counts: FrozenCountsMap
    know_how_levels: FrozenLevelMap

    problem_solving_points: FrozenPointsMap
    problem_solving_counts: FrozenCountsMap
    problem_solving_levels: FrozenLevelMap

    accountability_points: FrozenPointsMap
    accountability_counts: FrozenCountsMap
    accountability_levels: FrozenLevelMap

    @field_validator(
        "advanced_skill_modifiers",
        "excellent_knowledge_modifiers",
        "edu_high",
        "edu_mid",
        "ps_challenge",
        "ps_routine",
        "acc_autonomy",
    )
    @classmethod
    def _cues_are_lowercase(cls, cues: Iterable[str]) -> Iterable[str]:
        for cue in cues:
            if not cue.strip():
                raise ValueError("lexicon cues must be non-empty")
            if cue != cue.strip().lower():
                raise ValueError(f"lexicon cue {cue!r} must be lowercase and stripped")
        return cues

    @model_validator(mode="after")
    def _tables_carry_exactly_the_keys_the_estimator_reads(self) -> HaySignalRules:
        _exactly("know_how_points", set(self.know_how_points), _KNOW_HOW_POINTS)
        _exactly("know_how_counts", set(self.know_how_counts), _KNOW_HOW_COUNTS)
        _exactly(
            "problem_solving_points",
            set(self.problem_solving_points),
            _PROBLEM_SOLVING_POINTS,
        )
        _exactly(
            "problem_solving_counts",
            set(self.problem_solving_counts),
            _PROBLEM_SOLVING_COUNTS,
        )
        _exactly(
            "accountability_points",
            set(self.accountability_points),
            _ACCOUNTABILITY_POINTS,
        )
        _exactly(
            "accountability_counts",
            set(self.accountability_counts),
            _ACCOUNTABILITY_COUNTS,
        )
        for name, counts in (
            ("know_how_counts", self.know_how_counts),
            ("problem_solving_counts", self.problem_solving_counts),
            ("accountability_counts", self.accountability_counts),
        ):
            for key, value in counts.items():
                if value < 1:
                    raise ValueError(f"{name}.{key} must be >= 1, got {value}")
        return self

    @model_validator(mode="after")
    def _every_level_above_the_floor_has_an_ordered_cutoff(self) -> HaySignalRules:
        """Each factor scores a cutoff for every level except the floor (``low``).

        Derived from :data:`~src.jd_core.models.bank.HaySignalLevel`, so adding a
        level to the vocabulary makes the rulebook *demand* a cutoff for it in all
        three factors rather than silently never awarding it.
        """
        for name, cutoffs in self.factor_levels.items():
            _exactly(name, set(cutoffs), _HAY_CUTOFF_LEVELS)
            ordered = sorted(cutoffs.values())
            if len(set(ordered)) != len(ordered):
                raise ValueError(f"{name}: two levels share a cutoff — {dict(cutoffs)}")
        return self

    @model_validator(mode="after")
    def _the_evidence_cap_fits_the_signal_it_caps(self) -> HaySignalRules:
        """A full evidence list is actually constructible.

        Proved by construction at load (the same trick as
        :meth:`GatePolicy._reason_templates_render`): raise ``evidence_cap`` above
        what :class:`~src.jd_core.models.bank.HayFactorSignal` accepts and the
        rulebook refuses to load, rather than every sufficiently-evidenced JD
        blowing up in a ``ValidationError`` mid-estimate.
        """
        try:
            HayFactorSignal(
                factor="know_how",
                level=HAY_BASE_LEVEL,
                rationale="load-time probe",
                evidence=[f"phrase {i}" for i in range(self.evidence_cap)],
            )
        except ValidationError as exc:
            raise ValueError(
                f"evidence_cap {self.evidence_cap} is more evidence than "
                f"HayFactorSignal.evidence accepts: {exc}"
            ) from exc
        return self

    @property
    def factor_levels(self) -> Mapping[str, Mapping[HaySignalLevel, float]]:
        """Each factor's score cutoffs, keyed by the YAML field they came from."""
        return _freeze(
            {
                "know_how_levels": self.know_how_levels,
                "problem_solving_levels": self.problem_solving_levels,
                "accountability_levels": self.accountability_levels,
            }
        )


# --- JD-to-JD comparison (comparison.yaml) -----------------------------------

FrozenCueMap = Annotated[Mapping[str, tuple[str, ...]], AfterValidator(_freeze)]

#: The clustering algorithms JD Bank **actually implements** — the closed set
#: ``comparison.cluster_algo`` may name.
#:
#: It used to be ``str = Field(min_length=1)``, and that made the stamp a lie waiting
#: to happen: set it to ``louvain`` and every persisted cluster would be *stamped*
#: ``louvain`` while :func:`~src.jd_core.bank.clustering.build_clusters` went right on
#: running connected components. A provenance falsehood (CLAUDE.md non-negotiable #6)
#: in whatever Phase 3 persists, and it was on the backlog with an explicit deadline:
#: *"fix before Phase 3 writes a cluster row."* Louvain remains the documented fallback
#: if connected components over-merges on the real archive — but adding it here is now
#: the same edit as adding it to the dispatch table in ``clustering.py``, which is the
#: point. A data-only "switch" fails at load.
ClusterAlgorithm = Literal["connected_components"]

#: How a Tier-1 exact-duplicate group of N byte-identical files is written into
#: ``dedup_edges`` (HR-123). **Both are implemented** — a knob whose alternative is
#: unimplemented is precisely the ``cluster_algo`` bug in a new place.
#:
#: ``star``   N-1 edges from a canonical representative to each other member.
#: ``clique`` N(N-1)/2 edges — every unordered pair.
ExactEdgeTopology = Literal["star", "clique"]

#: Which dedup tiers connect a Phase-3.5 role cluster (``cluster_tiers``, HR-161). The
#: names are the ``DedupTier`` VALUES (``jd_bank.db.models``), mirrored here as a
#: Literal because ``jd_core`` must not import ``jd_bank`` (the layering ratchet). A
#: tier no JD Bank pass writes can never appear on an edge, so the closed set is the
#: three tiers.
ClusterTier = Literal["exact", "near_duplicate", "role_equivalent"]

#: How a Phase-3.5 role cluster picks the member every other member's drift is measured
#: against (``cluster_representative_policy``, HR-166). A closed set, like
#: :data:`ClusterAlgorithm`: a data-only switch to an unimplemented policy fails at load
#: rather than stamping a report with an anchor the runner never used.
ClusterRepresentativePolicy = Literal["max_parse_confidence"]

#: What the Bank does with a signed JD that lands in NO cluster of size >=
#: ``min_cluster_size`` — a job with no near-duplicate anywhere in the archive
#: (``singleton_role_policy``, HR-223). A closed set of ONE, exactly like
#: :data:`ClusterAlgorithm`, and for the same reason: **the alternatives are not
#: implemented, so they must not be selectable.**
#:
#: ``drop``  the document produces nothing. This is what the pipeline does today, and
#:           it is not a rule anyone wrote — clustering takes EDGES as its only input
#:           (:func:`~src.jd_core.bank.clustering.build_clusters`), so a document with
#:           no edge is never *considered*, let alone rejected.
#:
#: The two alternatives HR-223 puts to SFU HR, neither built:
#:   * ``mint_role``          — a one-of-a-kind document becomes a single-member role,
#:                              drafted and gated like any other.
#:   * ``queue_for_authoring`` — it is surfaced to the Builder as a seed for a human to
#:                              author, mirroring the ``origin: composed`` path.
#:
#: Enacting either is a code change in two more places — ``min_cluster_size`` is
#: ``Field(ge=2)`` here and ``ClusterRecord.member_count`` is ``Field(ge=2)`` in
#: ``jd_bank.cluster.models`` — which is why the decision is REGISTERED before
#: anything is built rather than settled by a knob.
SingletonRolePolicy = Literal["drop"]


class Comparison(_RuleFile):
    """Calibration for similarity, clustering and drift (``comparison.yaml``).

    Every number here is ``prior_calibration`` (HR-082 … HR-103): SFU publishes no
    similarity formula, no clone score, no cluster threshold and no drift metric.
    See the YAML header for the two that come closest — the drift escalations and
    the cloning rule — and why they still do not clear the ``sfu_rulebook`` bar.

    Two structural decisions the shape of this file *enforces*, both of them the
    duplicate-knob landmine that ``max_listed`` is on the backlog for:

    * :attr:`cluster_threshold` is **derived**, never stored. hris wrote
      ``CLUSTER_THRESHOLD = max(SIM_THRESHOLD, 0.80)``; shipping the answer as a
      third key would be two knobs holding one value with nothing keeping them in
      step. Only the two things that are actually decided are data.
    * :attr:`education_ladder` is the rulebook's **one** education ladder. hris
      held it twice (``drift._EDU_ORDINAL``, ``similarity._EDU_ORDER``); a rung's
      ordinal is now simply its index here, so drift's ordinals and similarity's
      ordinal closeness cannot disagree. The order the free-text cues are TRIED in
      is derived from it too (:attr:`education_text_rules`).
    """

    #: What a persisted neighbour/cluster was produced BY — identity, not policy.
    sim_version: str = Field(min_length=1)
    #: ...and it may only name an algorithm we implement (:data:`ClusterAlgorithm`).
    #: ``build_clusters`` DISPATCHES on this, so the stamp selects the algorithm rather
    #: than merely describing it.
    cluster_algo: ClusterAlgorithm

    #: Tier-1 dedup: how a group of N byte-identical archive files is written into
    #: ``dedup_edges`` — a star to a canonical representative (N-1 edges) or the full
    #: clique (N(N-1)/2). HR-123. Byte-identity is an EQUIVALENCE relation, so the
    #: clique's extra edges restate what transitivity already gives; the star is the
    #: minimal set of true statements that recovers the same connected component.
    exact_edge_topology: ExactEdgeTopology

    #: Education levels, LOW -> HIGH. A rung's ordinal is its index (high_school 0).
    education_ladder: tuple[str, ...] = Field(min_length=2)
    #: rung -> the lower-cased substring cues that place a requirement on it.
    education_text_cues: FrozenCueMap
    #: Which qualification KINDS an education requirement may be read out of — JDFN
    #: embeds the degree in the ``knowledge`` blob, not ``kind == education`` (HR-153).
    education_source_kinds: frozenset[str] = Field(min_length=1)

    #: Which qualification KINDS feed the skill keyword-bag (HR-149).
    skill_source_kinds: frozenset[str] = Field(min_length=1)
    #: Noise tokens dropped from the skill keyword-bag — the measured top-20 (HR-150).
    #: May be empty (no filtering) — that is exactly the mutation the bag is pinned
    #: against, so it is a representable state rather than a load error.
    skill_stopwords: frozenset[str] = Field(default_factory=frozenset)
    #: Tokens shorter than this are not skill keywords (HR-151).
    skill_min_token_len: int = Field(gt=0)

    #: sim = weight_vector*vector + weight_skill*skills + weight_seniority*seniority.
    #: The three must sum to 1.0 — that is what makes the score a 0-1 number.
    weight_vector: float = Field(ge=0.0, le=1.0)
    weight_skill: float = Field(ge=0.0, le=1.0)
    weight_seniority: float = Field(ge=0.0, le=1.0)

    #: Only surface a neighbour at or above this overall similarity (noise floor).
    sim_threshold: float = Field(ge=0.0, le=1.0)
    #: Near-identical -> reads as a true clone. Must sit at or above the noise floor.
    clone_threshold: float = Field(ge=0.0, le=1.0)
    #: Minimum idf-weighted skill overlap for two JDs to be CLUSTERED (Phase 3).
    min_cluster_skill_overlap: float = Field(ge=0.0, le=1.0)

    #: Partial credit when two skills share an ontology family but are not identical.
    family_weight: float = Field(ge=0.0, le=1.0)
    #: Catch-all families that grant NO family credit.
    non_matchable_families: frozenset[str] = Field(min_length=1)

    #: Seniority/level tokens dropped before two titles are compared.
    title_stopwords: frozenset[str] = Field(min_length=1)
    #: What an unknown signal (no experience bar, an off-ladder education) is worth.
    unknown_signal_closeness: float = Field(ge=0.0, le=1.0)
    #: Years apart at which experience closeness bottoms out (hris divided by 10.0).
    experience_span_years: float = Field(gt=0.0)

    #: The floor the DERIVED cluster threshold cannot go below.
    cluster_threshold_floor: float = Field(ge=0.0, le=1.0)
    #: Fewer members than this and it is not a redundancy cluster.
    min_cluster_size: int = Field(ge=2)

    #: Skill-set Jaccard-distance cutoffs for the drift level.
    drift_minor_at: float = Field(ge=0.0, le=1.0)
    drift_major_at: float = Field(ge=0.0, le=1.0)
    #: A material move of the experience bar, in years (>= this many).
    material_years_delta: int = Field(ge=1)
    #: A material change of supervisory scope, in direct reports (MORE than this).
    material_reports_delta: int = Field(ge=0)

    experience_years_pattern: Regex
    supervisory_reports_pattern: Regex
    #: Spelled-out year counts (JDFN writes "five years") -> int. The number words are
    #: DATA, not hardcoded in drift.py; :attr:`experience_word_year_pattern` derives the
    #: matcher from these keys, so this map is the single source of truth (HR-152).
    experience_word_numbers: FrozenRankMap
    #: Which qualification KINDS the adapter reads the experience bar from, IN ORDER —
    #: ``experience`` first (authoritative), ``knowledge`` the JDFN fallback (HR-154).
    #: A tuple, not a set: the order is the fallback policy, so it is on the hash.
    experience_source_kinds: tuple[str, ...] = Field(min_length=1)

    # ── Tier-3 role-equivalence (Phase 3.4b) — see the YAML header + HR-155…HR-160.
    #: The blended ``score_job_similarity`` two JDs must clear to be ROLE-EQUIVALENT
    #: (``DedupEdge(tier=ROLE_EQUIVALENT)``). MEASURED 0.5; ships with an adjudication
    #: sample, NOT a P/R gate (the 3.3 lesson). HR-158.
    role_equiv_threshold: float = Field(ge=0.0, le=1.0)
    #: family -> seniority BAND for the hard "conflict veto" (>``max_band_gap`` apart =
    #: never role-equivalent). ``unmapped`` is FORBIDDEN as a key — an unmapped title
    #: carries no seniority signal, so the veto must not fire on it (70% of titles are
    #: unmapped; the veto is partial BY DESIGN). The family names live here as DATA,
    #: never hardcoded in the runner (non-negotiable #2). HR-155.
    family_band_ladder: Annotated[Mapping[TitleFamily, int], AfterValidator(_freeze)]
    #: MORE than this many bands apart -> the conflict veto fires. HR-156.
    max_band_gap: int = Field(ge=0)
    #: The SOFT veto: drop a pair whose two employee groups are BOTH known and DIFFER
    #: (never when either is null). HR-157.
    group_conflict_veto: bool
    #: k nearest cosine neighbours per JD (within its ``function`` bucket) for Tier-3
    #: candidate generation — a starting value to be tuned by the adjudication sample,
    #: not a measured optimum. HR-159.
    candidate_k: int = Field(gt=0)
    #: Also seed candidates from Tier-2 ``NEAR_DUPLICATE`` edges (a near-dup IS
    #: role-equivalent, and reaches Tier-3 even when a JD has no vector). HR-160.
    seed_from_near_dup: bool

    # ── Clustering: the Phase-3.5 role-cluster runner (report-only) ──────────────
    # See the YAML header + HR-161…HR-166. The clustering runner groups JDs into role
    # clusters by connected-components over the admitted Tier-1/2/3 graph and writes
    # an HR "eyeball" report; it persists NOTHING (the Cluster table is Phase 4).
    #: Which dedup tiers connect a cluster. EXACT + NEAR are always-in; a ROLE edge is
    #: additionally gated by :attr:`cluster_role_equiv_min`. HR-161.
    cluster_tiers: frozenset[ClusterTier] = Field(min_length=1)
    #: The ROLE_EQUIVALENT edge-score gate for clustering — ABOVE the Tier-3
    #: role_equiv_threshold, because Tier-3 clusters over transitive closure and the raw
    #: role score is bimodal (41% skill-empty pairs floor ~0.52). MEASURED sweep of the
    #: largest cluster: 0.5->8884-blob, 0.7->696, 0.75->132, 0.8->61 — 0.75 is the knee
    #: where the archive-wide blob breaks. HR-162.
    cluster_role_equiv_min: float = Field(ge=0.0, le=1.0)
    #: A cluster whose MAPPED members span more than this many bands is FLAGGED
    #: (not split) for HR eyes — the cohesion cap. = ``max_band_gap`` by intent. HR-163.
    cluster_max_band_spread: int = Field(ge=0)
    #: Flag a cluster that mixes more than one KNOWN employee group (an unknown group is
    #: never a mix). HR-164.
    cluster_group_homogeneous: bool
    #: A cluster with more than this many members is FLAGGED as oversize — at gate 0.75
    #: the >50 clusters are [132, 108, 74, 57, 52], the ones needing HR eyes. HR-165.
    cluster_max_size: int = Field(gt=0)
    #: How a cluster picks its drift/report anchor (``ClusterRepresentativePolicy``).
    #: HR-166.
    cluster_representative_policy: ClusterRepresentativePolicy
    #: What becomes of a signed JD landing in NO cluster of size >= `min_cluster_size` —
    #: the one-of-a-kind job. Today: nothing at all. HR-223.
    singleton_role_policy: SingletonRolePolicy

    @field_validator("family_band_ladder")
    @classmethod
    def _bands_are_a_real_ladder(cls, ladder: Mapping[str, int]) -> Mapping[str, int]:
        """``unmapped`` carries no band, so the conflict veto never fires on it — an
        unmapped title is a "no seniority signal", not a conflict (the veto is partial
        BY DESIGN; HR-155). A band FOR it would silently veto the 70% of titles the
        HR-059 ladder cannot classify — the "gate that fires when it must not" inverse
        of this rulebook's standing "a gate that can never fire" failure."""
        if not ladder:
            raise ValueError("family_band_ladder must not be empty")
        if UNMAPPED in ladder:
            raise ValueError(
                f"family_band_ladder must not give {UNMAPPED!r} a band — an unmapped "
                f"title carries no seniority signal, so the conflict veto must not "
                f"fire on it"
            )
        return ladder

    @field_validator("non_matchable_families", "title_stopwords", "skill_stopwords")
    @classmethod
    def _tokens_are_lowercase(cls, tokens: frozenset[str]) -> frozenset[str]:
        for token in sorted(tokens):
            if not token.strip():
                raise ValueError("tokens must be non-empty")
            if token != token.strip().lower():
                raise ValueError(f"token {token!r} must be lowercase and stripped")
        return tokens

    @field_validator("education_source_kinds", "skill_source_kinds")
    @classmethod
    def _are_known_qualification_kinds(cls, kinds: frozenset[str]) -> frozenset[str]:
        unknown = sorted(kinds - _QUALIFICATION_KINDS)
        if unknown:
            raise ValueError(
                f"qualification kind(s) {unknown} are not a "
                f"QualificationKind ({sorted(_QUALIFICATION_KINDS)})"
            )
        return kinds

    @field_validator("experience_source_kinds")
    @classmethod
    def _ordered_kinds_are_known_and_unique(
        cls, kinds: tuple[str, ...]
    ) -> tuple[str, ...]:
        _no_repeats("experience_source_kinds", kinds)
        unknown = sorted(set(kinds) - _QUALIFICATION_KINDS)
        if unknown:
            raise ValueError(
                f"qualification kind(s) {unknown} are not a "
                f"QualificationKind ({sorted(_QUALIFICATION_KINDS)})"
            )
        return kinds

    @field_validator("experience_word_numbers")
    @classmethod
    def _word_numbers_are_well_formed(
        cls, mapping: Mapping[str, int]
    ) -> Mapping[str, int]:
        for word, value in mapping.items():
            if word != word.strip().lower() or not word:
                raise ValueError(f"number word {word!r} must be lowercase and stripped")
            if value < 1:
                raise ValueError(f"number word {word!r} must map to a positive int")
        return mapping

    @field_validator("education_text_cues")
    @classmethod
    def _cues_are_well_formed(
        cls, cues: Mapping[str, tuple[str, ...]]
    ) -> Mapping[str, tuple[str, ...]]:
        return _keywords_are_well_formed(cues)

    @model_validator(mode="after")
    def _the_weights_are_a_weighted_average(self) -> Comparison:
        """The three weights sum to 1.0.

        Not decoration: ``score_job_similarity`` is compared against
        :attr:`sim_threshold` and :attr:`clone_threshold`, which are 0-1 numbers. A
        rulebook whose weights sum to 1.2 would silently move every threshold.
        """
        total = self.weight_vector + self.weight_skill + self.weight_seniority
        if abs(total - 1.0) > 1e-9:
            raise ValueError(
                f"weight_vector + weight_skill + weight_seniority must sum to 1.0, "
                f"got {total}"
            )
        return self

    @model_validator(mode="after")
    def _the_thresholds_are_ordered(self) -> Comparison:
        if self.drift_minor_at >= self.drift_major_at:
            raise ValueError(
                f"drift_minor_at ({self.drift_minor_at}) must be below drift_major_at "
                f"({self.drift_major_at}) — otherwise no JD can ever be 'minor'"
            )
        if self.clone_threshold < self.sim_threshold:
            raise ValueError(
                f"clone_threshold ({self.clone_threshold}) must not sit below "
                f"sim_threshold ({self.sim_threshold}) — a clone is, at minimum, a "
                f"similar JD"
            )
        return self

    @model_validator(mode="after")
    def _the_ladder_and_its_cues_describe_the_same_rungs(self) -> Comparison:
        """One ladder, one cue table. A rung with no cues could never be read out of
        free text; cues for a rung that is not on the ladder would yield an ordinal
        the ladder cannot name."""
        _no_repeats("education_ladder", self.education_ladder)
        for rung in self.education_ladder:
            if rung != rung.strip().lower():
                raise ValueError(f"education rung {rung!r} must be lowercase")
        rungs = set(self.education_ladder)
        if set(self.education_text_cues) != rungs:
            raise ValueError(
                f"education_text_cues must give cues for every rung of "
                f"education_ladder and no other; got "
                f"{sorted(self.education_text_cues)} for {sorted(rungs)}"
            )
        return self

    @property
    def cluster_threshold(self) -> float:
        """The edge score two JDs must clear to be clustered — **derived**.

        hris: ``CLUSTER_THRESHOLD = max(SIM_THRESHOLD, 0.80)``. Cluster only on
        strong edges (well above the per-JD "show me similar" floor) to favour
        precision — but never *below* that floor, whatever HR does to it. Computed,
        so the two knobs cannot fall out of step; there is no third key holding the
        answer.
        """
        return max(self.sim_threshold, self.cluster_threshold_floor)

    @property
    def education_text_rules(self) -> tuple[tuple[str, tuple[str, ...]], ...]:
        """``(rung, cues)`` in the order they are TRIED — most senior rung first.

        Derived from :attr:`education_ladder` (reversed), not written down a second
        time. It is what makes "Master's degree" a *masters* rather than the generic
        "degree" -> *bachelors* rung: first match wins, seniors go first.
        """
        return tuple(
            (rung, self.education_text_cues[rung])
            for rung in reversed(self.education_ladder)
        )

    def education_ordinal(self, rung: str | None) -> int | None:
        """``rung``'s position on the ladder, or ``None`` if it is not a rung."""
        if rung is None or rung not in self.education_ladder:
            return None
        return self.education_ladder.index(rung)

    @property
    def experience_word_year_pattern(self) -> re.Pattern[str] | None:
        """The spelled-out-years matcher — **derived** from the word-number map.

        ``None`` when the map is empty (word support off, digits still work). Words are
        tried LONGEST-first so "seventeen" cannot be shadowed by "seven", and the count
        must be followed by "year" exactly as :attr:`experience_years_pattern` requires,
        so a bare determiner ("an equivalent combination") never reads as a year count.
        Not a stored key: a second copy of the number words next to the map is the
        ``max_listed`` duplicate-knob landmine.
        """
        if not self.experience_word_numbers:
            return None
        words = sorted(self.experience_word_numbers, key=len, reverse=True)
        alternation = "|".join(re.escape(word) for word in words)
        return re.compile(rf"\b({alternation})\b\s*\+?\s*year", re.IGNORECASE)


class GradeBand(BaseModel):
    """A grade's lower score cutoff (``score >= min_score`` -> ``grade``)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    min_score: float = Field(ge=0.0, le=100.0)
    grade: JDGrade


class Scoring(_RuleFile):
    """The score scale, severity penalties, decay, and grade bands
    (``scoring.yaml``)."""

    #: The perfect-JD baseline penalties are subtracted from, and the floor the
    #: score bottoms out at. Calibration, therefore data — hris hardcoded the
    #: baseline as a literal ``100.0`` in Python.
    max_score: float = Field(gt=0.0, le=100.0)
    min_score: float = Field(ge=0.0, lt=100.0)
    severity_penalty: FrozenPenaltyMap
    severity_decay: float = Field(ge=0.0, le=1.0)
    grade_bands: tuple[GradeBand, ...] = Field(min_length=1)
    fallback_grade: JDGrade

    @field_validator("severity_penalty")
    @classmethod
    def _covers_every_severity(
        cls, penalties: Mapping[JDIssueSeverity, float]
    ) -> Mapping[JDIssueSeverity, float]:
        missing = _SEVERITIES - set(penalties)
        if missing:
            raise ValueError(
                f"severity_penalty must define every JDIssueSeverity; "
                f"missing {sorted(missing)}"
            )
        return penalties

    @model_validator(mode="after")
    def _score_range_is_ordered(self) -> Scoring:
        if self.min_score >= self.max_score:
            raise ValueError("min_score must be less than max_score")
        unreachable = [
            b.grade for b in self.grade_bands if b.min_score > self.max_score
        ]
        if unreachable:
            raise ValueError(
                f"grade band(s) {unreachable} sit above max_score "
                f"({self.max_score}) and can never be awarded"
            )
        return self

    @model_validator(mode="after")
    def _bands_are_ordered_and_complete(self) -> Scoring:
        for upper, lower in itertools.pairwise(self.grade_bands):
            if upper.min_score <= lower.min_score:
                raise ValueError(
                    "grade_bands must be in strictly descending min_score order"
                )
        grades = [band.grade for band in self.grade_bands]
        if len(set(grades)) != len(grades):
            raise ValueError("grade_bands must not repeat a grade")
        if self.fallback_grade in grades:
            raise ValueError(
                f"fallback_grade {self.fallback_grade!r} must not also be a band grade"
            )
        return self

    def grade_for(self, score: float) -> JDGrade:
        """The grade for ``score`` — the first band it clears, else the fallback.

        Pure data lookup over the bands (no scoring logic); the bands are
        validated strictly descending, so every score maps to exactly one grade.
        """
        for band in self.grade_bands:
            if score >= band.min_score:
                return band.grade
        return self.fallback_grade


class RuleSpec(BaseModel):
    """One deterministic gate's catalogued metadata + copy.

    The catalog — not the validator — owns a rule's ``category``, ``section``,
    ``default_severity`` and its message / recommendation wording. Validators
    supply only the computed values a template interpolates.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rule_id: str = Field(min_length=1, max_length=64)
    category: JDIssueCategory
    section: SFUSection
    #: Which document TEMPLATE this rule can judge. **Required, with no default** — the
    #: same move P1.3 made with ``tier``: a rule must not be filed against a form by
    #: omission, which is exactly how one undifferentiated ruleset came to be applied to
    #: two different SFU forms.
    #:
    #: ⚠ A statement of FACT about the form, not a policy. Measured over the live
    #: archive, four rules fired on **100%** of CUPE documents because the WJQ
    #: questionnaire does not contain the sections they check (0.0% have a Problem
    #: Solving section; 3.1% an Impact of Decision Making one) — and this rulebook
    #: already holds that a rule which cannot NOT fire is a constant subtracted from
    #: every score, not a quality signal (see ``evaluable``). Whether SFU's
    #: *boilerplate* requirements ought to apply to a CUPE JD is a genuine policy
    #: question, registered as one (HR-201) rather than settled by a value here.
    applies_to: tuple[JDTemplate, ...] = Field(min_length=1)
    source_part: str = Field(min_length=1)  # the guide part, e.g. "Part 2B"
    default_severity: JDIssueSeverity
    title: str = Field(min_length=1)
    owner: RuleOwner = "deterministic"
    #: May the deterministic engine raise this rule at all? ``false`` means the parsed
    #: JD does not carry the data the rule judges, so the finding it would emit is
    #: **unfalsifiable** — it fires on every document, by construction, and a rule that
    #: cannot NOT fire is a constant subtracted from every score, not a quality signal.
    #: The rule stays catalogued (its text, severity and rulebook citation are real, and
    #: the register keeps the record of why it is silent); ``evaluate_jd_rules`` simply
    #: does not emit it. Flip this to ``true`` and it is raised again with no code
    #: change — which is what reinstating it costs once a producer populates its input.
    #: See ``RuleCatalog.unevaluable_rule_ids`` (HR-121) — the registered view.
    evaluable: bool = True
    #: variant name -> template (``default`` unless a gate has several phrasings)
    messages: FrozenStrMap
    recommendations: FrozenStrMap

    @model_validator(mode="after")
    def _copy_is_complete(self) -> RuleSpec:
        if not self.messages:
            raise ValueError(f"rule {self.rule_id!r} has no message templates")
        if set(self.messages) != set(self.recommendations):
            raise ValueError(
                f"rule {self.rule_id!r}: messages and recommendations must carry "
                f"the same variant keys, got {sorted(self.messages)} vs "
                f"{sorted(self.recommendations)}"
            )
        for key, template in {**self.messages, **self.recommendations}.items():
            if not template.strip():
                raise ValueError(f"rule {self.rule_id!r}: variant {key!r} is empty")
        return self

    def render(self, variant: str, context: Mapping[str, Any]) -> tuple[str, str]:
        """The ``(message, recommendation)`` for ``variant``, interpolated.

        Raises:
            RulesError: the variant is unknown, or a template names a placeholder
                the caller did not supply — both are rulebook/validator drift and
                must fail loudly rather than emit a half-rendered finding.
        """
        try:
            message = self.messages[variant]
            recommendation = self.recommendations[variant]
        except KeyError as exc:
            raise RulesError(
                f"rule {self.rule_id!r} has no message variant {variant!r}; "
                f"known: {sorted(self.messages)}"
            ) from exc
        try:
            return message.format(**context), recommendation.format(**context)
        except (KeyError, IndexError) as exc:
            raise RulesError(
                f"rule {self.rule_id!r} variant {variant!r}: template placeholder "
                f"{exc} was not supplied"
            ) from exc


class RuleCatalog(_RuleFile):
    """The rule catalog + checklist presentation data (``rule_catalog.yaml``)."""

    rules: tuple[RuleSpec, ...] = Field(min_length=1)
    #: the SFU template sections, in template order ("general" is not one of them)
    section_order: tuple[SFUSection, ...] = Field(min_length=1)
    section_labels: FrozenLabelMap
    #: where an *uncatalogued* (LLM) finding lands, by its category
    category_fallback_section: FrozenFallbackMap

    @model_validator(mode="after")
    def _catalog_is_consistent(self) -> RuleCatalog:
        ids = [spec.rule_id for spec in self.rules]
        duplicates = sorted({rid for rid in ids if ids.count(rid) > 1})
        if duplicates:
            raise ValueError(f"duplicate rule_id(s): {duplicates}")

        if GENERAL_SECTION in self.section_order:
            raise ValueError(
                f"{GENERAL_SECTION!r} is the cross-cutting bucket, not a template "
                f"section: it must not appear in section_order"
            )
        if len(set(self.section_order)) != len(self.section_order):
            raise ValueError("section_order must not repeat a section")

        unlabelled = _SECTIONS - set(self.section_labels)
        if unlabelled:
            raise ValueError(f"section_labels is missing {sorted(unlabelled)}")

        uncovered = _CATEGORIES - set(self.category_fallback_section)
        if uncovered:
            raise ValueError(
                f"category_fallback_section must cover every JDIssueCategory; "
                f"missing {sorted(uncovered)}"
            )
        return self

    @property
    def by_id(self) -> Mapping[str, RuleSpec]:
        """Every rule, keyed by ``rule_id`` (the lookup validators use)."""
        return _freeze({spec.rule_id: spec for spec in self.rules})

    @property
    def unevaluable_rule_ids(self) -> tuple[str, ...]:
        """The rules the deterministic engine must NOT raise — a *derived* view.

        Derived, exactly as :attr:`GatePolicy.blocking_rule_ids` is, and registered the
        same way (HR-121): flip ``evaluable`` on ANY rule and this set moves, so the
        drift check breaks the build until someone tells HR. There is no second list to
        keep in step with the flags.

        Today it holds one rule, and it holds it for a reason that is a fact about the
        parser rather than an opinion about SFU: ``SFU-STRUCT-HOW-WHY`` asks whether
        each duty spells out HOW and WHY, and reads ``SFUDuty.how_why`` — a field the
        deterministic segmenter (``segmenter.py``: "``how_why`` left empty") **never
        populates**. So ``not d.how_why`` was true for every duty of every JD: the rule
        fired on 77.7% of the new era, 99.4% of current practice, and **100% of the 628
        JDs the bar would approve** (Phase 2.5 baseline). It was not measuring the
        archive; it was measuring our parser.

        Muting it to ``info`` would have been the wrong fix and was checked rather than
        assumed: ``info`` costs zero score, so scores would have risen — while the
        finding still landed on every JD in every report. The constant would have been
        hidden, not removed.
        """
        return tuple(sorted(spec.rule_id for spec in self.rules if not spec.evaluable))

    @property
    def rules_by_severity(self) -> Mapping[str, tuple[str, ...]]:
        """The rule ids at each severity — the *second route to blocking*.

        A rule does not only block approval by being named in a gate's
        ``rule_ids``: :class:`SeverityFloorGate` blocks on *any* finding at or
        above its ``min_severity``, so raising a rule's ``default_severity`` to
        the floor silently promotes it to blocking. Membership of these tiers is
        therefore a policy fact, and the HR decision register pins the tiers that
        reach the floor — demote or promote any rule across it and the build
        fails.
        """
        by_severity: dict[str, list[str]] = {severity: [] for severity in _SEVERITIES}
        for spec in self.rules:
            by_severity[spec.default_severity].append(spec.rule_id)
        return _freeze(
            {
                severity: tuple(sorted(rule_ids))
                for severity, rule_ids in by_severity.items()
            }
        )

    def spec(self, rule_id: str) -> RuleSpec:
        """The rule ``rule_id``, or :class:`RulesError` if it is not catalogued."""
        try:
            return self.by_id[rule_id]
        except KeyError as exc:
            raise RulesError(f"unknown rule_id {rule_id!r}") from exc

    def section_for(self, category: JDIssueCategory, rule_id: str | None) -> SFUSection:
        """The SFU section a finding belongs to: its rule's section when
        catalogued, else the category fallback (an LLM finding)."""
        if rule_id is not None and rule_id in self.by_id:
            return self.by_id[rule_id].section
        return self.category_fallback_section.get(category, GENERAL_SECTION)

    def label(self, section: SFUSection) -> str:
        """The human label for ``section`` (validated to exist at load)."""
        return self.section_labels[section]


# --- approval gates (gates.yaml) ---------------------------------------------


class _GateBase(BaseModel):
    """What every approval gate carries, whatever it measures.

    ``reason`` is a ``str.format`` template — the copy a blocked decision explains
    itself with, in rulebook terms. It is validated against its gate type's
    placeholder set **at load**, so the gate runner (a pure function over JD state
    that must never raise) can always render it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    gate_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1)
    source_part: str = Field(min_length=1)  # the rulebook part the gate enforces
    reason: str = Field(min_length=1)
    #: May a human reviewer waive this gate? Per CLAUDE.md §1 an override always
    #: requires a written reason; a non-overridable gate cannot be waived at all.
    overridable: bool

    def render(self, context: Mapping[str, Any]) -> str:
        """``reason``, interpolated with the values the runner computed.

        Raises:
            RulesError: the template names a placeholder the runner does not
                supply, or applies a format spec the value does not support. Both
                are policy drift and are caught at load (see
                :meth:`GatePolicy._reason_templates_render`), never mid-decision.
        """
        try:
            return self.reason.format(**context)
        except (KeyError, IndexError, ValueError) as exc:
            raise RulesError(
                f"gate {self.gate_id!r}: reason template placeholder {exc} is not "
                f"one this gate can supply ({sorted(context)})"
            ) from exc

    def probe_context(self) -> dict[str, Any]:  # pragma: no cover - overridden
        """A dummy context with exactly the placeholders this gate type supplies.

        The load-time proof that ``reason`` renders. Subclasses must override.
        """
        raise NotImplementedError


class BlockingRulesGate(_GateBase):
    """Never approve if any of these catalogued rules fired ("never approve if…").

    ``rule_ids`` is cross-checked against ``rule_catalog.yaml`` when the whole
    rulebook is assembled — an unknown rule_id is a load error, not a gate that
    silently never fires.
    """

    type: Literal["blocking_rules"]
    rule_ids: tuple[str, ...] = Field(min_length=1)

    @field_validator("rule_ids")
    @classmethod
    def _are_unique(cls, rule_ids: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(rule_ids)) != len(rule_ids):
            raise ValueError("rule_ids must not repeat a rule")
        return rule_ids

    def probe_context(self) -> dict[str, Any]:
        return {"count": 1, "rule_ids": "SFU-EXAMPLE"}


class SeverityFloorGate(_GateBase):
    """Never approve while any finding sits at ``min_severity`` or above.

    Unlike a blocking-rule gate this also catches findings with no ``rule_id`` at
    all — i.e. the Phase-5 LLM pass.
    """

    type: Literal["severity_floor"]
    min_severity: JDIssueSeverity

    def probe_context(self) -> dict[str, Any]:
        return {
            "count": 1,
            "rule_ids": "SFU-EXAMPLE",
            "min_severity": self.min_severity,
        }


class ScoreFloorGate(_GateBase):
    """Never approve below this ``overall_score``."""

    type: Literal["score_floor"]
    min_score: float = Field(ge=0.0, le=100.0)

    def probe_context(self) -> dict[str, Any]:
        return {"score": 0.0, "min_score": self.min_score}


class GradeFloorGate(_GateBase):
    """Never approve below this :data:`JDGrade` (ranked by ``grade_order``)."""

    type: Literal["grade_floor"]
    min_grade: JDGrade

    def probe_context(self) -> dict[str, Any]:
        return {"grade": self.min_grade, "min_grade": self.min_grade}


#: One gate, discriminated by its ``type`` — the set of things a policy can measure.
GateSpec = Annotated[
    BlockingRulesGate | SeverityFloorGate | ScoreFloorGate | GradeFloorGate,
    Field(discriminator="type"),
]


class GatePolicy(_RuleFile):
    """The approval policy (``gates.yaml``): "never approve if…", as data.

    Every parameter the gate runner uses to reach a decision is here — the
    blocking rule-id sets, the severity / score / grade floors, each gate's
    overridability, its reason copy and its rulebook ``source_part``. Nothing in
    :mod:`src.jd_core.quality.gates` decides anything this file does not say.
    """

    #: JDIssueSeverity, least severe first (the rank the severity floor uses).
    severity_order: tuple[JDIssueSeverity, ...] = Field(min_length=1)
    #: JDGrade, worst first (the rank the grade floor uses).
    grade_order: tuple[JDGrade, ...] = Field(min_length=1)
    #: How many rule_ids / evidence snippets one blocked reason may cite.
    max_listed: int = Field(gt=0)
    gates: tuple[GateSpec, ...] = Field(min_length=1)

    @field_validator("severity_order")
    @classmethod
    def _ranks_every_severity(
        cls, order: tuple[JDIssueSeverity, ...]
    ) -> tuple[JDIssueSeverity, ...]:
        if set(order) != _SEVERITIES or len(set(order)) != len(order):
            raise ValueError(
                f"severity_order must rank every JDIssueSeverity exactly once; "
                f"got {list(order)}"
            )
        return order

    @field_validator("grade_order")
    @classmethod
    def _ranks_every_grade(cls, order: tuple[JDGrade, ...]) -> tuple[JDGrade, ...]:
        if set(order) != _GRADES or len(set(order)) != len(order):
            raise ValueError(
                f"grade_order must rank every JDGrade exactly once; got {list(order)}"
            )
        return order

    @model_validator(mode="after")
    def _gate_ids_are_unique(self) -> GatePolicy:
        ids = [gate.gate_id for gate in self.gates]
        duplicates = sorted({gid for gid in ids if ids.count(gid) > 1})
        if duplicates:
            raise ValueError(f"duplicate gate_id(s): {duplicates}")
        return self

    @model_validator(mode="after")
    def _reason_templates_render(self) -> GatePolicy:
        """Every gate's copy renders with the placeholders its type supplies.

        Proving this at load is what lets the runner promise it never raises on a
        JD: a template that names something the runner cannot compute is caught
        here, not while deciding whether an HR reviewer may approve.
        """
        for gate in self.gates:
            gate.render(gate.probe_context())
        return self

    @property
    def by_id(self) -> Mapping[str, GateSpec]:
        """Every gate, keyed by ``gate_id``."""
        return _freeze({gate.gate_id: gate for gate in self.gates})

    @property
    def blocking_rule_ids(self) -> frozenset[str]:
        """Every rule the policy will refuse to approve over ("never approve if…").

        A *derived* view of the whole policy, and the single most reviewable thing
        in it: the HR decision register pins this set, so promoting or demoting
        ANY rule — in any gate — breaks the build until the register says so.
        """
        return frozenset(
            rule_id
            for gate in self.gates
            if isinstance(gate, BlockingRulesGate)
            for rule_id in gate.rule_ids
        )

    @property
    def non_overridable_gate_ids(self) -> frozenset[str]:
        """The gates NO reviewer may waive, even with a written reason.

        The other derived view the register pins: removing a reviewer's discretion
        (or handing it back) is a policy change, and this is the one value that
        moves whichever gate's ``overridable`` flag is flipped.
        """
        return frozenset(gate.gate_id for gate in self.gates if not gate.overridable)

    def severity_rank(self, severity: JDIssueSeverity) -> int:
        """``severity``'s rank — higher is worse. Total, by construction."""
        return self.severity_order.index(severity)

    def grade_rank(self, grade: JDGrade) -> int:
        """``grade``'s rank — higher is better. Total, by construction."""
        return self.grade_order.index(grade)


# --- the HR decision register (decision_register.yaml) -----------------------
#
# The register is DATA, not a document, for one reason: a prose register rots
# silently, and a rotted register is worse than none — it *looks* like the policy
# was ratified. As data it is cross-checked against the rules it describes:
# `resolve_config_path` proves every entry still points at a live config key (at
# load — a renamed key is a `RulesError`), and `check_register` proves every
# `current_default` still equals the live value and every parameter on the
# decision surface is either registered or explicitly exempted (at `get_rules`
# and in the gate suite). Tuning a threshold without telling HR breaks the build.


#: Where a shipped default came from. The single most useful column for HR: it
#: separates "SFU already decided this, we transcribed it" from "we made it up".
DecisionProvenance = Literal[
    # Transcribed from SFU's published rulebook / Toolkit. `source_part` required.
    "sfu_rulebook",
    # Inherited from the hris pipeline's calibration (RULES_VERSION
    # jd_rules_sfu_v3). Not an SFU-published number.
    "prior_calibration",
    # JD Bank's own default. Nobody has ratified it. These are what HR must look
    # at first.
    "our_invention",
]

#: Where a decision stands. `open` = we defaulted it; `ratified` = HR decided it;
#: `deferred` = HR consciously postponed it (a decision in its own right).
DecisionStatus = Literal["open", "ratified", "deferred"]

#: WHO IS ASKED. The register does two incompatible jobs: it is the list of policy
#: calls SFU HR must sign, AND the completeness ledger that stops an engineer tuning
#: a threshold silently. The second job requires registering embedding dimensions and
#: MinHash band counts — parameters HR must never be handed. Undifferentiated, the
#: workshop ask is unanswerable, which is exactly what happened.
#:
#: This tier splits the two WITHOUT dropping an entry: every parameter stays
#: registered and every build-breaking check still covers all of them. Only the
#: AUDIENCE changes.
DecisionTier = Literal[
    # The answer changes what PASSES, FAILS, BLOCKS or SCORES — or it is SFU's own
    # published wording. HR is accountable; the bar is unsigned until they rule.
    # This tier, and only this tier, is the workshop ask.
    "hr_policy",
    # The answer changes what a reviewer is SHOWN, or what a DRAFT contains before a
    # human rules on it — never whether a JD passes. HR may object, and should be
    # able to find it; the default is legitimate without a signature.
    "hr_informed",
    # Plumbing: model names, dimensions, timeouts, retries, extraction regexes, index
    # parameters. A wrong value is an engineering bug, not a policy error. Registered
    # so it cannot drift silently — never put in front of HR.
    "technical",
]

#: The field a list-of-models is addressed by in a config path, in priority order
#: — so a path names a gate/rule/title/grade by its stable id, never by a list
#: index (which reordering the YAML would silently re-point).
_IDENTITY_FIELDS: Final[tuple[str, ...]] = ("gate_id", "rule_id", "key", "grade")


class ConfigRef(BaseModel):
    """Where a decision is configured: the YAML file, and a dotted key path.

    ``path`` is rooted at the :class:`Rules` field of the same name as the file's
    stem (``gates.yaml`` -> ``gates.…``), and is resolved against the *real loaded
    rules* by :func:`resolve_config_path`. It is deliberately expressive enough to
    name the thing that is actually decided:

    * ``thresholds.duties_max``                    — a scalar field
    * ``gates.SFU-APPROVE-SCORE-FLOOR.min_score``  — a gate, by its ``gate_id``
    * ``scoring.grade_bands.C.min_score``          — a band, by its ``grade``
    * ``scoring.severity_penalty.high``            — a mapping entry
    * ``coded_terms.low``                          — a whole lexicon tier
    * ``action_verbs.approved.accountable``        — membership of a set (bool)
    * ``gates.blocking_rule_ids``                  — a *derived* view: the whole
      "never approve if…" set, so promoting or demoting ANY rule breaks the build
    * ``segmentation.era_old_max_year``            — a rule file that is registered and
      drift-checked but deliberately NOT hashed into ``rules_version``
      (:data:`_UNHASHED_FILES`)
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    file: str = Field(min_length=1)
    path: str = Field(min_length=1)

    @field_validator("file")
    @classmethod
    def _is_a_rule_file(cls, name: str) -> str:
        if name not in RULE_FILES or name == REGISTER_FILE:
            raise ValueError(
                f"config.file must be one of the rule files "
                f"{sorted(set(RULE_FILES) - {REGISTER_FILE})}, got {name!r}"
            )
        return name

    @model_validator(mode="after")
    def _path_is_rooted_in_the_file(self) -> ConfigRef:
        root = self.file.removesuffix(".yaml")
        if self.path.split(".")[0] != root:
            raise ValueError(
                f"config path {self.path!r} must start with {root!r} — it names a "
                f"key in {self.file}"
            )
        if any(not segment for segment in self.path.split(".")):
            raise ValueError(f"config path {self.path!r} has an empty segment")
        return self

    def __str__(self) -> str:
        return f"{self.file} :: {self.path}"


class HRDecision(BaseModel):
    """One policy call SFU HR must make — and what we ship until they do."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^HR-\d{3}$")
    #: The decision, in HR's language — not the parameter's name.
    question: str = Field(min_length=1)
    config: ConfigRef
    #: What we ship today. Cross-checked against the live value (`check_register`)
    #: — this is what makes "review the config against the register" real.
    current_default: Any = None
    provenance: DecisionProvenance
    #: The rulebook part the default is transcribed from. Required for — and only
    #: meaningful for — `sfu_rulebook` provenance.
    source_part: str | None = None
    why_it_matters: str = Field(min_length=1)
    impact_if_changed: str = Field(min_length=1)
    #: Who is asked. REQUIRED and deliberately without a default: a new parameter
    #: must not be filed into a tier by omission — that is precisely how 197
    #: undifferentiated entries accumulated in the first place.
    tier: DecisionTier
    status: DecisionStatus = "open"
    decided_by: str | None = None
    decided_on: dt.date | None = None
    decision_note: str | None = None

    @model_validator(mode="after")
    def _provenance_cites_its_source(self) -> HRDecision:
        if self.provenance == "sfu_rulebook" and not (self.source_part or "").strip():
            raise ValueError(
                f"{self.id}: provenance 'sfu_rulebook' must cite a source_part"
            )
        if self.provenance != "sfu_rulebook" and self.source_part is not None:
            raise ValueError(
                f"{self.id}: source_part is only meaningful for 'sfu_rulebook' "
                f"provenance — {self.provenance!r} defaults are not in the rulebook"
            )
        return self

    @model_validator(mode="after")
    def _decision_fields_match_the_status(self) -> HRDecision:
        """A ratified entry carries who decided, when, and what they said; an open
        one must not (an open decision with a decider is a lie in the register)."""
        decided = {
            "decided_by": self.decided_by,
            "decided_on": self.decided_on,
            "decision_note": self.decision_note,
        }
        if self.status == "ratified":
            missing = sorted(k for k, v in decided.items() if v is None)
            if missing:
                raise ValueError(
                    f"{self.id}: a ratified decision must record {missing}"
                )
        elif self.status == "open":
            present = sorted(k for k, v in decided.items() if v is not None)
            if present:
                raise ValueError(
                    f"{self.id}: an open decision must not record {present} — "
                    f"set status to 'ratified' or 'deferred'"
                )
        return self


class TrivialExemption(BaseModel):
    """A decision-surface parameter that is NOT a policy call at this path, and why.

    The escape hatch that keeps the coverage check honest: it is explicit, it is
    reviewed, and it must say *why*. A parameter that is neither registered nor
    exempted breaks the build.

    Two honest kinds of exemption, and no third:

    * **not a decision at all** — presentation, or definitional given something
      else (``scoring.fallback_grade`` is F because F is what sits below the last
      band).
    * **decided elsewhere** — ``covered_by`` names the register entry that pins
      it. Each gate's ``overridable`` flag is a member of the un-waivable set that
      HR-005 pins as a whole, so flipping any one of them still breaks the build;
      registering all fourteen separately would only add noise.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    config: ConfigRef
    reason: str = Field(min_length=30)
    #: The HR-### entry that carries this decision, when it is decided elsewhere.
    #: Validated against the register's ids — a dangling reference is a load error.
    covered_by: str | None = Field(default=None, pattern=r"^HR-\d{3}$")


class DecisionRegister(_RuleFile):
    """The HR decision register (``decision_register.yaml``)."""

    decisions: tuple[HRDecision, ...] = Field(min_length=1)
    trivial: tuple[TrivialExemption, ...] = Field(default=())

    @model_validator(mode="after")
    def _ids_and_paths_are_unique(self) -> DecisionRegister:
        ids = [d.id for d in self.decisions]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        if duplicates:
            raise ValueError(f"duplicate decision id(s): {duplicates}")

        registered = [d.config.path for d in self.decisions]
        exempt = [t.config.path for t in self.trivial]
        both = sorted(set(registered) & set(exempt))
        if both:
            raise ValueError(
                f"config path(s) {both} are both registered and declared trivial — "
                f"a parameter is a decision or it is not"
            )
        for label, paths in (("registered", registered), ("trivial", exempt)):
            repeats = sorted({p for p in paths if paths.count(p) > 1})
            if repeats:
                raise ValueError(f"duplicate {label} config path(s): {repeats}")

        dangling = sorted(
            {
                t.covered_by
                for t in self.trivial
                if t.covered_by is not None and t.covered_by not in set(ids)
            }
        )
        if dangling:
            raise ValueError(
                f"trivial exemption(s) name covered_by decision id(s) that do not "
                f"exist: {dangling}"
            )
        return self

    @property
    def by_id(self) -> Mapping[str, HRDecision]:
        return _freeze({d.id: d for d in self.decisions})

    @property
    def registered_paths(self) -> frozenset[str]:
        """Every config path the register pins a ``current_default`` for."""
        return frozenset(d.config.path for d in self.decisions)

    @property
    def exempt_paths(self) -> frozenset[str]:
        """Every config path explicitly declared not-a-decision."""
        return frozenset(t.config.path for t in self.trivial)

    def by_status(self, status: DecisionStatus) -> tuple[HRDecision, ...]:
        in_status = (d for d in self.decisions if d.status == status)
        return tuple(sorted(in_status, key=lambda d: d.id))

    def by_tier(self, tier: DecisionTier) -> tuple[HRDecision, ...]:
        """Every decision in one audience tier — ``hr_policy`` is the workshop ask."""
        in_tier = (d for d in self.decisions if d.tier == tier)
        return tuple(sorted(in_tier, key=lambda d: d.id))


# --- the rules' content identity (what a ValidationReport is stamped with) ----

#: SemVer's build-metadata separator, between the declared version and the digest.
VERSION_SEPARATOR: Final[str] = "+"

#: How much of the digest the stamped version carries. A git short-sha: readable,
#: and 48 bits is far more than a rulebook of ~12 files needs.
CONTENT_HASH_LENGTH: Final[int] = 12


def _canonical(value: Any) -> Any:
    """``value`` as order-stable, JSON-encodable plain data.

    The canonical form is what makes the content hash an *identity* rather than a
    checksum of a file's bytes: a model is its sorted fields, a mapping its sorted
    keys, a set its sorted members (order is not policy), a sequence its items in
    order (order IS policy — ``family_match_order`` decides overlaps), and a compiled
    regex is its source plus its flags.
    """
    if isinstance(value, BaseModel):
        return {
            field: _canonical(getattr(value, field))
            for field in sorted(type(value).model_fields)
        }
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if isinstance(value, re.Pattern):
        compiled = cast(re.Pattern[str], value)
        return {"pattern": compiled.pattern, "flags": compiled.flags}
    if isinstance(value, Mapping):
        return {str(key): _canonical(value[key]) for key in sorted(value, key=str)}
    if isinstance(value, Set):
        return sorted((_canonical(member) for member in value), key=repr)
    if isinstance(value, Sequence):
        return [_canonical(item) for item in value]
    raise RulesError(  # pragma: no cover - defensive
        f"rule data of type {type(value).__name__} cannot be canonicalised; the "
        f"content hash would silently stop tracking it"
    )


def _hash_payload(canonicalised: Mapping[str, Any]) -> str:
    """SHA-256 over already-canonicalised data. The one place the bytes are decided,
    so a digest taken over a SUBSET of a file's fields is byte-comparable with one
    taken over all of them."""
    payload = json.dumps(
        {name: canonicalised[name] for name in sorted(canonicalised)},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _content_hash(rule_files: Mapping[str, _RuleFile]) -> str:
    """SHA-256 over the canonicalised rule files. Pure, portable, deterministic."""
    return _hash_payload({name: _canonical(rule_files[name]) for name in rule_files})


class Rules(BaseModel):
    """The whole validated rulebook — one frozen object, one ``version``.

    :attr:`version` is **derived from the rule content** (see
    :meth:`content_hash`), not declared. Before Phase 2.5 it was the literal string
    every YAML carried, and it tracked nothing: the rules under ``jd_rules_sfu_v3``
    changed materially across 2.2, 2.3 and 2.4 (new files, new gates, 45 new
    decisions) while the string every ``ValidationReport`` was stamped with stood
    still. Two reports stamped ``v3`` could have been produced by different
    rulebooks — a false audit trail (CLAUDE.md non-negotiable #6), about to have the
    archive baseline pinned to it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The human-readable version every rules YAML carries (``jd_rules_sfu_v4``).
    #: Bumped by hand when the rulebook changes in a way HR should be told about.
    declared_version: str = Field(min_length=1)
    thresholds: Thresholds
    action_verbs: ActionVerbs
    coded_terms: CodedTerms
    qualifications: Qualifications
    markers: Markers
    patterns: Patterns
    textnorm: TextNorm
    #: On the register, but NOT in the content hash — see :class:`Segmentation`.
    segmentation: Segmentation
    titles: Titles
    boilerplate: Boilerplate
    hay_signals: HaySignalRules
    comparison: Comparison
    scoring: Scoring
    rule_catalog: RuleCatalog
    gates: GatePolicy
    #: On the register, but NOT in the content hash — see :class:`Embeddings`.
    embeddings: Embeddings
    #: On the register, but NOT in the content hash — see :class:`Dedup`.
    dedup: Dedup
    #: On the register AND in the content hash — see :class:`Wjq` (Phase 3.4).
    wjq: Wjq
    #: On the register, but NOT in the content hash — see :class:`Harmonization`.
    harmonization: Harmonization
    #: On the register, but NOT in the content hash — see :class:`Rewrite` (Phase 4.2a).
    rewrite: Rewrite
    #: On the register, but NOT in the content hash — see :class:`QualityAuditRules`
    #: (Phase 4.2b).
    quality: QualityAuditRules
    #: On the register, but NOT in the content hash — see :class:`FunctionalFamilies`
    #: (Phase A2).
    functional_families: FunctionalFamilies
    org_units: OrgUnits
    #: On the register, but NOT in the content hash — see :class:`Classification`
    #: (Track P, P3f). ⚠ It moves ``PARSER_VERSION`` instead.
    classification: Classification
    #: On the register, but NOT in the content hash — see :class:`CupeForm` (Track J1).
    cupe_form: CupeForm
    #: On the register, but NOT in the content hash — see :class:`ApsaForm` (Track J4).
    apsa_form: ApsaForm
    #: On the register, but NOT in the content hash — see :class:`CompRequisition`
    #: (Track K3).
    comp_requisition: CompRequisition
    #: On the register, but NOT in the content hash — see :class:`Search` (Track I3).
    search: Search
    decision_register: DecisionRegister

    def thresholds_for(self, template: JDTemplate) -> Thresholds:
        """The numeric profile that judges a document of ``template`` (CUPE Phase C).

        ``jdfn`` is the top-level block itself — the shared values ARE the JDFN
        profile, which is why introducing a second form moved none of the paths HR's
        register entries already name. Any other template overlays its own block.

        **Re-validated, not patched.** The overlay is re-run through ``Thresholds``
        rather than assigned with ``model_copy(update=…)``, so a profile that resolves
        to an inverted range (``duties_min`` above the shared ``duties_max``, say)
        raises here instead of silently producing a validator that can never fire.
        """
        if template == DEFAULT_TEMPLATE:
            return self.thresholds
        data = self.thresholds.model_dump()
        data.update(self.thresholds.wjq.model_dump())
        return Thresholds(**data)

    def harmonization_for(self, template: JDTemplate) -> Harmonization:
        """The merge policy for a cluster of ``template`` members (CUPE Phase E).

        The same overlay ``thresholds_for`` performs, for the same reason and with the
        same re-validation. What made it necessary is measured: 95.4% of CUPE source
        documents carry ``additional_context``, averaging 5,524 characters — because
        that field is where the WJQ's **seven point-factor sections** live — and the
        JDFN policy is ``drop``, chosen when the field held noisy per-member notes. So
        the harmonizer was discarding half the CUPE form. (Verified on the live Bank:
        0 of 553 CUPE drafts carried any context at all.)
        """
        if template == DEFAULT_TEMPLATE:
            return self.harmonization
        data = self.harmonization.model_dump()
        data.update(self.harmonization.wjq.model_dump())
        return Harmonization(**data)

    @property
    def content_hash(self) -> str:
        """SHA-256 over the canonicalised rule data — the rules' content identity.

        Deterministic and portable: computed from the *loaded models*, so YAML key
        order, comments, quoting and line wrapping cannot move it, and two machines
        with the same rules always agree. No clock, no file mtime, no
        ``PYTHONHASHSEED`` (sets are canonicalised sorted, mappings by sorted key).

        :data:`_UNHASHED_FILES` is deliberately **excluded** —
        ``decision_register.yaml``, ``segmentation.yaml``, ``embeddings.yaml``,
        ``dedup.yaml`` and ``harmonization.yaml``. None of the five changes what the
        validator computes about a JD: the first *describes* the rules, the second
        decides which **files** an archive-baseline number is computed over, the third
        decides what text a JD becomes **for an embedding model**, the fourth decides
        which **documents** are similar to each other (Tier-2), the fifth decides
        **how** a cluster is merged into a draft (Phase 4.1) — none of it is about JD
        quality. Including any of them would mean a copy-edit to a ``why_it_matters``
        paragraph, a re-banding of the archive's eras, retuning ``max_chars``, retuning
        ``jaccard_min``, or retuning a merge policy invalidated every previously stamped
        report, while no rule had moved at all. And nothing is lost by it: every one of
        the unhashed files' ``current_default`` values
        is cross-checked against the live rules (:func:`check_register`), so a real
        change to any of them is caught anyway, and ``segmentation.yaml`` /
        ``embeddings.yaml`` / ``dedup.yaml`` each carry their own content identity
        (:attr:`Segmentation.stamp`, :attr:`Embeddings.stamp`, :attr:`Dedup.stamp`) for
        the artifacts that need one.

        Recomputed on access rather than cached: ``model_copy(update=...)`` (how the
        test suites retune a rulebook) must not be able to carry a stale identity
        into a report it stamps. It is ~1 ms.
        """
        return _content_hash({name: getattr(self, name) for name in _HASHED_FIELDS})

    @property
    def version(self) -> str:
        """What a ``ValidationReport`` is stamped with: ``<declared>+<short hash>``.

        Both halves earn their place. The declared half is what an HR reader can
        actually say out loud and look up; a bare digest is unreadable to them. The
        hash half is what makes the stamp *true* — it moves whenever any rule moves,
        so an HR reviewer holding an old report can settle the only question that
        matters ("was this produced by today's rules?") by comparing this one string
        against today's. ``+`` is SemVer's build-metadata separator, and 12 hex
        characters is a git short-sha: familiar, and 48 bits is far more than a
        rulebook needs.
        """
        return (
            f"{self.declared_version}"
            f"{VERSION_SEPARATOR}{self.content_hash[:CONTENT_HASH_LENGTH]}"
        )

    @model_validator(mode="after")
    def _restricted_titles_are_catalogued(self) -> Rules:
        catalogued = set(self.rule_catalog.by_id)
        unknown = sorted(
            t.rule_id for t in self.titles.restricted if t.rule_id not in catalogued
        )
        if unknown:
            raise ValueError(
                f"titles.yaml names rule_id(s) absent from rule_catalog.yaml: {unknown}"
            )
        return self

    @model_validator(mode="after")
    def _cupe_frequencies_are_parser_readable(self) -> Rules:
        """J2: the Builder may only offer frequencies the WJQ parser reads back."""
        check_cupe_frequencies_are_parser_readable(self.cupe_form, self.wjq)
        return self

    @model_validator(mode="after")
    def _blocking_gates_are_catalogued(self) -> Rules:
        """A gate that blocks on a rule nobody raises is a policy that silently
        does nothing — the worst failure mode for an approval bar."""
        catalogued = set(self.rule_catalog.by_id)
        unknown = sorted(self.gates.blocking_rule_ids - catalogued)
        if unknown:
            raise ValueError(
                f"gates.yaml blocks on rule_id(s) absent from rule_catalog.yaml: "
                f"{unknown}"
            )
        return self

    def _reachable_severities(self) -> Mapping[str, frozenset[JDIssueSeverity]]:
        """Every severity each catalogued rule can actually be raised at.

        ``default_severity`` is NOT the whole answer, and assuming it was is how the
        first version of :meth:`_no_gate_blocks_on_a_rule_the_engine_never_raises`
        shipped a hole. Two validators override the catalog from *other* rule files,
        and both are data:

        * ``SFU-LANG-CODED`` is raised at the severity of the ``coded_terms.yaml`` tier
          the matched term is filed under — the catalog's own default is dead config;
        * each restricted title is raised at the ``severity`` its ``titles.yaml`` entry
          carries.

        So a rule's *reachable* severity set is its default plus whatever the data can
        override it to. Derived from the rulebook, never hand-listed: a third override
        route added tomorrow lands here, or the rule that reads it is wrong.
        """
        reachable: dict[str, set[JDIssueSeverity]] = {
            spec.rule_id: {spec.default_severity} for spec in self.rule_catalog.rules
        }
        for severity, _ in self.coded_terms.tiers:
            reachable["SFU-LANG-CODED"].add(severity)
        for title in self.titles.restricted:
            reachable[title.rule_id].add(title.severity)
        return _freeze({rid: frozenset(sevs) for rid, sevs in reachable.items()})

    @model_validator(mode="after")
    def _no_gate_blocks_on_a_rule_the_engine_never_raises(self) -> Rules:
        """The other half of :meth:`_blocking_gates_are_catalogued`.

        A gate keyed to a rule nobody can raise is a gate that can never fire, and "a
        gate that cannot fire is a false safety guarantee" — the standing rule of this
        rulebook. Cataloguing the rule is not enough: an ``evaluable: false`` rule is
        never emitted, so gating on it would ship an approval bar that silently checks
        nothing. Retiring a rule and gating a rule are therefore mutually exclusive, and
        the rulebook refuses to load rather than let the two drift into each other.

        **BOTH ROUTES TO BLOCKING, because there are two and the first version of this
        validator only closed one.** :attr:`GatePolicy.blocking_rule_ids` is derived
        from the :class:`BlockingRulesGate`s alone, so checking against it left
        :class:`SeverityFloorGate` — the route :func:`decision_surface` documents in
        this very file: *"a rule promoted to the floor's severity starts blocking
        approval through SeverityFloorGate WITHOUT ever being named in a gate's
        rule_ids"* — wide open. Two pure-YAML edits, no code, and it loaded happily:

        1. ``titles.yaml``: ``SFU-AUTH-TITLE-REGISTRAR.severity: high`` (a free
           ``JDIssueSeverity`` data field, and these rules are deliberately gated by
           nothing) — the rule now blocks through ``SFU-APPROVE-SEVERITY-FLOOR``;
        2. ``rule_catalog.yaml``: ``evaluable: false`` on the same rule.

        The finding vanishes, approval flips ``False -> True``, and a live gate in the
        register is left with nothing that can trip it. That the shipped rulebook was
        not already exploitable this way is **luck** — its three ``high`` rules happen
        to sit in a ``BlockingRulesGate`` too, so the first check caught them by
        accident.

        So the test is a rule's *maximum reachable* severity
        (:meth:`_reachable_severities` — the catalog default is not the whole story)
        against every severity floor in the policy. Retire a rule that can reach the
        floor and the rulebook does not load.
        """
        floors = [
            gate for gate in self.gates.gates if isinstance(gate, SeverityFloorGate)
        ]
        unevaluable = set(self.rule_catalog.unevaluable_rule_ids)
        reachable = self._reachable_severities()

        silent = sorted(self.gates.blocking_rule_ids & unevaluable)
        if silent:
            raise ValueError(
                f"gates.yaml blocks on rule_id(s) {silent} that rule_catalog.yaml "
                f"marks `evaluable: false` — the deterministic engine never raises "
                f"them, so the gate could never fire. A gate that cannot fire is a "
                f"false safety guarantee: either the rule is evaluable, or it does "
                f"not gate."
            )

        for gate in floors:
            floor = self.gates.severity_rank(gate.min_severity)
            reaching = sorted(
                rule_id
                for rule_id in unevaluable
                if any(
                    self.gates.severity_rank(severity) >= floor
                    for severity in reachable[rule_id]
                )
            )
            if reaching:
                raise ValueError(
                    f"rule_catalog.yaml marks rule_id(s) {reaching} "
                    f"`evaluable: false`, but they can be raised at or above "
                    f"{gate.gate_id}'s `min_severity` ({gate.min_severity}) — so that "
                    f"gate would block on a finding the engine never emits. The same "
                    f"false safety guarantee, reached by the severity-floor route "
                    f"instead of a gate's `rule_ids`: either the rule is evaluable, or "
                    f"it must not be able to reach the floor."
                )
        return self

    @model_validator(mode="after")
    def _hay_modifiers_exist_on_the_rulebooks_own_scales(self) -> Rules:
        """The Hay estimator may only read modifiers the rulebook actually defines.

        ``hay_signals.yaml`` names which Toolkit modifiers count as depth
        (``advanced``/``expert`` skills, ``excellent`` knowledge). The *scales* those
        names come from are SFU's and live in ``qualifications.yaml``
        (``skill_modifiers``, ``knowledge_modifiers`` — rulebook Parts 5.2/5.1). Two
        files, the same vocabulary, and nothing kept them in step: rename or re-case
        a modifier in ``qualifications.yaml`` and every Know-How signal would
        silently stop scoring — no load error, no failing test, gates green. Exactly
        the ``max_listed`` duplicate-knob problem, but on a *registered* decision
        parameter (HR-071 / HR-072).

        So the subset relation is enforced here, at load, like every other cross-file
        fact (a restricted title's ``rule_id`` must be catalogued; a blocking gate's
        rules must exist). ``qualifications.yaml`` stays the single source of the
        vocabulary; ``hay_signals.yaml`` only says which end of it means depth.
        """
        scales = (
            (
                "advanced_skill_modifiers",
                self.hay_signals.advanced_skill_modifiers,
                "skill_modifiers",
                self.qualifications.skill_modifiers,
            ),
            (
                "excellent_knowledge_modifiers",
                self.hay_signals.excellent_knowledge_modifiers,
                "knowledge_modifiers",
                self.qualifications.knowledge_modifiers,
            ),
        )
        for hay_field, chosen, qual_field, scale in scales:
            unknown = sorted(chosen - scale)
            if unknown:
                raise ValueError(
                    f"hay_signals.yaml {hay_field} names modifier(s) {unknown} that "
                    f"are not on the rulebook's own scale "
                    f"(qualifications.yaml {qual_field}: {sorted(scale)}). The Hay "
                    f"estimator would score nothing for them."
                )
        return self

    @model_validator(mode="after")
    def _hay_education_cues_are_on_the_rulebooks_own_education_ladder(self) -> Rules:
        """The Hay estimator's education cues come from the rulebook's ONE ladder.

        ``hay_signals.yaml`` says which education reads as *graduate* (``edu_high``)
        and which as *undergraduate* (``edu_mid``). Those are cues — ``master``,
        ``doctora``, ``bachelor``, ``degree`` — and the same cues appear again in
        ``comparison.yaml`` (``education_text_cues``), which is where the rulebook's
        education vocabulary now lives. Two files, one vocabulary, and nothing kept
        them in step: rename ``doctora`` to ``doctoral`` in one and the other silently
        stops reading a PhD — no load error, no failing test, gates green. The same
        duplicate-vocabulary shape as
        :meth:`_hay_modifiers_exist_on_the_rulebooks_own_scales` (2.4b), so it gets
        the same treatment.

        ``comparison.yaml`` owns the vocabulary; ``hay_signals.yaml`` only says which
        end of it reads as depth. (The *tiering* is genuinely Hay's own — the ladder
        has five rungs, Know-How scores two — so only the subset relation is enforced,
        not a mapping.)
        """
        ladder_cues = {
            cue for cues in self.comparison.education_text_cues.values() for cue in cues
        }
        for hay_field, chosen in (
            ("edu_high", self.hay_signals.edu_high),
            ("edu_mid", self.hay_signals.edu_mid),
        ):
            unknown = sorted(set(chosen) - ladder_cues)
            if unknown:
                raise ValueError(
                    f"hay_signals.yaml {hay_field} names education cue(s) {unknown} "
                    f"that are not on the rulebook's own education ladder "
                    f"(comparison.yaml education_text_cues: {sorted(ladder_cues)}). "
                    f"One of the two files has drifted."
                )
        return self

    @model_validator(mode="after")
    def _register_entries_point_at_live_config(self) -> Rules:
        """Every register entry still names a real key in the real rules.

        A renamed or deleted config key is caught **here**, at load — the register
        can never quietly come to describe a parameter that no longer exists.
        (Whether each ``current_default`` still *equals* the live value, and
        whether the whole decision surface is accounted for, is
        :func:`check_register` — enforced on the shipped rulebook by
        :func:`get_rules` and by the gate suite. It is deliberately not enforced
        here, so a scratch ``load_rules(directory)`` can still explore a tuned
        policy without having to hand-edit the register first.)
        """
        register = self.decision_register
        refs = [(d.id, d.config) for d in register.decisions] + [
            ("trivial", t.config) for t in register.trivial
        ]
        for owner, ref in refs:
            try:
                resolve_config_path(self, ref.path)
            except RulesError as exc:
                raise ValueError(f"decision_register.yaml [{owner}]: {exc}") from exc
        return self


# --- config paths: addressing the rules the register talks about --------------


def _identity_of(item: BaseModel) -> tuple[str, str] | None:
    """The ``(field, value)`` a list item is addressed by, if it has one."""
    for field in _IDENTITY_FIELDS:
        if field in type(item).model_fields:
            return field, str(getattr(item, field))
    return None


def _step(node: Any, segment: str, path: str, walked: str) -> Any:
    """Walk one ``.``-separated segment of a config path. Raises RulesError."""

    def fail(detail: str) -> RulesError:
        return RulesError(
            f"config path {path!r} does not resolve: {detail} (at {walked!r})"
        )

    if segment.startswith("_"):
        raise fail(f"segment {segment!r} is private")

    if isinstance(node, BaseModel):
        model = type(node)
        is_field = segment in model.model_fields
        is_property = isinstance(getattr(model, segment, None), property)
        if is_field or is_property:
            value = getattr(node, segment)
            if callable(value):
                raise fail(f"{segment!r} is a method, not a config value")
            return value
        # A model that keys its members (`GatePolicy`, `RuleCatalog`, `Titles`) is
        # addressable by them directly: `gates.SFU-APPROVE-SCORE-FLOOR.min_score`
        # reads as the policy does, and names the gate by its stable id rather
        # than by a list position the YAML could reorder.
        keyed = getattr(node, "by_id", None)
        if isinstance(keyed, Mapping):
            members = cast(Mapping[str, Any], keyed)
            if segment in members:
                return members[segment]
            raise fail(
                f"{model.__name__} has no field or member {segment!r}; members: "
                f"{sorted(members)}"
            )
        raise fail(
            f"{model.__name__} has no {segment!r}; known fields: "
            f"{sorted(model.model_fields)}"
        )

    if isinstance(node, Mapping):
        if segment not in node:
            raise fail(f"mapping has no key {segment!r}")
        return node[segment]

    # A set is addressed by MEMBERSHIP: `action_verbs.approved.accountable` is
    # True/False. That is what lets the register pin a contested member of a big
    # word list without inlining the whole list.
    if isinstance(node, Set):
        return segment in node

    if isinstance(node, Sequence) and not isinstance(node, str | bytes):
        items = list(node)
        if not all(isinstance(item, BaseModel) for item in items):
            raise fail("a list of plain values cannot be addressed by key")
        for item in items:
            identity = _identity_of(cast(BaseModel, item))
            if identity is not None and identity[1] == segment:
                return item
        known = sorted(
            i[1]
            for i in (_identity_of(cast(BaseModel, item)) for item in items)
            if i is not None
        )
        raise fail(f"no list item identified by {segment!r}; known: {known}")

    raise fail(f"{type(node).__name__} cannot be addressed by {segment!r}")


def resolve_config_path(rules: Rules, path: str) -> Any:
    """The live value at ``path`` in ``rules``.

    Raises:
        RulesError: the path does not resolve — a register entry naming a config
            key that no longer exists.
    """
    node: Any = rules
    walked: list[str] = []
    for segment in path.split("."):
        node = _step(node, segment, path, ".".join(walked) or "<rules>")
        walked.append(segment)
    return node


def normalize_config_value(value: Any, path: str) -> Any:
    """A config value in the plain form the register writes it down in.

    The comparison contract between ``current_default`` and the live rules:

    * scalars (and ``None``) compare as themselves;
    * a **set** compares as its sorted members (``["excellent","none","working"]``);
    * a **mapping** compares as the whole mapping — keys *and* values. It is
      tempting to compare only the key set (a lexicon "decision" looks like *which
      terms are flagged*), but the values carry policy too: ``ksa_rank`` is a
      mapping whose *values* are the Knowledge -> Skills -> Abilities order that a
      blocking gate enforces, and permuting them while keeping the keys would slip
      past a key-set comparison;
    * a list/tuple of plain values compares as a list, in file order;
    * a regex compares as its pattern source.

    Raises:
        RulesError: the path stops on a whole model (or a list of them) — the
            register must name the parameter that is decided, not the object that
            contains it.
    """
    if isinstance(value, BaseModel):
        raise RulesError(
            f"config path {path!r} names a whole {type(value).__name__}; a register "
            f"entry must name the parameter that is decided (e.g. "
            f"{path}.<field>)"
        )
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if isinstance(value, re.Pattern):
        return cast(re.Pattern[str], value).pattern
    if isinstance(value, Set):
        return sorted(cast(Set[str], value))
    if isinstance(value, Mapping):
        entries = cast(Mapping[str, Any], value)
        return {key: normalize_config_value(entries[key], path) for key in entries}
    if isinstance(value, Sequence):
        items = list(value)
        if any(isinstance(item, BaseModel) for item in items):
            raise RulesError(
                f"config path {path!r} names a list of objects; address one of them "
                f"by its id (e.g. {path}.<id>.<field>)"
            )
        return items
    raise RulesError(  # pragma: no cover - defensive
        f"config path {path!r} resolves to an unsupported type {type(value).__name__}"
    )


def live_value(rules: Rules, path: str) -> Any:
    """The normalized live value at ``path`` — what a ``current_default`` must equal."""
    return normalize_config_value(resolve_config_path(rules, path), path)


# --- the decision surface: what MUST be registered or explicitly exempted ------


#: Rule files whose EVERY field is a decision-surface parameter. These files are
#: flat tables of matchers, limits and weights — a word list, a regex, a
#: threshold, a points table — and every one of them changes what the system
#: decides about a JD. Enumerating them field-by-field means a new key in any of
#: them is on the surface the moment it is added, with no enumerator change.
#:
#: ``hay_signals`` is deliberately kept **flat** (``know_how_points`` rather than
#: ``know_how.points``) precisely so it can live here: a nested rule file would
#: have to be hand-enumerated below, and a field added to it later would be
#: invisible to :func:`check_register` — which is exactly how four rule files once
#: went unregistered. Any new rule file should be shaped to qualify for this list.
_FLAT_SURFACE_FILES: Final[tuple[str, ...]] = (
    "thresholds",
    "patterns",
    "qualifications",
    "action_verbs",
    "markers",
    "textnorm",
    "boilerplate",
    "hay_signals",
    "comparison",
    "segmentation",
    "embeddings",
    "dedup",
    "wjq",
    "harmonization",
    "rewrite",
    "quality",
    "classification",
    "cupe_form",
    "apsa_form",
    "comp_requisition",
    "search",
)


def _flat_file_paths(prefix: str, model: BaseModel) -> set[str]:
    """Every decision-surface path a :data:`_FLAT_SURFACE_FILES` file contributes.

    Every field is on the surface — that is what "flat" buys — except that a field
    holding a NESTED BLOCK (``dedup.authoring_guard``) contributes its LEAVES, not
    itself: a register entry must name the parameter that is decided, and
    :func:`normalize_config_value` refuses a whole model outright, so
    ``dedup.authoring_guard`` is not a path anything could ever pin. Recursing keeps
    the flat-file guarantee intact through one — ``dedup.authoring_guard.max_matches``
    lands on the surface the moment it is declared, exactly as a top-level knob does,
    and :func:`check_register` breaks the build until someone says whether HR must
    ratify it.
    """
    paths: set[str] = set()
    for field in type(model).model_fields:
        if field == "version":
            continue
        value = getattr(model, field)
        if isinstance(value, BaseModel):
            paths |= _flat_file_paths(f"{prefix}.{field}", value)
        else:
            paths.add(f"{prefix}.{field}")
    return paths


def decision_surface(rules: Rules) -> frozenset[str]:
    """Every parameter of the loaded rules that carries a policy judgement.

    Enumerated **from the rules themselves**, not from a hand-kept list — so a
    gate, threshold, regex, word list, penalty, grade band, lexicon tier,
    restricted title or catalogued rule added later shows up here automatically,
    and the coverage check (:func:`check_register`) breaks the build until
    someone says whether HR must decide it.

    **Every rule file is walked.** The surface is everything that can change
    what the system decides about a JD:

    * ``gates.yaml`` — the approval policy: each gate's overridability and the
      parameter it measures, plus two *derived* views of the policy as a whole
      (:attr:`GatePolicy.blocking_rule_ids`,
      :attr:`GatePolicy.non_overridable_gate_ids`).
    * ``boilerplate.yaml`` — SFU's mandated text, and which of it the coded-term
      scan does not look inside. The text is a decision because *what counts as the
      mandated block* decides what is exempt; the exemption list is a decision
      because emptying it re-penalises every compliant JD (HR-104 … HR-107).
    * ``thresholds`` / ``patterns`` / ``qualifications`` / ``action_verbs`` /
      ``markers`` / ``boilerplate`` / ``hay_signals`` / ``comparison`` /
      ``segmentation`` / ``embeddings`` / ``dedup`` — every field
      (:data:`_FLAT_SURFACE_FILES`). These are the matchers the validators fire on,
      the weights the Hay estimator scores with, and the thresholds the similarity /
      clustering / drift maths compares against: a regex, a banned phrase, an
      approved verb, a placeholder marker, a points table, a score cutoff. Three of
      them (``patterns.incumbent``, ``patterns.senior_title``,
      ``qualifications.ksa_rank``) feed *blocking* gates, so a change to them is a
      change to the approval bar.
    * ``scoring.yaml`` — the scale, the per-severity penalties, the decay, the
      grade bands.
    * ``coded_terms.yaml`` — each severity tier of the lexicon.
    * ``titles.yaml`` — each restricted title's severity and reserved group, and
      **both** title dimensions in full: the vocabulary (which rungs/rows exist
      *is* the classification policy), the keywords that land a title on each, and
      the **match order** that resolves the overlaps. The seniority ladder is not
      SFU's (HR-059); the functional Application Table is (Part 3.3).
    * ``rule_catalog.yaml`` — each rule's ``default_severity``, **and** the derived
      set of rules that sit at or above a severity floor
      (:attr:`RuleCatalog.rules_by_severity`). Severity is not merely a score
      weight: a rule promoted to the floor's severity starts blocking approval
      through :class:`SeverityFloorGate` without ever being named in a gate's
      ``rule_ids``. That is a second route to blocking, and it is on the surface.
      Plus :attr:`RuleCatalog.unevaluable_rule_ids` — *which rules the engine raises
      at all*. Retiring one silences its finding wherever it fired and lifts the score
      of every JD that carried it (8,593 of 14,522 files, for the one rule retired so
      far — a majority of the archive, but not all of it).

    Pure copy (messages, recommendations, titles, notes, the ``*_labels`` a
    classifier renders) is not on the surface.
    """
    paths: set[str] = {
        # the two derived views of the whole policy: promoting/demoting ANY rule
        # moves the first, flipping ANY gate's overridability moves the second
        "gates.blocking_rule_ids",
        "gates.non_overridable_gate_ids",
        "gates.max_listed",
        "gates.severity_order",
        "gates.grade_order",
    }
    for gate in rules.gates.gates:
        paths.add(f"gates.{gate.gate_id}.overridable")
        if isinstance(gate, BlockingRulesGate):
            paths.add(f"gates.{gate.gate_id}.rule_ids")
        elif isinstance(gate, SeverityFloorGate):
            paths.add(f"gates.{gate.gate_id}.min_severity")
            # ...and the THIRD route to blocking: every rule whose default
            # severity already reaches this floor. Promote a `low` drafting nudge
            # to `high` and it starts blocking approval without appearing in any
            # gate's rule_ids — so the membership of each such tier is registered.
            floor = rules.gates.severity_rank(gate.min_severity)
            paths |= {
                f"rule_catalog.rules_by_severity.{severity}"
                for severity in rules.gates.severity_order
                if rules.gates.severity_rank(severity) >= floor
            }
        elif isinstance(gate, ScoreFloorGate):
            paths.add(f"gates.{gate.gate_id}.min_score")
        elif isinstance(gate, GradeFloorGate):
            paths.add(f"gates.{gate.gate_id}.min_grade")

    # thresholds / patterns / qualifications / action_verbs / markers: every field
    for file_field in _FLAT_SURFACE_FILES:
        rule_file = cast(_RuleFile, getattr(rules, file_field))
        paths |= _flat_file_paths(file_field, rule_file)

    paths |= {
        "scoring.max_score",
        "scoring.min_score",
        "scoring.severity_decay",
        "scoring.fallback_grade",
    }
    paths |= {
        f"scoring.severity_penalty.{sev}" for sev in rules.scoring.severity_penalty
    }
    paths |= {
        f"scoring.grade_bands.{band.grade}.min_score"
        for band in rules.scoring.grade_bands
    }

    paths |= {f"coded_terms.{severity}" for severity, _ in rules.coded_terms.tiers}

    for title in rules.titles.restricted:
        paths.add(f"titles.{title.key}.severity")
        paths.add(f"titles.{title.key}.reserved_for_employee_group")
    # Both title dimensions, in full. Which rungs/rows exist IS the classification
    # policy (a ladder without `lead` cannot classify a lead); the KEYWORDS decide
    # what lands on each; and the MATCH ORDER decides the overlaps — trying
    # `manager` before `director` is the whole reason "Associate Director" is a
    # manager. Shuffle the order and titles change family with no other edit, so
    # the order is on the surface, not just the contents. The seniority half is
    # not SFU's (HR-059); the functional half is (Part 3.3).
    paths |= {
        "titles.families",
        "titles.family_match_order",
        "titles.family_keywords",
        "titles.family_context_markers",
        "titles.comma_supervisory_families",
        "titles.functions",
        "titles.function_match_order",
        "titles.function_keywords",
    }

    paths |= {
        f"rule_catalog.{spec.rule_id}.default_severity"
        for spec in rules.rule_catalog.rules
    }
    # ...and WHICH RULES THE ENGINE RAISES AT ALL — the derived view of every rule's
    # `evaluable` flag (HR-121). Retiring a rule silences its finding wherever it fired
    # and lifts the score of every JD that carried it, which is a change to the approval
    # bar by any other name; reinstating one is a change back. Registering the set (not
    # 29 per-rule flags) pins 100% of that decision's content in one entry: flip any
    # flag and this set moves, and `check_register` breaks the build.
    paths.add("rule_catalog.unevaluable_rule_ids")

    # Functional families (Phase A2), enumerated per family exactly as the gates are
    # enumerated per gate — a family added tomorrow is on the surface the moment it is
    # declared, rather than hiding inside a mapping nothing walks.
    #
    # `label`, `slug` and `recall_note` are deliberately absent: they are pure copy,
    # and pure copy is not on the surface. Everything that decides WHO IS IN A FAMILY
    # (`classification_families`, `include`, `exclude`) and everything that decides
    # WHAT A REVIEWER IS SHOWN FIRST (`duty_terms`, `title_terms`, and the queue depth)
    # is.
    paths.add("functional_families.review_queue_min_score")
    for key in rules.functional_families.families:
        paths |= {
            f"functional_families.{key}.classification_families",
            f"functional_families.{key}.include",
            f"functional_families.{key}.exclude",
            f"functional_families.{key}.duty_terms",
            f"functional_families.{key}.title_terms",
            f"functional_families.{key}.department_terms",
        }
    # Org units (Track E). `departments` and `children` are the rollup itself — WHO IS
    # IN
    # a vice-president's portfolio — so both are decisions and neither may be edited
    # without the register noticing. `label`/`slug` are copy and routing, not decisions.
    for key in rules.org_units.units:
        paths |= {
            f"org_units.{key}.departments",
            f"org_units.{key}.children",
        }
    return frozenset(paths)


def check_register(rules: Rules) -> tuple[str, ...]:
    """Problems that make the register a lie. Empty tuple == in step.

    Three ways the register can rot, all of them build-breaking:

    1. **drift** — a ``current_default`` no longer equals the live value. Someone
       tuned a threshold in YAML and did not tell HR.
    2. **an unregistered parameter** — something on the decision surface is
       neither a register entry nor an explicit ``trivial:`` exemption. Someone
       added a gate/threshold/penalty and never decided whether HR must ratify it.
    3. **a stale exemption** — a ``trivial:`` entry for a path that is not (or is
       no longer) on the decision surface: dead weight that would silently absorb
       a future real decision at the same path.
    """
    problems: list[str] = []
    register = rules.decision_register

    for decision in sorted(register.decisions, key=lambda d: d.id):
        actual = live_value(rules, decision.config.path)
        if actual != decision.current_default:
            problems.append(
                f"{decision.id}: current_default {decision.current_default!r} != live "
                f"{actual!r} at {decision.config}. The config was changed without "
                f"updating the HR decision register."
            )

    surface = decision_surface(rules)
    accounted = register.registered_paths | register.exempt_paths
    for path in sorted(surface - accounted):
        problems.append(
            f"{path} is on the decision surface but is neither a register entry nor "
            f"an explicit `trivial:` exemption in decision_register.yaml."
        )
    for path in sorted(register.exempt_paths - surface):
        problems.append(
            f"{path} is declared trivial but is not on the decision surface — remove "
            f"the stale exemption."
        )
    return tuple(problems)


def assert_register_in_step(rules: Rules) -> None:
    """:func:`check_register`, as a hard failure. Raises :class:`RulesError`."""
    problems = check_register(rules)
    if problems:
        raise RulesError(
            "The HR decision register is out of step with the rules it describes:\n  - "
            + "\n  - ".join(problems)
        )


# --- loading -----------------------------------------------------------------

_FILE_MODELS: Final[tuple[tuple[str, str, type[_RuleFile]], ...]] = (
    ("thresholds.yaml", "thresholds", Thresholds),
    ("action_verbs.yaml", "action_verbs", ActionVerbs),
    ("coded_terms.yaml", "coded_terms", CodedTerms),
    ("qualifications.yaml", "qualifications", Qualifications),
    ("markers.yaml", "markers", Markers),
    ("patterns.yaml", "patterns", Patterns),
    ("textnorm.yaml", "textnorm", TextNorm),
    (SEGMENTATION_FILE, "segmentation", Segmentation),
    ("titles.yaml", "titles", Titles),
    ("boilerplate.yaml", "boilerplate", Boilerplate),
    ("hay_signals.yaml", "hay_signals", HaySignalRules),
    ("comparison.yaml", "comparison", Comparison),
    ("scoring.yaml", "scoring", Scoring),
    ("rule_catalog.yaml", "rule_catalog", RuleCatalog),
    ("gates.yaml", "gates", GatePolicy),
    (EMBEDDINGS_FILE, "embeddings", Embeddings),
    (DEDUP_FILE, "dedup", Dedup),
    (WJQ_FILE, "wjq", Wjq),
    (HARMONIZATION_FILE, "harmonization", Harmonization),
    (REWRITE_FILE, "rewrite", Rewrite),
    (QUALITY_FILE, "quality", QualityAuditRules),
    (FUNCTIONAL_FAMILIES_FILE, "functional_families", FunctionalFamilies),
    (ORG_UNITS_FILE, "org_units", OrgUnits),
    (CLASSIFICATION_FILE, "classification", Classification),
    (CUPE_FORM_FILE, "cupe_form", CupeForm),
    (APSA_FORM_FILE, "apsa_form", ApsaForm),
    (COMP_REQUISITION_FILE, "comp_requisition", CompRequisition),
    (SEARCH_FILE, "search", Search),
    (REGISTER_FILE, "decision_register", DecisionRegister),
)

#: Every YAML file that makes up the rulebook, in load order.
RULE_FILES: Final[tuple[str, ...]] = tuple(name for name, _, _ in _FILE_MODELS)

#: The rule files that are NOT part of the rulebook's content identity. Every one of
#: them is on the decision surface, every one is drift-checked against the register, and
#: **none can change what the validator computes about a JD** — which is the whole
#: test. (This said "all four" while listing nine, so it is now written in a way a
#: tenth cannot make wrong; the count of record is the set below.)
#:
#: * ``decision_register.yaml`` *describes* the rules;
#: * ``segmentation.yaml`` decides which FILES a baseline number is computed over;
#: * ``embeddings.yaml`` decides what text a JD becomes FOR AN EMBEDDING MODEL;
#: * ``dedup.yaml`` decides which DOCUMENTS are similar to each other (Tier-2);
#: * ``harmonization.yaml`` decides HOW a cluster's members are merged into a DRAFT
#:   (Phase 4.1) — never how a JD is scored/approved;
#: * ``classification.yaml`` decides how a PAY GRADE is read off a JD (P3f). ⚠ The one
#:   entry here that owes a re-parse: it cannot move ``rules_version``, but it DOES move
#:   ``PARSER_VERSION``, because it changes what the parser writes.
#: * ``cupe_form.yaml`` decides what an exported CUPE ``.docx`` LOOKS like (Track J1) —
#:   wording and placement only; nothing reads it back.
#: * ``apsa_form.yaml`` decides what an exported APSA/APEX/Poly ``.docx`` LOOKS like
#:   (Track J4), plus the criminal-record-check sentence the Builder inserts — which
#:   then reaches the validator only as a JD's own qualification text, never as rule.
#:
#: Hashing any of them would mean a copy-edit to an HR-facing paragraph, a re-banding of
#: the archive's eras, retuning ``max_chars``, retuning ``jaccard_min``, or retuning a
#: merge policy invalidated the stamp on every report ever produced — while no rule had
#: moved at all. See :meth:`Rules.content_hash`.
_UNHASHED_FILES: Final[frozenset[str]] = frozenset(
    {
        REGISTER_FILE,
        SEGMENTATION_FILE,
        EMBEDDINGS_FILE,
        DEDUP_FILE,
        HARMONIZATION_FILE,
        REWRITE_FILE,
        QUALITY_FILE,
        FUNCTIONAL_FAMILIES_FILE,
        ORG_UNITS_FILE,
        CLASSIFICATION_FILE,
        CUPE_FORM_FILE,
        APSA_FORM_FILE,
        COMP_REQUISITION_FILE,
        SEARCH_FILE,
    }
)

#: The :class:`Rules` fields whose content identifies a validation result — every
#: rule file except those in :data:`_UNHASHED_FILES`.
_HASHED_FIELDS: Final[tuple[str, ...]] = tuple(
    field for name, field, _ in _FILE_MODELS if name not in _UNHASHED_FILES
)


def _read_text(name: str, directory: Path | None) -> str:
    """Raw YAML text for ``name`` — from the package by default (importlib.
    resources, so no path walking and nothing outside ``core/`` is read), or from
    ``directory`` when one is given (tests supply a scratch copy)."""
    source: Path | Any = (
        importlib.resources.files(_PACKAGE).joinpath(name)
        if directory is None
        else directory / name
    )
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as exc:
        raise RulesError(f"Cannot read rule file {name!r}: {exc}") from exc
    if not isinstance(text, str):  # pragma: no cover - defensive
        raise RulesError(f"Rule file {name!r} did not yield text")
    return text


def _parse_yaml(name: str, text: str) -> dict[str, Any]:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise RulesError(f"Malformed YAML in rule file {name!r}: {exc}") from exc
    if not isinstance(data, dict):
        raise RulesError(
            f"Rule file {name!r} must contain a YAML mapping, got {type(data).__name__}"
        )
    return data


def load_rules(directory: Path | None = None) -> Rules:
    """Parse + validate the rulebook. Uncached — see :func:`get_rules`.

    ``directory`` overrides the packaged YAML (used by tests to exercise
    malformed/invalid data without touching the shipped rules).

    Raises:
        RulesError: a file is missing, its YAML is malformed, or the rule data
            fails validation (unknown key, bad regex, unordered grade bands,
            a severity outside ``JDIssueSeverity``, mismatched versions, ...).
    """
    parsed: dict[str, _RuleFile] = {}
    for name, field, model in _FILE_MODELS:
        raw = _parse_yaml(name, _read_text(name, directory))
        try:
            parsed[field] = model.model_validate(raw)
        except ValidationError as exc:
            raise RulesError(f"Invalid rule data in {name!r}: {exc}") from exc

    versions = {rule_file.version for rule_file in parsed.values()}
    if len(versions) != 1:
        raise RulesError(
            f"Rule files disagree on version: {sorted(versions)}. Every rules YAML "
            f"must be bumped together."
        )

    payload: dict[str, Any] = {"declared_version": versions.pop(), **parsed}
    try:
        return Rules.model_validate(payload)
    except ValidationError as exc:
        raise RulesError(f"Invalid rulebook: {exc}") from exc


@lru_cache(maxsize=1)
def get_rules() -> Rules:
    """The shipped rulebook — parsed once, cached, frozen.

    The single accessor every consumer (validators, gate runner, composer) uses.

    The **shipped** rulebook must also be in step with its HR decision register
    (:func:`assert_register_in_step`): every registered ``current_default`` still
    equals the live value, and no parameter on the decision surface is
    unaccounted for. A JD Bank process whose thresholds have drifted away from
    what HR was told they are is validating against a policy nobody agreed to, so
    it must not start.

    Raises:
        RulesError: the rulebook is malformed, or its register has drifted.
    """
    rules = load_rules()
    assert_register_in_step(rules)
    return rules
