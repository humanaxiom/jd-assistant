# SFU HR Decision Register

> **Generated file — do not edit by hand.** Rendered from `core/src/jd_core/rules/decision_register.yaml` by `make register`. `make register-check` (and CI) fails the build if this file drifts from it.

Rulebook version `jd_rules_sfu_v4+e59b1b5d62e3` · **332 decisions** (330 open · 2 ratified · 0 deferred) · 108 parameters explicitly exempted as trivial · 433 parameters on the decision surface, all accounted for.

**Of those 332, 93 still need an HR ruling.** **2 of them are already ratified** and are shown as settled. The other 237 are recorded for the same build check but are not yours to sign: 116 shape what a reviewer sees without deciding whether a job description passes, and 121 are engineering settings. **Read *Your decisions* below and you have read the ask.**

## What this is

Every policy call JD Bank currently makes **by default**, because SFU HR has not made it. For each one: the question, the value we ship, exactly where that value is configured, and — the column that matters most — whether the default came from SFU's published rulebook, from an earlier internal implementation we carried forward, or from nobody but us.

**Nothing here is a code change.** Every value below is a line in a versioned YAML file. Changing one is a data edit; `src/jd_core/quality/` is not touched.

**This document cannot rot.** The register is data, and the build checks it against the live rules three ways: every `Configured in` path must resolve; every `We ship` value must equal the real one; and every parameter on the decision surface must be either listed here or explicitly exempted as trivial. Tune a threshold without updating the register and `make gates` fails.

**Reading the last column.** Where each value came from is the whole point of this register — so it is written out plainly here, and no term of art is used anywhere in it:

| Where it came from | What that means for you |
|---|---|
| **SFU's published standard** | The number is SFU's own, taken from the JD Toolkit or the official template. *What we do about a breach* — whether it merely costs points or actually blocks approval — is still ours, and each entry says which part is which. |
| **an earlier version of this tool** | A number an earlier version of this software already used, which we kept. SFU has never published a scoring model, so this is **not** an SFU rule and it is **not** an industry standard — it is an engineering guess that happens to be older than the others. Treat it exactly as you would *"we chose it"*. |
| **we chose it** | We picked a value because the system needed one. There is no SFU precedent behind it, and nobody outside this project has approved it. |

Two of the three mean *nobody at SFU has agreed to this yet.* That is the honest position, and it is why this document exists.

## Open — we defaulted these; SFU HR has not decided them

### Your decisions — these set the bar a job description must meet

**This is the ask.** Every entry below changes whether a job description passes, fails, is blocked or is scored — or it is SFU's own published wording. Until you rule on these, the approval bar is unsigned. If you read one section of this document, read this one.

| ID | Decision | Default | Where the default came from |
|---|---|---|---|
| [HR-001](#hr-001) | What quality score must a job description reach before an HR reviewer is allowed to approve it? | `60.0` | we chose it |
| [HR-002](#hr-002) | What quality grade must a job description reach before approval? | `C` | we chose it |
| [HR-003](#hr-003) | At what finding severity does an outstanding problem make approval impossible, regardless of score? | `high` | we chose it |
| [HR-004](#hr-004) | Which rulebook failures should make approval impossible — the "never approve if…" list? | *14 entries — see below* | we chose it |
| [HR-005](#hr-005) | Which gates may a reviewer NEVER waive, even with a written justification in the audit log? | `SFU-APPROVE-MANDATORY-SECTIONS`, `SFU-APPROVE-NO-PLACEHOLDERS` | we chose it |
| [HR-006](#hr-006) | Which template sections are so essential that a job description without them cannot be reviewed at all? | `SFU-COMP-SUMMARY`, `SFU-COMP-DUTIES`, `SFU-COMP-QUALS` | we chose it |
| [HR-007](#hr-007) | Should a draft that still contains the template's own instructional text be un-waivably blocked? | `SFU-STRUCT-PLACEHOLDER` | we chose it |
| [HR-008](#hr-008) | How many points should a HIGH-severity problem cost a job description? | `20.0` | an earlier version of this tool |
| [HR-009](#hr-009) | How many points should a MEDIUM-severity problem cost? | `10.0` | an earlier version of this tool |
| [HR-010](#hr-010) | How many points should a LOW-severity problem cost? | `5.0` | an earlier version of this tool |
| [HR-011](#hr-011) | Should advisory (INFO) findings cost any score at all? | `0.0` | an earlier version of this tool |
| [HR-012](#hr-012) | Should the second, third and fourth problem of the same severity cost less than the first? | `0.7` | an earlier version of this tool |
| [HR-013](#hr-013) | What score earns an A? | `90.0` | an earlier version of this tool |
| [HR-014](#hr-014) | What score earns a B? | `75.0` | an earlier version of this tool |
| [HR-015](#hr-015) | What score earns a C — and is C really the pass mark? | `60.0` | an earlier version of this tool |
| [HR-016](#hr-016) | What score earns a D (rather than an F)? | `40.0` | an earlier version of this tool |
| [HR-017](#hr-017) | Should a flawless job description score 100? | `100.0` | an earlier version of this tool |
| [HR-018](#hr-018) | Should the score bottom out at 0, or can it go negative? | `0.0` | an earlier version of this tool |
| [HR-019](#hr-019) | SFU's template says a Position Summary is 100–150 words. Should a SHORT summary (under 100) be flagged at all — and should it ever block approval? | `100` | SFU's published standard |
| [HR-020](#hr-020) | Is 150 words the hard maximum for a Position Summary? | `150` | SFU's published standard |
| [HR-021](#hr-021) | SFU says 3–5 major responsibilities. Should FEWER than 3 duties be flagged — and should it block? | `3` | SFU's published standard |
| [HR-022](#hr-022) | Is 5 the maximum number of major duties? | `5` | SFU's published standard |
| [HR-023](#hr-023) | Duty time-allocations must total 100%. How much rounding slack do we allow at the bottom? | `99` | we chose it |
| [HR-024](#hr-024) | How much rounding slack at the top of the duty-percentage total? | `101` | we chose it |
| [HR-025](#hr-025) | Should the "duties must total 100%" check run on a JD that lists only ONE time allocation? | `2` | we chose it |
| [HR-028](#hr-028) | Three words on SFU's own replace-list — "individual", "honest", "trust" — are demoted to LOW severity here. Is that right? | *6 entries — see below* | we chose it |
| [HR-029](#hr-029) | NINE of these 31 "coded terms" are NOT on SFU's published list — we added them. Does SFU HR adopt them, or should they go? | *31 entries — see below* | an earlier version of this tool |
| [HR-030](#hr-030) | Should a job titled "Executive Director" that is NOT in the APEX group be blocked — and should the check even run when the employee group is unknown? | `low` | an earlier version of this tool |
| [HR-031](#hr-031) | Is "Executive Director" reserved for APEX-classified roles, and only those? | `apex` | SFU's published standard |
| [HR-032](#hr-032) | "Registrar" is reserved for AVPSI Student Services. We cannot verify that from a JD — should we still say anything? | `info` | an earlier version of this tool |
| [HR-033](#hr-033) | "Human Resources" is reserved for roles inside SFU HR (elsewhere: "personnel"). Same unverifiable-context problem — should we still say anything? | `info` | an earlier version of this tool |
| [HR-034](#hr-034) | A JD with no "Impact of Decision Making" section is incomplete. Should it be blocked from approval? | `medium` | an earlier version of this tool |
| [HR-035](#hr-035) | Same question for "Problem Solving & Level of Supervision" — should a missing section block approval? | `medium` | an earlier version of this tool |
| [HR-036](#hr-036) | SFU says a JD has 3–5 major duties. Should MORE THAN FIVE block approval? | `medium` | an earlier version of this tool |
| [HR-037](#hr-037) | Should FEWER than three duties be a defect at all? | `medium` | an earlier version of this tool |
| [HR-038](#hr-038) | Should a Position Summary shorter than 100 words be a defect at all? | `low` | an earlier version of this tool |
| [HR-039](#hr-039) | Is the territorial acknowledgement's WORDING correct — and is a missing territorial acknowledgement really only a `low` finding? | `low` | an earlier version of this tool |
| [HR-040](#hr-040) | SFU's knowledge tiers are EXCELLENT / WORKING / [NO MODIFIER]. We encode the third as the literal word "none". Is that the right representation? | `excellent`, `none`, `working` | an earlier version of this tool |
| [HR-041](#hr-041) | Should the banned-phrase check ("may include", "assets", "preferences") search the WHOLE document, or only the Qualifications section? | `may include`, `assets`, `preferences` | SFU's published standard |
| [HR-043](#hr-043) | SFU's action-verb glossary lists "accountable" — an adjective, not a verb. Should a duty be allowed to start with it? | `true` | SFU's published standard |
| [HR-044](#hr-044) | Same for "responsible" — an adjective in SFU's action-verb glossary. | `true` | SFU's published standard |
| [HR-045](#hr-045) | Should only PARENTHESIZED percentages — "(40%)" — count as duty time allocations? | *a text pattern — see below* | we chose it |
| [HR-046](#hr-046) | Should a Position Summary that mentions parking, housing or relocation be BLOCKED from approval? | *11 entries — see below* | we chose it |
| [HR-047](#hr-047) | Should the phrase "action verb" appearing anywhere in a JD un-waivably block it as an unfinished draft? | *7 entries — see below* | we chose it |
| [HR-048](#hr-048) | A JD is blocked for "incumbent-focused language" if its summary contains "my", "myself" or "I am". Is that the right test? | *a text pattern — see below* | we chose it |
| [HR-049](#hr-049) | A "Senior" title with no stated supervisory scope is blocked. Should the test be the bare word "senior" anywhere in the title? | *a text pattern — see below* | we chose it |
| [HR-053](#hr-053) | Are BASIC / INTERMEDIATE / ADVANCED / EXPERT the only accepted skill levels? | `advanced`, `basic`, `expert`, `intermediate` | SFU's published standard |
| [HR-054](#hr-054) | Must an ability literally start with "Ability to" / "Able to" to count as observable behaviour? | `ability to`, `able to` | an earlier version of this tool |
| [HR-055](#hr-055) | Is SFU's 116-verb action-verb glossary the right list — and should a duty that starts with a good verb NOT on it be flagged? | *116 entries — see below* | SFU's published standard |
| [HR-056](#hr-056) | Must every JD's Relationships section open with SFU's standard sentence, verbatim? | `establishes and maintains relationships and alliances` | SFU's published standard |
| [HR-057](#hr-057) | Which rules are severe enough that their mere presence blocks approval — whatever the score, and without being named in any gate? | `SFU-COMP-DUTIES`, `SFU-COMP-QUALS`, `SFU-COMP-SUMMARY` | we chose it |
| [HR-058](#hr-058) | SFU's mandatory, "do not edit" About SFU paragraph contains the word "compassionate" — which our lexicon flags as a coded term. Every compliant JD is penalised. What should give? | `"caring"` | an earlier version of this tool |
| [HR-104](#hr-104) | Is this SFU's current "About SFU" paragraph, word for word — the pre-populated block the template says not to edit? | `We are Canada's engaged university, defined by our dynamic integration of innovative education, cutting-edge research, and far-reaching community engagement.`, `We are unconventional, fearless, compassionate, approachable and ready.`, `We celebrate the diversity of people, ideas and cultures.` | SFU's published standard |
| [HR-105](#hr-105) | Is this SFU's current official territorial acknowledgement — including the spelling of every Nation's name? | `Simon Fraser University respectfully acknowledges the xwmethkweyem (Musqueam), Skwxwu7mesh Uxwumixw (Squamish), selilwetal (Tsleil-Waututh), q'ic'ey' (Katzie), kwikwetl'em (Kwikwetlem), Qayqayt, Kwantlen, Semiahmoo and Tsawwassen peoples on whose unceded traditional territories our three campuses reside.` | SFU's published standard |
| [HR-106](#hr-106) | Is this SFU's current Employment Equity statement, word for word? | `Simon Fraser University is committed to the principle of Employment Equity.` | SFU's published standard |
| [HR-107](#hr-107) | Should our scanners mark down text that SFU wrote, pre-populated, and forbids the JD author to edit? | `about_sfu`, `territorial_acknowledgement`, `employment_equity` | we chose it |
| [HR-119](#hr-119) | Should a duty that does not spell out HOW and WHY it is performed be marked down — when almost every job description SFU writes omits it? | `low` | an earlier version of this tool |
| [HR-120](#hr-120) | Should the banned-phrase check ("may include", "assets", "preferences") search only the Qualifications section — or the whole job description? | `qualifications` | SFU's published standard |
| [HR-121](#hr-121) | Which quality rules may the deterministic engine raise at all — and which are retired because the parsed JD does not carry the data they judge? | `SFU-STRUCT-HOW-WHY` | we chose it |
| [HR-143](#hr-143) | Should CUPE / WJQ-template job descriptions be excluded from the "current practice" cohort that the JDFN approval bar is ratified against? | `true` | we chose it |
| [HR-174](#hr-174) | How should SECURITY qualifications (e.g. a criminal-record check) be combined across a cluster's members? | `union` | we chose it |
| [HR-175](#hr-175) | How should the required EDUCATION and EXPERIENCE bars be chosen when a cluster's members disagree? | `max` | we chose it |
| [HR-194](#hr-194) | Which bargaining units does the JD Bank serve under the JDFN approval bar — and therefore which may the Phase-5 Builder author? Specifically: should CUPE (and exempt/`excluded`) roles remain OUT until HR defines a quality bar for them? | `apsa`, `apex`, `poly` | we chose it |
| [HR-201](#hr-201) | Must a CUPE job description carry SFU's boilerplate — the About SFU block, the territorial acknowledgement and the employment-equity statement — the way a JDFN one must? The WJQ form does not contain them, so today the three rules that check for them are declared JDFN-only and a CUPE JD is not marked down for their absence. | `jdfn` | we chose it |
| [HR-202](#hr-202) | How many major responsibilities may a CUPE (WJQ) job description list before it is marked down? The JDFN form asks for 3-5 (HR-022); the WJQ questionnaire has TWELVE duty slots. | `12` | we chose it |
| [HR-203](#hr-203) | What is the minimum number of major responsibilities for a CUPE (WJQ) job description? Held at the JDFN's 3 (HR-021). | `3` | we chose it |
| [HR-204](#hr-204) | How long may a CUPE (WJQ) Position Summary be? Held at the JDFN's 150-word maximum (HR-020). | `150` | we chose it |
| [HR-205](#hr-205) | What is the minimum length of a CUPE (WJQ) Position Summary? Held at the JDFN's 100 words (HR-019). | `100` | we chose it |
| [HR-206](#hr-206) | Which SFU job-description FORMS should the Bank harmonize into canonical drafts — the JDFN template only, as it has since Phase 4.4, or the CUPE (WJQ) questionnaire too? And when one cluster holds members of both forms, which form wins? | `jdfn`, `wjq` | we chose it |
| [HR-207](#hr-207) | When several CUPE job questionnaires are harmonized into one role, what happens to their point-factor sections — Level of Independence, Impact of Errors, Effort, Working Conditions and the rest? Today the harmonizer DROPS them, because that is the right answer for the JDFN form and nobody asked the question separately for the WJQ. | `longest` | we chose it |
| [HR-208](#hr-208) | When the LLM rewords a harmonized draft, which parts of the Qualifications section is it allowed to WRITE? Today it may reword the competencies (knowledge, skills, abilities) but not the hiring bars (education, experience, security clearance) — those come back exactly as the deterministic merge derived them from the source job descriptions. | `knowledge`, `skill`, `ability` | we chose it |
| [HR-209](#hr-209) | When the LLM rewords a harmonized draft, how many duties should it be asked for — the number the harmonization actually found in the source job descriptions, or the form's own minimum? Today it is asked for the number found, so a role harmonized from twelve duties comes back as twelve reworded duties rather than a shorter summary of them. | `grounded` | we chose it |
| [HR-210](#hr-210) | When several job descriptions are harmonized into one role, what happens to their IMPACT OF DECISION MAKING sections? Until 2026-08-20 the harmonizer dropped them for every cluster of every form, so no canonical draft the pipeline produced had one. | `union` | we chose it |
| [HR-211](#hr-211) | The same question for PROBLEM SOLVING — and it is a harder one, because fewer than half the source documents answer it. | `union` | we chose it |
| [HR-212](#hr-212) | And the same question for RELATIONSHIPS — who the role reports to, supervises, and works with inside and outside the university. | `longest` | we chose it |
| [HR-213](#hr-213) | When the tool rewords a harmonized job description whose source documents list NO duties at all, may it write some? Today it may not: it returns none, and the draft is reported as incomplete rather than filled in. | `true` | we chose it |
| [HR-214](#hr-214) | When the tool rewords a harmonized job description, may it return a whole SECTION empty that the source documents did state — for example the internal and external contacts a role works with? Today it may not: the harmonized version is put back. | `true` | we chose it |
| [HR-225](#hr-225) | When an author picks the CUPE (WJQ) form in the Builder, which existing JDs may they search and clone from? | `cupe` | we chose it |
| [HR-226](#hr-226) | Is a job description CUPE because it says the word "CUPE" somewhere, or only when it declares CUPE as its employee group? | `cupe` | we chose it |
| [HR-227](#hr-227) | Which departments make up the Finance & Administration (VPFA) portfolio? The Bank reports a role as VPFA's when the department written on its job description is on this list, or on the list of a unit that rolls up into it. | *7 entries — see below* | we chose it |
| [HR-228](#hr-228) | Which departments make up Facilities Services? It rolls up into VPFA, so these roles are counted in both. | *18 entries — see below* | we chose it |
| [HR-229](#hr-229) | Which departments make up IT Services (ITS)? It rolls up into VPFA. | *22 entries — see below* | we chose it |
| [HR-230](#hr-230) | Which departments make up Finance? It rolls up into VPFA. | `finance`, `financial services`, `financial reporting`, `finance - payroll` | we chose it |
| [HR-231](#hr-231) | Which departments make up Safety & Risk Services? It rolls up into VPFA. | `safety and risk services`, `program and policy development, safety and risk services`, `enterprise risk and resilience, safety and risk services` | we chose it |
| [HR-232](#hr-232) | Which departments make up Campus Services? It was named as part of VPFA, and no job description in the archive names it — so the unit currently contains nothing. | *(empty)* | we chose it |
| [HR-238](#hr-238) | Is the CUPE job description the Builder exports a faithful copy of HR's current "WJQ Custom — Part 1: Job Description" form? | `SIMON FRASER UNIVERSITY & C.U.P.E., LOCAL 3338`, `WEIGHTED JOB QUESTIONNAIRE (WJQ) CUSTOM`, `PART 1: JOB DESCRIPTION` | SFU's published standard |
| [HR-247](#hr-247) | Which frequency codes may a CUPE major function carry — is "Annual" one of them? | `daily`, `weekly`, `monthly`, `semester` | SFU's published standard |
| [HR-257](#hr-257) | Is this SFU's current wording for the criminal-record-check requirement the Builder adds to a JD's qualifications when the author ticks "criminal record check required"? | `due to the nature of this position there is a bona fide occupational requirement that the incumbent must have a current satisfactory criminal record check on file` | SFU's published standard |
| [HR-270](#hr-270) | When the LLM rewrite drops a point the source draft stated (a decision, a problem, a contact, a qualification), should the point be put back into the draft, or only listed for the reviewer? | `decision_making`, `problem_solving`, `relationships`, `qualifications` | we chose it |
| [HR-271](#hr-271) | When the LLM rewrite merges a job description's duties down to the form's limit and some duty content is no longer in any rewritten duty, should that content be folded back into the closest duty, or only listed for the reviewer? | `fold_back` | we chose it |
| [HR-283](#hr-283) | What should the merged job description put in front of a decision the incumbent refers to the supervisor, so that it is not read as a decision the incumbent makes? | `Refers to the supervisor:` | we chose it |
| [HR-296](#hr-296) | Must a CUPE (WJQ) job description pass the "equivalent combination" approval gate the way a JDFN one must — or is the WJQ's own section-13 choice ("an equivalent combination … is acceptable" / "… is not acceptable because:") the CUPE equivalent of that requirement? | `jdfn`, `wjq` | we chose it |
| [HR-297](#hr-297) | Must the qualifications of a CUPE (WJQ) job description run Knowledge -> Skills -> Abilities to be approvable, as a JDFN one must? | `jdfn`, `wjq` | we chose it |

#### We chose it — nobody has ratified these

We picked these because the system needed *a* value. There is no SFU precedent behind any of them. **Start here.**

##### HR-001 — What quality score must a job description reach before an HR reviewer is allowed to approve it?

- **We ship:** `60.0`
- **Configured in:** `gates.yaml` → `gates.SFU-APPROVE-SCORE-FLOOR.min_score`
- **Where the default came from:** we chose it
- **Why it matters:** This is the single number that decides how much of the archive is even presentable for review. It is OUR roll-up of the rulebook, not a number SFU published anywhere — SFU's rulebook names conditions ("never approve if…"), never a score. We chose 60 to line up with the C grade band. ✅ THE PHASE-2.5 ARCHIVE BASELINE HAS NOW TESTED THIS NUMBER AGAINST ALL 14,565 REAL JDs, AND IT SURVIVES. Measured on the CURRENT-PRACTICE COHORT (defined below): the median JD scores 77.3 (mean 76.4, range 47.5-95.0), and 869 of 874 — 99.4% — clear the floor of 60. The floor rejects FIVE files. Grades: 5 A, 509 B, 355 C, 5 D, and ZERO F. The archive ratifies the bar; it does not kill it. ⚠ BUT READ HR-004 BEFORE RATIFYING: 60 is not the number that is actually stopping anything. Of the 246 current-practice JDs that cannot be approved, this floor blocks 5 and the grade floor 5, while two FORMATTING gates block 134 and 104. HR would be ratifying a score bar that is very nearly inert. ⚠ AND DO NOT READ THE WHOLE-ARCHIVE NUMBER AS QUALITY. Across all 6,259 `new`-era JDs the score distribution is BIMODAL (a mode at 10-29, n=1,304; a mode at 60-79, n=3,929; a valley at 30-59, n=580) and this floor does sit in the valley — but the two modes are NOT good JDs and bad JDs. They are JDs that carry the territorial acknowledgement and JDs that do not (see HR-109). The floor is separating a document era, not a quality level, and read carelessly that would look like a ringing endorsement of 60 when it is really an artefact. COHORT DEFINITION (used by HR-001..HR-005, HR-019/020, HR-047, HR-109..HR-111, and reproducible from `docs/baseline/` with one filter): "current practice" = the 874 `new`-era JDs on which SFU-COMP-TERRITORIAL did NOT fire, i.e. the validator found SFU's mandated acknowledgement actually present. A raw-text scan of all 6,259 new-era JDs puts SFU-COMP-TERRITORIAL's false-positive rate at ~0.2% (10 files), so a text-presence cohort is ~883 and every figure above moves by under one point.
- **If it changes:** Directly sets the size of the review queue. Raising it to 70 turns every C-grade JD into a blocked draft; lowering it to 50 lets D-grade JDs through to a reviewer. MEASURED against the current-practice cohort: raising the floor to 70 would newly block 111 of 874 JDs (the 106 in the 60-69 band plus those already below); lowering it to 50 would release 4 of the 5 it currently rejects. So the knob is real but the region it operates in is nearly empty — which is the finding. RECOMMENDATION TO HR: ratify 60. It is defensible against the real corpus, it rejects almost nothing that current practice produces, and no evidence was found that it is wrong. It stays `open` because only SFU HR can ratify it; JD Bank does not get to mark its own homework.

##### HR-002 — What quality grade must a job description reach before approval?

- **We ship:** `C`
- **Configured in:** `gates.yaml` → `gates.SFU-APPROVE-GRADE-FLOOR.min_grade`
- **Where the default came from:** we chose it
- **Why it matters:** A second, independent floor next to the score floor (HR-001). The grade letter is what a reviewer actually sees, so this is the bar in the language the dashboard speaks. Also not an SFU number. ✅ MEASURED (Phase 2.5, current-practice cohort — see HR-001 for the definition): the grade floor blocks 5 of 874. The grade distribution is 5 A / 509 B / 355 C / 5 D / ZERO F — i.e. essentially the whole cohort already sits at C or above, and a C floor is where the population naturally begins rather than a bar it has to clear. ⚠ Like HR-001, this is nearly inert: 5 blocks, against 134 and 104 for two formatting gates (HR-004). HR should not mistake it for the operative bar.
- **If it changes:** Deliberately a separate knob from HR-001 and today aligned with it (grade C starts at 60.0 — HR-015). They can be tuned apart, but if they disagree the stricter one silently wins, which is confusing to a reviewer. Ratify them together. MEASURED: raising the floor to B would newly block the 355 C-grade JDs — 41% of everything current practice produces — turning a nearly-inert gate into the single largest blocker in the system. That is the asymmetry to be aware of: this knob is quiet at C and violent at B. RECOMMENDATION TO HR: ratify C, together with HR-001. Stays `open` — only SFU HR can ratify.

##### HR-003 — At what finding severity does an outstanding problem make approval impossible, regardless of score?

- **We ship:** `high`
- **Configured in:** `gates.yaml` → `gates.SFU-APPROVE-SEVERITY-FLOOR.min_severity`
- **Where the default came from:** we chose it
- **Why it matters:** The backstop: any finding at this severity or worse blocks approval even if the JD scores well. It is also the only gate that catches findings with no rule id at all — i.e. the Phase-5 LLM pass. Today only three rules are `high` (no summary / no duties / no qualifications). ✅ MEASURED (Phase 2.5, current-practice cohort — definition in HR-001): the severity floor blocks 7 of 874. It behaves exactly as a backstop should — it almost never fires on a JD written under current practice, and when it does, the JD is genuinely missing a mandatory section. No evidence was found that `high` is wrong.
- **If it changes:** Lowering it to `medium` would block on missing Decision-Making, missing Problem-Solving, banned qualification phrases, leftover placeholders and any coded term flagged `medium` — a very large share of the archive at once. That is no longer a guess: SFU-QUAL-BANNED-PHRASE alone has a KNOWN scoping bug (it scans the whole document though its rule text says Qualifications only — see the project backlog), so lowering this floor would promote a bug straight to blocking. Fix the scoping bug first, then reconsider. RECOMMENDATION TO HR: ratify `high`. Stays `open` — only SFU HR can ratify.

##### HR-004 — Which rulebook failures should make approval impossible — the "never approve if…" list?

- **We ship:** `SFU-AUTH-SUMMARY-CONDITIONS`, `SFU-AUTH-SUMMARY-INCUMBENT`, `SFU-COMP-DUTIES`, `SFU-COMP-EDI`, `SFU-COMP-QUALS`, `SFU-COMP-SUMMARY`, `SFU-COMP-TERRITORIAL`, `SFU-GATE-DUTY-PCT`, `SFU-GATE-KSA-ORDER`, `SFU-GATE-SENIOR-TITLE`, `SFU-QUAL-BANNED-PHRASE`, `SFU-QUAL-EQUIVALENT`, `SFU-STRUCT-PLACEHOLDER`, `SFU-STRUCT-SUMMARY-TOO-LONG`
- **Configured in:** `gates.yaml` → `gates.blocking_rule_ids`
- **Where the default came from:** we chose it
- **Why it matters:** THE master list, and the most reviewable line in the whole system: it is the complete set of rule failures that disable the approve button. The selection is ours. Notably ABSENT and therefore NOT blocking today — each a live question for HR: coded/gendered terms (SFU-LANG-CODED, HR-028/HR-029), a JD with more than five duties (SFU-STRUCT-DUTIES-TOO-MANY, HR-036), a missing Impact-of-Decision-Making or Problem-Solving section (HR-034/HR-035), and the three restricted-title rules (HR-030/HR-032/HR-033). ⚠⚠ THE SINGLE MOST IMPORTANT THING PHASE 2.5 LEARNED, AND HR MUST SEE IT BEFORE RATIFYING ANYTHING: **THE OPERATIVE APPROVAL BAR IS NOT THE SCORE FLOOR — IT IS TWO FORMATTING GATES.** Of the 246 current-practice JDs that cannot be approved (cohort defined in HR-001), the blocking gates are:
  SFU-APPROVE-SUMMARY-LENGTH     134  (54.5%)   <- the summary is too short/long
  SFU-APPROVE-QUAL-MINIMUM       104  (42.3%)
  SFU-APPROVE-QUAL-EQUIVALENT     42  (17.1%)
  SFU-APPROVE-EDI-FOOTER          10  ( 4.1%)   <- and these 10 are FALSE POSITIVES
  SFU-APPROVE-SUMMARY-CONDITIONS   9  ( 3.7%)
  SFU-APPROVE-MANDATORY-SECTIONS   7  ( 2.8%)   <- non-overridable (HR-005)
  SFU-APPROVE-SEVERITY-FLOOR       7  ( 2.8%)   (HR-003)
  SFU-APPROVE-SCORE-FLOOR          5  ( 2.0%)   (HR-001)
  SFU-APPROVE-GRADE-FLOOR          5  ( 2.0%)   (HR-002)
HR believes it is ratifying a quality bar. It is in fact ratifying a WORD-COUNT RANGE on the position summary (HR-019 / HR-020) and a qualifications-completeness rule. The score floor of 60 — the number everyone will argue about — turns away five files. That is not an argument for changing anything; it is an argument for knowing what is actually being decided.
- **If it changes:** Adding one id to a gate's `rule_ids` promotes that rule to blocking with no code change. This register entry is what makes such a promotion visible: the build fails until this list is updated, so a rule can never quietly start — or stop — blocking approval. ⚠ SFU-COMP-TERRITORIAL and SFU-COMP-EDI are on this list, and on the archive as it stands that makes them a DATE DETECTOR rather than a quality gate (HR-109). They block 86.2% of the `new` era — not because those JDs are bad, but because SFU's own acknowledgement rollout was still in progress when they were written. Removing them from the blocking set is one of the options open to HR; so is leaving them and accepting that pre-2024 JDs must be re-issued before they can be approved. Both are legitimate. Neither is JD Bank's call, and NOTHING HAS BEEN CHANGED.

##### HR-005 — Which gates may a reviewer NEVER waive, even with a written justification in the audit log?

- **We ship:** `SFU-APPROVE-MANDATORY-SECTIONS`, `SFU-APPROVE-NO-PLACEHOLDERS`
- **Configured in:** `gates.yaml` → `gates.non_overridable_gate_ids`
- **Where the default came from:** we chose it
- **Why it matters:** Every other gate is overridable: a reviewer who judges a block to be a false positive waives it WITH A WRITTEN REASON, which is exactly the audit trail CLAUDE.md §1 asks for. These two are absolute — a JD with no summary, duties or qualifications, and a draft still carrying the template's own instructional text. We asserted that no override could reasonably speak to either.
- **If it changes:** Removing a gate from this set hands reviewers discretion they do not have today; adding one takes discretion away. Flipping ANY gate's `overridable` flag moves this list and breaks the build until HR is told. ✅ MEASURED (Phase 2.5): on the current-practice cohort (HR-001) the un-waivable set almost never fires — SFU-APPROVE-MANDATORY-SECTIONS blocks 7 of 874, and SFU-APPROVE-NO-PLACEHOLDERS blocks **ZERO**. Both blocks are, on inspection, correct: a JD really is missing a mandatory section. Taking a reviewer's discretion away is only defensible when the gate is never wrong, and on current practice these two are not wrong. ⚠ The legacy corpus is a different story, and it is the reason HR-047 exists: SFU-APPROVE-NO-PLACEHOLDERS makes 29.4% of the WHOLE archive permanently un-approvable with no waiver available. See HR-047 — that is a legacy-corpus problem, not a current-practice one.

##### HR-006 — Which template sections are so essential that a job description without them cannot be reviewed at all?

- **We ship:** `SFU-COMP-SUMMARY`, `SFU-COMP-DUTIES`, `SFU-COMP-QUALS`
- **Configured in:** `gates.yaml` → `gates.SFU-APPROVE-MANDATORY-SECTIONS.rule_ids`
- **Where the default came from:** we chose it
- **Why it matters:** This is the un-waivable gate (HR-005), so its membership is the strongest claim in the policy. SFU's Part 2 template makes ALL its sections mandatory; restricting the absolute bar to these three is our call. Impact of Decision Making and Problem Solving — both Hay evaluation inputs — are deliberately NOT here (HR-034 / HR-035).
- **If it changes:** Anything added here becomes un-waivable: no reviewer, no reason, no override. A large slice of the legacy archive would become permanently un-approvable until rewritten.

##### HR-007 — Should a draft that still contains the template's own instructional text be un-waivably blocked?

- **We ship:** `SFU-STRUCT-PLACEHOLDER`
- **Configured in:** `gates.yaml` → `gates.SFU-APPROVE-NO-PLACEHOLDERS.rule_ids`
- **Where the default came from:** we chose it
- **Why it matters:** The second un-waivable gate (HR-005). It fires on the literal placeholder markers in markers.yaml — and one of those markers is the phrase "action verb" (HR-047). A real JD that happens to contain that phrase is therefore blocked with NO override available. That combination is a trap worth HR's attention.
- **If it changes:** Making this gate overridable (or narrowing the marker list) would let a reviewer waive a false positive. Leaving it as-is keeps genuinely unfinished drafts out of review at the cost of the false positives in HR-047.

##### HR-023 — Duty time-allocations must total 100%. How much rounding slack do we allow at the bottom?

- **We ship:** `99`
- **Configured in:** `thresholds.yaml` → `thresholds.duty_allocation_total_min`
- **Where the default came from:** we chose it
- **Why it matters:** SFU says 100%, full stop (Part 11.6, an explicit never-approve condition). The 99–101 tolerance is a rounding window WE invented so that a JD whose duties are 33/33/33 is not blocked over 1%. ⚠ OBSERVED 2026-10-19 (Track J4): HR's current APSA/APEX/Poly template (APSA_APEX_POLY_JD Template_20240530.docx) does NOT ask for a percentage per duty at all — its Duties section is "ACTION VERB… WHAT by" with "How and why" sub-bullets, and no allocation anywhere — while our rulebook copy (Parts 10.1 and 11.6) requires them. So the question under this window is really whether the allocation gate should apply to JDs written on the 2024 template. Not decided here; behaviour unchanged (the Builder still collects and the export still prints the "(NN%)" a draft carries).
- **If it changes:** Tightening to exactly 100 would block every JD whose percentages were written by hand and round; widening it lets genuinely wrong allocations through a gate SFU explicitly named.

##### HR-024 — How much rounding slack at the top of the duty-percentage total?

- **We ship:** `101`
- **Configured in:** `thresholds.yaml` → `thresholds.duty_allocation_total_max`
- **Where the default came from:** we chose it
- **Why it matters:** The upper half of the invented rounding window in HR-023.
- **If it changes:** See HR-023 — ratify the window as a pair.

##### HR-025 — Should the "duties must total 100%" check run on a JD that lists only ONE time allocation?

- **We ship:** `2`
- **Configured in:** `thresholds.yaml` → `thresholds.duty_allocation_min_count`
- **Where the default came from:** we chose it
- **Why it matters:** It does not today. The check only runs when at least two parenthesized "(NN%)" allocations are present, so a JD with a single duty marked "(50%)" — an obviously incomplete document — SILENTLY PASSES an SFU never-approve gate. The threshold exists to avoid false positives on documents where extraction found one stray percentage; the cost is this escape.
- **If it changes:** Setting it to 1 closes the escape and will fire on legacy documents whose extraction produced a single spurious "(100%)". Worth measuring against the Phase-2.5 archive baseline before deciding.

##### HR-028 — Three words on SFU's own replace-list — "individual", "honest", "trust" — are demoted to LOW severity here. Is that right?

- **We ship:** `he/she` → "they" or "the incumbent"; `his/her` → "their" or "the incumbent's"; `honest` → "candid"; `individual` → "single"/"lone", or "position"/"role" (as "this individual"); `s/he` → "they" or "the incumbent"; `trust` → "reliable"
- **Configured in:** `coded_terms.yaml` → `coded_terms.low`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's Part 6 lexicon lists these as terms to replace. We demoted them to `low` because they over-fire on ordinary JD prose ("the individual is responsible for…", "maintains the trust of stakeholders"), where a `medium` finding would drag the grade on a false positive. That demotion is OUR call, not SFU's. The generic pronouns (he/she, s/he, his/her) sit here too, though those are unambiguous.
- **If it changes:** Promoting them to `medium` doubles their score cost (HR-009 vs HR-010) and would fire on a large share of the archive. Note also that NO coded term blocks approval today (HR-004) — this is only about score and the reviewer's checklist.

##### HR-045 — Should only PARENTHESIZED percentages — "(40%)" — count as duty time allocations?

- **We ship:** `\((\d{1,3})\s*%\)`
- **Configured in:** `patterns.yaml` → `patterns.duty_allocation`
- **Where the default came from:** we chose it
- **Why it matters:** Our pattern, not SFU's. A JD that writes "40% of time" or "40 percent" without brackets contributes NOTHING to the total, so its allocations can never fail the "must total 100%" gate — the JD escapes an SFU never-approve condition through a formatting choice. Chosen to keep false positives low (any bare "%" would sweep up "95% uptime").
- **If it changes:** Loosening the pattern catches more real violations and more noise. Interacts with HR-025 (a JD needs ≥2 matches before the gate runs at all).

##### HR-046 — Should a Position Summary that mentions parking, housing or relocation be BLOCKED from approval?

- **We ship:** `on-call`, `on call`, `shift work`, `evenings and weekends`, `evening and weekend`, `weekends and holidays`, `standby`, `stand-by`, `housing`, `parking`, `relocation`
- **Configured in:** `markers.yaml` → `markers.working_conditions`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's rule (Part 2B) is that the summary states the role's PURPOSE, not its working conditions. This specific word list is ours, and it BLOCKS approval (overridable). "housing", "parking" and "relocation" are the risky entries: a Parking Services or Residence & Housing role whose summary names its own domain is blocked by a rule about shift patterns.
- **If it changes:** Removing the three domain-noun entries removes a class of false blocks that falls hardest on exactly the units named. Adding entries widens a blocking gate — do it knowingly.

##### HR-047 — Should the phrase "action verb" appearing anywhere in a JD un-waivably block it as an unfinished draft?

- **We ship:** `action verb`, `how and why`, `what by`, `spell out acronyms`, `provide a high level summary`, `____`, `[insert`
- **Configured in:** `markers.yaml` → `markers.placeholder`
- **Where the default came from:** we chose it
- **Why it matters:** These are the fragments of the template's own instructional text that a writer is supposed to delete. Finding one means the draft is unfinished — and that gate is NON-OVERRIDABLE (HR-005/HR-007): no reviewer can waive it. But "action verb", "how and why" and "what by" are ordinary English. A JD for a writing-instruction role, or one whose Qualifications say "coaches staff on how and why decisions are made", is permanently un-approvable until the words are removed. The strictest gate in the system rests on the loosest markers.
- **If it changes:** Either make the gate overridable (HR-007) or make the markers more specific (e.g. require the template's full instructional sentence). Both are config edits. ✅ MEASURED (Phase 2.5) — AND THE PRIORITY OF THIS ENTRY CHANGES AS A RESULT. The damage is real but it is **entirely in the legacy corpus**:
  * whole archive:          4,268 of 14,522 scored JDs (29.4%) are permanently
                            un-approvable by this gate, with no waiver available;
  * latest-per-position:    1,474 of 6,295 (23.4%) — i.e. it condemns nearly a
                            quarter of SFU's CURRENT position records;
  * current-practice cohort (874 JDs, definition in HR-001): **ZERO**.
So this gate is a legacy-corpus menace and **not a threat to what SFU writes today**. Whoever prioritises the fix should know both halves of that: it is not urgent for new authoring (it stops nothing), and it is severe for any project that needs to bring the existing archive up to an approvable state (it blocks a quarter of it, un-waivably, largely because those documents merely *discuss* action verbs). If JD Bank is ever pointed at the back catalogue, this becomes the first thing to fix. NOTHING HAS BEEN CHANGED.

##### HR-048 — A JD is blocked for "incumbent-focused language" if its summary contains "my", "myself" or "I am". Is that the right test?

- **We ship:** `\bmy\b|\bmyself\b|\bi am\b`
- **Configured in:** `patterns.yaml` → `patterns.incumbent`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's Part 2B rule ("describe the position, not the person") is real; this three-word regex is our entire implementation of it, and it BLOCKS approval (SFU-APPROVE-SUMMARY-INCUMBENT). It is both too narrow — "he is responsible for…", the commonest incumbent-focused phrasing in the legacy archive, sails through — and capable of false positives on "my" inside quoted text.
- **If it changes:** Widening it blocks more of the archive; narrowing it makes a blocking gate nearly inert. Either way the approval bar moves, with no change to gates.yaml.

##### HR-049 — A "Senior" title with no stated supervisory scope is blocked. Should the test be the bare word "senior" anywhere in the title?

- **We ship:** `\bsenior\b`
- **Configured in:** `patterns.yaml` → `patterns.senior_title`
- **Where the default came from:** we chose it
- **Why it matters:** Blocking (SFU-APPROVE-SENIOR-TITLE). SFU Part 3.5 reserves "Senior" for roles supervising junior peers — but the pattern matches the word ANYWHERE in the title, so "Advisor, Senior Leadership Programs" or "Senior Citizens Programs Coordinator" is blocked for having no supervisory scope. The rule is about a title PREFIX; the pattern does not know that.
- **If it changes:** Anchoring it to a leading "Senior" would remove a class of false blocks. A config edit.

##### HR-057 — Which rules are severe enough that their mere presence blocks approval — whatever the score, and without being named in any gate?

- **We ship:** `SFU-COMP-DUTIES`, `SFU-COMP-QUALS`, `SFU-COMP-SUMMARY`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.rules_by_severity.high`
- **Where the default came from:** we chose it
- **Why it matters:** THERE ARE TWO ROUTES TO BLOCKING, NOT ONE. A rule blocks if it is named in a gate's rule_ids (pinned by HR-004) — OR if its severity reaches the severity floor (HR-003, currently `high`), because SFU-APPROVE-SEVERITY-FLOOR blocks on *any* finding at or above it. So raising a `low` drafting nudge like SFU-STRUCT-ACTION-VERB to `high` would silently make a non-approved verb block a JD, with no edit to gates.yaml at all. This entry pins the membership of every tier that reaches the floor, so that promotion cannot happen quietly.
- **If it changes:** Anything added to this list starts blocking approval. Note the list adjusts itself: if HR lowers the severity floor (HR-003) to `medium`, the `medium` tier becomes a blocking tier too, appears on the decision surface, and the build fails until it is registered here as well.

##### HR-107 — Should our scanners mark down text that SFU wrote, pre-populated, and forbids the JD author to edit?

- **We ship:** `about_sfu`, `territorial_acknowledgement`, `employment_equity`
- **Configured in:** `boilerplate.yaml` → `boilerplate.coded_term_scan_exempt`
- **Where the default came from:** we chose it
- **Why it matters:** WE SAY NO, AND THIS IS US SAYING IT — not SFU. It is the fix for HR-058, and the only entry in this group that is a judgement rather than a transcription. Before it, a JD that obeyed SFU scored 91.5/A without the About-SFU paragraph and 81.5/B with it — because SFU's own sentence says "compassionate", which our lexicon (HR-028/HR-029) files at `medium`. Removing the paragraph to dodge that tripped SFU-COMP-ABOUT instead. The JD could not win, on nearly every compliant JD in the archive, systematically depressing the very baseline the score floor (HR-001) is to be ratified against. So the Part-6 scan no longer looks inside the blocks named here. SCOPE, precisely: the exemption is granted to SFU's TEXT, never to a section — only a verbatim mandated passage (whitespace / case / smart-quote insensitive, nothing else) is skipped, so coded language cannot be smuggled past the scan by putting it under an "About SFU" heading, by quoting a fragment, or by splicing words into a mandated sentence. Every other scan (placeholders, banned qualification phrases, duty percentages, and the PRESENCE gates SFU-COMP-ABOUT / -TERRITORIAL / -EDI) still reads the whole document.
- **If it changes:** Empty this list and HR-058 returns in full: every compliant JD in the archive is docked 10 points and a grade for SFU's own word. Alternatives HR may prefer instead of (or as well as) this: drop "compassionate" from the lexicon entirely — it is one of the nine terms SFU never published (HR-029) — or demote it to `low`. Those are lexicon decisions and are separately open. Note the exemption is currently doing work ONLY for `about_sfu`; the other two blocks carry no coded term today and are listed so that the same class of defect cannot reappear the day a term is added to the lexicon.

##### HR-121 — Which quality rules may the deterministic engine raise at all — and which are retired because the parsed JD does not carry the data they judge?

- **We ship:** `SFU-STRUCT-HOW-WHY`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.unevaluable_rule_ids`
- **Where the default came from:** we chose it
- **Why it matters:** A rule that CANNOT NOT FIRE is not a quality signal. It is a constant subtracted from every score, and it tells a reviewer nothing about the JD in front of them. This entry is the list of rules the engine therefore stays silent on, and it exists because Phase 2.5 found one. SFU-STRUCT-HOW-WHY (HR-119) asks whether each duty spells out HOW and WHY it is performed — a real SFU expectation (Part 2C). It reads `SFUDuty.how_why`. Our deterministic segmenter **never populates that field** ("how_why left empty" — it cannot split a duty's sub-points out of a regex-parsed line), so the test `not d.how_why` was true for every duty of every JD, by construction. MEASURED (2.5): it fired on 77.7% of the new era, 99.4% of current practice, and **100% of the 628 JDs the bar would approve**. It was measuring our parser, not SFU's writing. The rule is retired, not deleted: it stays catalogued with its text, its severity and its rulebook citation, and `evaluable: true` reinstates it with NO code change. ✅ MEASURED AFTER THE FIX (Phase 2.6, full archive re-run): the finding disappears from all **8,593** files it fired on (59.2% of the archive). **Every score that carried it rose; NOT ONE SCORE FELL.** Precisely: of the 14,522 scored files, 9,217 rose, 5,305 are unchanged (they had no duties for the rule to fire on) and 0 fell — the two 2.6 fixes combined. Even inside the 874-JD cohort, 4 scores do not move. "Every score in the archive rose" is NOT true and is not claimed. On the current-practice cohort (874 JDs): median **77.3 -> 79.0**, mean 76.4 -> **79.5**, grades **5 A / 509 B / 355 C / 5 D -> 81 A / 551 B / 240 C / 2 D** (zero F before and after), score floor cleared by 99.4% -> **99.8%**, and the score floor's rejections fall from 5 to 2. AND IT MOVED **ZERO APPROVALS** — the rule never blocked, and nothing was blocked by the floors alone. It changed what every JD is WORTH, not what any JD is PERMITTED. Say that plainly to HR: the score distribution they are about to ratify HR-001/002/003 against has moved up by ~2 points and gained 76 A grades, and not one JD changed status. That is what a constant looks like when you remove it.
- **If it changes:** Adding a rule here silences its finding wherever it fired and lifts the score of every JD that carried it; removing one does the reverse. That is a change to the approval bar by any other name, which is why the whole set is pinned here rather than left to 29 per-rule flags — flip `evaluable` on any rule and this list moves and the build fails until HR is told. REINSTATE SFU-STRUCT-HOW-WHY when a producer actually populates `how_why`: the Phase-4.2 `sfu_jd_extract` LLM pass is the one on the plan (it is what populated the field in the earlier build, which is why the rule worked there and not here). Then re-baseline and tell HR what the finding rate on real JDs turns out to be — that number has never been measured, because until now the rule could not produce one. A rule in this list may NOT also sit in a blocking gate: the rulebook refuses to load, because a gate keyed to a rule nobody raises is a gate that can never fire — a false safety guarantee. SFU-STRUCT-HOW-WHY blocks nothing, so it retires cleanly.

##### HR-143 — Should CUPE / WJQ-template job descriptions be excluded from the "current practice" cohort that the JDFN approval bar is ratified against?

- **We ship:** `true`
- **Configured in:** `segmentation.yaml` → `segmentation.wjq_excluded_from_current_practice`
- **Where the default came from:** we chose it
- **Why it matters:** The WJQ questionnaire is a DIFFERENT template with no About-SFU / territorial footer by design, so `SFU-APPROVE-EDI-FOOTER` fails it for a reason that has nothing to do with its quality — scoring it on the JDFN bar is a category error. ✅ MEASURED: the WJQ marker's era split is old 1,848 / transition 1,991 / new 1,011 / current 182, so without this exclusion 1,193 newly-parseable WJQ files (v2 router) would flow into the 874-JD cohort and move the number HR ratifies. Whether CUPE gets an approval bar of its OWN is a SEPARATE deferred HR decision — deliberately NOT built here.
- **If it changes:** Does not move `rules_version` (segmentation.yaml is unhashed) but moves `Segmentation.stamp`. `false` lets WJQ JDs into `current_practice_cohort` and shifts its approval rate. Pinned by mutation (`test_baseline_aggregate.py`: a current-era WJQ file is in the cohort under `false`, excluded under `true`).

##### HR-174 — How should SECURITY qualifications (e.g. a criminal-record check) be combined across a cluster's members?

- **We ship:** `union`
- **Configured in:** `harmonization.yaml` → `harmonization.security_policy`
- **Where the default came from:** we chose it
- **Why it matters:** A security requirement is a hard legal/role constraint, so `union` keeps every distinct security qualification ANY member states (deduped near-identical) — a requirement one member states is real even if the others omit it. `core_only` instead keeps a security qualification only when required by >= `core_skill_min_fraction` of members (treating it like a skill), which risks dropping a genuine requirement a single JD carried. ⚠ COUPLING: under `core_only` this SHARES `core_skill_min_fraction` (HR-173) — re-calibrating that knob would move the security threshold too. MEASURED (1,801 JDFN clusters): ZERO clusters carry ANY security qualification archive-wide — the JDFN parser extracts none — so union vs core_only is INERT and untestable on this corpus. Kept at `union` as the safe no-op; revisit if security extraction lands.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by mutation in the KSA security test (a security qualification stated by only 1 of 3 members survives under `union` and is dropped under `core_only`).

##### HR-175 — How should the required EDUCATION and EXPERIENCE bars be chosen when a cluster's members disagree?

- **We ship:** `max`
- **Configured in:** `harmonization.yaml` → `harmonization.seniority_bar_policy`
- **Where the default came from:** we chose it
- **Why it matters:** `max` takes the highest bar any member states (a masters over a bachelors, 5 years over 3) and emits the representative qualification whose parsed bar matches — the conservative "the role needs at least the strongest stated bar" reading. `modal` takes the most common bar instead, which better reflects the typical member but can understate a genuinely senior role. The bar is read from the SAME parsers `build_job_signals` uses (`education_level_from_text` / `experience_years_from_text`), so it never manufactures a bar no member stated. MEASURED (1,801 JDFN clusters): bars rarely diverge — education spread is 0 in 817/844 clusters that state one, experience spread is 0 in 756/843 — and `max` differs from `modal` in only 16 (education) / 61 (experience) clusters. Kept at `max` (do not understate a stated requirement). ⚠ On those ~77 divergent clusters, max-vs-modal is arguably an HR POLICY call, not a pure measurement — flag it for the 4.5 pilot.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by mutation in the KSA seniority test (a cluster mixing a bachelors and a masters emits the masters qualification under `max` and the modal (bachelors) one under `modal`).

##### HR-194 — Which bargaining units does the JD Bank serve under the JDFN approval bar — and therefore which may the Phase-5 Builder author? Specifically: should CUPE (and exempt/`excluded`) roles remain OUT until HR defines a quality bar for them?

- **We ship:** `apsa`, `apex`, `poly`
- **Configured in:** `segmentation.yaml` → `segmentation.jdfn_employee_groups`
- **Where the default came from:** we chose it
- **Why it matters:** This is the scope boundary of the whole product, made explicit. CUPE is ~29.5% of the archive (~4,300 WJQ-instrument files, `parser/wjq.py`) — a major bargaining unit, not an edge case. It is deliberately absent because there is NO ratified CUPE quality bar: the validator (the oracle for everything the Builder does — NN #3) can only score the JDFN template, so scoring a CUPE JD on the JDFN gates is a category error (the same one HR-143 keeps out of the baseline cohort), and the Builder must not offer to author a role it cannot check. Before Phase 5 this list lived as a hardcoded tuple in `compose_ui.py`; lifting it here makes "the Bank does not serve ~30% of SFU JDs" a decision HR can see and change on purpose, not one made silently by omission — exactly what this register exists to prevent. To SERVE CUPE the order is: HR defines a CUPE bar (a WJQ ruleset with an oracle) FIRST, THEN a token is added here. Adding one without a bar would surface the group in the Builder with nothing behind it. Whether that CUPE bar should be built at all is the real open question this entry raises. MEASURED 2026-08-14 — the category error is no longer an argument, it is a number (`docs/decisions/cupe-scope-measured-2026-08-14.md`). CUPE is 4,440 of 14,522 current -parser JDs (30.6%); JDFN is 5,416 (37.3%). Scored through the SHIPPED validator path, 600 CUPE vs 600 JDFN: mean 51.7 vs 72.4, and **0 of 600 CUPE JDs are approvable** (JDFN 11.3%) with no CUPE JD reaching even a B. FOUR rules fire on 100% of CUPE — `SFU-COMP-TERRITORIAL`, `SFU-GATE-REL-HEADER`, `SFU-COMP-EDI`, `SFU-COMP-PROBLEM` — and by this rulebook's own `evaluable` rationale a rule that cannot NOT fire is a constant subtracted from every score, not a quality signal. The mechanism is the WJQ form itself: 0.0% of CUPE JDs have a Problem Solving section and 3.1% an Impact of Decision Making section, because the instrument never asks for them, while `duties_max: 5` (calibrated on a JDFN cohort averaging 3.8 duties) fires on 78.8% of a CUPE cohort averaging 9.7. AND THE COST ESTIMATE MOVES THE OTHER WAY: CUPE does not parse badly, it parses RICHER — 9.7 duties vs 3.8 and 19.5 qualifications vs 1.0 — so the WJQ parser is done and a CUPE bar is a RULES project (which WJQ sections carry a quality expectation, and what it is), not a pipeline one.
- **If it changes:** Does NOT move `rules_version` (segmentation.yaml is unhashed) but moves `Segmentation.stamp`. The list is the employee-group dropdown the Builder offers and the only groups it will assemble a draft for. Adding `cupe` here would surface CUPE in the Builder and let a user author a CUPE JD that the validator then mis-scores on the JDFN bar — do not, until a CUPE bar exists. Pinned by mutation (`test_compose_ui.py`: the dropdown equals this list and excludes `cupe`).

##### HR-201 — Must a CUPE job description carry SFU's boilerplate — the About SFU block, the territorial acknowledgement and the employment-equity statement — the way a JDFN one must? The WJQ form does not contain them, so today the three rules that check for them are declared JDFN-only and a CUPE JD is not marked down for their absence.

- **We ship:** `jdfn`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-COMP-TERRITORIAL.applies_to`
- **Where the default came from:** we chose it
- **Why it matters:** This is the one genuinely POLICY-shaped question inside an otherwise factual field. `applies_to` normally states a fact about the form — the WJQ has no Problem Solving section, so a rule checking for one cannot judge it. The boilerplate is different: the territorial acknowledgement and the EDI statement are SFU-WIDE commitments, not JDFN-template furniture, and one could argue every SFU job description should carry them regardless of which form it was written on. MEASURED, all three currently fire on ~100% of CUPE documents because the WJQ form simply has no such block — so applying them would mark down all 4,440 CUPE JDs for a property of the FORM rather than of the job description, while NOT applying them means the Bank holds CUPE JDs to a weaker inclusion standard than JDFN ones. The default keeps them JDFN-only because scoring a document for lacking a section its official form never provides is the category error this whole phase exists to remove — but that is an engineering judgement standing in for a policy call, which is exactly what this register is for. If HR rules that the boilerplate is universal, the honest fix is the FORM (ask SFU to add the block to the WJQ), not a rule that every CUPE JD fails by construction. The same question covers `SFU-COMP-ABOUT` and `SFU-COMP-EDI`, which move together.
- **If it changes:** 🔴 THIS RULING DECIDES WHETHER CUPE JDs CAN BE APPROVED AT ALL — it is not a score adjustment, and an earlier version of this entry said it was ("restoring roughly a third of the score gap"). MEASURED over the whole archive 2026-08-14 (`docs/decisions/cupe-phase-b-measured-2026-08-14.md`): `SFU-COMP-TERRITORIAL` and `SFU-COMP-EDI` feed the EDI-footer BLOCKING gate, so with them withheld the WJQ cohort is approvable at **59.0%** (4,300 documents) and with them applied it was **0.0%**. Adding `wjq` to these three rules therefore returns all 4,440 CUPE JDs to un-approvable, because the WJQ form contains no such block for them to find — which is precisely why the recorded view is that if HR rules the boilerplate universal, the honest fix is the FORM. Also moves `rules_version` (rule_catalog.yaml is hashed). Pinned by `test_rule_applies_to_template.py`, which fails if the JDFN-only set moves.

##### HR-202 — How many major responsibilities may a CUPE (WJQ) job description list before it is marked down? The JDFN form asks for 3-5 (HR-022); the WJQ questionnaire has TWELVE duty slots.

- **We ship:** `12`
- **Configured in:** `thresholds.yaml` → `thresholds.wjq.duties_max`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED over all 4,440 CUPE documents at `jd_segmenter_v4`: `SFU-STRUCT-DUTIES -TOO-MANY` fired on 82.3% of them against the JDFN's `duties_max: 5`, and the distribution says why — CUPE duty counts are BIMODAL, not averaging anything. 77.4% of CUPE JDs carry EXACTLY twelve duties and 16.2% carry zero; almost nothing sits in between, so the "9.7 average" an earlier version of this work quoted describes no actual document. Twelve is the number of duty slots the WJQ instrument provides, which makes this a property of the FORM rather than a judgement about CUPE job descriptions — the same category as `applies_to`. `SFUJobDescription.duties` is independently capped at 12, which is the identical fact recorded a third time. Marking a JD down for filling in the form it was given is the category error this whole phase exists to remove. ⚠ WHAT THIS DOES NOT SETTLE: whether twelve duties is *good practice* is a real question, and SFU may well hold that a role described in twelve separate duties needs consolidating — but that is an argument to put to CUPE about the WJQ FORM, not a defect to charge 3,436 existing job descriptions with.
- **If it changes:** Moves `rules_version` (thresholds.yaml is hashed). Lowering it toward the JDFN's 5 re-applies the finding to ~82% of the CUPE cohort. ⚠ Until parser v9, raising it above 12 had no effect because the parser kept at most twelve functions; since v9 (HR-263) a CUPE source keeps all its functions (measured p50 24, max 92), so this value now DOES bite on re-parsed sources — though not on drafts, which the merge holds to 12 (HR-172). Advisory either way — `SFU-STRUCT-DUTIES-TOO-MANY` is in no blocking set (`gates.yaml` omission (d)), so this costs score, never approval.

##### HR-203 — What is the minimum number of major responsibilities for a CUPE (WJQ) job description? Held at the JDFN's 3 (HR-021).

- **We ship:** `3`
- **Configured in:** `thresholds.yaml` → `thresholds.wjq.duties_min`
- **Where the default came from:** we chose it
- **Why it matters:** Kept at the JDFN value because nothing measured argues against it: the WJQ's under-run is rare (`SFU-COMP-DUTIES` fires on 0.6% of CUPE against 40.6% of JDFN). Registered rather than silently inherited because a value that is the same by DECISION and a value that is the same by OMISSION look identical in the YAML and are not the same thing — the omission is what this phase is fixing.
- **If it changes:** Moves `rules_version`. Advisory; the rule is in no blocking set.

##### HR-204 — How long may a CUPE (WJQ) Position Summary be? Held at the JDFN's 150-word maximum (HR-020).

- **We ship:** `150`
- **Configured in:** `thresholds.yaml` → `thresholds.wjq.summary_max_words`
- **Where the default came from:** we chose it
- **Why it matters:** ⚠ THIS ONE CORRECTS A FRAMING THIS PROJECT CARRIED FOR SEVERAL DAYS. The plan said "CUPE averages 168 words against a 100-150 band", which reads as an argument to RAISE the ceiling. Measured over all 4,440 CUPE documents, the distribution says the opposite: 39.9% of CUPE summaries fall UNDER 100 words and only 15.1% exceed 300 (maximum 671). The 168 mean is a thin heavy tail pulling, not a typical document — the median is 108, essentially the JDFN's 102. Raising the ceiling would therefore help ~15% of the cohort and abandon the ~40% whose real defect is under-run. Held at 150 pending HR, with the finding recorded rather than acted on unilaterally.
- **If it changes:** Moves `rules_version`. `SFU-STRUCT-SUMMARY-TOO-LONG` currently fires on 27.1% of CUPE. It IS gated for the JDFN form (SFU's Part 11.6 names the over-run), so unlike the duty count this one can affect approval.

##### HR-205 — What is the minimum length of a CUPE (WJQ) Position Summary? Held at the JDFN's 100 words (HR-019).

- **We ship:** `100`
- **Configured in:** `thresholds.yaml` → `thresholds.wjq.summary_min_words`
- **Where the default came from:** we chose it
- **Why it matters:** The knob with the largest measured population behind it and the least evidence for a value: 39.9% of CUPE summaries are under 100 words, so this is the CUPE cohort's single commonest summary finding — and `SFU-STRUCT-SUMMARY-TOO-SHORT` is deliberately in NO blocking set (`gates.yaml` tension #1: the under-run is our drafting nudge, not an SFU condition), so today it costs score and blocks nothing. Whether the WJQ's shorter summaries are a defect at all, or simply what that form elicits, is exactly the sort of question this register exists to put to HR rather than answer with a number we picked.
- **If it changes:** Moves `rules_version`. Lowering it would silence the CUPE cohort's most frequent summary finding; raising it would penalise ~40% of CUPE JDs further. Advisory — the rule is in no blocking set.

##### HR-206 — Which SFU job-description FORMS should the Bank harmonize into canonical drafts — the JDFN template only, as it has since Phase 4.4, or the CUPE (WJQ) questionnaire too? And when one cluster holds members of both forms, which form wins?

- **We ship:** `jdfn`, `wjq`
- **Configured in:** `harmonization.yaml` → `harmonization.templates_harmonized`
- **Where the default came from:** we chose it
- **Why it matters:** Until Phase D the producer dropped every WJQ member and skipped a cluster that held nothing else — 657 of 2,458 recomputed clusters (26.7%) and 3,511 member documents, counted but never drafted. That was never a considered policy; it was the same category error the rest of this phase removed, in the last place it still lived. The dedup + clustering pipeline has been ready for CUPE since Phase 3 (49,448 role-equivalent edges, MORE than APSA's 49,008), and Phases B and C gave the WJQ its own applicable rules and its own numbers — so a CUPE draft is now judged against its own form rather than against a form it was never written on. ⚠ WHAT THIS IS NOT: it does not decide whether the BUILDER may author a new CUPE JD from scratch — that is HR-194, a separate scope question. This knob decides only whether the roles CUPE already has get a harmonized draft for a human to read. Nothing here publishes anything (non-negotiable #1); every draft is a DRAFT. The list is a PRIORITY order because `canonical_jds` is UNIQUE on (cluster_id, version) — a cluster can hold one draft, so a mixed cluster needs a rule for which form wins, and `jdfn` first means every mixed cluster (10 of 2,458 measured — 0.4%) authors exactly what it authored before this knob existed. That is deliberate: JDFN is the untouched control, as it was in Phases B and C.
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed) — this decides how a draft is ASSEMBLED, never how one is scored. Removing `wjq` restores the exact pre-Phase-D behaviour: 657 clusters produce no draft and their members are counted as excluded. Removing `jdfn` would stop refreshing the 1,801 existing JDFN drafts and is almost certainly not what anyone wants — the loader accepts it (the list is a policy, not a safety rail) but the producer's counters would show it immediately. Re-ordering to `[wjq, jdfn]` re-authors the 10 mixed clusters on the CUPE form, which would rewrite drafts a reviewer may already be reading; the no-clobber rule still protects any draft a reviewer has touched. Pinned by an integration test that turns red in BOTH directions — a fully-WJQ cluster persists a `wjq` draft with the list as shipped, and persists nothing with `wjq` removed.

##### HR-207 — When several CUPE job questionnaires are harmonized into one role, what happens to their point-factor sections — Level of Independence, Impact of Errors, Effort, Working Conditions and the rest? Today the harmonizer DROPS them, because that is the right answer for the JDFN form and nobody asked the question separately for the WJQ.

- **We ship:** `longest`
- **Configured in:** `harmonization.yaml` → `harmonization.wjq.additional_context_policy`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS WAS A DEFECT, FOUND BY PROBING THE LIVE BANK ON 2026-08-17, not a design choice anyone made. `additional_context` means something completely different on the two forms: on a JDFN job description it is an optional trailing note, which is why `drop` (HR-169) is right there — a union of per-member notes is noisy and position-specific. On the WJQ it is where `parser/wjq.py` stores SEVEN OF THE FOURTEEN SECTIONS (`wjq.context_sections`), which is exactly why Phase A's 4,000-character truncation of that field was worth re-parsing all 14,565 files over. MEASURED: 4,237 of 4,440 CUPE source documents (95.4%) carry it, averaging 5,524 characters — and **0 of 553 CUPE canonical drafts had any**, because the harmonizer applied the JDFN policy. The Bank was discarding half of every CUPE form at merge time, silently, and a reviewer reading a CUPE draft would have seen a role with no Level of Independence, no Impact of Errors and no Working Conditions without anything saying they had ever existed. `longest` carries the single most complete member's blocks VERBATIM — the same shape `summary_policy` already uses (pick a representative member, do not synthesize), so nothing is invented and nothing is merged into prose no source wrote. ⚠ WHAT THIS DOES NOT SETTLE: whether `longest` is the right REPRESENTATIVE is a genuine question. A cluster's members may describe materially different working conditions, and one member's block is then a defensible summary of the role but not of every position in it. The alternatives (a per-section longest, or carrying each member's blocks with attribution) are more faithful and much noisier; this is the smallest change that stops the loss, and HR can ask for more.
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed) — it decides how a draft is ASSEMBLED, never how one is scored. Setting it back to `drop` restores the pre-Phase-E behaviour and CUPE drafts lose their point-factor content again. It changes NOTHING for JDFN: the top-level `additional_context_policy` (HR-169) is untouched and still `drop`, and `merge_cluster` only overlays this block when every member of the cluster is a WJQ document. Existing CUPE drafts do not gain the content until the producer re-runs over them.

##### HR-208 — When the LLM rewords a harmonized draft, which parts of the Qualifications section is it allowed to WRITE? Today it may reword the competencies (knowledge, skills, abilities) but not the hiring bars (education, experience, security clearance) — those come back exactly as the deterministic merge derived them from the source job descriptions.

- **We ship:** `knowledge`, `skill`, `ability`
- **Configured in:** `rewrite.yaml` → `rewrite.rewritable_qualification_kinds`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS WAS A DEFECT, FOUND BY AN ADVERSARIAL REVIEW ON 2026-08-19. The anti-fabrication guard checked whether a rewritten qualification's wording was grounded in the merge draft — but it checked ONLY the three competency kinds. The other three passed through unexamined, so the model could discard the grounded qualification and insert `PhD in Astrophysics required`, `Ten years of nuclear reactor experience` and `Enhanced Reliability security clearance` on a clerical CUPE draft, and the record of what the guard caught would be EMPTY. On an HR system an invented hiring bar is the highest-consequence fabrication there is: a competency describes the role, but a bar is what screens a candidate out, and a person reading a job posting has no way to tell an invented requirement from a real one. The distinction this draws is about SOURCES, not about trust: education, experience and security are structural facts the 4.1 merge derives from what the member documents state, and the model is not given them to derive from. ⚠ WHAT THIS DOES NOT SETTLE: whether a bar should ever be rewordable — SFU may well want "Grade 12 or equivalent" and "High school graduation" harmonized to one phrasing across the Bank. That is a real editorial need, and the answer to it is a deterministic normalization at merge time (where the sources are), not a licence for the rewrite. HR can also ask for the reverse: freezing the competencies too, which would make the pass a pure prose polish.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed) — it decides how a draft is WORDED, never how one is scored. Adding `education` here restores the previous behaviour: the model's education line ships, subject only to the grounding threshold (HR-183), which is a token-overlap test a plausible-sounding invented bar can pass. Removing a competency kind freezes it to the merge's wording. Existing drafts are unaffected until the producer re-runs over them.

##### HR-209 — When the LLM rewords a harmonized draft, how many duties should it be asked for — the number the harmonization actually found in the source job descriptions, or the form's own minimum? Today it is asked for the number found, so a role harmonized from twelve duties comes back as twelve reworded duties rather than a shorter summary of them.

- **We ship:** `grounded`
- **Configured in:** `rewrite.yaml` → `rewrite.duty_floor_policy`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 MEASURED AGAINST THE LIVE BANK ON 2026-08-19, over the five largest all-CUPE clusters (132, 108, 74, 52 and 47 source documents): 60 harmonized duties came back as 36 reworded ones, and only 10 of those still carried how often the role performs the duty. Phase D had already fixed the destructive version of this — the prompt states the drafted form's own numbers, so a CUPE rewrite asks for 3–12 duties and not the JDFN form's 3–5. What was left is quieter and survived every gate: the FLOOR of 3 licensed the model to compress twelve grounded duties into seven, and nothing objected, because the WJQ profile's own minimum is 3 (HR-203) — so the compressed draft passes its own bar — and the anti-fabrication guard is looking the other way, since it exists to stop the model ADDING content rather than dropping it. The scores stayed in the 67–85 band and the grades stayed at B. For a CUPE role this matters twice over: the WJQ form has twelve duty slots and 77.4% of CUPE job descriptions fill all twelve, and duty frequency is an input to the point-factor evaluation, so a dropped duty is not only missing text but a missing evaluation signal. The judgement being registered is that a rewrite is a REWORDING pass: handed twelve duties, its job is to reword twelve, not to decide how many duties a role has. The form's minimum stays exactly right for the VALIDATOR, which judges a finished job description whatever its source; it is the wrong number to hand a pass whose input is already known. ⚠ WHAT THIS DOES NOT SETTLE — whether a harmonized role SHOULD carry every duty its sources stated. Folding two near-identical duties into one is legitimate editorial work, and HR may well want a harmonized role to be shorter than the sum of its sources. That is a question about the harmonization (4.1, `harmonization.max_duties`), where the source documents are, and not a licence for the rewrite to decide it silently.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed) — it decides how a draft is WORDED, never how one is scored. `form_minimum` restores the pre-HR-209 behaviour exactly. A sparse harmonization is deliberately NOT rounded up to the form's minimum: a cluster that grounded two duties has two duties, and asking for three asks the model to invent one — the validator reports that under-run (`SFU-COMP-DUTIES`) instead, which is the right place for it to be noticed. Existing drafts are unaffected until the producer re-runs over them.

##### HR-210 — When several job descriptions are harmonized into one role, what happens to their IMPACT OF DECISION MAKING sections? Until 2026-08-20 the harmonizer dropped them for every cluster of every form, so no canonical draft the pipeline produced had one.

- **We ship:** `union`
- **Configured in:** `harmonization.yaml` → `harmonization.decision_making_policy`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS WAS A DEFECT WITH A MEASURED PRICE, not a design choice anyone made — see `docs/baseline/jdfn-remeasure-2026-08-19.md`. The merge documented these sections as "out of scope" for 4.1 and flagged the loss honestly (`sections_not_merged`), which was defensible while nothing downstream depended on them. Then the CUPE Phase D anti-fabrication guard began refusing to let the rewrite CREATE a section the grounded draft does not have. Because the merge never populated this one, that antecedent was true on every real cluster of every template, and the guard fired on the whole JDFN cohort — which had been described as "the untouched control" across Phases B–E. MEASURED on the live Bank: the 685 post-guard JDFN drafts have ZERO decision_making sections and a mean score of 66.42, against 84.61 for the 1,156 written before it; `SFU-COMP-DECISION` went from firing on 6.2% of drafts to 100%, which makes it a constant rather than a signal. ⚠ THE FIX IS NOT TO LOOSEN THE GUARD. The rewrite is fed the merge draft and nothing else, so the 1,084 pre-guard sections were invented from NO SOURCE AT ALL — the 18.19 points were fabricated, and the guard withdrawing them was correct. What is broken is one layer up: 97.0% of JDFN source documents (5,254 of 5,416) state their decision-making scope and the merge discarded all of it before the rewrite could see a word. `union` pools the statements across the members that make them, folding near-identical ones at the same token-Jaccard the duty and qualification dedup already use (HR-171) — the settled policy for a list of discrete statements, which is what this section is. ⚠ WHAT THIS DOES NOT SETTLE: whether a harmonized role's decision scope should be the UNION of its positions' scopes. A union describes a role with the authority of its most senior member in every dimension at once, which may overstate the typical position; `longest` (one member's list verbatim) understates it instead. Neither is obviously right and HR should rule.
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed) — it decides how a draft is ASSEMBLED, never how one is scored. `drop` restores the pre-2026-08-20 behaviour exactly and drafts lose the section again. Nothing is invented under any setting: every statement is carried verbatim from a source document, and a member that states nothing contributes nothing. Existing drafts do not gain the content until the producer re-runs over them.

##### HR-211 — The same question for PROBLEM SOLVING — and it is a harder one, because fewer than half the source documents answer it.

- **We ship:** `union`
- **Configured in:** `harmonization.yaml` → `harmonization.problem_solving_policy`
- **Where the default came from:** we chose it
- **Why it matters:** Same defect and same measurement as HR-210 (`SFU-COMP-PROBLEM` also went from 6.2% to 100% of JDFN drafts), so the argument for merging the section at all is that one. `union` is shipped to MATCH HR-210: the two sections have the same shape — a list of discrete statements — and splitting their policies would be a special case nobody asked for. ⚠ THIS IS THE KNOB MOST LIKELY TO BE WRONG, and it is flagged rather than smoothed over. Only 2,434 of 5,416 JDFN source documents (44.9%) carry a Problem Solving section, against 97.0% for decision-making. So a cluster where half the members describe their problem-solving and half are silent is a genuine question about what the harmonized role should say, not a mechanical merge. The union answers it by pooling ONLY the members that spoke — silence is not a statement, and nothing is written on a silent member's behalf — but that means a role's Problem Solving section can be sourced from a minority of its positions without saying so on the page. The change log records which members fed the section (non-negotiable #6), so the provenance is recoverable; whether that is enough is HR's call.
- **If it changes:** Does NOT move `rules_version`. `drop` restores the pre-2026-08-20 behaviour; `longest` carries one member's list verbatim, which for this section means the harmonized role describes the problem-solving of a single position and says nothing about the others. Existing drafts are unaffected until the producer re-runs.

##### HR-212 — And the same question for RELATIONSHIPS — who the role reports to, supervises, and works with inside and outside the university.

- **We ship:** `longest`
- **Configured in:** `harmonization.yaml` → `harmonization.relationships_policy`
- **Where the default came from:** we chose it
- **Why it matters:** Same defect and same measurement as HR-210 (`SFU-COMP-RELATIONSHIPS` went from 5.9% to 100% of JDFN drafts), and the content is there to merge: 5,275 of 5,416 JDFN source documents (97.4%) carry it. But this section is DELIBERATELY GIVEN A DIFFERENT DEFAULT from the two above, and the difference is the point. Decision Making and Problem Solving are lists of independent statements, so pooling them composes cleanly. `relationships` is a STRUCTURED object whose `supervisory` field is prose describing ONE reporting structure — "Reports to the Associate Director; supervises three coordinators". Two members' supervisory lines cannot be pooled into a third without stating a reporting relationship that no source document wrote, which is exactly the fabrication the CUPE guard exists to prevent. `longest` carries the single richest member's object verbatim, the representative-member shape HR-207 and HR-168 already use. ⚠ WHAT THIS DOES NOT SETTLE: `longest` means the harmonized role's contacts are one position's contacts. The `union` option pools the internal/external contact LISTS (while still taking `supervisory` from one member verbatim, for the reason above) and is more complete — but a 132-member CUPE cluster's pooled contact list describes no single position and would read as though every incumbent works with all of it.
- **If it changes:** Does NOT move `rules_version`. `drop` restores the pre-2026-08-20 behaviour. Under no setting is a supervisory line synthesized from more than one member. Existing drafts are unaffected until the producer re-runs over them.

##### HR-213 — When the tool rewords a harmonized job description whose source documents list NO duties at all, may it write some? Today it may not: it returns none, and the draft is reported as incomplete rather than filled in.

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.duties_never_invented`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS WAS A DEFECT FOUND BY MEASURING THE LIVE SYSTEM ON 2026-08-22, and it is the most serious one this project has found: **153 canonical drafts carry 1,219 duties that no source document states.** 101 of the 649 CUPE drafts (15.6%) are affected, accounting for 996 of those duties; the rest are on the APSA form and on documents whose employee group we cannot yet classify. Duties are the core content of a job description, so this is a more serious version of the invented-sections defect corrected earlier. The chain has three links and only the last one is a policy question. First, the reader recovers no duties from 719 of 4,440 CUPE documents (16.2%) against 2.2% on the APSA form — a gap in how we read the Weighted Job Questionnaire, which we are fixing separately and which is NOT for HR to rule on. Second, the deterministic harmonizer correctly produces no duties from documents that state none. Third, the language model then wrote eight to twelve plausible, specific duties out of nothing — for one role, verifying bibliographic records against the library online catalogue, for a position whose sources list no duties whatsoever. Nothing objected, because the guard that watches duties only FLAGS what the model adds and never removes it. That is the right rule when the draft HAS duties for a reworded one to drift from, and vacuous when it has none: there is no wording to preserve, so every duty returned is an invention, and "flagged" is the wrong word for content with no source. ⚠ WHAT THIS COSTS, stated plainly: a draft that honestly reports no duties FAILS the completeness rule `SFU-COMP-DUTIES` and cannot be approved until a human writes them. That is the intended outcome — it is the reader's gap becoming visible in the one place someone will act on it, rather than being papered over with text that reads well and describes nobody's job.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed) — it decides what a draft may CONTAIN, never how one is scored. `false` restores the pre-2026-08-22 behaviour and the tool may again write duties for roles whose sources state none. Existing affected drafts are not repaired until the producer re-runs over them, and until then the Bank still holds the 1,219 duties already written.

##### HR-214 — When the tool rewords a harmonized job description, may it return a whole SECTION empty that the source documents did state — for example the internal and external contacts a role works with? Today it may not: the harmonized version is put back.

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.sections_never_emptied`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THE EXACT MIRROR OF THE INVENTED-DUTIES DEFECT, ON THE OPPOSITE DIRECTION, AND IT WENT UNWATCHED FOR THE SAME REASON. The guard that protects whole sections was built to stop the language model WRITING a section the source documents never contained — a real risk, because the CUPE questionnaire simply does not ask some of the questions the university's standard template does. It was never asked the reverse question: what if the model DELETES a section the sources did state? The code even recorded an assumption that this "drops nothing a source document stated". That was asserted, never measured, and it is false. **MEASURED 2026-08-23 over the 50 roles a production run had processed before it was stopped: the harmonizer grounded a contacts section for 43 of them from the real documents, and 11 of the finished drafts came back WITHOUT it — 25.6% — while ZERO sections were invented.** The guard was working perfectly, on the one direction that was not losing anything. One role had all 40 of its source documents listing contacts, harmonized into twenty internal and one external, and its draft carried none. Against the roles the run had not yet touched, which retain that section 90.4% of the time, the difference is far outside chance. This matters to HR because contacts are content a person wrote about a real job: losing them makes the description quietly less true, and nothing in the system reported the loss. ⚠ WHAT THIS ENTRY DELIBERATELY DOES NOT SETTLE: a section the model DID return is left as it wrote it, even when much shorter than the harmonized version — the same role compressed twenty internal contacts to three on a later attempt. Whether that is acceptable editing or unacceptable loss is a real question and a separate one, and it is put to HR rather than answered quietly by a number chosen here. (Update 2026-10-20: that separate question now has a shipped DEFAULT — HR-269 and HR-270 treat a dropped point as loss and put it back — registered `open` so HR can overrule it. This entry still governs only the whole-section case.)
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed) — it decides what a draft may CONTAIN, never how one is scored. `false` restores the pre-2026-08-23 behaviour and the tool may again delete a stated section while reporting success. Drafts already affected are not repaired until the producer re-runs over them.

##### HR-225 — When an author picks the CUPE (WJQ) form in the Builder, which existing JDs may they search and clone from?

- **We ship:** `cupe`
- **Configured in:** `segmentation.yaml` → `segmentation.wjq_employee_groups`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 REPORTED 2026-08-28: selecting CUPE (WJQ) and searching "start from an existing JD" returned JDFN documents, and cloning one landed the author back in the APSA form. The clone was behaving correctly — `_render_clone` derives the form from the SOURCE — so the visible "it resets to APSA" was a SYMPTOM: the search excluded CUPE unconditionally, so every result was JDFN and every clone correctly opened a JDFN draft. The exclusion was `_NON_JDFN_GROUP = "cupe"`, A CONSTANT IN PYTHON (`composer/search.py`), invisible to this register and mis-cited in its own comment to HR-143 — which governs the approval COHORT and says nothing about search scope. So the Builder offered a WJQ flow it could not find a single source for. The form now scopes the search, and the form choice is carried from the picker through search to clone.
- **If it changes:** Scope only — no score, grade or gate reads it. ⚠ THE TWO DIRECTIONS ARE DELIBERATELY NOT SYMMETRIC and this is the trap to preserve: WJQ scope is an INCLUDE list (only these groups may seed a WJQ draft), while JDFN scope is "NOT in this list" — it is NOT an include-list of `jdfn_employee_groups` (HR-194). MEASURED: `employee_group` is recorded on only ~48% of the archive, so making JDFN an include-list would silently drop every document whose group was never parsed, a large and invisible loss of search recall. Pinned by `test_jdfn_search_still_keeps_documents_with_no_group_recorded`. Adding a group here makes it clonable in the WJQ flow AND removes it from the JDFN flow in the same edit, so this is the one list where an addition is also a subtraction elsewhere.

##### HR-226 — Is a job description CUPE because it says the word "CUPE" somewhere, or only when it declares CUPE as its employee group?

- **We ship:** `cupe`
- **Configured in:** `segmentation.yaml` → `segmentation.employee_group_label_only`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 MEASURED 2026-08-29 against the RAW ARCHIVE FILES, after "there should be more CUPE than APSA — the numbers don't add up". Of the 4,440 documents the Bank labels `cupe`, **2.2% (~98) were never routed to the WJQ segmenter at all** — they are JDFN documents that merely MENTION the word. Of 24 examined, **ZERO declared "Employee Group: CUPE"** and all 24 were passing mentions: "Directly supervises CUPE employees", "administers the collective agreement between the University and CUPE, Local 3338", "supervises temporary CUPE staff and volunteers". They are APSA MANAGERS WHO SUPERVISE CUPE STAFF — Manager, Director Advancement, Student Recruiter. A job is not CUPE because its staff are, exactly as an Executive Assistant is not a VP because their boss is (HR-224). The cost was not cosmetic: `template_of` reads this field, so each of those ~98 was scored on the WJQ profile instead of the JDFN one, dropped from the JDFN current-practice cohort (HR-143), and counted as CUPE in every facet. CONTROL, measured the same day: apsa/apex/poly/ excluded documents contain their own token 100% of the time, `cupe` only 2.5% — because CUPE is set by ROUTING (`is_wjq`), never by reading the word. So excluding it from the bare-token scan costs no genuine detection at all.
- **If it changes:** Parser behaviour, and it moves `PARSER_VERSION` (v5 -> v6), so changing it REQUIRES an archive re-parse in the same change — every layer filters `parsed_jds` on that literal, and a bump without a re-parse leaves them querying a version with no rows, i.e. an apparently empty Bank. An explicit "Employee Group: X" label still establishes ANY group including cupe, so a genuine declaration is never lost; emptying this list restores the old bare-token behaviour and the ~98 mislabels with it. Adding a group here makes it undetectable except by an explicit label — safe for `cupe`, which routing already covers, and WRONG for apsa/apex/poly, which are read from the text and have no other source.

##### HR-227 — Which departments make up the Finance & Administration (VPFA) portfolio? The Bank reports a role as VPFA's when the department written on its job description is on this list, or on the list of a unit that rolls up into it.

- **We ship:** `office of the vice-president, finance and administration`, `vice president finance and administration`, `vice-president finance and administration`, `vice president finance`, `finance and administration`, `avp finance administration`, `vp finance and`
- **Configured in:** `org_units.yaml` → `org_units.vpfa.departments`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS IS THE ONE SETTING THAT DECIDES WHAT A VICE-PRESIDENT IS TOLD ABOUT THEIR OWN PORTFOLIO, and it cannot be derived from the archive. MEASURED 2026-09-09: filtering on the portfolio's own name returns TWO roles, because a vice-presidency is never the string written on a job description — the roles say "Finance", "IT Services", "Facilities Services". So a portfolio is a ROLLUP of the units under it, and the tree has to be supplied by someone who knows the organisation. The tree shipped here was given by the project owner on 2026-09-09: Campus Services, Facilities Services, Finance, IT Services and Safety & Risk Services roll up into VPFA. ⚠ WHAT THIS ENTRY DOES NOT SETTLE, and the reader should know it: Human Resources (52 roles — the largest single candidate either way) is NOT in the portfolio as configured, because it was not named. Neither are Procurement Services (7), Budget Office (4), Payroll (2) or Financial Aid & Awards (8) — "financial" in a name is not evidence of a reporting line, and the same data has `Student Services - Student Accounts` to prove it. Every one of those renders on the page as an UNASSIGNED CANDIDATE rather than being guessed into the portfolio. ⚠ AND THE PAGE PUBLISHES THREE NUMBERS, NOT ONE: 677 of 2,496 roles (27.1%) carry no department at all and are invisible to any rollup. A page reporting only "N roles in VPFA" would read as complete while blind to a quarter of the Bank — the defect the IT collection shipped with once already.
- **If it changes:** Does NOT move `rules_version` — this decides what a BROWSE surface shows, never how a job description is scored, graded or approved. Adding a department adds its roles to the portfolio and removes it from the unassigned list; removing one does the reverse. Nothing is re-validated and no draft changes.

##### HR-228 — Which departments make up Facilities Services? It rolls up into VPFA, so these roles are counted in both.

- **We ship:** `facilities services`, `facilities management`, `facilities`, `facilities capital projects`, `facilities customer services`, `facilities management - sfu surrey`, `facilities operations`, `facilities services surrey`, `facilities services - major projects division`, `facilities services, vancouver campus`, `facilities strategic support`, `facilities and capital planning`, `sfu surrey facilities services`, `campus security`, `campus safety and security services`, `operations and maintenance`, `parking services`, `occupational health and trades safety`
- **Configured in:** `org_units.yaml` → `org_units.facilities_services.departments`
- **Where the default came from:** we chose it
- **Why it matters:** Owner ruling 2026-09-09, and it settles the boundary call Track E had flagged as open: CAMPUS SECURITY IS IN FACILITIES (11 roles, plus 3 more written as `Campus Safety & Security Services`), as are operations, maintenance, parking and trades safety. The rest are the Facilities-named departments — and there are THIRTEEN spellings of them in the archive, including `SFU Surrey Facilities Services`, `Facilities Services, Vancouver Campus` and `Facilities Management - SFU Surrey`. Each is listed EXACTLY rather than matched by pattern: matching the word "Facilities" would also claim anything a future department happens to call itself, and this repo has had a term list lie to it four times, most recently when the substring `lan` claimed 63% of the archive. ⚠ NOT SETTLED: `Campus Public Safety` (2 roles) was not named and is not included — it may be the same function under a third spelling, which is a question for someone who knows the org, not for a matcher.
- **If it changes:** Does NOT move `rules_version`. Because Facilities rolls up into VPFA, a department added here is added to BOTH units' counts — which is what "rolls up into" means and is the reason the rollup is a tree rather than a flat list.

##### HR-229 — Which departments make up IT Services (ITS)? It rolls up into VPFA.

- **We ship:** `information technology services`, `it services`, `information technology`, `it services, application services`, `it services, client services`, `it services, strategic services`, `it services - infrastructure`, `it services infrastructure services`, `it services - application services`, `it services - audio visual`, `it services - cars client services innovations`, `it services - high performance computing`, `it services, av services`, `it services, learning and community systems`, `it services (its) - sfu surrey campus`, `information technology services, sfu vancouver campus`, `application services, it services`, `application services, information technology services`, `learning and community systems, it services`, `research computing, it services`, `business solutions, it services`, `client services, it services`
- **Configured in:** `org_units.yaml` → `org_units.its.departments`
- **Where the default came from:** we chose it
- **Why it matters:** TWENTY-TWO SPELLINGS OF ONE UNIT, read off the live Bank — `IT Services`, `Information Technology`, `Information Technology Services`, plus sub-teams written both ways round (`IT Services, Application Services` and `Application Services, IT Services`), campus suffixes, and en-dash and comma variants of the same team. They are enumerated rather than matched because of the specific false positive sitting in the same data: `Science - IT Services` (1 role). A phrase match on "IT Services" claims it for the central ITS whether or not it is the Faculty of Science's own IT staff, and nothing downstream would object. It is deliberately EXCLUDED and renders as an unassigned candidate. ⚠ The mechanical half of the aliasing is handled by a normaliser rather than by listing every case: `&` becomes `and`, unicode dashes become `-`, whitespace collapses and case is folded. Word ORDER is deliberately not normalised — deciding that two orderings name the same team is a judgement, not a spelling rule.
- **If it changes:** Does NOT move `rules_version`. Adding a spelling moves its roles into ITS and therefore into VPFA.

##### HR-230 — Which departments make up Finance? It rolls up into VPFA.

- **We ship:** `finance`, `financial services`, `financial reporting`, `finance - payroll`
- **Configured in:** `org_units.yaml` → `org_units.finance.departments`
- **Where the default came from:** we chose it
- **Why it matters:** DELIBERATELY CONSERVATIVE, and the omissions are the point. The owner named "Finance" and did not place the neighbouring units, so `Procurement Services` (7), `Budget Office` (4), `Payroll` standing alone (1), `Accounting Services` (1) and `Research Accounting` (3) are NOT included, and neither is `Financial Aid & Awards` (8 across two spellings). The word "financial" in a department name is not evidence of a reporting line into Finance — the same archive contains `Student Services - Student Accounts`, which is exactly the counter-example. All of them render as unassigned candidates on the unit page, which is the question being asked where someone can answer it rather than resolved by a matcher that cannot know.
- **If it changes:** Does NOT move `rules_version`. This is the entry most likely to grow once someone rules on the five neighbouring units above.

##### HR-231 — Which departments make up Safety & Risk Services? It rolls up into VPFA.

- **We ship:** `safety and risk services`, `program and policy development, safety and risk services`, `enterprise risk and resilience, safety and risk services`
- **Configured in:** `org_units.yaml` → `org_units.safety_risk.departments`
- **Where the default came from:** we chose it
- **Why it matters:** Small and mostly mechanical: `Safety & Risk Services` (5) and `Safety and Risk Services` (3) are one unit differing only by an ampersand, which the normaliser resolves. ⚠ THE JUDGEMENT IS ELSEWHERE: `Enterprise Risk and Resilience` standing ALONE (3 roles across two spellings) is NOT included — it names itself as its own unit, and whether it reports into Safety & Risk is a fact about the organisation that the archive does not record. The compound string `Enterprise Risk and Resilience, Safety & Risk Services` IS included, because that one says so.
- **If it changes:** Does NOT move `rules_version`.

##### HR-232 — Which departments make up Campus Services? It was named as part of VPFA, and no job description in the archive names it — so the unit currently contains nothing.

- **We ship:** *(empty)*
- **Configured in:** `org_units.yaml` → `org_units.campus_services.departments`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THE EMPTINESS IS THE FINDING, AND IT SHIPS VISIBLE RATHER THAN QUIET. Campus Services was named as a VPFA sub-unit on 2026-09-09, and NO DEPARTMENT STRING IN THE ARCHIVE NAMES IT — not once in 742 distinct department strings. The plausible constituents are all present under their own names: Ancillary Services (6), Bookstore (17 across four spellings), Residence & Housing (32 across four), Meeting/Event/Conference Services (7 spellings) and Parking Services (1). Which of those constitute Campus Services is a question about how SFU is organised, not one the parser can answer, so NONE is assigned. The unit ships empty and renders "0 roles, and here is why", because a unit that reports zero with its reason is answerable while one quietly dropped from the tree is not — and one quietly FILLED by inference is the confidently wrong number this whole track exists to avoid.
- **If it changes:** Does NOT move `rules_version`. Assigning departments here adds them to Campus Services and therefore to VPFA.

##### HR-270 — When the LLM rewrite drops a point the source draft stated (a decision, a problem, a contact, a qualification), should the point be put back into the draft, or only listed for the reviewer?

- **We ship:** `decision_making`, `problem_solving`, `relationships`, `qualifications`
- **Configured in:** `rewrite.yaml` → `rewrite.restore_uncovered_items_in`
- **Where the default came from:** we chose it
- **Why it matters:** "Reword this draft" licenses no loss. MEASURED on the rewrite pilot: 1d68c603's Decision Making went 13 points -> 5; a WJQ draft's qualifications went 40 -> 15, and while most of that was honest de-duplication, "circuit fabrication/assembly", "web publishing software" and "instruct others on safe work environments" were simply gone and NOTHING recorded it. Every source sentence no kept point covers (HR-269 / HR-183) is now recorded in `uncovered_items` and shown on the review page; a section listed here gets those sentences put back, verbatim, after the model's own points (`restored_items`) — the same "loses nothing" principle as the how/why restore. A section not listed keeps the model's points as returned and the loss is visible but not repaired. ⚠ A restored point is the source's wording, so a section can read as part-rewritten, part-original; that is the honest form of "the model dropped this".
- **If it changes:** Does NOT move `rules_version`. Removing a section stops restoring it (losses are still recorded and shown). Pinned by `test_rewrite_fidelity.py`.

##### HR-271 — When the LLM rewrite merges a job description's duties down to the form's limit and some duty content is no longer in any rewritten duty, should that content be folded back into the closest duty, or only listed for the reviewer?

- **We ship:** `fold_back`
- **Configured in:** `rewrite.yaml` → `rewrite.duty_coverage_policy`
- **Where the default came from:** we chose it
- **Why it matters:** The APSA/APEX/Poly form holds five duties (HR policy, `thresholds.duties_max` — NOT changed here), so a twelve-duty merge must be merged to fit. MEASURED on the rewrite pilot, the model met the limit by DROPPING whole duty areas instead: on 1d68c603 "Community Liaison & Committee Representation" and "Research & Museum Career Skills Training" were recorded in `removed_duties` and gone from the draft. Every SENTENCE of every source duty must now be covered (HR-267's fraction of its tokens) by ONE rewritten duty. `fold_back`: an uncovered sentence is appended, verbatim, as a how/why point of the rewritten duty that covers the rest of its source duty best — content kept, limit kept (`folded_duty_content`). `record_only`: the draft stays as the model returned it and each uncovered sentence is listed for the reviewer as dropped from the merge (`dropped_duty_content`). Shipped `fold_back` because a reviewer reading a five-duty draft cannot see what is not on the page; either way nothing is silent. Prompt v4 (HR-180) also asks the model to merge, not drop — the guard is what holds it.
- **If it changes:** Does NOT move `rules_version`. `record_only` keeps the model's duties exactly as returned and shows the loss on the review page instead. Pinned by `test_rewrite_fidelity.py`.

##### HR-283 — What should the merged job description put in front of a decision the incumbent refers to the supervisor, so that it is not read as a decision the incumbent makes?

- **We ship:** `Refers to the supervisor:`
- **Configured in:** `harmonization.yaml` → `harmonization.referred_decision_label`
- **Where the default came from:** we chose it
- **Why it matters:** The label is written in front of each referred decision (HR-282) unless it already starts "Refer…" ("Refers decisions that have broader implications…"), and it is what the rewrite's guard holds a rewritten decision to: a Decision Making point grounded only in a referred decision must keep the referral — share a word with this label — or it is dropped and the source's own line comes back (HR-269/270). MEASURED (second pilot): the model wrote "Makes decisions regarding the expenditure of University funds" from a decision its source refers. Neutral by design: it states what the questionnaire asked, not who the supervisor is. ⚠ The guard cannot catch the same inversion in a DUTY ("Oversee budgetary decisions…" on cb73e45c): duties are flagged, never dropped (HR-184), and that duty IS flagged. Tier `hr_policy` (review of c873b13): these words are printed into the Impact of Decision Making section of every merged job description that has a referred decision — HR's wording on HR's form, not a technical setting. Since that review a rewritten decision keeps the referral only if it carries EVERY word of the label ("refers" and "supervisor"); one shared word let "Approves …, informing the supervisor" through.
- **If it changes:** Does NOT move `rules_version`. Changes the wording of every referred decision in the merge draft. An empty label switches the labelling off. Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-296 — Must a CUPE (WJQ) job description pass the "equivalent combination" approval gate the way a JDFN one must — or is the WJQ's own section-13 choice ("an equivalent combination … is acceptable" / "… is not acceptable because:") the CUPE equivalent of that requirement?

- **We ship:** `jdfn`, `wjq`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-QUAL-EQUIVALENT.applies_to`
- **Where the default came from:** we chose it
- **Why it matters:** HR-042 ratified the PHRASE ("equivalent combination"); its recorded measurement (Phase 2.5, 2026-07-12) predates the WJQ parser and CUPE Phase B, and which FORMS the rule judges was set by engineering in CUPE Phase B and never put to HR. On the WJQ it cannot do what it does on the JDFN form. MEASURED 2026-10-27 over the 3,563 CUPE documents behind the 636 CUPE drafts (`docs/audit/2026-10-27-wjq-approvability.md`): the phrase is in the SOURCE FILE of 3,556 (99.8%) — because the WJQ prints BOTH options of a "check one" box, the "acceptable" one and the "not acceptable because" one — and the parser drops those option lines as form instructions (`wjq.instruction_markers`, HR-144), so it survives in only 235 parses. The gate therefore blocks 610 of 636 CUPE drafts (95.9%), before and after the rewrite alike, on a property of the form, not the job. Simply keeping the option lines would be no better: both options contain the phrase, so every CUPE JD would pass — including one whose author ticked "not acceptable". The information is WHICH box is ticked, and the Builder already records it as a structured field (HR-252); archive drafts do not carry it. ⚠ THIS CONTRADICTS THE ARCHIVE BASELINE, AND BOTH ARE RIGHT: the baseline (`docs/baseline/summary.json`) has this gate blocking 9 of 4,300 WJQ documents, and HR-201's 59.0% CUPE approvability rests on that. The baseline scores each file against its RAW text, which still holds both options, so the gate passes vacuously; the Bank scores a draft against its own parse, which drops them. Read the archive's CUPE approvability as overstated by this gate until the tick is read.
- **If it changes:** Withholding the rule from the WJQ (`[jdfn]`) moves `rules_version` (rule_catalog.yaml is hashed) and removes this gate from 610 CUPE drafts; on its own it unblocks 11 of them, because 591 of the 610 are also blocked by the K/S/A order gate (HR-297) — see the write-up's blocking-set table. The alternative that keeps the requirement is engineering, not a YAML edit: read the ticked option into the structured field and judge THAT on the WJQ form. Either way the ratified phrase (HR-042) is unchanged for JDFN.

##### HR-297 — Must the qualifications of a CUPE (WJQ) job description run Knowledge -> Skills -> Abilities to be approvable, as a JDFN one must?

- **We ship:** `jdfn`, `wjq`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-GATE-KSA-ORDER.applies_to`
- **Where the default came from:** we chose it
- **Why it matters:** HR-052 ratified the ORDER; which FORMS the order binds was set by engineering in CUPE Phase B and never put to HR. The WJQ's section 13 is not written in K/S/A at all — it asks for education, certification, years, "occupational skills" and "occupational requirements" — so the knowledge/skill/ability label on a CUPE line is inferred by the parser or the rewrite, not chosen by the author. MEASURED 2026-10-27 (`docs/audit/2026-10-27-wjq-approvability.md`): the deterministic merge draft passes this gate on all 636 CUPE drafts; the rewritten drafts fail it on 612 (96.2%). That jump is a defect in the rewrite (it relabels lines and does not keep the order), which engineering should fix whatever HR rules here — this entry is the separate question of whether the order is a CUPE requirement at all.
- **If it changes:** `[jdfn]` moves `rules_version` (rule_catalog.yaml is hashed) and removes this gate from the CUPE cohort; HR-052's ranks are unchanged for JDFN. Keeping `[jdfn, wjq]` is coherent only once the rewrite preserves the order; until then the gate blocks CUPE drafts for an ordering the rewrite introduced.

#### An earlier version of this tool chose it — also unratified

Numbers an earlier version of this software already used, which we kept. SFU has never published a scoring model, so these are **not** SFU rules and **not** industry standards — they are engineering guesses that happen to be older than the rest. They need your ruling exactly as much as the group above.

##### HR-008 — How many points should a HIGH-severity problem cost a job description?

- **We ship:** `20.0`
- **Configured in:** `scoring.yaml` → `scoring.severity_penalty.high`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Sets what "high" means numerically. Three high-severity findings (missing summary + duties + qualifications) take a JD from 100 to ~59 — just under the approval floor (HR-001). The calibration and the floor were tuned to agree; moving either alone breaks that agreement.
- **If it changes:** Moves every score in the archive and therefore the whole grade distribution.

##### HR-009 — How many points should a MEDIUM-severity problem cost?

- **We ship:** `10.0`
- **Configured in:** `scoring.yaml` → `scoring.severity_penalty.medium`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The tier most SFU never-approve conditions sit in (duty percentages, banned qualification phrases, leftover placeholders, most coded terms).
- **If it changes:** Six medium findings currently cost ~28 points, not 60, because of the decay factor (HR-012). Raising this without revisiting the decay changes that arithmetic sharply.

##### HR-010 — How many points should a LOW-severity problem cost?

- **We ship:** `5.0`
- **Configured in:** `scoring.yaml` → `scoring.severity_penalty.low`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The drafting-nudge tier: action verbs, "how and why" detail, proficiency modifiers, a thin summary. These are the findings the archive fires most.
- **If it changes:** Because low-severity findings are common, this is the knob most likely to move the median JD across the approval floor in either direction.

##### HR-011 — Should advisory (INFO) findings cost any score at all?

- **We ship:** `0.0`
- **Configured in:** `scoring.yaml` → `scoring.severity_penalty.info`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Zero, today: `info` findings appear on the reviewer's checklist but are free. That is what makes the two unverifiable restricted-title checks (Registrar, Human Resources — HR-032 / HR-033) harmless.
- **If it changes:** Giving `info` a non-zero cost would make every advisory observation drag the grade, including checks we KNOW cannot verify their own context.

##### HR-012 — Should the second, third and fourth problem of the same severity cost less than the first?

- **We ship:** `0.7`
- **Configured in:** `scoring.yaml` → `scoring.severity_decay`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Diminishing returns: the k-th finding in a tier costs penalty × 0.7^k, so a tier can never cost more than penalty ÷ (1 − 0.7). A wall of minor nudges therefore cannot alone force an F, while genuine high-severity failures still drive a low grade. It is the reason a badly-extracted legacy document does not automatically score zero.
- **If it changes:** At 1.0 (no decay) a JD with ten low findings would score 50 and be blocked. At 0.0 only the worst finding in each tier would count at all.

##### HR-013 — What score earns an A?

- **We ship:** `90.0`
- **Configured in:** `scoring.yaml` → `scoring.grade_bands.A.min_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The grade letters are what HR sees on the dashboard and in reports.
- **If it changes:** Re-labels the archive; does not by itself change what is approvable.

##### HR-014 — What score earns a B?

- **We ship:** `75.0`
- **Configured in:** `scoring.yaml` → `scoring.grade_bands.B.min_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The grade letters are what HR sees on the dashboard and in reports.
- **If it changes:** Re-labels the archive; does not by itself change what is approvable.

##### HR-015 — What score earns a C — and is C really the pass mark?

- **We ship:** `60.0`
- **Configured in:** `scoring.yaml` → `scoring.grade_bands.C.min_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** This band is load-bearing: the grade floor (HR-002) is C and the score floor (HR-001) is 60.0, so this number is where the two floors meet. It is the de facto definition of "good enough to review".
- **If it changes:** Changing it without changing HR-001 and HR-002 silently decouples the score floor from the grade floor.

##### HR-016 — What score earns a D (rather than an F)?

- **We ship:** `40.0`
- **Configured in:** `scoring.yaml` → `scoring.grade_bands.D.min_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Both D and F are below the approval floor, so this line only affects how a failing JD is *reported* — "needs work" vs "start over".
- **If it changes:** Cosmetic for approval; matters for how the archive triage reads.

##### HR-017 — Should a flawless job description score 100?

- **We ship:** `100.0`
- **Configured in:** `scoring.yaml` → `scoring.max_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The perfect-JD baseline every penalty is subtracted from, and therefore the scale the approval floor (HR-001) and the grade bands are measured on. The earlier build hardcoded it as a literal in Python; it is data here precisely so it is visible.
- **If it changes:** Changing the top of the scale silently rescales HR-001, HR-002 and every grade band at once. In practice: don't — tune the penalties and floors.

##### HR-018 — Should the score bottom out at 0, or can it go negative?

- **We ship:** `0.0`
- **Configured in:** `scoring.yaml` → `scoring.min_score`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The floor a saturating pile of findings stops at. Keeps a badly-extracted legacy `.doc` from producing a meaningless −40.
- **If it changes:** Presentation of the worst documents only; nothing is approvable there anyway.

##### HR-029 — NINE of these 31 "coded terms" are NOT on SFU's published list — we added them. Does SFU HR adopt them, or should they go?

- **We ship:** `actress` → "actor"; `aggressive` → "rapid", "intense", or "large"; `agreement` → "contract" or "partnership"; `ambitious` → "motivated"; `businessman` → "business person" or "executive"; `chairman` → "chair" or "chairperson"; `championing` → "advocating" or "promoting"; `compassionate` → "caring"; `competitive` → "tough" or "intense"; `confidential` → "restricted"; `craftsman` → "artisan" or "craftsperson"; `dominant` → "top"; `fireman` → "firefighter"; `foreman` → "foreperson"; `guru` → "specialist"; `in-kind` → "non-monetary"; `man-hours` → "work hours"; `mankind` → "humankind"; `manmade` → "artificial", "manufactured", or "synthetic"; `manpower` → "workforce" or "staffing"; `middleman` → "intermediary" or "go-between"; `ninja` → "expert"; `persistent` → "tenacious" or "continuing"; `policeman` → "police officer"; `repairman` → "technician" or "repairer"; `rockstar` → "skilled"; `salesman` → "sales representative"; `spokesman` → "spokesperson"; `stewardess` → "flight attendant"; `waitress` → "server"; `workman` → "worker"
- **Configured in:** `coded_terms.yaml` → `coded_terms.medium`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** DO NOT READ THIS LIST AS SFU POLICY. It is NOT a transcription of SFU's Part 6 lexicon, and labelling it as one (which an earlier draft of this register did) would invite HR to rubber-stamp our own guesses as their published standard. The gendered occupational nouns (chairman, foreman, policeman, waitress, manpower, …) ARE SFU's. But NINE terms — aggressive, ambitious, championing, competitive, compassionate, confidential, dominant, agreement, in-kind — plus the three slang entries (rockstar, ninja, guru) do NOT appear in SFU's Part 6 list. The earlier build added them ("plus a few widely-recognised coded terms") and we inherited them unexamined. Several over-fire badly on ordinary JD prose: "handles confidential information" and "negotiates the agreement" are flagged today. "compassionate" is the worst of them: it appears in SFU's OWN mandatory About-SFU paragraph. The scan no longer looks inside that paragraph (HR-107), so SFU's boilerplate no longer trips our lexicon — but the term is still `medium` in a JD's own prose, and it is still not SFU's term. See HR-058. --- MEASURED over all 14,522 current-parser JDs (2026-08-07), so this is decidable on evidence rather than impression. The rule fires on **11,160 documents (76.8%)**, 19,895 findings. Three terms produce **83% of everything the rule says**, and all three are ours, not SFU's: `confidential` **4,320 docs (29.8%)**, `individual` **3,719 (25.6%)** and `agreement` **1,678 (11.6%)** — exactly the over-firing this entry predicted, now quantified. By contrast the terms HR would most expect to matter barely appear: `ambitious` 29 docs, `aggressive` 22, `chairman` 14, `workman` 1, and **16 of the 37 terms never fire at all** (ninja, rockstar, policeman, salesman, waitress, mankind, …). The single largest real signal in the archive is not in this list's disputed part at all: the generic pronoun `his/her`, **8,344 docs (57.5%)** — unambiguous, and mechanically fixable. Also measured and recorded so it is not re-proposed: a Gender-Decoder-style SOFT lexicon (Gaucher et al. 2011) was evaluated as an expansion of this list and **rejected** — 99.5% of JDs trip both the masculine and feminine word lists, and 38-77% of its hits are not gendered lean but stemming collisions and SFU's own template headings. See `docs/decisions/coded-language-soft-lexicon.md`.
- **If it changes:** Two separate calls. (a) The nine additions: adopt them as SFU policy, or drop them. **Dropping just `confidential` and `agreement` would remove ~30% of this rule's total findings** — that is the size of the call. (b) The one deliberate OMISSION: SFU's list also carries "supporting", which we do not flag (SFU marks it "vague — clarify" rather than a hard replace, and it appears in almost every JD); adding it would fire on most of the archive. Nothing here blocks approval today (HR-004) — it only costs score and fills the reviewer's checklist.

##### HR-030 — Should a job titled "Executive Director" that is NOT in the APEX group be blocked — and should the check even run when the employee group is unknown?

- **We ship:** `low`
- **Configured in:** `titles.yaml` → `titles.executive_director.severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Two problems, one entry. (a) The finding is only `low` and does not block approval (HR-004), so a mis-titled Executive Director can be approved. (b) Worse: THE CHECK SILENTLY PASSES WHEN `employee_group` IS UNPARSED — a legacy JD whose group we could not extract escapes the restriction entirely, and says nothing about having done so. Restricted titles are an SFU governance rule (Part 3.5), so a rule that quietly no-ops is the wrong default.
- **If it changes:** Blocking on it would mean blocking JDs whose employee group we cannot read — a check that cannot know whether it is right should arguably not gate. The real fix may be a third state ("cannot verify") rather than a severity bump.

##### HR-032 — "Registrar" is reserved for AVPSI Student Services. We cannot verify that from a JD — should we still say anything?

- **We ship:** `info`
- **Configured in:** `titles.yaml` → `titles.registrar.severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** `info` means: shown on the reviewer's checklist, costs zero score (HR-011), blocks nothing. We chose to surface it as a prompt to a human rather than pretend to adjudicate it.
- **If it changes:** Any severity above `info` starts penalising JDs for a restriction the validator cannot actually check.

##### HR-033 — "Human Resources" is reserved for roles inside SFU HR (elsewhere: "personnel"). Same unverifiable-context problem — should we still say anything?

- **We ship:** `info`
- **Configured in:** `titles.yaml` → `titles.human_resources.severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** As HR-032. Note this rule fires on the SUBSTRING "human resources" in a title, so "Human Resources Advisor" inside SFU HR — a correct title — is flagged too. Harmless at `info`; not harmless at anything higher.
- **If it changes:** Raising the severity would penalise SFU HR's own correctly-titled roles.

##### HR-034 — A JD with no "Impact of Decision Making" section is incomplete. Should it be blocked from approval?

- **We ship:** `medium`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-COMP-DECISION.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** It is NOT blocked today (absent from HR-004): `medium` costs 10 points and appears on the checklist, but the JD is still approvable. The section is a Hay evaluation input — a JD missing it cannot be properly evaluated for classification, which is arguably a stronger reason to block than several things we DO block on.
- **If it changes:** Promoting to `high` would make it trip the severity floor (HR-003) automatically; adding it to SFU-APPROVE-MANDATORY-SECTIONS would make it un-waivable (HR-006). Either is a one-line YAML edit.

##### HR-035 — Same question for "Problem Solving & Level of Supervision" — should a missing section block approval?

- **We ship:** `medium`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-COMP-PROBLEM.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** As HR-034: the other Hay input, also `medium`, also non-blocking today. Decide the pair together.
- **If it changes:** See HR-034.

##### HR-036 — SFU says a JD has 3–5 major duties. Should MORE THAN FIVE block approval?

- **We ship:** `medium`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-STRUCT-DUTIES-TOO-MANY.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** This is the side of the duty-count rule that SFU actually names as the defect ("more than 3-5 main responsibilities"), and we do NOT gate it (HR-004). We defaulted to leniency because duty granularity is an authoring judgement and gating it would block a large slice of the archive on a formatting call. That is a reasonable position — but it is OUR position, not SFU's.
- **If it changes:** Gating it costs one line in gates.yaml (add SFU-STRUCT-DUTIES-TOO-MANY to a gate's rule_ids). Measure against the Phase-2.5 archive baseline first.

##### HR-037 — Should FEWER than three duties be a defect at all?

- **We ship:** `medium`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-STRUCT-DUTIES-TOO-FEW.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** SFU names the over-run, not the under-run (HR-021). Firing at `medium` — the same cost as a genuine SFU never-approve condition — on a JD that consolidated its work into two well-written duties is our invention, and is arguably too harsh relative to HR-036, which does not block at all.
- **If it changes:** Demoting to `low` (5 points) would put it in line with the other drafting nudges. Note the inconsistency: today a JD with 2 duties and a JD with 9 duties are penalised identically.

##### HR-038 — Should a Position Summary shorter than 100 words be a defect at all?

- **We ship:** `low`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-STRUCT-SUMMARY-TOO-SHORT.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The summary-length rule is split in two precisely so this question can be answered separately (HR-019/HR-020): the over-run blocks approval, the under-run is a `low` nudge that only costs score. Firing on the under-run at all is our choice — SFU states a maximum.
- **If it changes:** Low stakes on its own, but it is one of the most frequently-fired rules in the archive, so it moves the median score.

##### HR-039 — Is the territorial acknowledgement's WORDING correct — and is a missing territorial acknowledgement really only a `low` finding?

- **We ship:** `low`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-COMP-TERRITORIAL.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** CLAUDE.md's standing open flag, and the one entry here that blocks PUBLICATION rather than development. TWO distinct gaps. (a) SEVERITY: a missing acknowledgement is `low` (5 points) — yet it DOES block approval via the EDI-footer gate, so a `low` finding is doing a `high` finding's job. (b) WORDING: THE SYSTEM STILL ONLY CHECKS PRESENCE, NEVER TEXT. Nothing verifies the JD carries SFU's current official acknowledgement rather than an outdated or paraphrased one. UPDATED (2.5-prep): the config key this entry said was missing now EXISTS — `boilerplate.territorial_acknowledgement` (HR-105) — but it was added to serve the coded-term scan exemption (HR-107), and NO VALIDATOR COMPARES A JD AGAINST IT. Storing a wording is not verifying one, and our stored copy is itself unverified (three known wordings disagree — see HR-105). This entry stays open on both counts.
- **If it changes:** Must be signed off against SFU's current official text before any external distribution (Phase 6). Until then every "approved" JD carries an unverified acknowledgement. ENFORCING the wording (making SFU-COMP-TERRITORIAL compare text rather than detect presence) is a validator change, not a config edit, and would fail a large share of the archive at once — the archive template and our rulebook copy do not agree.

##### HR-040 — SFU's knowledge tiers are EXCELLENT / WORKING / [NO MODIFIER]. We encode the third as the literal word "none". Is that the right representation?

- **We ship:** `excellent`, `none`, `working`
- **Configured in:** `qualifications.yaml` → `qualifications.knowledge_modifiers`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** "[NO MODIFIER]" in the rulebook means *the absence of a modifier*. We model it as a sentinel value `none`, which means a JD that literally writes "None knowledge of Python" passes the modifier-vocabulary check, while a knowledge item with genuinely no modifier depends on the parser emitting the sentinel. A representation choice, made in the earlier build, that SFU never made.
- **If it changes:** Modelling absence as `null` instead would be a parser + validator change, not a config edit — the one entry here where ratifying a change is NOT free. Flagged so that is known before HR is asked.

##### HR-054 — Must an ability literally start with "Ability to" / "Able to" to count as observable behaviour?

- **We ship:** `ability to`, `able to`
- **Configured in:** `qualifications.yaml` → `qualifications.ability_prefixes`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** SFU Part 5.3 gives the FORMAT 'Ability to [observable behavior]'. Our check is a literal prefix test, so "Demonstrated ability to lead teams" — which is the same thing, better written — is flagged (SFU-AUTH-ABILITIES-OBSERVABLE, `low`, non-blocking).
- **If it changes:** Score and checklist only; not the approval bar.

##### HR-058 — SFU's mandatory, "do not edit" About SFU paragraph contains the word "compassionate" — which our lexicon flags as a coded term. Every compliant JD is penalised. What should give?

- **We ship:** `"caring"`
- **Configured in:** `coded_terms.yaml` → `coded_terms.medium.compassionate`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** ⚠ THE FALSE POSITIVE IS FIXED (Phase 2.5-prep) — the QUESTION IS STILL OPEN. Read the history, then what is left to decide.
HISTORY. SFU's pre-populated About-SFU block reads "We are unconventional, fearless, COMPASSIONATE, approachable and ready." The template says do not edit it. Our lexicon files "compassionate" at `medium` — one of the nine terms that are NOT on SFU's own published list (HR-029). Measured on a clean JD: WITHOUT the About-SFU paragraph, score 91.5 / grade A, no coded-term finding. WITH it — i.e. exactly as SFU mandates — score 81.5 / grade B, one `medium` coded-term finding. A JD was penalised 10 points for obeying SFU, and penalised again (SFU-COMP-ABOUT) if it left the paragraph out. It could not win. Because it fired on nearly every compliant JD it systematically DEPRESSED THE WHOLE ARCHIVE BASELINE — the very baseline the score floor (HR-001) is to be ratified against.
WHAT WAS DONE. Of the three ways out, we took the third: the coded-term scan no longer looks inside SFU's mandated boilerplate. That is a decision in its own right and it is registered as its own entry — HR-107, provenance `our_invention`, status open — with the mandated text itself at HR-104 (About SFU), HR-105 (territorial) and HR-106 (equity). The archive baseline is now measured with the artefact removed, so HR-001 can be ratified against a real number. Behaviour is pinned by tests both ways: paragraph present -> no coded-term finding AND no SFU-COMP-ABOUT; paragraph absent -> SFU-COMP-ABOUT still fires.
WHAT IS STILL OPEN, AND WHY THIS ENTRY STAYS. The scan exemption made the JD stop losing points; it did NOT settle whether "compassionate" belongs in the lexicon at all. It is still `medium` — so a JD that uses the word in its OWN prose (a Health & Counselling JD asking for "compassionate client care") is still docked 10 points and a grade for a word SFU itself uses approvingly and never published as coded. That is the question below, and it is HR's.
- **If it changes:** The remaining choice, both config: drop "compassionate" from the lexicon (`coded_terms.medium`) — it is not SFU's term anyway (HR-029) — or demote it to `low` (`coded_terms.low`, 5 points instead of 10, and it cannot drag a grade). Doing NEITHER is also a choice: the word stays a `medium` finding everywhere except inside SFU's own mandated sentences. Whichever way HR goes, the scan exemption (HR-107) stands on its own — a scanner should not mark down text SFU forbids the author to edit, whatever the lexicon ends up saying.

##### HR-119 — Should a duty that does not spell out HOW and WHY it is performed be marked down — when almost every job description SFU writes omits it?

- **We ship:** `low`
- **Configured in:** `rule_catalog.yaml` → `rule_catalog.SFU-STRUCT-HOW-WHY.default_severity`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** SFU's Part 2C asks that a duty say what is done, HOW it is done and WHY. The rule fires once per duty that carries no "how/why" clause. It does NOT block approval — it only costs score — which is why it sat in the register's `trivial` list as a "low drafting nudge" until Phase 2.5 measured it. ⚠ IT IS THE LARGEST SINGLE DEPRESSANT ON THE ENTIRE SCORE DISTRIBUTION. MEASURED:
  * it fires on 4,865 of 6,259 `new`-era JDs — **77.7%**;
  * on the current-practice cohort (874 JDs, defined in HR-001) it fires on
    **869 of 874 — 99.4%**;
  * on the 246 current-practice JDs that cannot be approved, **98.0%**; and
  * on the 628 that CAN be approved, **628 of 628 — 100%**.
Read the last two lines together. This rule fires on essentially every JD SFU writes, approved and blocked alike. A finding that is present on 100% of the JDs we are willing to approve is not distinguishing anything — it is a constant subtracted from every score in the corpus. Either SFU's authors are near-universally ignoring Part 2C (possible, and worth telling them), or the parser's notion of a "how/why clause" is too narrow (also possible, and untested). We do not yet know which, and that is exactly why this is registered rather than tuned. It is the top candidate for the next false-positive investigation — and the one to look at BEFORE anyone concludes anything from the shape of the score distribution.
- **If it changes:** It is `low`, so each finding costs little — but at ~4,865 firings across the new era it is doing more to the median score than any other rule in the rulebook. Demoting it to `info` would lift scores corpus-wide; promoting it toward the severity floor (HR-003 / HR-057) would make it BLOCKING and instantly un-approve ~99% of everything SFU currently writes. That asymmetry is the reason this is now a registered decision and not a `trivial:` exemption. ✅ PHASE 2.6 ANSWERED THE QUESTION 2.5 LEFT OPEN, AND IT WAS THE SECOND ANSWER: THE RULE IS BROKEN, NOT SFU'S WRITING. `SFU-STRUCT-HOW-WHY` reads `SFUDuty.how_why`, and our deterministic segmenter LEAVES THAT FIELD EMPTY — always, by construction (`segmenter.py`: "how_why left empty"; it has no way to split a duty's how/why sub-points out of a regex-parsed line). So `not d.how_why` was true for every duty of every JD and the rule COULD NOT NOT FIRE. The 100% figure was never a fact about SFU's job descriptions; it was a fact about our parser. (This is the Phase-2.4 `render.py` lesson again: faithful to the earlier build, wrong here — in the earlier build an LLM populated `how_why`, so the same rule worked there.) THE FIX IS NOT THIS KNOB. The severity still ships at `low` and this entry stays `open` — because `low` is the right severity for the rule IF it is ever evaluable, and demoting it to `info` would have been the wrong fix twice over: `info` costs zero score (checked, not assumed — `scoring.severity_penalty.info` is 0.0), so scores would have risen while the finding still landed on every JD in every report. That hides the constant instead of removing it. The rule is instead marked `evaluable: false` (HR-121) — catalogued, silent, and reinstatable in one YAML line when Phase 4's extractor populates the field. ✅ MEASURED, full-archive re-run: the finding is gone from all 8,593 files it fired on (0 archive-wide; 0 of 628 approved -> 0 of 687). **Every score that carried the finding rose — all 8,593 of them — and NOT ONE SCORE FELL.** Said exactly: across the 14,522 scored files, 9,217 rose, 5,305 are unchanged and 0 fell (the two 2.6 fixes combined); the 5,305 are the JDs that had no duties for the rule to fire on. "Every score in the archive rose" would be false, and a false number under a ✅ MEASURED banner is precisely what this register exists to prevent. The current-practice cohort (n=874) moved as follows — median **77.3 -> 79.0**, mean 76.4 -> **79.5**, grades **5 A / 509 B / 355 C / 5 D -> 81 A / 551 B / 240 C / 2 D** (zero F throughout), and the share clearing the score floor of 60 went 99.4% -> **99.8%**. IT MOVED ZERO APPROVALS, and that is the honest headline: the rule never blocked, and no JD was blocked by the score/grade floors ALONE, so retiring it changed what every JD is WORTH without changing what any JD is PERMITTED. (The +59 approvals in this re-run are HR-120's, not this one's.) It also makes HR-001/002/003 measurable for the first time against a distribution that is not being pushed down by a constant.

#### SFU's published standard — but read the caveats

The value is SFU's own, from the JD Toolkit or the official template — but *what we do about a breach* (whether it merely costs points or actually blocks approval, and how widely we search for it) is still ours. Each entry says which part is which.

##### HR-019 — SFU's template says a Position Summary is 100–150 words. Should a SHORT summary (under 100) be flagged at all — and should it ever block approval?

- **We ship:** `100`
- **Configured in:** `thresholds.yaml` → `thresholds.summary_min_words`
- **Where the default came from:** SFU's published standard (Part 2B)
- **Why it matters:** Note the asymmetry, which is the real question here. SFU states a MAXIMUM ("100-150 words MAXIMUM") and its Part 11.6 never-approve list names only the over-run. So the 100-word floor is rulebook text, but CHOOSING TO FIRE on it is ours: SFU-STRUCT-SUMMARY-TOO-SHORT is a `low` advisory that costs score and does NOT block (HR-038). A 60-word summary that says everything necessary is penalised today.
- **If it changes:** Raising it makes more of the archive score lower; setting the rule non-firing would require removing the check, which is a rulebook question, not a code one. ✅ MEASURED (Phase 2.5, current-practice cohort — definition in HR-001): the under-run fires on 340 of 874 JDs (38.9%) — so more than a third of everything SFU writes today has a summary under 100 words — and because we chose NOT to gate it, it blocks ZERO of them. The asymmetry this entry describes is real, it is large, and it is currently working as intended: 340 JDs are nudged, none are stopped. Had we gated the under-run "for symmetry", it would instantly have become the single largest blocker in the system.

##### HR-020 — Is 150 words the hard maximum for a Position Summary?

- **We ship:** `150`
- **Configured in:** `thresholds.yaml` → `thresholds.summary_max_words`
- **Where the default came from:** SFU's published standard (Part 2B)
- **Why it matters:** This one IS an SFU never-approve condition, and we gate it: a summary over 150 words blocks approval (overridable). It is the only two-sided threshold whose over-run blocks and whose under-run does not. ⚠⚠ MEASURED (Phase 2.5): **THIS IS THE #1 OPERATIVE APPROVAL BAR IN THE ENTIRE SYSTEM.** On the current-practice cohort (874 JDs — definition in HR-001), 246 cannot be approved, and SFU-APPROVE-SUMMARY-LENGTH blocks **134 of them (54.5%)** — every one of them driven by SFU-STRUCT-SUMMARY-TOO-LONG, i.e. by this number. For comparison, the score floor everyone will argue about (HR-001) blocks 5. So: whatever HR believes it is ratifying when it ratifies "the approval bar", the thing that is actually turning JDs away is a 150-WORD LIMIT ON THE POSITION SUMMARY. It is the most consequential integer in the rulebook, and — unlike the score floor — it is genuinely SFU's own (Part 2B, and Part 11.6 names the over-run explicitly). That is the good news: the bar that is really operating is the one bit of it SFU actually published.
- **If it changes:** Legacy JDs commonly run long. This threshold is a major driver of how many archive documents are blocked on first pass — MEASURED: 134 of the 246 unapprovable current-practice JDs, more than all other gates combined bar one. Moving it is the single highest-leverage change available to HR: relaxing it to, say, 200 words would release the majority of the review queue at a stroke; tightening it would swamp the queue. Because it is SFU's own published number, JD Bank recommends NOT moving it — but HR should ratify it knowing that this, not the score, is the bar.

##### HR-021 — SFU says 3–5 major responsibilities. Should FEWER than 3 duties be flagged — and should it block?

- **We ship:** `3`
- **Configured in:** `thresholds.yaml` → `thresholds.duties_min`
- **Where the default came from:** SFU's published standard (Part 2C)
- **Why it matters:** Rulebook text, but the same asymmetry as HR-019: SFU names the over-run as the defect ("more than 3-5 main responsibilities"). Firing on the under-run is our choice, and it is advisory only (HR-037).
- **If it changes:** Duty granularity is an authoring judgement — one author's 2 duties are another's 4. Blocking on this would be blocking on a formatting call.

##### HR-022 — Is 5 the maximum number of major duties?

- **We ship:** `5`
- **Configured in:** `thresholds.yaml` → `thresholds.duties_max`
- **Where the default came from:** SFU's published standard (Part 2C)
- **Why it matters:** Rulebook text. But see HR-036: exceeding it does NOT block approval today, even though this is the side SFU actually names. That is the single biggest "we defaulted to leniency" call in the policy.
- **If it changes:** Gating the over-run (a one-line YAML edit — add SFU-STRUCT-DUTIES-TOO-MANY to a gate's rule_ids) would block a large slice of the archive on a duty-count technicality. HR to ratify.

##### HR-031 — Is "Executive Director" reserved for APEX-classified roles, and only those?

- **We ship:** `apex`
- **Configured in:** `titles.yaml` → `titles.executive_director.reserved_for_employee_group`
- **Where the default came from:** SFU's published standard (Part 3.5)
- **Why it matters:** The only restricted title whose restriction is checkable from the JD alone (the other two need organisational context — HR-032, HR-033). If the APEX claim is wrong or out of date, the one title check that CAN fire is firing on the wrong condition. ⚠ AND A MATCHER DEFECT MEASURED 2026-08-14, recorded here rather than fixed, because fixing it changes what the rule finds and that is this entry's subject. `titles.restricted.executive_director.phrase` is matched as a SUBSTRING of the title, so it also fires on roles that merely REPORT TO an Executive Director. Over the live archive at `jd_segmenter_v4`, 5 CUPE documents carry the phrase and 3 of them are that near-miss ("Assistant to the Executive Director", "Secretary to the Executive Director, Student Affairs …" ×2); the other 2 ("Executive Director of Development", "Executive Director, Business Career Management") are genuine hits which most likely indicate a mis-parsed `employee_group` rather than a real CUPE executive — itself worth seeing. THE DEFECT IS NOT TEMPLATE-SHAPED and must not be papered over with one: CUPE Phase B briefly declared this rule JDFN-only, which would have suppressed all five. It judges both templates. The fix is a head-noun check (the title must START with the phrase, or the phrase must not be preceded by "to the"), which is a change to what the rule catches and therefore HR's to weigh here. It is advisory either way — `gates.yaml` omission (b) keeps all three restricted titles out of every blocking set.
- **If it changes:** Confirm against the current Job Titling Guide. Setting it to null would turn this into a third unverifiable advisory.

##### HR-041 — Should the banned-phrase check ("may include", "assets", "preferences") search the WHOLE document, or only the Qualifications section?

- **We ship:** `may include`, `assets`, `preferences`
- **Configured in:** `qualifications.yaml` → `qualifications.banned_phrases`
- **Where the default came from:** SFU's published standard (Part 2H)
- **Why it matters:** The phrases are SFU's (they signal *desired* rather than the *minimum* needed). The SCOPE is ours, and it is wrong in a knowable way: the match runs over the whole raw document, so a DUTY that mentions "capital assets" or "manages physical assets" raises a QUALIFICATIONS gate and BLOCKS APPROVAL. Every facilities, finance and property JD in the archive is a candidate. The gate is overridable for exactly this reason — but a reviewer has to waive it by hand, with a written reason, every time.
- **If it changes:** Narrowing the scope to the Qualifications section removes a large class of false blocks. Removing "assets" from the list would diverge from SFU's text. This is the highest-frequency false block we know of. ⚠⚠ MEASURED (Phase 2.5) — AND IT IS WORSE THAN THIS ENTRY GUESSED. This rule is the **#2 OPERATIVE APPROVAL BAR IN THE SYSTEM**. On the current-practice cohort (874 JDs — definition in HR-001), 246 cannot be approved, and SFU-APPROVE-QUAL-MINIMUM blocks **104 of them (42.3%)** — and **all 104 are raised by this rule alone** (SFU-QUAL-BANNED-PHRASE is that gate's only member). For comparison, the score floor blocks 5. So the second-largest thing standing between SFU's current JDs and approval is a qualifications rule **whose scope is a known bug** — it matches "may include" / "assets" / "preferences" anywhere in the document, including in DUTIES prose, which this entry already documented and which the project backlog already tracks. We do not yet know how many of the 104 are genuine; what is now certain is that the population is large enough that the answer matters, and that fixing the scope is no longer a tidy-up — it is a change to the approval bar. ✅ FIXED IN PHASE 2.6, AND RE-MEASURED. The scope is now rulebook data — HR-120, `qualifications.banned_phrase_scope`, shipping as `qualifications` — so the rule finally does what this entry's own question describes, and the whole-document scan remains selectable in one YAML word if HR wants it. THE PHRASE LIST ITSELF (this entry) IS UNCHANGED and stays `open`: "may include" / "assets" / "preferences" are SFU's words, and whether "assets" belongs among them is still HR's call. What changed is only WHERE we look for them. MEASURED, full-archive re-run: this rule now fires on **10 of 14,522 files (0.1%)**, down from 1,600 (11.0%) — and on **ZERO of the 874 current-practice JDs**, down from 104. Read that again: *all 104 blocks were matches outside the Qualifications*. SFU-APPROVE-QUAL-MINIMUM, the #2 gate in the bar, now blocks nothing at all in current practice, and approval rises 628 -> 687 (71.9% -> 78.6%) — exactly the 59 JDs it was the SOLE blocker of. ⚠ AND THE FINDING THAT REPLACES IT: correctly scoped, this list is now **nearly inert**. "may include" / "assets" / "preferences" essentially do not appear in the Qualifications sections SFU actually writes (10 files in 14,522). Either the list is right and simply not binding — fine, but then HR should know it is decorative — or it is missing the phrases SFU's authors really use. That question is now the live one, and it cannot be answered from a rule whose 104 hits were all in the wrong section.

##### HR-043 — SFU's action-verb glossary lists "accountable" — an adjective, not a verb. Should a duty be allowed to start with it?

- **We ship:** `true`
- **Configured in:** `action_verbs.yaml` → `action_verbs.approved.accountable`
- **Where the default came from:** SFU's published standard (Glossary)
- **Why it matters:** It is in SFU's published glossary, so we kept it (fidelity over tidiness). The consequence: "Accountable for the departmental budget" passes the action-verb check, while "Accountable to the Director" — not a duty at all — also passes. The glossary is SFU's to fix, not ours. CAVEAT ON THE PROVENANCE: the glossary lives in the JD Toolkit, which is NOT among the sources shipped in this repo (docs/rulebook/sfu-jd-standards.txt does not contain it), so the citation is inherited from the earlier build and CANNOT BE VERIFIED FROM OUR OWN SOURCES. Confirming it is part of the decision.
- **If it changes:** Removing it tightens the check but diverges from SFU's own glossary. Purely a YAML edit either way.

##### HR-044 — Same for "responsible" — an adjective in SFU's action-verb glossary.

- **We ship:** `true`
- **Configured in:** `action_verbs.yaml` → `action_verbs.approved.responsible`
- **Where the default came from:** SFU's published standard (Glossary)
- **Why it matters:** As HR-043. "Responsible for…" is the single most common opening in the legacy archive, and SFU's glossary blesses it — while the same rulebook asks for action-verb-led duties. Decide the pair with HR-043. The same provenance caveat applies: the glossary is not among the sources shipped in this repo, so the citation cannot be verified from them.
- **If it changes:** Removing it would fire the action-verb rule on a very large share of the archive at once.

##### HR-053 — Are BASIC / INTERMEDIATE / ADVANCED / EXPERT the only accepted skill levels?

- **We ship:** `advanced`, `basic`, `expert`, `intermediate`
- **Configured in:** `qualifications.yaml` → `qualifications.skill_modifiers`
- **Where the default came from:** SFU's published standard (Part 5.2)
- **Why it matters:** SFU's Toolkit vocabulary, transcribed. A skill tagged "proficient" or "strong" — common in the archive — is flagged as non-standard (SFU-QUAL-MODIFIER-VOCAB, `low`, non-blocking).
- **If it changes:** Accepting synonyms reduces noise but diverges from the published vocabulary. Score and checklist only.

##### HR-055 — Is SFU's 116-verb action-verb glossary the right list — and should a duty that starts with a good verb NOT on it be flagged?

- **We ship:** `accomplishes`, `accountable`, `accounts`, `acknowledges`, `acts`, `adapts`, `administers`, `advises`, `allocates`, `analyzes`, `applies`, `approves`, `arranges`, `assemble`, `assembles`, `assesses`, `assigns`, `assists`, `assures`, `attends`, `audits`, `authorizes`, `calculates`, `carries`, `checks`, `collaborates`, `communicates`, `compiles`, `composes`, `computes`, `conducts`, `constructs`, `contributes`, `controls`, `coordinates`, `corrects`, `counsels`, `creates`, `decides`, `delegates`, `demonstrates`, `designs`, `determines`, `develops`, `directs`, `disciplines`, `distributes`, `drafts`, `enforces`, `ensures`, `establishes`, `estimates`, `evaluates`, `examines`, `exercises`, `facilitates`, `forecasts`, `formulates`, `guides`, `handles`, `identifies`, `implements`, `initiates`, `inspects`, `instructs`, `integrates`, `interprets`, `interviews`, `investigates`, `leads`, `maintains`, `manages`, `measures`, `monitors`, `motivates`, `negotiates`, `observes`, `operates`, `organizes`, `outlines`, `oversees`, `participates`, `performs`, `plans`, `prepares`, `processes`, `programs`, `promotes`, `proposes`, `provides`, `purchases`, `receives`, `recommends`, `records`, `repairs`, `reports`, `represents`, `requisitions`, `researches`, `resolves`, `responsible`, `reviews`, `revises`, `schedules`, `screens`, `selects`, `services`, `sorts`, `suggests`, `supervises`, `tests`, `trains`, `transcribes`, `transfers`, `troubleshoots`, `verifies`
- **Configured in:** `action_verbs.yaml` → `action_verbs.approved`
- **Where the default came from:** SFU's published standard (Glossary)
- **Why it matters:** The glossary is a CLOSED list: a duty beginning with any verb outside it is flagged (SFU-STRUCT-ACTION-VERB, `low`, non-blocking). Ordinary, perfectly good verbs are absent — "supports", "delivers", "liaises", "administrates", "writes", "edits", "responds", "escalates" — so well-written duties are penalised for word choice. It also contains two adjectives (HR-043, HR-044) and both "assemble" and "assembles". The whole list is pinned here so it cannot be edited without SFU HR being told. Same provenance caveat as HR-043: the glossary is in the JD Toolkit, which is not shipped in this repo.
- **If it changes:** Adding verbs reduces a very common false positive; removing any tightens it. Score and checklist only today — but if SFU-STRUCT-ACTION-VERB were ever gated (HR-004) or promoted to the severity floor (HR-057), this list would become the approval bar.

##### HR-056 — Must every JD's Relationships section open with SFU's standard sentence, verbatim?

- **We ship:** `establishes and maintains relationships and alliances`
- **Configured in:** `markers.yaml` → `markers.relationships_header`
- **Where the default came from:** SFU's published standard (Part 2F)
- **Why it matters:** A literal case-folded substring test. SFU's boilerplate, transcribed — but a JD that paraphrases it is flagged (SFU-GATE-REL-HEADER, `low`, non-blocking). The composer restores the boilerplate anyway, which is why this is a nudge rather than a bar.
- **If it changes:** Score and checklist only.

##### HR-104 — Is this SFU's current "About SFU" paragraph, word for word — the pre-populated block the template says not to edit?

- **We ship:** `We are Canada's engaged university, defined by our dynamic integration of innovative education, cutting-edge research, and far-reaching community engagement.`, `We are unconventional, fearless, compassionate, approachable and ready.`, `We celebrate the diversity of people, ideas and cultures.`
- **Configured in:** `boilerplate.yaml` → `boilerplate.about_sfu`
- **Where the default came from:** SFU's published standard (Part 1.5)
- **Why it matters:** This text is now load-bearing, not decoration: the coded-term scan (Part 6) SKIPS it (HR-107), because SFU's own second sentence contains "compassionate", which our lexicon files at `medium` (HR-058). Get the wording wrong and the exemption silently stops applying — the JD is docked 10 points again and nothing fails. Two things HR should know. (a) OUR COPY MAY BE STALE: it is transcribed from our copy of the rulebook, not from SFU's live source. (b) THE ARCHIVE DISAGREES WITH THE RULEBOOK: SFU's own new-template JDs carry only the first TWO sentences — the third ("We celebrate the diversity...") is absent from the template we have. That is precisely why the block is a LIST of passages and each is matched on its own: a whole-paragraph match would have failed on the real archive and left the false positive in place. ⚠ (c) THREE SOURCES NOW DISAGREE (recorded 2026-10-19, Track J4). HR's 2024-05-30 APSA/APEX/Poly template (APSA_APEX_POLY_JD Template_20240530.docx) pre-populates a DIFFERENT paragraph, not a variant of this one: "We are a leading research university, advancing an inclusive and sustainable future. Our purpose – the essence of SFU – is to create and connect knowledge, learning and community for deeper understanding and meaningful impact." / "We are committed to fostering excellence, innovation, belonging and community in all that we do." The Toolkit (S3, 2024-03) and our rulebook copy carry the "Canada's engaged university" text above; the archive's new-template JDs carry its first two sentences. (d) THE EXPORT NOW PRINTS THIS BLOCK: since J4 every APSA/APEX/Poly `.docx` opens with an About SFU section printed from THIS list, as it stands — so the wording HR rules here is the wording every exported JD carries. Not decided in J4; the text is unchanged.
- **If it changes:** Config only. Correcting a word restores the exemption for JDs carrying the corrected text and withdraws it from JDs carrying the old text — so if SFU has revised this paragraph, BOTH wordings belong in this list until the archive is re-issued. Adding a passage that is not SFU's would hand every JD quoting it a free pass from the coded-term scan, which is the only real abuse route here.

##### HR-105 — Is this SFU's current official territorial acknowledgement — including the spelling of every Nation's name?

- **We ship:** `Simon Fraser University respectfully acknowledges the xwmethkweyem (Musqueam), Skwxwu7mesh Uxwumixw (Squamish), selilwetal (Tsleil-Waututh), q'ic'ey' (Katzie), kwikwetl'em (Kwikwetlem), Qayqayt, Kwantlen, Semiahmoo and Tsawwassen peoples on whose unceded traditional territories our three campuses reside.`
- **Configured in:** `boilerplate.yaml` → `boilerplate.territorial_acknowledgement`
- **Where the default came from:** SFU's published standard (Part 1.6)
- **Why it matters:** CLAUDE.md's standing open flag, and HR-039's missing half. HR-039 records that the system "only checks presence, never text — there is no configured canonical wording anywhere in the rulebook data, and deciding the wording implies ADDING a config key to hold it." THIS IS THAT KEY — but adding it VERIFIES NOTHING. Three wordings are now known to exist and no two agree: our rulebook copy (above, an ASCII transliteration that is almost certainly NOT SFU's current orthography for the Nations' names), the archive template (English names only), and whatever SFU publishes today. Getting an Indigenous Nation's name wrong is not a typo. NOTE: nothing today reads this text as an acknowledgement CHECK — SFU-COMP-TERRITORIAL still only checks presence — so this key does not yet enforce a wording on anyone. It exists because the acknowledgement is mandated boilerplate and therefore, like About SFU, exempt from the coded-term scan (HR-107); it happens to contain no coded term today, so the exemption is currently a no-op that guards against a future lexicon addition. ⚠ A FOURTH WORDING (recorded 2026-10-19, Track J4): HR's 2024-05-30 APSA/APEX/Poly template (APSA_APEX_POLY_JD Template_20240530.docx) prints the acknowledgement with the Nations' names in their own orthography — "xʷməθkʷəy̓əm (Musqueam), Sḵwx̱wú7mesh Úxwumixw (Squamish), səlilwətaɬ (Tsleil-Waututh), q̓íc̓əy̓ (Katzie), kʷikʷəƛ̓əm (Kwikwetlem), Qayqayt, Kwantlen, Semiahmoo and Tsawwassen" — where our text above has an ASCII transliteration. The template is HR's own document, so it is the strongest candidate yet; it is not adopted here, because this entry is HR's to rule and the CLAUDE.md flag asks for SFU's CURRENT official text. The APSA export prints THIS list as it stands.
- **If it changes:** Must be verified against SFU's official text before ANY external distribution (Phase 6 sign-off; blocks publish, not development). Deciding to ENFORCE the wording — i.e. having SFU-COMP-TERRITORIAL compare text rather than detect presence — is a separate decision (HR-039) and would be a validator change, not a config edit.

##### HR-106 — Is this SFU's current Employment Equity statement, word for word?

- **We ship:** `Simon Fraser University is committed to the principle of Employment Equity.`
- **Configured in:** `boilerplate.yaml` → `boilerplate.employment_equity`
- **Where the default came from:** SFU's published standard (Part 1.6)
- **Why it matters:** The second of the two statements Part 1.6 says MUST appear on every SFU JD. Same shape as HR-105: transcribed from our copy of the rulebook, unverified against SFU's live source, and held here because mandated boilerplate is exempt from the coded-term scan (HR-107). It contains no coded term today, so the exemption is a no-op for it — it is registered so that it cannot QUIETLY become one.
- **If it changes:** Config only. Presence is still what SFU-COMP-EDI checks (and that gate DOES block approval — HR-004); this key does not change that.

##### HR-120 — Should the banned-phrase check ("may include", "assets", "preferences") search only the Qualifications section — or the whole job description?

- **We ship:** `qualifications`
- **Configured in:** `qualifications.yaml` → `qualifications.banned_phrase_scope`
- **Where the default came from:** SFU's published standard (Part 2H)
- **Why it matters:** SFU bans these phrases FROM QUALIFICATIONS: they advertise *desired* extras where the rulebook wants the *minimum* needed to do the job. Until Phase 2.6 we searched the WHOLE DOCUMENT for them, which is not what the rule says and not what SFU asked for — so a duty reading "responsibilities may include arranging catering" or "manages capital assets" raised a QUALIFICATIONS finding and BLOCKED APPROVAL through SFU-APPROVE-QUAL-MINIMUM. ⚠ THE 2.5 BASELINE MEASURED WHAT THAT COST, AND IT WAS NOT A ROUNDING ERROR. On the current-practice cohort (874 JDs — definition in HR-001), 246 could not be approved and SFU-APPROVE-QUAL-MINIMUM blocked 104 of them — **all 104 raised by this one rule**, making it the #2 operative gate in the entire approval bar, ahead of everything except the summary word-count. For comparison, the score floor everybody argues about blocks 5. ✅ MEASURED AFTER THE FIX (Phase 2.6, full archive re-run), on the current-practice cohort of 874:
  * SFU-QUAL-BANNED-PHRASE fires on **0 files** (was 104 — every one of them a match
    in the wrong section);
  * SFU-APPROVE-QUAL-MINIMUM blocks **0** (was 104), and drops out of the operative
    bar entirely;
  * **approval 628 -> 687 (71.9% -> 78.6%)** — precisely the 59 JDs this gate was the
    SOLE blocker of, which is the ceiling this fix was predicted to have and did;
  * blocked JDs 246 -> 187. The remaining bar is SUMMARY-LENGTH 134 · QUAL-EQUIVALENT
    42 · EDI-FOOTER 10 · SUMMARY-CONDITIONS 9 · MANDATORY-SECTIONS 7 · SEVERITY-FLOOR
    7 · SCORE-FLOOR 2 · GRADE-FLOOR 2 · KSA-ORDER 1.
Archive-wide the rule falls from 1,600 files (11.0%) to **10 (0.1%)**.
- **If it changes:** Set it back to `document` and the whole-document scan returns, along with the 104 blocks — every facilities, finance and property JD in the archive is a candidate, and a reviewer must waive each one by hand with a written reason. ⚠ THE NEW QUESTION THIS FIX HANDS HR: correctly scoped, the rule is **nearly inert** (10 files in 14,522). SFU's three banned phrases barely occur in the Qualifications sections SFU actually writes. Either that is fine — the rule is a guard-rail nobody hits — or the list is missing the phrases its authors really use, in which case the phrases (HR-041), not the scope, are what needs HR's attention. The ceiling was known BEFORE the fix and is worth stating, because it is lower than it looks: of the 104 JDs this gate blocked, only 59 were blocked by NOTHING ELSE — the other 45 also trip SUMMARY-LENGTH or QUAL-EQUIVALENT and stay blocked either way. So the fix could not have lifted approval past 78.6% (628 -> 687) whatever it did, and "naive 628 + 104" was never on offer. HONEST LIMIT OF THE NARROWED SCOPE: a phrase that lives ONLY in a Qualifications *header* line ("Qualifications may include:") is no longer seen — the segmenter drops lines ending in ":" as headers rather than requirements. And a JD with no parseable Qualifications section at all cannot trip this rule; that is safe only because SFU-COMP-QUALS then fires and blocks it NON-OVERRIDABLY through SFU-APPROVE-MANDATORY-SECTIONS, which is strictly stricter than the gate it escapes. Both are pinned by tests, neither is hidden.

##### HR-238 — Is the CUPE job description the Builder exports a faithful copy of HR's current "WJQ Custom — Part 1: Job Description" form?

- **We ship:** `SIMON FRASER UNIVERSITY & C.U.P.E., LOCAL 3338`, `WEIGHTED JOB QUESTIONNAIRE (WJQ) CUSTOM`, `PART 1: JOB DESCRIPTION`
- **Configured in:** `cupe_form.yaml` → `cupe_form.banner`
- **Where the default came from:** SFU's published standard (SFU HR "WJQ Custom Part I: Job Description Template" (CUPE_Job_Description_Template_Sept2013.docx, file modified 2026-05-12), vendored with its sha256 in fixtures/hr/cupe/)
- **Why it matters:** CUPE 3338 Art. 15.04: "The standard job description form cannot be revised without mutual agreement between the University and the Union." Until J1 every CUPE draft exported in the APSA layout with the APSA territorial/equity footer — a different form. The export now prints HR's own form: its banner, its fourteen numbered sections in order, its identification labels, instructions, checkbox options and table headings, transcribed verbatim from the template HR links today (typos and all — revising the wording is not ours to do). Every one of those strings lives in `cupe_form.yaml`; this entry pins the banner and the trivial exemptions below point here for the rest. The template's filename says "Sept2013" while the file was modified on 2026-05-12, so HR should confirm this IS the form in force before any export is circulated.
- **If it changes:** Does NOT move `rules_version` and does NOT move `PARSER_VERSION`: no validator reads this file and the parser never sees it (`_UNHASHED_FILES`). It changes only what an exported CUPE `.docx` looks like. ⚠ The fourteen section HEADINGS are NOT here — the export reads them from `wjq.section_headings` so the Bank's own parser can read its export back; editing a heading there is a parser change (hashed, re-parse). Pinned by the round-trip tests (`test_jd_export_cupe.py`, and the live smoke `test_a_live_cupe_role_survives_export_and_reparse`).

##### HR-247 — Which frequency codes may a CUPE major function carry — is "Annual" one of them?

- **We ship:** `daily`, `weekly`, `monthly`, `semester`
- **Configured in:** `cupe_form.yaml` → `cupe_form.function_frequencies`
- **Where the default came from:** SFU's published standard (SFU HR "WJQ Custom Part I: Job Description Template" (S13, section 3): "(D) Daily; (W) Weekly; (M) Monthly; (S) Semester". Contradicted by the CUPE JD Writing Guide (S14, p.3), which adds "Annual".)
- **Why it matters:** HR's form asks for each major function's frequency, not a percentage of time; the Builder used to ask CUPE authors for "% of time" (a JDFN concept) and could not set the frequency at all, although `SFUDuty.frequency` existed and the parser fills it. J2 offers exactly the template's four codes and prints the letter after each function, as HR's sample does. ⚖ HR's own sources disagree on a fifth: the writing guide adds "Annual", the template omits it and puts annual work under MINOR FUNCTIONS ("duties and responsibilities that occur annually and periodically"). Not ours to decide, so "annual" is NOT offered. Adding it also needs a parser letter: the loader refuses any frequency `wjq.frequency_markers` has no letter for, because it would be exported and read back as nothing.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Removing a code makes drafts that use it refuse to assemble (visibly, with this id). ADDING "annual" is NOT a one-line change: `wjq.yaml` (hashed) needs a marker letter for it, which moves `rules_version` and `PARSER_VERSION` and owes an archive re-parse. Pinned by `test_a_frequency_hrs_template_does_not_offer_is_refused` and `test_every_offered_frequency_is_one_the_parser_reads_back`.

##### HR-257 — Is this SFU's current wording for the criminal-record-check requirement the Builder adds to a JD's qualifications when the author ticks "criminal record check required"?

- **We ship:** `due to the nature of this position there is a bona fide occupational requirement that the incumbent must have a current satisfactory criminal record check on file`
- **Configured in:** `apsa_form.yaml` → `apsa_form.security_check_sentence`
- **Where the default came from:** SFU's published standard (Part 10.2 (and Part 2, "Criminal Record Check language"))
- **Why it matters:** The Toolkit says the qualifications "must include … E. Security credentials (if applicable)", and the Builder had no way to say so — and cloning a role silently DROPPED its security qualifications (gap analysis A14). The Builder now asks a yes/no and inserts THIS sentence; the author never types it, so every JD that needs it says it the same way. It is transcribed verbatim from OUR COPY of the rulebook (lower-case first word and no full stop included), not checked against SFU's live Toolkit. The criteria for when it applies (children or vulnerable adults, unsupervised access, provincially licensed or funded) are the author's judgement — nothing here decides them. On clone, a security qualification that matches this sentence (ignoring case, spacing and a trailing full stop) comes back as the ticked box; any other security line is kept verbatim.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`: no validator reads this file. Changing the wording changes what NEW drafts carry; an existing draft keeps the sentence it was assembled with, and on clone the old wording no longer matches, so it is kept as an "other security credential" line rather than lost.

### For your information — these shape what a reviewer sees

These change what a reviewer is *shown*, or what a draft *contains* before a human rules on it. **None of them decides whether a job description passes.** You do not have to sign them off, but you should be able to find them — say so if any looks wrong and we will move it into your section.

| ID | Decision | Default | Where the default came from |
|---|---|---|---|
| [HR-050](#hr-050) | What counts as "a degree requirement" in a JD? | *a text pattern — see below* | an earlier version of this tool |
| [HR-051](#hr-051) | What wordings count as "allows a related or relevant discipline"? | *a text pattern — see below* | an earlier version of this tool |
| [HR-059](#hr-059) | What are SFU's job-title seniority levels — the ladder every title is classified onto (and, later, compared and de-duplicated by)? | *7 entries — see below* | an earlier version of this tool |
| [HR-061](#hr-061) | Which title words signal each seniority family? | *7 entries — see below* | an earlier version of this tool |
| [HR-062](#hr-062) | SFU writes a supervisory title as "Manager, Laboratory Operations" and a non-supervisory one as "Laboratory Operations Manager" (Part 3.4). WHICH families, written first and followed by a comma, actually signal supervision? | *5 entries — see below* | an earlier version of this tool |
| [HR-063](#hr-063) | What are the functional title types — SFU's Job-Title Application Table? | *10 entries — see below* | SFU's published standard |
| [HR-065](#hr-065) | Which words in a title map it onto each functional type? | *10 entries — see below* | SFU's published standard |
| [HR-066](#hr-066) | Which words in a JD's education requirement mean "graduate-level"? | `phd`, `doctora`, `master` | an earlier version of this tool |
| [HR-067](#hr-067) | Which words in a JD's education requirement mean "undergraduate"? | `bachelor`, `undergraduate`, `degree` | an earlier version of this tool |
| [HR-068](#hr-068) | Which language in the Problem Solving section signals independent, non-routine thinking? | *14 entries — see below* | an earlier version of this tool |
| [HR-069](#hr-069) | Which language in the Problem Solving section signals routine, closely supervised work — and should it really SUBTRACT? | *8 entries — see below* | an earlier version of this tool |
| [HR-070](#hr-070) | Which language in the Impact of Decision Making section signals freedom to act and magnitude of impact? | *15 entries — see below* | an earlier version of this tool |
| [HR-071](#hr-071) | Which Toolkit skill modifiers count as "advanced" depth for the Know-How signal? | `advanced`, `expert` | an earlier version of this tool |
| [HR-072](#hr-072) | Which Toolkit knowledge modifiers count as top-level knowledge? | `excellent` | an earlier version of this tool |
| [HR-082](#hr-082) | Are these the education levels JD Bank recognises, in this order — high school < associate < bachelors < masters < phd? | *5 entries — see below* | an earlier version of this tool |
| [HR-083](#hr-083) | Which words in a free-text qualification place it on each rung of the education ladder — and is "degree", with no adjective, a bachelors? | *5 entries — see below* | an earlier version of this tool |
| [HR-093](#hr-093) | At what similarity score do we call two JDs a CLONE (identical role, no re-evaluation needed)? | `0.92` | an earlier version of this tool |
| [HR-097](#hr-097) | Is a pair of near-duplicate JDs already a "cluster", or does it take three? | `2` | an earlier version of this tool |
| [HR-098](#hr-098) | How much can a posting's skill set diverge from its canonical role before the drift is called MINOR? | `0.25` | an earlier version of this tool |
| [HR-099](#hr-099) | And at what divergence is a posting's drift MAJOR — i.e. worth a re-evaluation conversation? | `0.5` | an earlier version of this tool |
| [HR-100](#hr-100) | How many years may a posting's experience bar move from its canonical role's before it counts as a change to the technical knowledge required? | `2` | an earlier version of this tool |
| [HR-101](#hr-101) | Is a change of MORE THAN 5 direct reports a material change of supervisory scope? | `5` | an earlier version of this tool |
| [HR-109](#hr-109) | What marks a JD as having been authored under SFU's CURRENT template — and should that mark override the JD's date? | `JDFN` | we chose it |
| [HR-110](#hr-110) | Where does the OLD template era end? | `2009` | we chose it |
| [HR-111](#hr-111) | Where does the TRANSITION era end and the CURRENT template era begin? | `2018` | we chose it |
| [HR-113](#hr-113) | Are files with no readable position ID part of the "current JD" population, or excluded from it? | `true` | we chose it |
| [HR-122](#hr-122) | Where does the CURRENT era begin — i.e. from what year is a JD judged by the bar that assumes SFU's territorial acknowledgement and EDI footer? | `2023` | we chose it |
| [HR-142](#hr-142) | What does a WJQ duty's `(D)` / `(W)` / `(M)` / `(S)` frequency tag mean, and should it be captured as a field on the duty? | `D` → daily; `W` → weekly; `M` → monthly; `S` → semester | we chose it |
| [HR-145](#hr-145) | Where do the WJQ point-factor (Hay) sections go — and is IMPACT OF ERRORS mapped to the JDFN Decision-Making / Problem-Solving fields? | *7 entries — see below* | we chose it |
| [HR-149](#hr-149) | Which qualification kinds are treated as the source of a JD's SKILLS? | `ability`, `knowledge`, `skill` | we chose it |
| [HR-153](#hr-153) | Which qualification kinds may an EDUCATION requirement be read out of? | `education`, `knowledge` | we chose it |
| [HR-154](#hr-154) | Which qualification kinds is a JD's EXPERIENCE bar read from, and in what fallback order? | `experience`, `knowledge` | we chose it |
| [HR-155](#hr-155) | Which title seniority bands are "too far apart to be the same role", and where does each title family sit on that band ladder? | *7 entries — see below* | we chose it |
| [HR-156](#hr-156) | How many seniority bands apart may two titles be and still be considered the same role? | `1` | we chose it |
| [HR-157](#hr-157) | Should two JDs from DIFFERENT employee groups (e.g. APSA vs CUPE) be barred from being the same role? | `true` | we chose it |
| [HR-163](#hr-163) | How many seniority bands may a role cluster's members span before it is flagged for HR review? | `1` | we chose it |
| [HR-164](#hr-164) | Should a role cluster that mixes more than one known employee group (e.g. APSA + CUPE) be flagged for HR review? | `true` | we chose it |
| [HR-165](#hr-165) | Above how many members is a role cluster flagged as oversize (too big for one canonical JD without HR eyes)? | `50` | we chose it |
| [HR-166](#hr-166) | How does a role cluster pick the member that every other member's drift is measured against (and that the report names)? | `max_parse_confidence` | we chose it |
| [HR-167](#hr-167) | How should the harmonization engine choose the canonical TITLE for a role cluster's merged draft? | `modal_normalized` | we chose it |
| [HR-168](#hr-168) | How should the engine pick which member's POSITION SUMMARY becomes the draft's summary (with no rewrite)? | `within_target_then_central` | we chose it |
| [HR-169](#hr-169) | What should the engine do with members' ADDITIONAL CONTEXTUAL INFORMATION when merging a cluster? | `drop` | we chose it |
| [HR-170](#hr-170) | How should the engine set the boilerplate PRESENCE booleans (About SFU, territorial acknowledgement, employment equity) on the merged draft? | `or_across_members` | we chose it |
| [HR-172](#hr-172) | How many deduped duties may a merged draft carry before the extras are dropped and the draft is flagged for HR review? | `12` | we chose it |
| [HR-173](#hr-173) | What fraction of a cluster's members must require a skill before it is treated as a CORE qualification (kept) rather than an incidental one (dropped)? | `0.5` | we chose it |
| [HR-181](#hr-181) | Should the anti-fabrication guard run at all on the rewrite output? | `true` | we chose it |
| [HR-184](#hr-184) | Below what token-Jaccard with any draft duty should a rewritten duty be flagged for HR review? | `0.2` | we chose it |
| [HR-189](#hr-189) | Should the anti-fabrication (verbatim-evidence) guard run at all on the audit findings? | `true` | we chose it |
| [HR-195](#hr-195) | When the Builder warns an author that their new job description looks like roles SFU already has, how many of those existing roles should it list? | `5` | we chose it |
| [HR-200](#hr-200) | How many characters of a JD's Additional Contextual Information does the parser keep? For a CUPE/WJQ document this field holds the seven point-factor sections verbatim, so the answer decides how much of a CUPE job description the Bank retains at all. | `16000` | we chose it |
| [HR-215](#hr-215) | When we offer a reviewer a ranked list of "roles that might belong to this job family", how far down the list should we go before stopping? | `7` | we chose it |
| [HR-216](#hr-216) | Which of SFU's own job families should be treated as authoritative evidence that a role belongs to the Information Technology function? | `ITP` | we chose it |
| [HR-217](#hr-217) | Should a person be able to add a role to a job family by hand when our signals miss it, and which roles have been added that way? | *(empty)* | we chose it |
| [HR-218](#hr-218) | Should a person be able to remove a role from a job family when our signals wrongly include it, and which roles have been removed that way? | *(empty)* | we chose it |
| [HR-219](#hr-219) | Which words in a job description's duties should make it rank higher on a reviewer's "might be IT" worklist? | *37 entries — see below* | we chose it |
| [HR-220](#hr-220) | Which words in a job TITLE should make it rank higher on a reviewer's "might be IT" worklist? | *8 entries — see below* | we chose it |
| [HR-222](#hr-222) | Should a job description sitting in one of a unit's departments be put in front of a reviewer as a possible member of that job family, even when its duties never mention the family's vocabulary? | *33 entries — see below* | we chose it |
| [HR-223](#hr-223) | When a job exists exactly once at SFU — no near-duplicate anywhere in the archive — should it become a role in the Bank, or produce nothing? | `drop` | we chose it |
| [HR-224](#hr-224) | A title often names the role and then whose office it sits in — "Executive Assistant to the Vice-President". Where does the ROLE stop and its CONTEXT begin? | ` to `, ` office of ` | we chose it |
| [HR-239](#hr-239) | Where on the CUPE form does the export print the parts of a draft that the form has no field of its own for? | *6 entries — see below* | we chose it |
| [HR-240](#hr-240) | Should the CUPE export ever print a classification or grade — in HR's "FOR USE BY HUMAN RESOURCES" box, or as the "Current Position Classification"? | `Classification & Grade Approved:`, `Effective Date:`, `Approved by:`, `Next Review:` | we chose it |
| [HR-246](#hr-246) | How many major functions (section 3) and minor functions (section 4) may a CUPE job description list in the Builder? | `major_functions` → 12; `minor_functions` → 12 | we chose it |
| [HR-248](#hr-248) | What duration scale do the CUPE form's contacts (section 8) and effort (section 10) tables use? | `< 1 hour`, `1-2 hours`, `> 2 hours` | SFU's published standard |
| [HR-249](#hr-249) | What frequency scale do the CUPE form's tables use (contacts, effort, and the working-conditions exposures)? | `Occasional`, `Frequent`, `Continuous` | SFU's published standard |
| [HR-250](#hr-250) | How does the CUPE export show a level the author ticked in sections 5, 6, 7 and 12 (and the "completed by" and equivalency choices)? | `☒` | we chose it |
| [HR-251](#hr-251) | On a CUPE draft, which lead phrases may the author pick for an Occupational Skills line — and where do an older draft's knowledge / skill / ability lines go when it is loaded or cloned into the Builder? | `knowledge` → Knowledge of; `ability` → Ability to | we chose it |
| [HR-252](#hr-252) | Must a CUPE author who marks the equivalency "not acceptable" give the reason before the draft can be checked? | `true` | SFU's published standard |
| [HR-253](#hr-253) | When an older CUPE draft's knowledge line folds into the one Occupational Skills list, which lines already read as a phrase and so get no "Knowledge of" in front? | *a text pattern — see below* | we chose it |
| [HR-256](#hr-256) | Should the APSA/APEX/Poly export print a heading above the territorial acknowledgement and Employment Equity statement, when HR's 2024 template prints them with no heading at all? | `TERRITORIAL ACKNOWLEDGEMENT AND EDI COMMITMENT` | we chose it |
| [HR-258](#hr-258) | Is the identification table the APSA/APEX/Poly export prints in its page header a faithful copy of HR's 2024 template — and is printing the supervisor's title and position # there, which the template does not ask for, acceptable? | *7 entries — see below* | we chose it |
| [HR-259](#hr-259) | May the APSA/APEX/Poly export type its bullets as characters (so the Bank can read its own export back) instead of using Word's list formatting as HR's template does? | `•` | we chose it |
| [HR-261](#hr-261) | How many characters of ONE duty statement does the parser keep when it reads an archive job description? Anything longer is cut off. | `1200` | we chose it |
| [HR-262](#hr-262) | How many duties does the parser keep from one APSA/APEX/POLY (or unrecognised) archive job description? Duties past this number are dropped. | `120` | we chose it |
| [HR-263](#hr-263) | How many functions does the parser keep from one CUPE questionnaire (major functions first, then minor)? Functions past this number are dropped. | `120` | we chose it |
| [HR-264](#hr-264) | Which line in a job description's duties is a DUTY HEADLINE — the template's "ACTION VERB … WHAT by:" — so that the bullet points under it are read as that duty's "how and why", not as duties of their own? | *a text pattern — see below* | we chose it |
| [HR-265](#hr-265) | How many "how and why" points does the parser keep under one duty? | `60` | we chose it |
| [HR-266](#hr-266) | How many characters of ONE "how and why" point does the parser keep? | `1200` | we chose it |
| [HR-267](#hr-267) | When the rewrite rewords a duty's "how and why" points, how much of each point must come from the source duty for it to be kept? | `0.5` | we chose it |
| [HR-268](#hr-268) | How many Impact of Decision Making / Problem Solving points does the parser keep from one archive job description section? | `60` | we chose it |
| [HR-269](#hr-269) | When the LLM rewords Impact of Decision Making, Problem Solving or Relationships, how much of each point must come from the SAME section of the source draft for the point to be kept — and how much of a source point must survive for it to count as kept rather than lost? | `0.5` | we chose it |
| [HR-272](#hr-272) | Must every name or acronym the LLM rewrite writes — "ICOM", "Engineering Science" — appear in the source draft itself, even when the rest of the line is grounded? | `true` | we chose it |
| [HR-278](#hr-278) | Must every number the LLM rewrite writes — a staff count, an amount, a duration — appear in the source text the line comes from? | `true` | we chose it |
| [HR-279](#hr-279) | When the LLM rewrite loses part of a source duty and it is put back (HR-271), how closely must the rewritten duty it is filed under match that source duty — and what happens when no duty matches that closely? | `0.11` | we chose it |
| [HR-280](#hr-280) | Should one rewritten duty be limited in how many restored source points it can take, so that restored content is spread across the duties? | `0` | we chose it |
| [HR-281](#hr-281) | When text in a job description matches SFU's standard wording (the territorial acknowledgement, About SFU, the employment-equity statement) and is set aside before the rewrite, in which sections should the reviewer be asked to check it is not actually part of the role? | `duties`, `decision_making`, `problem_solving`, `relationships` | we chose it |
| [HR-282](#hr-282) | Which lines of a job description's Decision Making say that the decisions after them are REFERRED to the supervisor rather than made by the incumbent? | *19 entries — see below* | we chose it |
| [HR-284](#hr-284) | When the LLM has reworded a sentence of a duty, how much of the sentence must one piece of its wording keep for the sentence to count as already in the draft (so it is not put back a second time)? | `0.4` | we chose it |
| [HR-289](#hr-289) | In a job description's Decision Making, which lines end a run of decisions referred to the supervisor — so that the decisions after them are read as the incumbent's own again? | *a text pattern — see below* | we chose it |
| [HR-290](#hr-290) | When the LLM rewrite returns more duties than the job description's form holds, should the draft be brought back within the form by merging the closest duties together, or left over the limit? | `merge` | we chose it |
| [HR-292](#hr-292) | When the LLM rewords a CUPE major function so heavily that it no longer matches any source function, may it still carry how often the function is done (daily, weekly, …) from the source function it clearly rewords? | `1.0` | we chose it |
| [HR-293](#hr-293) | After the LLM rewrite, in what order should a job description's qualifications stand — the form's own (education and experience, then knowledge, skills, abilities) or the order the model wrote them in? | `form` | we chose it |
| [HR-294](#hr-294) | On which forms should a rewritten qualification line keep the kind (knowledge, skill, ability) of the source line it rewords, rather than the kind the LLM gave it? | `wjq` | we chose it |
| [HR-295](#hr-295) | May the LLM rewrite add working conditions (evenings and weekends, on-call, shift work) to a Position Summary whose source summary does not mention them? | `true` | we chose it |
| [HR-298](#hr-298) | When a sentence in an old Word (.doc) job description wraps so that its last word ("duties", "relationships", "education and experience") sits alone on a line, should the parser keep reading it as part of that sentence rather than as the start of a new section? | `true` | we chose it |
| [HR-299](#hr-299) | Which characters at the end of a line mean the sentence has finished, so that a lower-case heading word on the next line is a real heading and not a wrapped word? | `.:;?!` | we chose it |
| [HR-300](#hr-300) | In the old (pre-2024) APSA position description, should the parser read the section headed "H. Entrance Qualifications" as the job's Qualifications? | *a text pattern — see below* | we chose it |
| [HR-301](#hr-301) | In the old APSA position description, should the parser read "I. Organizational Relationships" (the reporting chart) as part of the job's Relationships? | *a text pattern — see below* | we chose it |
| [HR-305](#hr-305) | The old APSA position description has a "G. Unusual Working Conditions" section the 2024 template has no place for. Should the parser leave it out of the job description and record that it did? | *a text pattern — see below* | we chose it |
| [HR-306](#hr-306) | Should the signature block at the end of an old position description ("J. Approvals": incumbent's, supervisor's and next level's signatures and dates) be kept out of the job description? | *a text pattern — see below* | we chose it |
| [HR-307](#hr-307) | The old position description prints questions for whoever fills it in — under its qualifications heading ("What combination of experience, training and/or formal education do you believe is the minimum required to perform the duties of this position?") and over its Decision Making answers ("Decisions the incumbent is expected to make in carrying out duties"). Should the parser keep those questions out of the job description and record that it did? | *a text pattern — see below* | we chose it |
| [HR-308](#hr-308) | How many characters of one qualification does the parser keep from an archive job description? | `null` | we chose it |
| [HR-309](#hr-309) | When a harmonized role lacks a department or an employee group, may the Compensation Requisition Form take it from the role's source files instead? | `department`, `employee_group` | we chose it |
| [HR-310](#hr-310) | When the source files disagree on a fact (two departments across one role), should the form stay blank, or take the majority? | `true` | we chose it |
| [HR-311](#hr-311) | Should the Bank tick the "Type of request" box (A–E) the requester chose, or leave every box for them to tick on the form? | `true` | we chose it |
| [HR-312](#hr-312) | When the Bank lists the positions a request is based on (Section A or B), should it also tick that section's "based off of an existing position? Yes" box? | `true` | we chose it |
| [HR-313](#hr-313) | May the Bank type the signed-in requester's name and email into "Contact Name & Position Title" / its Email box, when they leave that choice ticked? | `true` | we chose it |
| [HR-314](#hr-314) | Should the choices page SHOW the grades the role's source files carry, as reference, while never writing a grade to the form? | `true` | we chose it |
| [HR-315](#hr-315) | Should a self-hosted chat model read what a person types into the Library and Builder search boxes before the title and vector passes run? | `false` | we chose it |
| [HR-324](#hr-324) | How many characters of the supervisory text ("Supervision Exercised" and the relationships it describes) does the parser keep from an archive job description? | `null` | we chose it |
| [HR-328](#hr-328) | When does a short or oddly padded number in a file name need confirming before it is treated as a position? | `unvouched_min_digits` → 3; `seven_digit_00_requires_corroboration` → True | we chose it |
| [HR-331](#hr-331) | Which features use the full file-name position reading (HR-325 … HR-330) instead of only the zero-padded form? | `crf`, `search`, `source_page` | we chose it |
| [HR-332](#hr-332) | Should job descriptions people have written in the Builder, and not yet had published, be left out of the Library's normal list and search (shown only when a reader ticks "Include drafts written in the Builder")? | `true` | we chose it |
| [HR-337](#hr-337) | When the requester picks one position on the form's choices page, should the Department box show where THAT position sits (as its own job description files say), rather than the department of the whole family of similar roles? | `true` | we chose it |
| [HR-338](#hr-338) | When the text of an archive job description has no title we can read, should its page show the title written in its file name instead of "Untitled Position"? | `true` | we chose it |
| [HR-339](#hr-339) | When someone types only a position number into the Library or Builder search (`61`, `00000061`, `Pos 61`), should it list the archive files filed under that position and the roles built from them, rather than search the digits as words? | *a text pattern — see below* | we chose it |
| [HR-340](#hr-340) | How many characters of one Decision Making or Problem Solving item, or of one internal or external contact, does the parser keep from an archive job description? | `null` | we chose it |

#### We chose it — nobody has ratified these

We picked these because the system needed *a* value. There is no SFU precedent behind any of them. **Start here.**

##### HR-109 — What marks a JD as having been authored under SFU's CURRENT template — and should that mark override the JD's date?

- **We ship:** `JDFN`
- **Configured in:** `segmentation.yaml` → `segmentation.era_template_token`
- **Where the default came from:** we chose it
- **Why it matters:** This is the most consequential line in the file, because era is what the archive actually fails on. The Phase-0 census (§4b) found body headings unusable as an era signal across the whole 2008-2021 middle band and concluded that era "is most reliably inferred from the JDFN filename token, not body headings" — so we read the token. `JDFN` is SFU's own job-description form marker; it appears in 4,637 of the 14,565 files (re-measured against the archive; the census says 4,637 too). ⚠ THE PART AN HR REVIEWER MUST ACTUALLY RULE ON: the token OVERRIDES the date band, IN BOTH DIRECTIONS. A file carrying `JDFN` is classified `new` however old its date. MEASURED CONSEQUENCE: 50 real files carry `JDFN` with a pre-2019 date (1 in 2010, 1 in 2012, 1 in 2015, 2 in 2016, 20 in 2017, 25 in 2018) and are therefore judged `new` — i.e. held to the CURRENT approval bar — despite predating the band that otherwise defines it. We ship the override because a JD written on the current form should be judged against the current form, whatever year it was filed. It is a judgement, not a fact, and it is why this entry exists.
- **If it changes:** Retire the token (or empty it) and era collapses to the date bands alone: those 50 files fall back to `old`/`transition`, and — far more importantly — the `new` segment stops meaning "authored under the current template" and starts meaning only "filed after 2018", which re-imports every mis-dated re-save into the population the bar is being ratified against. Change the token string and it matches nothing: every file falls to its date band and the override silently stops existing. Nothing about any JD's SCORE moves either way — only which files' scores are averaged together. ⚠⚠ THE ARCHIVE BASELINE DISPROVED THE MODEL THIS ENTRY ASSUMES. We assumed SFU made ONE transition. IT MADE TWO, FOUR YEARS APART: (1) the JDFN TEMPLATE rolled out in 2019 (1 file in 2010 … 332 in 2019, 1,131 in 2020); and (2) the TERRITORIAL ACKNOWLEDGEMENT / EDI FOOTER became standard practice only in 2023-2024. MEASURED presence by year across all 6,259 `new`-era JDs — 2019 0.2% · 2020 0.8% · 2021 1.4% · 2022 1.0% · 2023 10.0% · 2024 63.1% · 2025 84.9% · 2026 88.6%. It is a rollout STILL IN PROGRESS, not a settled standard. `new` captures transition (1), and is then judged by SFU-APPROVE-EDI-FOOTER — a BLOCKING gate that only transition (2) satisfies. So a 2019 JDFN document, authored CORRECTLY under the template of its day, is un-approvable for lacking a paragraph that did not yet exist. THE COST, MEASURED: `new`-era approval is 10.0%; current-practice approval is 71.9%. Same rulebook, same bar, two populations — A SEVENFOLD GAP, and every point of it is a date, not a quality difference. The gate itself is NOT wrong: a raw-text scan of all 6,259 new-era JDs puts SFU-COMP-TERRITORIAL's false-positive rate at ~0.2% (10 files). The archive genuinely does not have the paragraph yet. ✅ PHASE 2.6 TOOK OPTION (a): A FOURTH BAND, `current`, FROM 2024 (HR-122) — the year footer adoption crosses 50% (11% in 2023 -> 63% in 2024). The model, not the token, was what the baseline disproved, so the model is what changed. WHAT THIS ENTRY STILL DECIDES, AND IT IS UNCHANGED: the token is still `JDFN` and it still overrides a pre-2019 date for those 50 files. One thing about it DID change, and it is the reason a naive fourth band would not have worked: the token used to win OUTRIGHT, in both directions. Every JD SFU writes today carries `JDFN`, so a token that wins outright would have pulled every 2024+ file straight back into `new` and collapsed the new band on the day it was added. The token now PROMOTES an old file up the ladder and never demotes a current one down it. ✅ MEASURED, full-archive re-run: `old` 3,339 and `transition` 4,964 are UNCHANGED (re-banding the top of the ladder cannot move a file across the bottom of it), and the old 6,262-file `new` era splits into **`new` 5,228 (2019-2023)** and **`current` 1,034 (2024+)**. Approval: `new` **1.0%**, `current` **61.2%** — against the 10.0% that the merged band used to report. The merged number was an average of two populations that share a template and nothing else. OPTION (b) IS STILL LIVE AND IS STILL HR'S: define the era by the FOOTER'S PRESENCE rather than by a date. It is the truer signal — it is how the 874-JD current-practice cohort in HR-001 is defined, and a date band provably cannot reproduce that cohort (see HR-122) — but it makes era depend on document CONTENT, so `file_facets` would stop being a pure, never-raising function of a filename. That is an architectural change, not a knob, and we have not taken it.

##### HR-110 — Where does the OLD template era end?

- **We ship:** `2009`
- **Configured in:** `segmentation.yaml` → `segmentation.era_old_max_year`
- **Where the default came from:** we chose it
- **Why it matters:** The census (§4a) puts the OLD band at 1967-2009 — paper-derived, `.doc`-dominated, lettered section headings, an incumbent NAME field. Re-measured on the leading YYYYMMDD filename prefix (present on all 14,565 files): 3,339 files fall at or below 2009. These JDs predate the About-SFU paragraph, the territorial acknowledgement and the Employment Equity statement entirely, so three completeness rules and a BLOCKING gate fire on essentially all of them. Reporting that as "non-compliance" would be reporting that they are old.
- **If it changes:** Moves the OLD/TRANSITION boundary. Every file in the years that change sides moves segment, so both segments' score distributions and approval rates move — with no change to any JD's score. The bands must stay ordered (`era_old_max_year` below `era_transition_max_year`) or the config refuses to load, because a `transition` segment nothing can land in is a segment that silently reports nothing. ⚠ THE BASELINE SHOWED THE THREE-BAND MODEL IS THE WRONG SHAPE (see HR-109 for the evidence): SFU made TWO transitions, four years apart — the template in 2019 and the territorial/EDI footer in 2023-2024 — and this ladder only has a rung for the first. The OLD/TRANSITION boundary itself is not what is wrong (nothing in the baseline contradicts 2009), but the ladder it sits on is incomplete, so ratifying this band in isolation would ratify a model the data does not support. Read HR-109, HR-110 and HR-111 together, or not at all. ✅ PHASE 2.6 GAVE THE LADDER ITS MISSING RUNG (HR-122: `current`, from 2024). THIS BOUNDARY IS UNCHANGED at 2009 — the baseline never contradicted it — but it can now be ratified as part of a model the data actually supports, which is the whole reason it was held back. MEASURED, and the number that matters for THIS band is that it did not move: re-banding the top of the ladder cannot move a file across the bottom of it. `old` is 3,339 files before and after.

##### HR-111 — Where does the TRANSITION era end and the CURRENT template era begin?

- **We ship:** `2018`
- **Configured in:** `segmentation.yaml` → `segmentation.era_transition_max_year`
- **Where the default came from:** we chose it
- **Why it matters:** The bar is FOR the current-template population, so this line decides who the bar is actually being tried on. The census (§4a) puts TRANSITION at 2010-2018 and NEW at 2019+, and the JDFN rollout confirms the cliff: 25 JDFN files in 2018, then 332 in 2019 and 1,131 in 2020. Re-measured on the leading date prefix: 5,014 files in 2010-2018 and 6,212 from 2019. Anything above this year is `new` — there is deliberately no upper bound, so a file dated 2030 cannot fall off the end of the ladder into no segment at all.
- **If it changes:** Directly changes the population the approval bar is ratified against, which is the whole point of Phase 2.5. Lower it and pre-current-template JDs are judged by the current bar; raise it and genuinely current JDs are excused from it. Note the JDFN token (HR-109) already overrides this for 50 files, so the two entries interact and should be read together. ⚠⚠ AND THE BASELINE SHOWED THIS BOUNDARY IS IN THE WRONG PLACE FOR THE JOB IT IS DOING. `new` (2019+) is meant to be "the population the bar is FOR". It is not. MEASURED: `new`-era approval is 10.0%, while approval among JDs that actually carry SFU's mandated acknowledgement is 71.9% — a SEVENFOLD gap produced entirely by SFU-APPROVE-EDI-FOOTER blocking 86.2% of the `new` era, because the acknowledgement only became standard practice in 2023-2024 (year-by-year adoption in HR-109). Judged by this boundary, the archive looks catastrophically non-compliant. Judged by the population the bar is really for, it PASSES — 99.4% clear the score floor, median 77.3, zero F grades (HR-001). ✅ PHASE 2.6 FIXED THE LADDER, NOT THIS BOUNDARY. The 2018 default is UNCHANGED, and that is deliberate: 2018/2019 is where the JDFN TEMPLATE rollout really happened (25 JDFN files in 2018, 332 in 2019, 1,131 in 2020), and nothing in the baseline contradicts it. What was wrong was that `new` had no CEILING — so it was made to carry a second rollout it knows nothing about. It now ends in 2023, and `current` (2024+) carries the footer era (HR-122). `new` therefore means what this entry always claimed it meant: "authored under the JDFN template, before the acknowledgement became standard practice". ✅ MEASURED after the 2.6 re-banding: `new` is now **5,225 scored files (2019-2023)** with **1.0% approval** and a median of 68.3, while `current` (2024+, 1,034 files) runs at **61.2%**. THE 1.0% IS NOT A QUALITY VERDICT AND MUST NOT BE READ AS ONE: 5,146 of those 5,171 blocks are SFU-APPROVE-EDI-FOOTER, i.e. the paragraph that did not exist yet. It is the cleanest statement of the whole finding — hold the template era to the footer era's bar and essentially nothing passes, at a median score of 68. Read with HR-109 and HR-122. Moving THIS year still moves who is judged by the current-template bar at all, and it remains `open`.

##### HR-113 — Are files with no readable position ID part of the "current JD" population, or excluded from it?

- **We ship:** `true`
- **Configured in:** `segmentation.yaml` → `segmentation.keep_files_without_position_id`
- **Where the default came from:** we chose it
- **Why it matters:** ~7% of the archive (993 of 14,565 files by our own pattern — see HR-114) carries no zero-padded position ID at all, so it cannot be de-versioned: there is no position to be the latest version OF. We keep them, each as its own position. The alternative is to drop them — which would silently shrink the decision-relevant population by about a thousand JDs, and would do so NON-RANDOMLY (un-IDed files skew old and skew toward the irregular filenames the census flags), quietly biasing the very number the approval bar is about to be judged against.
- **If it changes:** Set it `false` and the `latest_per_position` population loses ~993 files. Every distribution, grade count and approval rate reported for that population moves, and the files it loses are not a random sample of the archive. No JD's score changes.

##### HR-122 — Where does the CURRENT era begin — i.e. from what year is a JD judged by the bar that assumes SFU's territorial acknowledgement and EDI footer?

- **We ship:** `2023`
- **Configured in:** `segmentation.yaml` → `segmentation.era_new_max_year`
- **Where the default came from:** we chose it
- **Why it matters:** This is the fourth era band the 2.5 baseline said we needed, and the fix to the modelling error registered as HR-109 / HR-110 / HR-111. SFU made TWO transitions, four years apart: the JDFN TEMPLATE in 2019, and the TERRITORIAL / EDI FOOTER in 2023-24. The three-band model had a rung for the first only — and then judged the whole `new` era with SFU-APPROVE-EDI-FOOTER, a BLOCKING gate that only the second satisfies. A 2019 JDFN document, authored correctly under the template of its day, was un-approvable for missing a paragraph that did not yet exist. MEASURED: 10.0% approval for `new` against 71.9% among JDs that actually carry the acknowledgement — a SEVENFOLD gap that was pure date and no quality. 2024 IS THE YEAR THE SECOND ROLLOUT CROSSES 50%. Measured footer adoption by year: 0.2% (2019) · 1.0% (2020) · 1.4% (2021) · 1.0% (2022) · 11.2% (2023) · **63.3% (2024)** · 84.9% (2025) · 88.6% (2026). So `new` ends in 2023 and `current` begins in 2024 — the first year in which carrying the acknowledgement is the norm rather than the exception, which is exactly the population the bar is written for. ✅ MEASURED AFTER THE FIX (Phase 2.6, full archive re-run). The 6,262-file `new` era splits into **`new` 5,228 (2019-2023)** and **`current` 1,034 (2024+)**; `old` (3,339) and `transition` (4,964) are untouched. Approval, which was reported as a single meaningless 10.0%, resolves into:
  * `new` (2019-2023): **1.0%**, median 68.3 — and 5,146 of its 5,171 blocks are
    SFU-APPROVE-EDI-FOOTER. It is not a quality verdict. It is the footer, and it is
    the clearest possible statement of the modelling error: judge the template era by
    the footer era's bar and nothing passes, at a median score of 68.
  * `current` (2024+): **61.2%**, median 78.0, 85.9% clear the score floor.
The two bands now say two different, true things. The merged band said one false one.
- **If it changes:** No JD's SCORE moves — segmentation decides which files a number is computed OVER, never what any of them is worth, and `segmentation.yaml` is excluded from the rulebook's content hash for exactly that reason (`rules_version` does not churn). What moves is WHICH POPULATION SFU'S APPROVAL BAR IS RATIFIED AGAINST, which is the most consequential judgement in the whole baseline. Lower the year and JDs written before the footer was standard are held to a bar they could not have met; raise it and genuinely current JDs are excused from it. ⚠ THE `current` BAND IS NOT THE SAME THING AS THE 874-JD "CURRENT PRACTICE" COHORT (HR-001), AND IT MUST NOT BE PASSED OFF AS IT. That cohort is defined on validator post-state — the JDs on which SFU-COMP-TERRITORIAL did not fire, i.e. those that actually CARRY the acknowledgement. A date band cannot reproduce it, because the 2024 rollout is 63% complete, not 100%. MEASURED: the `current` band holds **1,034** JDs against the cohort's **874**, and they agree on only **795**. **239** JDs dated 2024+ STILL DO NOT CARRY the acknowledgement (in the band, not in the cohort — and 249 of the band's 401 blocks are the footer gate), and **79** JDs that DO carry it predate 2024 (in the cohort, not in the band). So the band reads **61.2%** approval where the cohort reads **78.6%**. THE BAND IS NOT THE COHORT AND MUST NOT BE QUOTED AS IT: quote the cohort when the claim is about the BAR, and the band when the claim is about a DATE. The 17-point gap between them is the rollout's remaining 37%, nothing else. The alternative HR may still prefer (HR-109 option (b)) is to define the era by the FOOTER'S PRESENCE rather than by a date. It is the truer signal, and it is what the cohort already does — but it makes era depend on document CONTENT, so `file_facets` would stop being a pure, never-raising function of a filename and would need the extracted text. That is a real architectural change to `facets.py`, not a knob.

##### HR-142 — What does a WJQ duty's `(D)` / `(W)` / `(M)` / `(S)` frequency tag mean, and should it be captured as a field on the duty?

- **We ship:** `D` → daily; `W` → weekly; `M` → monthly; `S` → semester
- **Configured in:** `wjq.yaml` → `wjq.frequency_markers`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's WJQ MAJOR FUNCTIONS section tags each duty with how often it is performed. The user's decision (Phase 3.4) is to ADD a `frequency` field to `SFUDuty` (additive, optional; JDFN duties leave it `None`), strip the marker from the duty statement, and store the meaning here. The detection is anchored to a STANDALONE, UPPERCASE `(D)/(W)/(M)/(S)` token — the false-positive guard against lowercase `(s)` mid-word (`location(s)`, ✅ present in the archive), which must never read as a frequency.
- **If it changes:** Moves `rules_version`. Pinned by mutation (`test_parser_wjq.py`: a duty with a trailing `(D)` gets `frequency == "daily"` and the marker stripped; a duty containing `location(s)` is neither split nor tagged).

##### HR-145 — Where do the WJQ point-factor (Hay) sections go — and is IMPACT OF ERRORS mapped to the JDFN Decision-Making / Problem-Solving fields?

- **We ship:** `level_of_independence`, `training_exercised`, `direction_exercised`, `impact_of_errors`, `effort`, `working_conditions`, `continuing_education`
- **Configured in:** `wjq.yaml` → `wjq.context_sections`
- **Where the default came from:** we chose it
- **Why it matters:** These seven checkbox/point-factor sections are stored VERBATIM in `additional_context` (lossless), NOT mapped to `decision_making` / `problem_solving` — which are left EMPTY. WJQ carries no Hay Accountability / Problem-Solving prose, and force-mapping IMPACT OF ERRORS -> decision_making would feed `bank/hay_signals.py` a bogus signal. ✅ MEASURED: the checkbox glyphs are unreliable (present in 280/2,553 `.docx`, 0/2,473 `.doc`), so the sections are treated as plain text. The embedding-quality concern (checkbox boilerplate diluting WJQ vectors) is an explicit Phase-3.5 follow-up, NOT solved here.
- **If it changes:** Moves `rules_version`. Removing a section here drops it from `additional_context`. Pinned by mutation (`test_wjq_rules.py`).

##### HR-149 — Which qualification kinds are treated as the source of a JD's SKILLS?

- **We ship:** `ability`, `knowledge`, `skill`
- **Configured in:** `comparison.yaml` → `comparison.skill_source_kinds`
- **Where the default came from:** we chose it
- **Why it matters:** The skill keyword-bag is built ONLY from these kinds. `skill`/`knowledge`/`ability` carry what a role needs to know and do; `experience` and `education` are deliberately EXCLUDED because they inject year-counts ("five years") and degree words ("bachelor") into the bag as if they were skills. MEASURED context: 41% of archive JDs have zero qualifications of any kind, so their skill bag is empty — an honest consequence, not a bug (`build_job_signals` returns `frozenset()`). Note `knowledge` ALSO feeds education detection (HR-153): the same JDFN blob legitimately states both a degree and a domain.
- **If it changes:** Moves `rules_version`. Adding `experience`/`education` would pollute the bag with seniority tokens; dropping `knowledge` would empty the bag for JDFN JDs that state their competencies only in the knowledge blob. Pinned by mutation in `test_bank_signals.py`.

##### HR-153 — Which qualification kinds may an EDUCATION requirement be read out of?

- **We ship:** `education`, `knowledge`
- **Configured in:** `comparison.yaml` → `comparison.education_source_kinds`
- **Where the default came from:** we chose it
- **Why it matters:** Two facts pull in opposite directions and `[education, knowledge]` is the balance point. (1) SFU's JDFN template files the degree inside the `knowledge` blob — "Bachelor's degree in Computing Science or related discipline, and five years of related experience" is kind=knowledge, not kind=education — so `knowledge` is REQUIRED beyond `education`. Scoped to JDFN, reading `kind == education` alone finds a degree in only ~40 of ~10,000 JDFN JDs. (2) BUT the bachelors cue list contains the bare substring `degree`, and SFU's CUPE clerical JDs say "55 wpm keyboarding skill with a high degree of accuracy" under kind=skill/ability, which `degree` misreads as a bachelors. MEASURED over the WHOLE v2 corpus with the real `education_level_from_quals`: all-6-kinds -> 8,417 extractions but 1,161 are "degree of ..." FALSE-POSITIVE bachelors (18.6% of all bachelors, a systematic clerical-typist upward bias); [education, knowledge] -> 7,880 (93.6% of the all-6 win) with only 4 such FPs (-99.7%); [education] alone -> 3,307 (loses the JDFN blob degrees). So `[education, knowledge]` keeps almost the whole win and removes almost all the noise, and it is DATA.
- **If it changes:** Moves `rules_version`. Adding `skill`/`ability` back re-injects the ~1,161 "degree of accuracy" false positives; dropping `knowledge` loses the JDFN blob degrees. Pinned by mutation in `test_bank_drift.py` / `test_bank_signals.py`: a JD whose only degree signal is in a `knowledge` qual yields None under `[education]`, and a `skill` qual saying "high degree of accuracy" yields an ordinal once `skill` is added back.

##### HR-154 — Which qualification kinds is a JD's EXPERIENCE bar read from, and in what fallback order?

- **We ship:** `experience`, `knowledge`
- **Configured in:** `comparison.yaml` → `comparison.experience_source_kinds`
- **Where the default came from:** we chose it
- **Why it matters:** The adapter reads the years bar from these kinds IN ORDER — the first that yields any count wins. `experience` quals are authoritative; `knowledge` is the JDFN fallback, because JDFN spells the years inside the same knowledge blob that carries the degree ("...and five years of related experience"). Order is policy, not cosmetic: a JD stating "2 years" under experience and "10 years" inside a knowledge blob reads as 2, not 10 (fallback, not union). Held as DATA so this matches its siblings HR-149 (skills) / HR-153 (education) rather than being a bare literal tuple in signals.py — the standing rule is that every non-trivial signal-source decision is on the surface.
- **If it changes:** Moves `rules_version`. `[experience]` alone would miss every JDFN JD whose bar lives only in the knowledge blob; reordering to `[knowledge, experience]` would let a blob count override an explicit experience qual. Pinned by mutation in `test_bank_signals.py` (a knowledge-only JD yields its blob years; emptying the fallback loses them).

##### HR-155 — Which title seniority bands are "too far apart to be the same role", and where does each title family sit on that band ladder?

- **We ship:** `assistant` → 0; `associate` → 1; `chief` → 5; `director` → 4; `lead` → 2; `manager` → 3; `vp` → 6
- **Configured in:** `comparison.yaml` → `comparison.family_band_ladder`
- **Where the default came from:** we chose it
- **Why it matters:** This is the HARD constraint on role-equivalence: a pair whose title families sit more than `max_band_gap` (HR-156) bands apart is NEVER role-equivalent, whatever the blended score. The bands are the reverse-index of the HR-059 seniority ladder (`titles.yaml :: families`), highest first. ⚠ PARTIAL BY DESIGN: `unmapped` carries NO band (the loader FORBIDS giving it one), and MEASURED 70% of archive titles are `unmapped` — the HR-059 ladder classifies only ~30% — so the veto fires ONLY when BOTH sides map. On that 30% it cleanly stops director<->assistant merges; the threshold (HR-158) does the rest. Note the ladder itself is inherited the earlier build calibration nobody at SFU has ratified (HR-059), so this band map inherits that caveat: it is a defensible ordering, not an SFU standard.
- **If it changes:** Moves `rules_version`. Collapsing all families to one band disables the veto; giving adjacent families the same band widens what counts as "same band". Pinned by mutation in `test_dedup_role_pure.py` (a director<->assistant pair is dropped pre-scoring even at blended 1.0; setting `max_band_gap` high lets it survive) and by the loader refusing to load an `unmapped` band.

##### HR-156 — How many seniority bands apart may two titles be and still be considered the same role?

- **We ship:** `1`
- **Configured in:** `comparison.yaml` → `comparison.max_band_gap`
- **Where the default came from:** we chose it
- **Why it matters:** The conflict veto (HR-155) fires when the two families' bands differ by MORE than this. 1 keeps adjacent rungs admissible (a Manager and a Lead can still be scored as the same role) while vetoing a two-rung gap (Director vs Lead) and anything wider (Director vs Assistant). It only bites on the ~30% of pairs where BOTH titles map to a band.
- **If it changes:** Moves `rules_version`. 0 would require the SAME band exactly; a large value disables the veto entirely (everything is "close enough"). Pinned by mutation in `test_dedup_role_pure.py`.

##### HR-157 — Should two JDs from DIFFERENT employee groups (e.g. APSA vs CUPE) be barred from being the same role?

- **We ship:** `true`
- **Configured in:** `comparison.yaml` → `comparison.group_conflict_veto`
- **Where the default came from:** we chose it
- **Why it matters:** A SOFT veto: when `true`, a pair whose two `employee_group`s are BOTH known and DIFFER is dropped before scoring — an APSA role and a CUPE role are governed by different agreements and instruments and are not the same position. It vetoes ONLY when both sides state a group; an unknown group is NOT a conflict (a null never vetoes), so a JD whose group could not be read is still eligible.
- **If it changes:** Moves `rules_version`. `false` lets cross-group pairs through to scoring. Pinned by mutation in `test_dedup_role_pure.py` (an apsa<->cupe pair is dropped, but an apsa<->null pair is never dropped; turning the veto off lets the apsa<->cupe pair survive).

##### HR-163 — How many seniority bands may a role cluster's members span before it is flagged for HR review?

- **We ship:** `1`
- **Configured in:** `comparison.yaml` → `comparison.cluster_max_band_spread`
- **Where the default came from:** we chose it
- **Why it matters:** The cohesion cap on seniority: a cluster whose MAPPED members (the ~30% on the HR-059 family band ladder) span more than this many bands is FLAGGED (never split) as possibly welding a director to an assistant. Set to `max_band_gap` (HR-156) by intent — the same "how far apart is too far" call, applied to the whole cluster rather than a single edge. ⚠ NEAR-INERT on this corpus: 70% of titles are `unmapped` (no band), so the check bites only where both a spread and a mapping exist; the ROLE gate and the size cap do the real work. A cheap correctness backstop, honestly weak.
- **If it changes:** Moves `rules_version`. Report-only — it sets a `constraint_violations` flag and the report's sort order, never the cluster membership. Pinned by mutation in the pure cohesion-cap test (a band-0/1/2 chain flags `band_spread` at 1 but not when raised).

##### HR-164 — Should a role cluster that mixes more than one known employee group (e.g. APSA + CUPE) be flagged for HR review?

- **We ship:** `true`
- **Configured in:** `comparison.yaml` → `comparison.cluster_group_homogeneous`
- **Where the default came from:** we chose it
- **Why it matters:** The cohesion cap on employee group: when `true`, a cluster spanning more than one KNOWN `employee_group` is FLAGGED (never split). An unknown group is never a mix (a null never flags). ⚠ NEAR-INERT: `employee_group` is non-null on only 36% of JDs, so most clusters cannot trip this at all — it catches the clear APSA<->CUPE case a null-group JD bridged, and nothing more. The ROLE gate + the human eyeball carry the cohesion argument; this is a backstop.
- **If it changes:** Moves `rules_version`. Report-only (a flag + sort order, not membership). Pinned by mutation in the pure cohesion-cap test (a null-group-bridged APSA+CUPE cluster flags `group_mix` when `true`, and does not when `false`).

##### HR-165 — Above how many members is a role cluster flagged as oversize (too big for one canonical JD without HR eyes)?

- **We ship:** `50`
- **Configured in:** `comparison.yaml` → `comparison.cluster_max_size`
- **Where the default came from:** we chose it
- **Why it matters:** The cohesion cap on size: a cluster with more than this many members is FLAGGED (never split). MEASURED at gate 0.75 the clusters with >50 members are [132, 108, 74, 57, 52] — exactly the ones an HR reviewer must eyeball before they become a single canonical role. A flag, not a split: a report surfaces them; it does not silently break a real role apart on a member count.
- **If it changes:** Moves `rules_version`. Report-only. Lower it and more clusters carry the `oversize` flag (more HR review); raise it and the biggest clusters pass unremarked. Pinned by mutation in the pure cohesion-cap test.

##### HR-166 — How does a role cluster pick the member that every other member's drift is measured against (and that the report names)?

- **We ship:** `max_parse_confidence`
- **Configured in:** `comparison.yaml` → `comparison.cluster_representative_policy`
- **Where the default came from:** we chose it
- **Why it matters:** The cluster's drift/report anchor. `max_parse_confidence` picks the best-parsed member (tie-break: the `order_key` archive order, deterministic), so the within-cluster drift roll-up compares every member to the most reliably-read JD rather than an arbitrary one. A closed set (like `cluster_algo`, HR-093): a data-only switch to an unimplemented policy fails to LOAD rather than stamping a report with an anchor the runner never used.
- **If it changes:** Moves `rules_version`. Report-only — it changes which member is the drift baseline and the `representative_filename` column, never the cluster membership. Pinned by the pure representative test (highest parse_confidence wins; ties break on `order_key`).

##### HR-167 — How should the harmonization engine choose the canonical TITLE for a role cluster's merged draft?

- **We ship:** `modal_normalized`
- **Configured in:** `harmonization.yaml` → `harmonization.title_policy`
- **Where the default came from:** we chose it
- **Why it matters:** The draft's title is descriptive, not authoritative (a human approves it later). `modal_normalized` groups members by their `normalize_title` stem, takes the most-populous group (the role the cluster mostly is), and picks the representative raw title by SHORTEST-then-lexicographic — a deterministic tie-break so the same member SET yields a byte-identical draft in any order. It does NOT rewrite the title (that is 4.2). `first_raw` is the trivial alternative (lexicographically-first raw title, modality ignored). MEASURED (1,801 JDFN clusters): the modal role DOMINATES — 72% (1,297) carry a single distinct normalized title, and the modal-group fraction spikes at 0.9–1.0 (1,308 clusters), so representative-of-modal reflects what the cluster mostly is. Kept.
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed). Pure, report-only — it only changes the drafted title a human reviews. Pinned by mutation in the pure title-selection test (a cluster whose modal-group representative differs from the lexicographically-first raw title flips its drafted title when set to `first_raw`).

##### HR-168 — How should the engine pick which member's POSITION SUMMARY becomes the draft's summary (with no rewrite)?

- **We ship:** `within_target_then_central`
- **Configured in:** `harmonization.yaml` → `harmonization.summary_policy`
- **Where the default came from:** we chose it
- **Why it matters:** 4.1 is deterministic and LLM-free, so it SELECTS an existing member summary verbatim rather than composing one (rewrite is 4.2). `within_target_then_central` prefers a summary already inside SFU's published 100–150-word range (`thresholds.summary_min_words`/`_max_words` — one rulebook fact, one home), then the most-central (highest token-Jaccard to the others), falling back to most-central over all when none is in range. `most_central` drops the in-range preference. Choosing an in-range summary is what keeps the draft from tripping SUMMARY-LENGTH — the single biggest operative gate (HANDOFF: 134 of 187 current-practice blocks). MEASURED (1,798 multi-member JDFN clusters): an in-range (100–150w) summary exists in 731 clusters and is chosen every time one exists; 1,050 have a summary but none in range and fall back to most-central; the remaining ~17 carry no member summary at all. The in-range preference engages whenever it possibly can. Kept.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by mutation in the pure summary-selection test (a cluster whose most-central summary is OUT of range but has an in-range alternative picks the in-range one by default, and the out-of-range central one when set to `most_central`).

##### HR-169 — What should the engine do with members' ADDITIONAL CONTEXTUAL INFORMATION when merging a cluster?

- **We ship:** `drop`
- **Configured in:** `harmonization.yaml` → `harmonization.additional_context_policy`
- **Where the default came from:** we chose it
- **Why it matters:** Additional context is free-text and often position-specific (one incumbent's parking, one office's hours), so a union across members is noisy. `drop` omits it from the draft (the reviewer/LLM pass can add role-level context deliberately); `longest` carries the single longest member note verbatim. MEASURED (7,391 JDFN members across 1,801 clusters): only 44 members (0.6%) carry any additional_context, and just 12 clusters have more than one — so a union would be near-empty and noisy where present. `drop` justified; kept.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by mutation in the pure section-selection test (a cluster with per-member context yields no `additional_context` by default and the longest note when set to `longest`).

##### HR-170 — How should the engine set the boilerplate PRESENCE booleans (About SFU, territorial acknowledgement, employment equity) on the merged draft?

- **We ship:** `or_across_members`
- **Configured in:** `harmonization.yaml` → `harmonization.boilerplate_presence_policy`
- **Where the default came from:** we chose it
- **Why it matters:** The model carries these as presence BOOLEANS, not boilerplate TEXT (bank/render.py), so a draft asserting "present" still cannot render the mandated paragraphs — a re-parse trips SFU-COMP-ABOUT / the footer gates regardless. `or_across_members` asserts present iff ANY member had it — the honest reading. MEASURED (1,801 JDFN clusters): members frequently DISAGREE on presence — mixed in 106 (about_sfu) / 129 (employment_equity) / 179 (territorial) clusters — so the OR really engages, and asserting present iff any member carried it is the defensible reading of a merge. ⚠ This flips to `all_present` ONLY IF HR ratifies composer auto-insert of the footer (an HR-pending decision — see the HR-DECISION-MATRIX footer question); shipping `all_present` now would pre-empt that ruling and make the draft claim compliance it does not carry. Kept, pending HR's footer ruling.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by mutation in the draft-is-a-draft test (a cluster whose members all LACK the footer yields `territorial_acknowledgement_present=False` by default — so the draft honestly trips the footer gate — and True when set to `all_present`).

##### HR-172 — How many deduped duties may a merged draft carry before the extras are dropped and the draft is flagged for HR review?

- **We ship:** `12`
- **Configured in:** `harmonization.yaml` → `harmonization.max_duties`
- **Where the default came from:** we chose it
- **Why it matters:** Above this many deduped duties, the top-by-member-coverage duties are kept and the draft is FLAGGED `duties_over_max` (never a silent drop — HR eyeballs it). CALIBRATED (measured over 1,801 JDFN clusters): the deduped-duty count spikes at exactly 12 — 237 real clusters sit at the model's own `SFUJobDescription.duties` cap (`max_length=12`, parsed_jd.py) — and the provisional cap of 10 flagged 374 clusters (20.8%), 288 of which held 11–12 duties the model could have kept. Raised 10 → 12 so the flag fires only when the model cap forces a REAL drop (86 clusters, 4.8%): non-destructive, and the flag is now honest. SFU's Toolkit guidance is "3–5 major duties", but real clusters carry far more and dropping a real duty is destructive. Still `open` — the model's 12-duty ceiling is itself our_invention, not an SFU number.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by a BOUNDARY mutation in the duty-cap test: a cluster that dedups to exactly 12 distinct duties keeps all 12 and does NOT flag at the shipped 12, and drops to the top 11 with a `duties_over_max` flag when the cap is lowered to 11 — so reverting the YAML to 10 turns a behavioural test red even with the register silenced.

##### HR-173 — What fraction of a cluster's members must require a skill before it is treated as a CORE qualification (kept) rather than an incidental one (dropped)?

- **We ship:** `0.5`
- **Configured in:** `harmonization.yaml` → `harmonization.core_skill_min_fraction`
- **Where the default came from:** we chose it
- **Why it matters:** The KSA rebuild keeps a skill token's representative qualification iff at least this fraction of members require it (at/above, `>=`), and drops one-offs — SFU is minimum-not-desired, so an incidental skill is not carried as "desired". CALIBRATED (1,801 JDFN clusters): skill-frequency is bimodal — a spike at 0.9–1.0 (21,335 skill tokens required by ~all members) with a sparse middle — so 0.5 sits in the valley, robustly away from either mode. The `no_core_skills` rate is FLAT at 852–854 clusters across candidate fractions 0.3–0.7: it is dominated by the ~47% of clusters that carry no skill quals AT ALL (the keyword bag is empty — a known parser limitation), not by this fraction. Kept at 0.5 — robustly placed in the sparse middle; the binding constraint is skill-qual absence, not the threshold.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by a BOUNDARY mutation in the KSA test: a skill required by exactly 2 of 4 members (fraction 0.5) is CORE at the shipped 0.5 and DROPPED when the knob is raised to 0.6 (the surviving qualification disappears — red).

##### HR-181 — Should the anti-fabrication guard run at all on the rewrite output?

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.anti_fabrication_enabled`
- **Where the default came from:** we chose it
- **Why it matters:** THE core safety of 4.2a. The rewrite may rephrase the grounded draft but must not INTRODUCE skills/duties/qualifications the merge draft did not contain. With the guard ON, any output qualification whose skill/knowledge/ability content is not grounded in the draft's vocabulary is SCRUBBED (dropped, recorded), and a duty with no token overlap to any draft duty is FLAGGED (recorded, not dropped). `false` ships the model's output unscrubbed — the escape hatch, registered so flipping it can never be quiet. There is no reason to ship it off; it exists so a deliberate off-switch is a visible, ratifiable decision rather than a code edit. PROVISIONAL calibration of the thresholds below, but the guard itself should stay ON.
- **If it changes:** Does NOT move `rules_version`. Pinned BY MUTATION (acceptance #2): with the guard on, a fake LLM that injects a skill NOT in the merge draft has it scrubbed and absent from the returned draft; flip this to `false` (and update this entry so the drift alarm stays silent) and a BEHAVIOURAL assertion — the injected skill is gone — goes red.

##### HR-184 — Below what token-Jaccard with any draft duty should a rewritten duty be flagged for HR review?

- **We ship:** `0.2`
- **Configured in:** `rewrite.yaml` → `rewrite.duty_flag_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** A rewritten duty is FLAGGED (recorded in the anti-fabrication record, never dropped) when its best token-Jaccard against any draft duty falls below this — the signal that the model may have invented a duty rather than reworded one. Duties are flagged, not scrubbed, because a legitimate rewrite can rephrase heavily; the human reviewer (4.4) decides. Too high floods the reviewer; too low never catches an invented duty. 0.2 is a provisional low bar. NOT measured — calibrate at the 4.5 pilot.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the anti-fabrication test (a duty with no overlap to any draft duty is flagged at the shipped threshold; raising the knob flags a duty that shared some overlap, and disabling the guard clears the flags).

##### HR-189 — Should the anti-fabrication (verbatim-evidence) guard run at all on the audit findings?

- **We ship:** `true`
- **Configured in:** `quality.yaml` → `quality.anti_fabrication_enabled`
- **Where the default came from:** we chose it
- **Why it matters:** THE core safety of 4.2b. Every audit finding must cite a VERBATIM quote from the JD; with the guard ON, any finding whose `evidence` is not a casefold substring of the flattened JD (empty/None evidence included) is DROPPED and recorded in the audit's `dropped` list — so a model that fabricates a quote cannot inject an ungrounded issue. `false` keeps every finding unscrubbed — the escape hatch, registered so flipping it can never be quiet. There is no reason to ship it off; it exists so a deliberate off-switch is a visible, ratifiable decision rather than a code edit. The guard itself should stay ON.
- **If it changes:** Does NOT move `rules_version`. Pinned BY MUTATION (acceptance #2): with the guard on, a fake LLM finding whose evidence is NOT in the JD is dropped and absent from `issues`; flip this to `false` (and update this entry so the drift alarm stays silent) and a BEHAVIOURAL assertion — the fabricated finding is absent — goes red, because it now survives unscrubbed.

##### HR-195 — When the Builder warns an author that their new job description looks like roles SFU already has, how many of those existing roles should it list?

- **We ship:** `5`
- **Configured in:** `dedup.yaml` → `dedup.authoring_guard.max_matches`
- **Where the default came from:** we chose it
- **Why it matters:** This is how much advice the panel gives while someone is typing, and it is a judgement about attention, not a measurement. It is set to 5 because the useful signal is concentrated at the very top of the ranking: MEASURED over the live `jd_role_embeddings` index (1,797 role vectors), for the 790 roles that have a same-title sibling the sibling is in the top 5 for 76% of them and in the top 10 for 84% — so rows 6-10 add 8 points of recall and double the reading. A shorter list (3) is a stronger nudge and misses more real duplicates; a longer one (10) turns an advisory panel into a search results page the author will scroll past. The panel ALSO states one non-vector fact that carries no cutoff at all — how many existing roles already hold the exact same title, and across how many departments — and that sentence is unaffected by this number.
- **If it changes:** Does NOT move `rules_version` (dedup.yaml is unhashed); it does move `Dedup.stamp`. Purely how many rows the Builder's advisory panel shows — it cannot change a score, a grade, a gate, a dedup edge or a cluster, and nothing downstream reads it. Pinned by mutation (`test_composer_duplicates.py`: retune it to 2 and the guard returns 2 matches from a 6-neighbour result).

##### HR-200 — How many characters of a JD's Additional Contextual Information does the parser keep? For a CUPE/WJQ document this field holds the seven point-factor sections verbatim, so the answer decides how much of a CUPE job description the Bank retains at all.

- **We ship:** `16000`
- **Configured in:** `segmentation.yaml` → `segmentation.additional_context_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** It was 4,000, and not by decision — the parser reused `_MAX_SUMMARY`, the ceiling belonging to `position_summary`, a field with entirely different semantics. MEASURED consequence over the live archive: 81.4% of CUPE JDs (3,613 of 4,440) sat exactly at the cap, against 0% of APSA. Because the cut falls in document order it removed the TAIL of the WJQ instrument, so `continuing_education` — the last of the seven point-factor sections — survived in only 17.0% of documents. The code called this storage "verbatim — lossless" while doing it. FIXING IT RECOVERED THE SECTION: re-parsed at the new cap, `continuing_education` is present in 85.8% of CUPE JDs (was 17.0%) and `working_conditions` in 95.3% (was 79.0%). 16,000 is chosen against a WHOLE-CORPUS measurement, and the history is kept because it is a lesson about sampling: a 500-file random sample (149 WJQ documents with context) gave max 9,916, so 12,000 was picked for ~21% headroom — and re-parsing all 14,522 files then put TWO documents at exactly 12,000, whose true length is 13,379. The sample had UNDERSTATED the corpus maximum by 35%, while predicting the corpus MEAN within 2% (5,379 vs 5,271): a good estimator of the middle and a poor one of the tail, which is the part a cap has to clear. 16,000 gives ~20% headroom over the measured corpus maximum. It is filed `hr_informed` and not `hr_policy` deliberately: there is no policy choice here, only a question of fidelity — bigger is simply more faithful up to the point where a bound stops being a bound — but HR should know that CUPE job descriptions were previously being stored incomplete. It remains a real bound: an unbounded field is how one malformed document becomes a database problem.
- **If it changes:** Does NOT move `rules_version` (segmentation.yaml is unhashed) but moves `Segmentation.stamp`. Raising or lowering it changes what a parsed JD CONTAINS, so it requires a `parser_version` bump and a full re-parse of all 14,565 files shipped together — bumping without re-parsing leaves every layer querying a version with no rows, i.e. an apparently empty Bank (#101 precedent). It must also stay at or below `SFUJobDescription.additional_context`'s `max_length` ceiling (20,000): a configured cap above it turns a lossy parse into a ValidationError, i.e. a parse failure. Pinned by `test_wjq_context_not_truncated.py`.

##### HR-215 — When we offer a reviewer a ranked list of "roles that might belong to this job family", how far down the list should we go before stopping?

- **We ship:** `7`
- **Configured in:** `functional_families.yaml` → `functional_families.review_queue_min_score`
- **Where the default came from:** we chose it
- **Why it matters:** This decides the LENGTH OF A REVIEWER'S WORKLIST and nothing else. It is emphatically NOT a test of whether a role belongs to a family, and the measurement is the reason the distinction is written into the rulebook rather than left to good intentions. Scoring every role by how many distinct IT terms its duties contain, and checking the result against the 45 roles SFU's own ITP classification already calls IT: keeping 98% of them requires returning 1,141 roles, which is 46% of the entire archive, while trimming to a plausible-looking couple of hundred keeps only 48.9% of them. There is no cut point that is both accurate and complete. At the value shipped here the sweep would find just 17.8% of the known-IT roles — so if this number were ever used to decide family membership it would silently discard three of every four roles the university itself classifies as IT. It is used only to order and truncate a list a human then works through. 7 was chosen because it yields about 60 roles to review, which is one sitting's work, and because it contains every role in the measurement's top table.
- **If it changes:** Does NOT move `rules_version` (functional_families.yaml is unhashed) and does NOT change who is in any family — the membership resolver never reads this value. Lowering it gives a reviewer a longer worklist with more weak candidates; raising it gives a shorter one and risks never showing a genuine family member at all. Nothing published, scored, graded or approved moves either way.

##### HR-216 — Which of SFU's own job families should be treated as authoritative evidence that a role belongs to the Information Technology function?

- **We ship:** `ITP`
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.classification_families`
- **Where the default came from:** we chose it
- **Why it matters:** One of THREE signals that decide who is in the IT family — any one of them is enough. It defers to SFU rather than to us: ITP (Information Technology Professional) is the university's own job family, recorded in the source document filename. On its own it finds 45 roles. ⚠ It was ONCE the only membership signal, and that was a serious, measured failure: 9,481 of 14,565 documents (65%) carry no code in their filename at all, so a filename-only collection reported 45 IT roles where the archive holds roughly 211 — a third of the function, presented as the whole of it. The measurement also showed why duty TEXT cannot replace it. Nine IT roles — Business Analyst, Business Systems Analyst, Information Technology Business Analyst, Information Security Analyst and others — score 0 or 1 on the duty-term sweep, because an analyst writes about processes, requirements and stakeholders rather than about servers and operating systems. For those roles SFU's classification is the only thing that finds them at all. The evidence is therefore UNIONED, never intersected: requiring both signals would delete the analyst half of the IT function while looking more precise for doing it.
- **If it changes:** Does NOT move `rules_version`. Changes WHO IS IN the IT collection, which is what a stakeholder browsing "the IT roles" sees. It changes no JD's content, score, grade or approval state, and it can never publish anything. Emptying it would leave the family with only whatever a human has explicitly listed under HR-217.

##### HR-217 — Should a person be able to add a role to a job family by hand when our signals miss it, and which roles have been added that way?

- **We ship:** *(empty)*
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.include`
- **Where the default came from:** we chose it
- **Why it matters:** IT at SFU is not confined to the IT department. The measured evidence is direct: the strongest candidates outside the ITP family sit in Library Systems, Linguistics, Facilities Management, the Faculty of Science, Mechatronics, Computing Science, Earth Sciences, Beedie, Education and Health Sciences — and not one of them is in a central IT unit. No org chart gathers a function. This list is how a reviewer records the judgement that one of those roles is genuinely IT, and it is a list of decisions rather than a computation on purpose: the sweep can rank candidates but it was measured to be incapable of deciding them. It ships EMPTY because nobody has done the review yet, and pre-filling it from a score would be exactly the automatic assignment the measurement rules out.
- **If it changes:** Does NOT move `rules_version`. Adds named roles to what the IT collection shows. Nothing is scored, graded, approved or published as a result. An entry that names a cluster which no longer exists is inert rather than an error — the resolver reports the roles it can find.

##### HR-218 — Should a person be able to remove a role from a job family when our signals wrongly include it, and which roles have been removed that way?

- **We ship:** *(empty)*
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.exclude`
- **Where the default came from:** we chose it
- **Why it matters:** The counterpart to HR-217, and the reason a mis-sorted role is fixed by editing one line rather than by re-tuning a word list and re-running everything downstream. A recorded rejection is evidence in its own right: it tells the next person that a candidate was considered and declined, rather than never seen. The measurement produced a concrete example of what belongs here — a Research Technician in the Faculty of Arts and Social Sciences ranks as highly as genuine IT roles on duty text alone, and is very likely not IT. It ships EMPTY for the same reason as HR-217: the review has not happened.
- **If it changes:** Does NOT move `rules_version`. Removes named roles from what the IT collection shows, and takes precedence over every other signal including HR-216 — which is deliberate, so a human ruling always beats a rule. Nothing is scored, graded, approved, published or deleted; the role itself is untouched and stays in the library.

##### HR-219 — Which words in a job description's duties should make it rank higher on a reviewer's "might be IT" worklist?

- **We ship:** `network`, `servers?`, `hardware`, `software`, `troubleshooting`, `troubleshoot`, `operating systems?`, `architecture`, `identity management`, `application development`, `data centre`, `databases?`, `systems analyst`, `programming`, `programmer`, `cybersecurity`, `information security`, `help ?desk`, `workstations?`, `lan`, `wan`, `firewall`, `virtualization`, `api`, `sql`, `linux`, `unix`, `active directory`, `technical support`, `web application`, `middleware`, `information technology`, `computing`, `desktop`, `encryption`, `scripting`, `debugging`
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.duty_terms`
- **Where the default came from:** we chose it
- **Why it matters:** A word list like this is a HYPOTHESIS about what a job family looks like, and it will be shaped by whoever writes it. That is not a worry, it is a measured fact about this exact list, twice over. The first version encoded one person's mental model of IT as desktop support and missed 38 of the 45 roles SFU classifies as IT — every architect and engineer among them. This corrected version reaches 98% of them, but it nearly misses the opposite group: the ANALYSTS, who describe processes rather than technologies. Both failures were invisible until the list was checked against a known-good set of roles. That is why it is registered, why it can only ORDER a worklist rather than decide membership, and why any change to it must be re-checked against SFU's ITP roles rather than judged by reading it.
- **If it changes:** Does NOT move `rules_version` and does NOT change who is in any family. It reorders and lengthens or shortens a reviewer's worklist. One caution is technical and was learned the hard way: these terms are matched on WORD BOUNDARIES. Matched loosely as fragments, the three-letter term `lan` also matches "plan", "planning" and "Langara", and pulls in 1,568 of 2,493 roles — 63% of the corpus from a single term, which does not look absurd when you are already expecting IT to be bigger than the org chart suggests. A short term added here is safe only because of that boundary rule.

##### HR-220 — Which words in a job TITLE should make it rank higher on a reviewer's "might be IT" worklist?

- **We ship:** `systems analyst`, `network`, `computer`, `technical support`, `developer`, `information technology`, `programmer`, `web`
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.title_terms`
- **Where the default came from:** we chose it
- **Why it matters:** A MEMBERSHIP signal since 2026-08-28: a role whose title matches any term here is in the family. Reversed from "ordering only" after the filename-only design was measured blind to 65% of the archive — on its own, the title finds 149 IT roles the filename cannot see. Recall comes first because the two error types are not symmetric: a wrongly included role is rejected by a reviewer in seconds, while a missing role is invisible and surfaces as a credibility failure when a domain expert notices it. Precision is handled by curation — "Research Technician", the sweep's one measured false positive, is deliberately NOT in this list — and by the HR-218 exclusions, which remove a mistake with one line.
- **If it changes:** Does NOT move `rules_version`. DOES change who is in the family: adding a term adds every role whose title matches it, removing one hides those roles from the collection entirely. The word-boundary caution of HR-219 applies, and matters more here than there — a membership signal that substring-matched `lan` would not lengthen a worklist, it would wrongly admit hundreds of roles.

##### HR-222 — Should a job description sitting in one of a unit's departments be put in front of a reviewer as a possible member of that job family, even when its duties never mention the family's vocabulary?

- **We ship:** `Information Technology`, `Information Technology Services`, `Information Technology Services, SFU Vancouver Campus`, `IT Services`, `IT Services (ITS) – SFU Surrey Campus`, `IT Services - Infrastructure`, `IT Services Infrastructure Services`, `IT Services – Application Services`, `IT Services – Audio Visual`, `IT Services – CaRS Client Services Innovations`, `IT Services – High Performance Computing`, `IT Services, Application Services`, `IT Services, AV Services`, `IT Services, Client Services`, `IT Services, Learning and Community Systems`, `IT Services, Strategic Services`, `IT Client Services`, `IT Client Services – AV Services`, `IT Service Desk (11-8246)`, `Application Services, IT Services`, `Application Services, Information Technology Services`, `Business Solutions, IT Services`, `Client Services, IT Services`, `Learning and Community Systems, IT Services`, `Research Computing, IT Services`, `Science – IT Services`, `Enterprise Systems`, `Enterprise Systems - Application Services`, `ESPM Enterprise Systems`, `Academic Computing Services`, `Advanced Research Computing`, `Research Computing`, `Library Systems`
- **Configured in:** `functional_families.yaml` → `functional_families.information_technology.department_terms`
- **Where the default came from:** we chose it
- **Why it matters:** Without this list a whole population of real IT staff is invisible, and the measurement is blunt. Forty-seven job descriptions record an IT department but do not carry SFU's ITP classification, and forty-five of them appeared NOWHERE — not in the IT collection, and not even in the list of possible members a reviewer is offered. Among them are Systems Administrator, Senior Systems Engineer, PeopleSoft Developer, Research Computing Analyst and Audio-Visual and Computing Support Technician: roles nobody would accept as "not IT". They were missed because the only signal in use read the DUTIES, and these particular descriptions are written in language that scores too low to reach the list. This adds a second, independent way in. It matters most in the room: an IT director reviewing their own function and not finding their own staff concludes, reasonably, that the system does not have them.
- **If it changes:** Does NOT move `rules_version`. DOES decide membership since 2026-08-28: a role in any department listed here is in the family. Reversed from "candidates only" after the filename-only design was measured blind to 65% of the archive — the department finds 73 IT roles on its own, including the leadership and administrative roles no other signal can see. The precision worry that motivated "candidates only" is real and is handled by CURATION rather than demotion: the list is exact-match, "School of Computing Science" (an academic unit that looks identical to IT Services to any automatic matcher) is deliberately absent, and an HR-218 exclusion removes any mistake with one line. Adding a department here adds its roles to the collection; removing one makes them invisible.

##### HR-223 — When a job exists exactly once at SFU — no near-duplicate anywhere in the archive — should it become a role in the Bank, or produce nothing?

- **We ship:** `drop`
- **Configured in:** `comparison.yaml` → `comparison.singleton_role_policy`
- **Where the default came from:** we chose it
- **Why it matters:** Today it produces nothing, and NOBODY DECIDED THAT. `build_clusters` takes EDGES as its only input, so a document with no near-duplicate is never CONSIDERED — it is not rejected by any rule, it simply never enters clustering. The Bank's contract is "many documents become one role"; it has no answer for "one document is already the role". This is the only registered decision that changes the CEILING on what the Bank can ever publish, which is why it is registered before anything is built. MEASURED over all 14,522 current-version parses by `make singletons` (2026-08-29, `jd_segmenter_v7`; `docs/singletons/singleton-summary.json`): 1,222 documents carry no `dedup_edges` row at either end, and 1,204 of those are in no role — 18 reached one anyway, through the Builder, which mints roles from no source documents at all. Split so the could-not-evaluate bucket is VISIBLE rather than folded into an answer: **462 have a title appearing exactly once** in the archive (Manager, Health Data Research Network · Sexual Violence Prevention Educator · Director, 4D LABS · Coordinator, Web Content), **497 share a title with a document that DID reach a role** — a dedup recall miss (plan.md D3), not a unique job, since the role already exists — **163 share a title only with other orphans**, and **82 CANNOT BE JUDGED** because the parser recovered no usable title. The same split over the 10,808 documents that did reach a role is reported beside it as a CONTROL (484 / 9,311 / 0 / 1,013): the could-not-evaluate rate is 6.8% in the pool against 9.4% in the control, so the probe is measuring the archive rather than the parser. Separately, the clustering report calls 3,658 documents `singletons` (coverage 74.81%) — a DIFFERENT unit, counting every document that ends in a component of one, including those whose edges were vetoed. ⚠ **462 is an UPPER BOUND.** A 60-title sample read verbatim contains banner text (`ADMINIISTRATIVE AND PROFESSIONAL STAFF ASSOCIATION POSITION`), truncations (`Assistant to the Director, External Programs and`), a label bleed (`Accreditation Manager Position#: 00110757`) and one incumbent's name (`Leigh McGregor. Departmental Assistant`, plan.md P3c) — all counted as unique because they ARE unique strings. Only the definitional case is excluded (a title with no letter in it, e.g. `#01246`); the judgement calls are deliberately not made here, because a junk-title classifier invented on a 60-document sample is the failure mode this register exists to prevent.
- **If it changes:** NOT config only — this is the one entry here whose alternatives need code. `drop` is a closed set of one on purpose (the `cluster_algo` rule: a knob whose alternative is unimplemented is a provenance lie), so selecting another value fails at load until it is built. Enacting `mint_role` means relaxing TWO independent `ge=2` floors — `comparison.min_cluster_size` in the loader (HR-097) and `ClusterRecord.member_count` in `jd_bank.cluster.models` — and deciding what a "cluster" of one is called in a report whose whole vocabulary is redundancy; no approval gate reads cluster size, so a single-member role would be judged purely on its content. `queue_for_authoring` needs no clustering change at all: the Builder ALREADY mints roles with no source documents (`composer/persist.py` writes `source_document_ids=[]`, `origin: composed`, and one of the four currently PUBLISHED JDs is such a role), so this option routes the 462 to a human author instead of inventing a one-member cluster. ⚠ Whichever is chosen, `mint_role` applied to all 1,204 would also mint a role for each of the 497 recall misses — duplicating roles that already exist — so it should not be enacted before D3 is measured. ⚠ **The draft of this entry (2026-08-28) claimed the pool is qualification-poor — "mean 1.46 against 8.84" — and used it to discount the headline. RE-DERIVED, IT DOES NOT HOLD.** The same probe returns 8.89 for the in-role population, reproducing that half almost exactly, and **9.54 for the pool**: on this measure the one-of-a-kind documents are not poorer at all. The medians say why neither mean means much — **0.0 for the pool and 1.0 for the in-role population** — so over half of BOTH populations have no parsed qualifications and the means are driven by a minority with many. The qualification evidence therefore neither supports nor discounts the 462, and it must not be quoted as if it did.

##### HR-224 — A title often names the role and then whose office it sits in — "Executive Assistant to the Vice-President". Where does the ROLE stop and its CONTEXT begin?

- **We ship:** ` to `, ` office of `
- **Configured in:** `titles.yaml` → `titles.family_context_markers`
- **Where the default came from:** we chose it
- **Why it matters:** The seniority family was matched against the WHOLE title, so a title was classified by WHO SOMEONE WORKS FOR. 🔴 REPORTED 2026-08-28 (the clusters dashboard showed 136 VPs) and then MEASURED across all 14,522 parsed titles: 40 titles matched the `vp` keywords and NOT ONE WAS A VICE-PRESIDENT — every one was an assistant, secretary, manager or director working for one ("Executive Assistant to the Vice-President" ×8, "Manager, Office of the Vice-President, Academic", "Director, Office of the Vice-President, Research"). `vp` leads `family_match_order` (HR-060), so it beat `assistant` and `manager` outright. The same shape hit `director`: "Assistant to the Director of X" classified as a director. With these markers the family is read only from the text BEFORE the first one. MEASURED EFFECT: 88 of 14,522 documents (0.6%) change family — vp 40→0, director 1,249→1,225, assistant 1,225→1,268, unmapped 9,286→9,316; the commonest moves are director→assistant (24), vp→assistant (20), vp→manager (8). ⚠ vp→0 is the honest answer, not a broken filter: this archive is APSA/CUPE/APEX/Poly staff JDs and SFU's vice-presidents are executive appointments that are not in it. A test pins that a real "Vice-President, Research" STILL classifies as vp, so "classify nothing as vp" cannot pass.
- **If it changes:** Config only, and advisory — no gate reads the family; it shapes the clusters/dedup dashboards and the cohesion flags a reviewer sees. EMPTYING the list restores the old whole-title match exactly, which is the rollback. Adding a marker moves every title carrying it toward `unmapped` unless its role word comes first, so a marker that appears mid-role ("head of") would cut a real title short — the two shipped are both unambiguously relational. Deliberately scoped to the SENIORITY family and NOT to `function_keywords` (HR-063): the functional Application Table has the same theoretical exposure but no measured defect, and changing it would move a classification nobody has questioned. Measure before extending it there.

##### HR-239 — Where on the CUPE form does the export print the parts of a draft that the form has no field of its own for?

- **We ship:** `education` → education; `experience` → experience; `knowledge` → skills; `skill` → skills; `ability` → requirements; `security` → requirements
- **Configured in:** `cupe_form.yaml` → `cupe_form.qualification_blocks`
- **Where the default came from:** we chose it
- **Why it matters:** The Bank's model is the APSA template's shape, and HR's CUPE form is a different one, so some placements are ours. Qualifications — knowledge and skill print under "Occupational Skills" (HR's Dec-2024 sample puts knowledge-type lines there); ability and security under "Occupational Requirement(s)", which mirrors the parser (`wjq.qualification_cues` reads that block back as ability) so an export round-trips its kinds. ⚠ The model's `ability` is not HR's distinction: the rewrite pass files "Ability to exercise mature judgment" as an ability, which HR would put under Occupational Skills. ✅ Owner ruling 2026-10-19 (plan Q9, option C), applied in J2 and RECORDED here rather than ratified — it is the project owner's product call, not an HR signature, so this entry stays open: a CUPE draft COLLECTS ONE "Occupational Skills" list, with optional "Knowledge of / Ability to" lead phrases (HR-251), and a separate Occupational Requirement(s) box. So a draft authored on the J2 Builder has no K/S/A for this table to place: its Occupational Skills are all `skill` lines (printed under Occupational Skills) and its requirements are stored on the CUPE form block (`wjq_form.occupational_requirements`) and printed under Occupational Requirement(s). The table below still governs content the Builder did not author — the 627 CUPE roles harmonized from the archive and any draft written before J2 — and is unchanged, because for those `ability` is mostly where the PARSER read the Occupational Requirement(s) block. ✅ Second owner ruling 2026-10-19, "Abilities → Requirements", recorded the same way (open, not ratified): when such a role is loaded or cloned into the Builder, its `ability` lines go to the Occupational Requirement(s) box — consistent with this table, so a clone prints them where the role's own export does — and only its knowledge + skill lines fold into the one Occupational Skills list (HR-251, HR-253). In code, no data migration. Also decided here (trivial exemptions point at this entry): the Relationships section's supervisory scope prints under DIRECTION EXERCISED; problem-solving / decision-making prose (empty on every live CUPE role) under LEVEL OF INDEPENDENCE; each duty's how/why clauses print inside its duty sentence, as HR's form asks ("what + how + why"). ✅ Since J2 an AUTHORED draft keeps its major/minor split (minor functions print under MINOR FUNCTIONS), its ticked levels (HR-250) and its table rows. A role PARSED from the archive carries none of that — the parser merges sections 3 and 4 and stores 5-12 as text — so for it every duty still prints under MAJOR FUNCTIONS, every option prints UNTICKED and the duration, frequency and hours cells print BLANK: a split or a tick there would be a guess. The free text itself is printed inside its section, minus the form's own instruction / prompt sentences (archive-parsed roles store them flattened into the section), but WITH its options and column headings: an archive form types its tick beside an option ("_X An equivalent combination …"), and that tick is the only record of the choice. Text that cannot be split honestly (an authored "impact of errors" with no Common/Uncommon prompts) is printed under the first prompt.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Moving a kind to another block moves where HR reads it and what kind it re-parses as; leaving a kind out is refused at load (`CupeForm._tables_are_complete`), because an unmapped kind would be silently left off the export. Pinned by the round-trip oracle (`tests/export_roundtrip.py`).

##### HR-240 — Should the CUPE export ever print a classification or grade — in HR's "FOR USE BY HUMAN RESOURCES" box, or as the "Current Position Classification"?

- **We ship:** `Classification & Grade Approved:`, `Effective Date:`, `Approved by:`, `Next Review:`
- **Configured in:** `cupe_form.yaml` → `cupe_form.hr_box_labels`
- **Where the default came from:** we chose it
- **Why it matters:** The export prints HR's box with these four labels and ALWAYS leaves their values blank, and does not print the draft's grade anywhere else either. The box is "FOR USE BY HUMAN RESOURCES" (S13; the CUPE writing guide: "a staff member of the human resources department will indicate approval"); pre-filling it would assert an HR approval that has not happened (non-negotiable #1). The draft's grade is not a safe "Current Position Classification" either: for a role harmonized from many archive files it is a cluster-level value, and the Builder currently asks the AUTHOR for "the approved classification and grade" — the inversion the gap analysis flags (§2a item 1h). Consequence, stated plainly: an exported CUPE draft re-ingested by the Bank comes back with no grade. ✅ J2 (2026-10-19) removed that inversion: the CUPE Builder no longer asks the author for "the approved classification and grade" at all. It asks for the position's CURRENT classification, the evaluating supervisor's title, the date completed and who completed Part 1 (employee or evaluating supervisor) — the left half of section 1 — and prints those; HR's box stays blank whatever the author typed. A pre-J2 answer set's `grade` is read as that current classification (the author's own typed value, shown for editing). Cloning a role does NOT copy its grade into the current classification: a harmonized role's grade is a cluster-level value, not this position's.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Printing a grade into HR's box is a non-negotiable-#1 question, not a formatting one — it needs HR's ruling, not a config edit. Pinned by `test_the_hr_box_and_the_sign_off_lines_are_blank` and `test_the_hr_box_stays_blank_even_with_a_current_classification`.

##### HR-246 — How many major functions (section 3) and minor functions (section 4) may a CUPE job description list in the Builder?

- **We ship:** `major_functions` → 12; `minor_functions` → 12
- **Configured in:** `cupe_form.yaml` → `cupe_form.function_limits`
- **Where the default came from:** we chose it
- **Why it matters:** Until J2 the Builder MERGED majors and minors into one list and CUT it at twelve, silently (`wjq_assemble.py`), because the model holds twelve duties. HR's own Dec-2024 pre-classified sample (fixtures/hr/cupe/, S20) has 11 major + 3 minor = 14 functions, so it lost its last two minor functions — including the catch-all the writing guide asks for (S14 p.3: "Performs other duties and responsibilities consistent with the job description and classification on request."; the sample words it "Performs other related duties and responsibilities …"). J2 keeps the two sections apart (minor functions are stored on their own, not in `duties`) and replaces the cut with a VISIBLE limit: over it, the author is told the count, the limit and this entry, and nothing is removed. The numbers are ours — HR's current template (S13, rev. 2026-05-12) has no numbered slots at all (two blank paragraphs under section 3, eleven under section 4); twelve majors is the WJQ's historical slot count (HR-202). The parser limit J2 recorded here — the WJQ parser read at most TWELVE functions back, so an export with more re-ingested short — was lifted by parser v9 (`segmentation.wjq_duty_max_count`, HR-263, 120): HR's 14-function sample now round-trips whole.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION` (cupe_form.yaml is unhashed). A lower limit refuses, with this id, a draft that already holds more — it never trims it. The major limit may not exceed the model's duty ceiling (150 since parser v9; it was 12) and the minor limit not its twenty (refused at load, `CupeForm._builder_structure_is_sound`). Pinned by `test_over_the_limit_the_author_is_told_and_nothing_is_cut` and the UI twin `test_over_the_limit_the_author_is_told_and_every_row_is_kept`.

##### HR-250 — How does the CUPE export show a level the author ticked in sections 5, 6, 7 and 12 (and the "completed by" and equivalency choices)?

- **We ship:** `☒`
- **Configured in:** `cupe_form.yaml` → `cupe_form.checkbox_ticked_glyph`
- **Where the default came from:** we chose it
- **Why it matters:** HR's form uses Word check-box form fields; the export writes a glyph instead — `☐` for an option not chosen (HR-238) and this one for a chosen one — so the document reads correctly in any viewer and the Bank's own parser keeps the tick in the section's text when the export is read back (a form field's state is invisible to antiword, which is why archive forms carry no readable tick). Only an AUTHORED draft has a stored choice; a role parsed from the archive still prints every option unticked (HR-239), because ticking one would be a guess.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Changes only how a tick looks. Pinned by `test_the_export_ticks_only_the_chosen_levels` and the round-trip oracle (`tests/export_roundtrip.py`), which looks for this glyph beside each chosen level after re-parse.

##### HR-251 — On a CUPE draft, which lead phrases may the author pick for an Occupational Skills line — and where do an older draft's knowledge / skill / ability lines go when it is loaded or cloned into the Builder?

- **We ship:** `knowledge` → Knowledge of; `ability` → Ability to
- **Configured in:** `cupe_form.yaml` → `cupe_form.occupational_skills_helpers`
- **Where the default came from:** we chose it
- **Why it matters:** Two owner rulings, both 2026-10-19, RECORDED here rather than ratified — they are the project owner's product calls, not an HR signature, so this entry stays open. (1) Plan Q9, option C: a CUPE draft collects ONE "Occupational Skills" list, as HR's form and its Dec-2024 sample have, with optional "knowledge of / ability to" phrase helpers inside it, plus a separate Occupational Requirement(s) box. The Builder had asked CUPE authors for knowledge, skills and abilities with the APSA Toolkit's modifiers — concepts HR's CUPE form does not have. The two phrases are the owner's. (2) "Abilities → Requirements" (after review): when a role with no CUPE form block — a role harmonized from the archive, or a draft written before J2 — is cloned or its old answers are loaded, its `ability` lines go to Occupational Requirement(s), and only its knowledge + skill lines to the one Occupational Skills list. That is where the PARSER read them (it files the Occupational Requirement(s) block as `ability`) and where the same role's export prints them today (HR-239), so a clone no longer moves them. A knowledge line gets "Knowledge of" in front only when it is a bare topic — never when it already reads as a phrase (HR-253) or carries a Toolkit modifier, which is kept as text (the J1 export's rule); this replaced the first J2 fold, which also put "Ability to" in front of ability lines and so produced "Ability to Excellent interpersonal…". MEASURED 2026-10-19 over the 627 current CUPE roles: 1,285 knowledge, 3,093 skill and 3,552 ability lines; at most 20 ability lines on any one role (the requirements box holds 20) and at most 38 knowledge + skill lines (the draft holds 40 qualification lines). ⚖ Not every ability line is a requirement by HR's definition — 2,925 of them start "Ability…" and many read as skills ("Ability to follow oral and written instructions"); they now land in the requirements box on clone, visible and editable, which is the owner's call, not a keyword guess. Done in code, no data migration: nothing stored is rewritten.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. A phrase removed here makes an answer that uses it refuse to assemble (visibly, with this id); renaming one changes the text a folded legacy knowledge line gets on its next clone. Pinned by `test_a_parsed_roles_abilities_clone_into_occupational_requirements`, `test_no_lead_phrase_goes_in_front_of_a_line_that_is_already_a_phrase` and `test_a_helper_that_is_not_hrs_phrase_is_refused`; live by `test_a_live_cupe_role_clones_into_the_j2_form_and_exports_whole`.

##### HR-253 — When an older CUPE draft's knowledge line folds into the one Occupational Skills list, which lines already read as a phrase and so get no "Knowledge of" in front?

- **We ship:** `(?i)\b(?:knowledge|proficien|familiar|understand|skill|experience|abilit|able|competen|expert|aware|capab|complet|valid|course|train|certif|formal|fluen|good|excellent|basic|intermediate|advanced|working|thorough|strong|some|general|comprehensive|demonstrat|extensive|beginner|current|sound|solid)`
- **Configured in:** `cupe_form.yaml` → `cupe_form.occupational_skills_full_phrase_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Review 2026-10-19 found the J2 fold making sentences nobody wrote ("Ability to Excellent interpersonal…"). A knowledge line now gets the owner's "Knowledge of" only when it is a bare topic ("Health terminology"); a line containing one of these word-starts already reads as a phrase ("Good knowledge of …", "Proficiency with …", "Functional fluency in …") and is left exactly as written. MEASURED 2026-10-19 over the 627 live CUPE roles: 1,269 of the 1,285 knowledge lines match and are left alone; the 16 that do not are bare topics ("Standard office practices and record-keeping procedures", "University regulations, policies and procedures") that read correctly with the phrase. The author sees, and can change, the result in the Builder before anything is saved.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION` (cupe_form.yaml is unhashed). Changes only which folded knowledge lines a clone puts "Knowledge of" in front of; nothing stored is rewritten. Pinned by `test_no_lead_phrase_goes_in_front_of_a_line_that_is_already_a_phrase`.

##### HR-256 — Should the APSA/APEX/Poly export print a heading above the territorial acknowledgement and Employment Equity statement, when HR's 2024 template prints them with no heading at all?

- **We ship:** `TERRITORIAL ACKNOWLEDGEMENT AND EDI COMMITMENT`
- **Configured in:** `apsa_form.yaml` → `apsa_form.footer_heading`
- **Where the default came from:** we chose it
- **Why it matters:** HR's template (APSA_APEX_POLY_JD Template_20240530.docx) prints the two statements between QUALIFICATIONS and ADDITIONAL CONTEXTUAL INFORMATION with no heading. The heading is OURS, and it is there for the Bank, not for the reader. Without one, the Bank's own parser files the footer into the Qualifications section, and an exported JD re-ingested by the Bank comes back with its last qualification carrying the territorial acknowledgement glued to its end. Before J4 the export printed a heading too ("Territorial Acknowledgement & Employment Equity"), but one the parser did not know, so it did not help. The heading printed now is the one the parser reads as the footer (`CANONICAL_HEADING[FOOTER]`); the export also moved the footer to where the template puts it (after Qualifications, before Additional Contextual Information).
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`; changes only the exported `.docx`. Any value must be a heading the parser files under the footer (`test_the_footer_heading_is_one_the_parser_knows`), so "no heading, exactly like the template" is not a config edit: it needs either a parser change (hashed heading vocabulary, PARSER_VERSION bump, archive re-parse) or accepting that a re-ingested export loses its last qualification's boundary.

##### HR-258 — Is the identification table the APSA/APEX/Poly export prints in its page header a faithful copy of HR's 2024 template — and is printing the supervisor's title and position # there, which the template does not ask for, acceptable?

- **We ship:** `title` → Position Title:; `position_number` → Position #:; `employee_group` → Employee Group:; `initial_effective_date` → Initial Effective Date:; `latest_revision_date` → Latest Revision Date:; `supervisor_title` → Supervisor's Title:; `supervisor_position_number` → Supervisor's Position #:
- **Configured in:** `apsa_form.yaml` → `apsa_form.id_labels`
- **Where the default came from:** we chose it
- **Why it matters:** The first five labels are HR's, transcribed verbatim from APSA_APEX_POLY_JD Template_20240530.docx — but NOT all from the same place: the template puts the banner, Position Title, Position # and Employee Group in its FIRST-PAGE header only (later pages repeat just "Position #:" and the page number), and the two dates in its page FOOTER. The export prints all five rows in one header on every page; that placement is ours (re-verified 2026-10-19 by the J4 review). The two dates are not in the Bank's model, so they print BLANK — never guessed. Before J4 the export printed only the title, and no position #. The supervisor rows are OURS: the 2024 template has no supervisor field, but the Toolkit asks for the supervisor's title when writing a new JD and the JAQ asks for the "Position # of Supervisor", so the Builder now collects both and the export prints them after the template's own rows. Title, position # and employee group are spellings the Bank's own parser reads back, so an exported JD re-ingested by the Bank keeps them; the supervisor labels are chosen so the parser does NOT read them as the position's own title or number. Department is not printed: the 2024 template has no department row.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Re-spelling title, position # or employee group is only safe as a spelling the parser's label regexes match (`test_the_modelled_id_labels_are_ones_the_parser_reads`); otherwise a re-ingested export loses the field. A row cannot be removed: every model field the header prints must have a label (`ApsaForm._labels_are_complete`).

##### HR-259 — May the APSA/APEX/Poly export type its bullets as characters (so the Bank can read its own export back) instead of using Word's list formatting as HR's template does?

- **We ship:** `•`
- **Configured in:** `apsa_form.yaml` → `apsa_form.bullet_glyph`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-10-19: 1,798 of 1,876 current non-CUPE roles exported and re-read by the Bank came back with a different duty count — usually 5 exported, 1 re-read. The export used Word's "List Bullet" style, and a Word list bullet is formatting: it never reaches the text the parser reads, so every duty ran into one. The archive has the same problem in reverse (measured read-only over all 9,947 archive .docx: of the 5,114 JDFN files whose duties are Word-formatted lists, 48.4% parse as ONE duty), so the parser, not the archive, is the reader that cannot see Word bullets — fixing that is a parser change, not made here. The export now types this mark, a tab and a hanging indent before every duty, decision, problem, contact and qualification: it looks like a bullet, and it IS one to the parser. The template's "How and why" sub-bullets stay Word sub-bullets on purpose, so they re-read as part of their duty. The trade-off HR should know: editing the exported file in Word, a new line after an item does not continue the list automatically.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`; changes only the exported `.docx`. The mark must be one the parser reads as a bullet (`test_the_bullet_glyph_is_one_the_parser_reads`); a mark it does not read brings the merged-duties defect straight back, and the live smoke (`test_every_live_apsa_role_exports_and_rereads_its_duties`) goes red.

##### HR-261 — How many characters of ONE duty statement does the parser keep when it reads an archive job description? Anything longer is cut off.

- **We ship:** `1200`
- **Configured in:** `segmentation.yaml` → `segmentation.duty_statement_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** It was 400, a code constant nobody registered, inherited with the data model. MEASURED at parser v8 over all 14,522 parsed documents: 25,095 of 96,784 duty statements (26%) sat at EXACTLY 400 characters — APSA 47%, APEX 50%, CUPE 15%, ungrouped 29% — and every one of the 4,068 one-duty non-CUPE parses was at the cap. Most of that was a second defect (Word list items fused into one run-on, fixed in the same parser bump); with lists read as items, MEASURED on a copy of the Bank re-parsed at v9 with the cap lifted to 4,000, real duty statements run p50 130 · p90 245 · p99 618 characters on the APSA/APEX form and p50 179 · p90 400 · p99 754 on the CUPE form. 1,200 is about 1.6x the CUPE p99. ABOVE it the population is a different thing — roughly one statement per document, a whole duty section with no bullets that the parser cannot split (the older questionnaire's instruction text plus every duty, in one paragraph). At 1,200, 4,504 statements (as shipped, grouped; 4,498 in 3,381 documents read flat) are still cut: that is the residual run-on defect, recorded in docs/plans/PARSER-V9-LISTS-AND-CAPS.md, and no cap value fixes it — a bigger cap only stores a longer run-on. Filed `hr_informed`: this is fidelity, not policy, but HR should know a quarter of stored duty text was being cut.
- **If it changes:** Does NOT move `rules_version` (segmentation.yaml is unhashed) but moves `Segmentation.stamp`, and changes what a parsed JD CONTAINS — so it requires a `PARSER_VERSION` bump and a full archive re-parse shipped together (#101 precedent), then `make embed` (the document/duty vectors change) and a producer pass for the drafts whose sources changed. Must stay at or below `SFUDuty.statement`'s `max_length` (4,000) — the loader refuses a larger value, because over the ceiling a long duty is a parse FAILURE, not a trim. Shared by the APSA/APEX/POLY and CUPE readers. Pinned by `test_parser_v9_lists_and_caps.py`.

##### HR-262 — How many duties does the parser keep from one APSA/APEX/POLY (or unrecognised) archive job description? Duties past this number are dropped.

- **We ship:** `120`
- **Configured in:** `segmentation.yaml` → `segmentation.duty_max_count`
- **Where the default came from:** we chose it
- **Why it matters:** It was 12, a code constant shared with the CUPE reader. Once Word list items are read as items (parser v9), MEASURED on a v9 re-parse of a copy of the Bank with the cap lifted to 150: read FLAT (every sub-bullet a duty), APSA/APEX/POLY documents carry p50 20 · p90 34 · p99 46 duties, max 82 (ungrouped documents max 93), and at 12 9,813 documents would have been cut. As SHIPPED, the "… by:" headline groups its sub-bullets into `how_why` (HR-264, owner ruling 2026-10-20), so the counts are lower — p50 / p99 APSA 4 / 25, APEX 3 / 11, POLY 5 / 82, ungrouped 5 / 49 — but a list with no headline above it still yields one duty per item, and 1,471 non-CUPE documents still carry 13 or more (docs/plans/PARSER-V9-LISTS-AND-CAPS.md §4.1). 120 is ~30% over the flat corpus maximum (93), the same headroom rule HR-200 uses, and cuts NO document today. This is what a PARSED SOURCE may carry, not what a draft may: a canonical draft is still held to `harmonization.max_duties` (HR-172), and the validator still marks a JDFN JD down above `thresholds.duties_max` (HR-022) — neither is changed here.
- **If it changes:** Same as HR-261: unhashed, moves `Segmentation.stamp`, needs a `PARSER_VERSION` bump + full re-parse + `make embed`. Must stay at or below `SFUJobDescription.duties`' `max_length` (150; loader-enforced). Lowering it below the corpus maximum silently drops the TAIL of long duty lists — the defect this entry exists to stop.

##### HR-263 — How many functions does the parser keep from one CUPE questionnaire (major functions first, then minor)? Functions past this number are dropped.

- **We ship:** `120`
- **Configured in:** `segmentation.yaml` → `segmentation.wjq_duty_max_count`
- **Where the default came from:** we chose it
- **Why it matters:** It was 12, majors first — so every minor function of a full questionnaire was lost, and the "77.4% of CUPE JDs carry exactly twelve duties" that HR-202 cites was this cap, not the documents. HR's own Dec-2024 CUPE sample carries 14 functions, and the Builder now writes up to 24 (12 major + 12 minor, HR-246). MEASURED on a v9 re-parse of a copy of the Bank with the cap lifted to 150: CUPE documents carry p50 24 · p90 42 · p99 63 functions, max 92 (continuation pages of the form; read and confirmed on the 103-function maximum of an earlier run). 120 is ~30% over the measured maximum and cuts no document today.
- **If it changes:** Same as HR-261/262. Read by the WJQ parser only — the CUPE Builder keeps majors and minors apart under its own visible limits (`cupe_form.function_limits`, HR-246, J2), which must stay at or under this so an export re-reads whole. ⚠ Interacts with HR-202: `thresholds.wjq.duties_max` is 12 (advisory, not blocking), so a re-parsed CUPE source with more than 12 functions now draws `SFU-STRUCT-DUTIES-TOO-MANY` where at v8 the cap made that impossible (HR-202's impact text is updated to say so).

##### HR-264 — Which line in a job description's duties is a DUTY HEADLINE — the template's "ACTION VERB … WHAT by:" — so that the bullet points under it are read as that duty's "how and why", not as duties of their own?

- **We ship:** `(?i)\bby\s*:\s*$`
- **Configured in:** `segmentation.yaml` → `segmentation.duty_headline_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Owner ruling 2026-10-20: a "… by:" headline IS the duty and its sub-bullets are its how/why. Until parser v9 every duty line ending in ":" was DROPPED — MEASURED over the archive, 18,583 such lines in 5,365 APSA/APEX/POLY documents, 17,209 (92.6%) of them ending "by:" — and once Word lists were read (v9) each sub-bullet became a duty of its own, so a document following the template drew `SFU-STRUCT-DUTIES-TOO-MANY`. Only "by:" is matched, deliberately: the other 7% are mostly intro lines ("Duties include:", and 200 copies of the old questionnaire's instruction "Starting with those you consider…"), and grouping every duty under one of those would collapse a whole section into one duty (such an intro is now KEPT as a line of its own instead of dropped, so no words are lost). A list with no headline above it stays as separate duties. Measured effect on a copy of the Bank: docs/plans/PARSER-V9-LISTS-AND-CAPS.md §4.
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version` — but changes what a parsed JD contains: bump `PARSER_VERSION` and re-parse. A broader pattern (any ":") groups whole sections under intro lines; a narrower one returns the headline-dropping behaviour. CUPE questionnaires are not affected (their reader does not group). Pinned by `test_parser_v9_lists_and_caps.py`.

##### HR-265 — How many "how and why" points does the parser keep under one duty?

- **We ship:** `60`
- **Configured in:** `segmentation.yaml` → `segmentation.duty_how_why_max_count`
- **Where the default came from:** we chose it
- **Why it matters:** A fidelity bound, not a policy. MEASURED on a v9 re-parse of a copy of the Bank: 18,245 duties carry how/why (in 5,127 documents), p50 5 · p90 11 · p99 19 · max 36 points per duty (the cap-lifted run of an earlier build peaked at 45). 60 is over both and cuts no duty today. The model's own ceiling is 100 (loader-enforced).
- **If it changes:** As HR-264. Lowering it below the corpus maximum silently drops the tail of a duty's how/why.

##### HR-266 — How many characters of ONE "how and why" point does the parser keep?

- **We ship:** `1200`
- **Configured in:** `segmentation.yaml` → `segmentation.duty_how_why_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** Held at the duty statement's value (HR-261) — a how/why point is the same kind of text. MEASURED with the cap lifted to 4,000: ~106k points, p50 136 · p90 246 · p99 410 characters (final build at 1,200: 111,858 points, 120 cut) — the same whole-paragraph run-on shape HR-261 records (a headline followed by an unbulleted paragraph), which no cap repairs.
- **If it changes:** As HR-264. Must stay at or below the statement ceiling (4,000; loader-enforced).

##### HR-267 — When the rewrite rewords a duty's "how and why" points, how much of each point must come from the source duty for it to be kept?

- **We ship:** `0.5`
- **Configured in:** `rewrite.yaml` → `rewrite.how_why_grounding_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** Parser v9 fills how/why with the template's sub-bullets, and prompt v3 tells the model to reword them without inventing any. Until this check, the guard matched only the WHOLE duty (HR-184's Jaccard ≥ 0.2), so a reworded duty could carry a clause no source states (review M2). Now each clause needs at least this fraction of its content tokens in ONE source duty's headline plus ONE of that duty's clauses (not the union of all: on a real 14-clause archive duty, invented clauses stitched from words scattered over many clauses passed the union). Below it the clause is DROPPED and recorded (`scrubbed_how_why`). Since 2026-10-20 (rewrite fidelity) that unit may come from ANY source duty, not just the one the rewritten duty matched: the model merges duties to reach the form's cap, and grounding a merged duty's clauses against one source scrubbed 8 faithful clauses on the pilot's 1d68c603 and all 15 on 22994d3a (a flagged duty's clauses are now judged the same way, not all dropped). The same rule is asked from the other end, one SENTENCE at a time: every source duty sentence must be covered by ONE rewritten duty (statement + kept clauses), or it is folded back as a clause (HR-271) — this replaces v9 review round 2's "the source's clauses replace the model's", which asked only of the matched duty and misfired once duties were merged. ⚠ No stemming: "grants" does not ground "grant", so a loose paraphrase also falls back to the source wording — conservative (loses the rewording, never content), and the pilot's `scrubbed_how_why` rate is the number to read. Held at the qualification bar's value (HR-183, the same token-overlap rule) — not calibrated; the 4.5 pilot should.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed); moves the rewrite's behaviour on the next producer pass. Higher keeps fewer reworded clauses (more source restores); lower lets more paraphrase — and more invention — through. Pinned by `test_v9_how_why_consumers.py`.

##### HR-268 — How many Impact of Decision Making / Problem Solving points does the parser keep from one archive job description section?

- **We ship:** `60`
- **Configured in:** `segmentation.yaml` → `segmentation.bullet_max_count`
- **Where the default came from:** we chose it
- **Why it matters:** It was the code constant 20 (`_MAX_BULLETS`), unregistered. Once parser v9 read Word list items apart (and kept their "… related to:" lead-ins, review H1), 11 archive sections had more than 20 points and lost the tail. MEASURED over all 14,522 parses with the cap at the model ceiling: p50 2 · p99 15 · max 25 (Decision Making), p99 8 · max 14 (Problem Solving). It is held AT the model ceiling (60), not below it: a draft's list is a union the merge cuts at that ceiling, and its export must re-read whole — at 40, the v9 Bank smoke found 50-item drafts re-reading as 40.
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version`; changes what a parsed JD contains, so it needs a `PARSER_VERSION` bump and a re-parse. Must stay at or below `SFUJobDescription.decision_making` / `problem_solving`'s ceiling (60; loader-enforced).

##### HR-269 — When the LLM rewords Impact of Decision Making, Problem Solving or Relationships, how much of each point must come from the SAME section of the source draft for the point to be kept — and how much of a source point must survive for it to count as kept rather than lost?

- **We ship:** `0.5`
- **Configured in:** `rewrite.yaml` → `rewrite.section_item_grounding_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THIS CHANGES WHAT HR SEES, AND IT ANSWERS A QUESTION HR-214 EXPLICITLY LEFT TO HR: whether a rewrite that returns a section SHORTER than the source draft's (twenty contacts compressed to three) is rewording or loss. HR-214 declined to settle it "by a number chosen here"; this entry and HR-270 now settle it by default — as loss, per point, at the number below — on the pilot's evidence, and both stay `open` for HR to overrule. Drafts produced after 2026-10-20 read part-reworded, part-original in these sections. Until 2026-10-20 a section the merge draft HAD was "left entirely to the rewrite": only a section created from nothing (CUPE Phase D) or emptied (HR-214) was ever checked. MEASURED on the rewrite pilot, that let through Decision Making points no source states ("Approves acquisition, deaccession and loan decisions", "Allocates budgetary resources and approves funding proposals" on 1d68c603), a Problem Solving point ("Navigates funding constraints while maintaining program quality"), and a WJQ draft whose Biomedical Physiology and Kinesiology contacts — with their duration and frequency cells — were REPLACED by "Engineering Science" contacts the Relationships section never names (0a75edf1). Now each rewritten point needs at least this fraction of its content tokens in ONE point of the merge draft's same section (not the whole document — a contact named in the duties is not a contact the Relationships section lists); below it the point is DROPPED and recorded (`scrubbed_items`). Read the other way, a source sentence with less than this fraction of its tokens in the kept points is LOST (`uncovered_items`; put back per HR-270). One number, both directions, the HR-183 / HR-267 rule family. ⚠ No stemming: "loans" does not ground "loan", so a loose paraphrase is dropped and the source's own wording comes back — conservative (it loses the rewording, never the content).
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed); changes the rewrite's output on the next producer pass. Higher drops more paraphrase (more of the source's own wording comes back); lower lets more paraphrase — and more invention — through. Pinned by `test_rewrite_fidelity.py`.

##### HR-272 — Must every name or acronym the LLM rewrite writes — "ICOM", "Engineering Science" — appear in the source draft itself, even when the rest of the line is grounded?

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.named_terms_must_be_grounded`
- **Where the default came from:** we chose it
- **Why it matters:** A token-overlap bar (HR-183/267/269) counts words, so a new NAME rides on grounded ones. MEASURED on the rewrite pilot: "Familiarity with international museum standards and conventions (e.g., ICOM Code of Ethics, CITES)" kept at 5 of 9 tokens where the source says only "International Council on Museums" (1d68c603), and a contact "Engineering Science Faculty (lab course instructors)" kept at 4 of 6 on a section about Biomedical Physiology and Kinesiology (0a75edf1). A NAMED term — a word with two or more capitals, or a capitalized word that does not start a sentence — must now itself be in the text the line is grounded in (the whole source for a qualification, the source duties for a how/why point, the same section for HR-269's points), or the line is dropped and recorded. Since review round 1 a duty STATEMENT is read too ("…program under FIPPA" passed with no flag); a statement is FLAGGED for the reviewer, never dropped (HR-184). ⚠ It also drops a FAITHFUL expansion ("Truth and Reconciliation Commission" for "TRC"); the source's own wording then comes back through HR-270, so nothing is lost but the rewording. Since 2026-10-21 (round 3) the rule is also read the OTHER way, in fold-back's coverage test (HR-284): a rewritten duty covers a source sentence only if it also states that sentence's names — "opportunities in Cooperative Education" had been "covered" by a duty that never says Cooperative (cb73e45c), and was in no record. In a Title Case heading ("Compliance with International, National, & Provincial Heritage Legislation") a capital names nothing, so there only acronyms and numbers count.
- **If it changes:** Does NOT move `rules_version`. `false` restores the pre-2026-10-20 behaviour (token overlap alone, both ways). Pinned by `test_rewrite_fidelity.py` and `test_rewrite_fidelity_r3.py`.

##### HR-278 — Must every number the LLM rewrite writes — a staff count, an amount, a duration — appear in the source text the line comes from?

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.numbers_must_be_grounded`
- **Where the default came from:** we chose it
- **Why it matters:** A changed number is a changed claim about the job, and until review round 1 the rewrite's checks could not see one: a number of one or two digits was shorter than the minimum word length, so "Decides daily work assignments for 2 staff" reworded to "…for 12 staff" was kept and nothing recorded it. Numbers are now counted as words whatever their length, and with this on, a line whose number the source does not state is treated like a line with an invented name (HR-272): a point, clause or qualification is dropped and recorded (its source wording comes back through HR-270/271), and a duty statement is flagged for the reviewer. ⚠ It also drops a faithful rewording that writes "two" for "2" or the reverse; nothing is lost but the rewording.
- **If it changes:** Does NOT move `rules_version`. `false` stops requiring numbers to be grounded (they still count as words in the half-of-its-words bars). Pinned by `test_rewrite_fidelity_review.py`.

##### HR-279 — When the LLM rewrite loses part of a source duty and it is put back (HR-271), how closely must the rewritten duty it is filed under match that source duty — and what happens when no duty matches that closely?

- **We ship:** `0.11`
- **Configured in:** `rewrite.yaml` → `rewrite.fold_back_relevance_min`
- **Where the default came from:** we chose it
- **Why it matters:** Fold-back (HR-271) put lost duty content under the rewritten duty that best matched it, with no minimum. Two defects, MEASURED by replaying the 28 recorded pilot replies (22 clusters) offline. (1) It read each duty's text as it grew, so the first duty to take a fold attracted the next: on 1d68c603 one duty took 30 of 37 folds, and 89 of 314 folds went under a duty that was not the best match. That is fixed outright (placement reads only what the model wrote): 0 of 323. (2) With no minimum, a source duty that matches NOTHING still lands somewhere — "approves leaves of absence" and "Performs other duties as assigned" under an unrelated duty at 0% shared words, "Research & Museum Career Skills Training" under "Acquire and develop museum assets" at 8–10%, "Provides support to visiting scholars" under "budgetary and financial administration" at 10%. Every measured fold at 10% or less was unrelated; the next source duties up (11.5%+) were related to their target as DUTIES (financial-support content under a financial duty) — but the cut is not clean sentence by sentence: in the 11–13% band a list of library associations and a staff-supervision point both went under "the annual budget process and year-end financial reporting" (review of 528f694, by eye over the ten folds either side). 0.11 is the lowest floor that removes the clearly unrelated folds, not a line above which every fold reads right. Below 0.11 the content now comes back as its own duty, verbatim, when the form has room (`thresholds.duties_max`, HR policy, unchanged), and is otherwise listed on the review page as not in the draft. On the pilot: 15 sentences from 8 source duties (the two 1d68c603 replies counted separately), all on full five- or twelve-duty drafts, so all 15 are listed rather than folded — among them the whole "Research & Museum Career Skills Training" area, which is the trade HR is asked to rule on.
- **If it changes:** Only drafts produced after the change. Does NOT move `rules_version`. 0.0 folds every lost sentence under the best match whatever it is (the 2026-10-20 behaviour, minus the snowball). Higher lists more content instead of folding it; at 0.2 about a quarter of the pilot's folds would be listed. Pinned by `test_rewrite_provenance.py`.

##### HR-280 — Should one rewritten duty be limited in how many restored source points it can take, so that restored content is spread across the duties?

- **We ship:** `0`
- **Configured in:** `rewrite.yaml` → `rewrite.fold_back_max_per_duty`
- **Where the default came from:** we chose it
- **Why it matters:** After the HR-279 fix, one rewritten duty can still take many restored points: on the pilot's 57db4a16 one duty took 27, because those source duties are about the same work as that duty. MEASURED on the 28 recorded pilot replies, a limit of 10 per duty did not improve placement: it moved 22 points to a duty that matches them less well and pushed 19 more points out of the draft into the "not in the draft" list (36 listed instead of 17). So no limit is shipped (0). The knob is kept so HR can ask for one if a long duty reads worse than a spread-out one.
- **If it changes:** Only drafts produced after the change. Does NOT move `rules_version`. A value N passes the (N+1)th point to the next-best duty above the HR-279 floor, or lists it. Pinned by `test_rewrite_provenance.py`.

##### HR-281 — When text in a job description matches SFU's standard wording (the territorial acknowledgement, About SFU, the employment-equity statement) and is set aside before the rewrite, in which sections should the reviewer be asked to check it is not actually part of the role?

- **We ship:** `duties`, `decision_making`, `problem_solving`, `relationships`
- **Configured in:** `rewrite.yaml` → `rewrite.boilerplate_review_sections`
- **Where the default came from:** we chose it
- **Why it matters:** The rewrite sets aside any sentence that reproduces SFU's standard wording (HR-273/274), wherever it appears, and until now the review page called every such sentence "form text". That is wrong for a duty: a duty of an Indigenous programs role about organizing events that acknowledge the Coast Salish territories matches the acknowledgement and is set aside, and "form text" told the reviewer there was nothing to check. In the sections listed here the page now says it "matched SFU's standard wording and was set aside — check it is not part of the role"; elsewhere it says it is standard wording the form supplies. The text set aside is the same either way. Qualifications are not listed: MEASURED over the 22 pilot merge drafts, all 23 such sentences were in Qualifications, in 9 drafts, and every one was the real employment-equity statement or acknowledgement that the parser reads in as a qualification line — a "check this" there would be a false alarm on 41% of drafts. No pilot draft had one in a duty.
- **If it changes:** Display only; only drafts produced after the change (an older record does not say which section a piece came from and keeps a combined reason). Does NOT move `rules_version`. Adding `qualifications` asks the reviewer to check the employment-equity lines too. Pinned by `test_rewrite_provenance.py`.

##### HR-282 — Which lines of a job description's Decision Making say that the decisions after them are REFERRED to the supervisor rather than made by the incumbent?

- **We ship:** `Give some examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to her/his supervisor.`, `Give some examples of the types of decisions the incumbent would refer to his or her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to the supervisor.`, `Give some typical examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Give some typical examples of the most important decisions the incumbent would refer to his/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to this/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to his I her supervisor.`, `Examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Examples of the types of decisions the incumbent would refer to her/his supervisor.`, `Examples of decisions the incumbent would refer to his/her supervisor.`, `Examples of the types of decisions referred to the supervisor.`, `Examples of decisions the incumbent is expected to refer.`, `Examples of decisions referred to supervisor.`, `Types of decisions the incumbent would refer to his/her supervisor.`, `Decisions the incumbent would refer to the Associate Director, Clinical Services.`, `Decisions the incumbent would refer to the Director.`, `Decisions the incumbent would refer to his/her supervisor.`, `Refers decisions regarding`
- **Configured in:** `harmonization.yaml` → `harmonization.referred_decision_markers`
- **Where the default came from:** we chose it
- **Why it matters:** The old APSA questionnaire asks two Decision Making questions — the decisions the incumbent MAKES, then "…the types of decisions the incumbent would refer to his/her supervisor" — and each answer follows its question. MEASURED over the whole archive (14,522 in-process parses): 4,115 documents carry the refer question; its answer is fused into the question's own item in 2,928, and 5,721 referred decisions follow it as items of their own. The merge pools and SORTS this section (HR-210), so the question no longer stands before its answers, and the rewrite strips the question as form text (HR-275). On the second rewrite pilot (cb73e45c) "Decisions regarding the expenditure of University funds" — a decision the source says is REFERRED — came out as one the incumbent makes. The merge now labels each referred decision (HR-283) per member, before pooling, while the order still says which they are: a line matching one of these starts a referred run, which ends at the next questionnaire prompt (HR-275) or template lead-in (HR-289). Matched on the word sequence; "Refers decisions regarding" is the newer template's own lead-in. Review of c873b13 (the same 4,115 documents): the prompt's "her/his", "his or her" and "the supervisor" spellings are markers too (each is also stripped by HR-275); text fused BEFORE the prompt (the answer to the MAKE question) is not referred; and a marker that is not the questionnaire prompt starts a run only as a lead-in ("Refers decisions regarding:") — "Refers decisions regarding X to the Director." is a complete referral and labels nothing after it (it had labelled 47 made decisions in the archive, "Makes decisions regarding…" among them). 2026-10-27 (the v9 full pass): fourteen more wordings of the refer question — the questionnaire's other editions and typos ("Examples of the types of decisions the incumbent would refer to his/her supervisor", "…to this/her supervisor", "Decisions the incumbent would refer to his/her supervisor:", …) — are markers and prompts (HR-275). On 82e5c2d0 the missed wording let "Staff terminations" read as a decision the incumbent makes. MEASURED over the 14,522 v9 parses: 154 documents' Decision Making labelling changes, 457 more decisions labelled referred, in the merge drafts of 34 clusters (read by eye, 12 sampled clusters: every new label is on a referral answer — "Budget requests", "Space allocations", "Requests for unbudgeted funds"; one, 1255208a, labels an item the parser had already fused with the next prompt). A prompt followed only by another marker ("…supervisor Refers decisions regarding") or by one lower-case word ("…supervisor are") adds no item. Still unlabelled (≤ 6 documents each): typos "referto", "his/lier", "supen'is"; lead-ins naming the title ("The Project Manager, Advanced Research Computing would refer decisions involving", "The Systems & Web Developer would refer their supervisor for").
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed), but changes the merge draft — the deterministic draft too — of every cluster whose members carry a marker; drafts are rebuilt by the next producer pass. Removing a marker returns that question's answers to an unlabelled pool. Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-284 — When the LLM has reworded a sentence of a duty, how much of the sentence must one piece of its wording keep for the sentence to count as already in the draft (so it is not put back a second time)?

- **We ship:** `0.4`
- **Configured in:** `rewrite.yaml` → `rewrite.reworded_unit_min_share`
- **Where the default came from:** we chose it
- **Why it matters:** Fold-back (HR-271) puts back every source duty sentence the rewritten duties do not cover. On the second pilot it also put back sentences the model HAD reworded: "Monitors possible copyright infringement." beside the model's "…, monitor copyright issues, …", the museum's revenue-stream sentence beside "Manage revenue streams from cash donations, grant funding and sale of image use rights while protecting SFU copyright" — the same content twice. A source sentence now also counts as covered when ONE piece of the model's text (a statement or clause cut at ";" and sentence ends, or a comma part of one) has at least HR-267's fraction of its own words in that sentence and keeps at least this share of the sentence's words (stemmed, HR-285). For a how/why clause the words it shares with its own headline do not count. The same round tightened the other side: the whole-duty test now needs the sentence's named terms (HR-272) and restored text covers only as ONE restored sentence, never pooled — on cb73e45c "careers as they relate to academic programs" and "opportunities in Cooperative Education" had been counted covered and were in no record. MEASURED (round-2 replay, 912 source duty sentences): 16 sentences are now covered that were folded back beside their rewording — by hand-check 12 genuine, 3 PARTIAL (e.g. 44% of a sentence whose "budgetary and HR aspects" the model dropped), 1 borderline — and 20 counted covered before are now folded or listed. At 0.25 a false cover appeared; at 0.5 a genuine rewording kept at 48% came back as a duplicate. ⚠ Below the share, a model piece that kept little is not a rewording: "liaise with Risk Management for insurance" keeps 3 of 12 words of a sentence whose "$1 M" threshold it dropped, and that sentence still comes back. Coverage only — nothing here can ground a claim. Review of c873b13: the RESTORED-sentence test now needs the sentence's named terms and numbers too ("opportunities in Cooperative Education" was covered by a restored sentence sharing only "opportunities"). ⚠ OPEN, measured: the PIECE test does NOT, so a reworded sentence can lose an audience or a unit silently — "…guidance on financial policy issues to the Dean, Associate Deans, Chairs, Directors…" is covered by "Offer strategic advice … on financial policy issues". Requiring names there listed 98 more sentences on the round-2 replay (folding them duplicated the rewording), most a member's own unit name the harmonized role rightly generalises ("AAE's website" / "the School's website" -> "website"). Of 20 piece-only covers at a share of 0.40-0.55 graded by hand, about 11 were genuine rewordings and 7 partial (an audience, a unit list or a second clause gone).
- **If it changes:** Does NOT move `rules_version`. Lower: more sentences counted as reworded, fewer duplicates, and more compression accepted silently. Higher: more source sentences come back beside their rewording. Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-289 — In a job description's Decision Making, which lines end a run of decisions referred to the supervisor — so that the decisions after them are read as the incumbent's own again?

- **We ship:** `(?:\:|\b(?:regarding|concerning|related to|responsible for|such as|following))\s*$`
- **Configured in:** `harmonization.yaml` → `harmonization.referred_decision_run_end_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** A referred run (HR-282) labels every decision after the refer prompt until the next questionnaire prompt or a template LEAD-IN line ("Makes decisions regarding:"), matched case-insensitively by this pattern: a line ending on a colon or on "regarding", "concerning", "related to", "responsible for", "such as" or "following". MEASURED in review of c873b13, over the 4,115 archive documents that carry the refer prompt: the run used to end at anything the rewrite's FRAGMENT rule (HR-287) matches — which includes any list item ending "," or ";" — so in 136 documents the referred decisions after an item like "Major equipment purchases;" were left unlabelled (621 items), reading in the merged job description as decisions the incumbent MAKES: the very ambiguity HR-282/283 exist to remove.
- **If it changes:** Does NOT move `rules_version` (harmonization.yaml is unhashed) but changes the merge draft of every cluster whose members carry a referred run. Broader ends runs earlier (referred decisions read as made); narrower runs longer (a made decision after an unrecognised lead-in reads as referred). Pinned by `test_rewrite_fidelity_r3_review.py`.

##### HR-290 — When the LLM rewrite returns more duties than the job description's form holds, should the draft be brought back within the form by merging the closest duties together, or left over the limit?

- **We ship:** `merge`
- **Configured in:** `rewrite.yaml` → `rewrite.duties_over_form_limit`
- **Where the default came from:** we chose it
- **Why it matters:** The CUPE form takes at most twelve major functions (HR-246) and the WJQ parser reads at most twelve back from an export; the APSA form holds five duties (`thresholds.duties_max`). The prompt states the form's number, but nothing held the model's reply to it. MEASURED (the v9 full pass, 2,446 drafts): one CUPE draft (0cd5db26) came back with 13 major functions, so the Builder refused to clone it ("the form takes at most 12"); every JDFN rewrite stayed within five. `merge` brings the draft within the form one duty at a time. If the two most similar duties reach HR-304's similarity (token Jaccard 0.2) they are MERGED — the second's statement and clauses become clauses of the first (a frequency both agree on is kept, a dispute recorded) — and each merge is recorded (`merged_duties`). Below 0.2 nothing is merged: the model's LAST duty is LISTED for the reviewer (`over_form_limit`), not kept. That is the usual case, not the exception: measured in round-2 review, 395 of the 587 CUPE drafts with 12 or more model duties have their closest pair below 0.2 (0cd5db26's is). Either way fold-back (HR-271) puts back any SOURCE sentence the draft no longer covers, so the source content is protected; only the model's own wording of a listed duty leaves the draft. A clause the how/why cap cannot hold is listed the same way, and a model duty with more how/why clauses than the parser reads back (`segmentation.duty_how_why_max_count`, HR-265) is cut to it. Which duty is listed — the last, the model's own order — is an open choice (listing the least similar one instead was considered and not shipped). `keep` leaves the draft over the limit, as before.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed). `keep` lets a rewritten CUPE draft exceed its form again, and the Builder then refuses to clone it. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-292 — When the LLM rewords a CUPE major function so heavily that it no longer matches any source function, may it still carry how often the function is done (daily, weekly, …) from the source function it clearly rewords?

- **We ship:** `1.0`
- **Configured in:** `rewrite.yaml` → `rewrite.flagged_duty_frequency_min_coverage`
- **Where the default came from:** we chose it
- **Why it matters:** A rewritten duty carries its source duty's frequency only when the two match (HR-184's 0.2 token overlap); a FLAGGED duty carried none. MEASURED (the v9 full pass, each CUPE draft against its OWN merge): 4,339 frequencies where the merges carried 4,596 (59.3% vs 63.1%). No unflagged duty that matches a source duty with a frequency lacks one; the loss is on flagged duties. A flagged duty that, by itself, covers this share of ONE source duty's sentences (the fold-back's own coverage test, HR-267/284) is that duty reworded — "Assign and supervise temporary staff, checking their work…" for "Assigns and checks the work of temporary staff" — and carries its frequency, only when every source duty it so covers agrees on one. At 1.0 (every sentence) this recovers few of them by design — on the stored v9 drafts, 19 frequencies in 18 CUPE drafts: most flagged duties cover no single source duty, and a frequency guessed from a weak match would state a fact the source does not. ⚠ The audit's own "the rewrite is destroying a field" flag compares rewritten drafts with the 50 FAILED ones (59.3% vs 59.5%, z = 0.03) — different clusters, so it is noise; the paired number above is the measurement.
- **If it changes:** Does NOT move `rules_version`. Lower carries frequencies on weaker evidence; 0 restores the old rule (a flagged duty has none). Pinned by `test_rewrite_postpass_v9.py`.

##### HR-293 — After the LLM rewrite, in what order should a job description's qualifications stand — the form's own (education and experience, then knowledge, skills, abilities) or the order the model wrote them in?

- **We ship:** `form`
- **Configured in:** `rewrite.yaml` → `rewrite.qualification_order`
- **Where the default came from:** we chose it
- **Why it matters:** SFU-GATE-KSA-ORDER is BLOCKING (K → S → A, HR-052). MEASURED (the v9 full pass): every CUPE merge draft passes it and 612 of 636 rewritten CUPE drafts fail it — the reassembly kept the MODEL's order, appended restored lines, then put the education/experience bars last, and nothing re-applied the rank. `form` puts the bars where the merge has them and sorts the competencies by `qualifications.ksa_rank` (stable, so lines of one kind keep the model's order). Whether K → S → A binds a CUPE job description at all is a separate question for HR (raised on the branch feat/v9-targeted-rerun, which registers it as an `applies_to` entry for SFU-GATE-KSA-ORDER); this only stops the rewrite producing an inversion its source does not have. REPLAYED offline over the 2,396 rewritten v9 drafts (each reply reconstructed as the stored draft minus the guard's own restores; with this branch's rules off the replay reproduces the stored blocking set on 2,390 of them): K → S → A blocks 612 → 0 CUPE drafts and 359 → 0 JDFN drafts — every JDFN failure had the same cause. With HR-290…295 together, approvable 0 → 7 CUPE and 452 → 742 JDFN.
- **If it changes:** Does NOT move `rules_version`. `model` restores the order that failed the gate. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-294 — On which forms should a rewritten qualification line keep the kind (knowledge, skill, ability) of the source line it rewords, rather than the kind the LLM gave it?

- **We ship:** `wjq`
- **Configured in:** `rewrite.yaml` → `rewrite.qualification_kind_from_source`
- **Where the default came from:** we chose it
- **Why it matters:** The kind decides where a line is printed and which ORDER rule it is judged by. MEASURED (the v9 full pass): CUPE merge drafts carry `skill` and `ability` lines only (the WJQ parser never writes `knowledge`), yet 568 of the 612 rewritten CUPE drafts failing K → S → A carry a `knowledge` line. On the CUPE form the kind IS the form section — `skill` is printed under Occupational Skills, `ability` under Occupational Requirements — so a CUPE line takes the kind of the source line it rewords, and the change is recorded (`relabelled_qualifications`). On the APSA form the kind is only a READING of the words, and the source's reading can be wrong: review of 6000ba6 found 93 lines in 79 JDFN drafts forced to a kind their own wording contradicts ("Ability to build consensus…" -> skill, from "Excellent interpersonal skills with the ability to…"; "Excellent project management skills" -> knowledge), 407 more with no kind word relabelled arbitrarily, and approvable moved on only 6 JDFN drafts. So it is OFF for JDFN. Wherever it is on, the relabel needs HR-302's overlap and never contradicts a line's own lead word (HR-303). The order rule (HR-293) holds the gate by itself; this decides the LABEL — on CUPE, the form section.
- **If it changes:** Does NOT move `rules_version`. Adding `jdfn` relabels APSA lines from their source lines' (often parser-inferred) kinds; `[]` lets the model relabel CUPE lines, moving them between the form's two sections. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-295 — May the LLM rewrite add working conditions (evenings and weekends, on-call, shift work) to a Position Summary whose source summary does not mention them?

- **We ship:** `true`
- **Configured in:** `rewrite.yaml` → `rewrite.summary_conditions_must_be_grounded`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's toolkit keeps working conditions out of the Position Summary (SFU-AUTH-SUMMARY-CONDITIONS, a blocking gate). MEASURED (the v9 full pass): 35 CUPE drafts newly fail it after the rewrite, ~30 because the model moved the WJQ's working-conditions block into the summary ("…flexible hours, including evenings and weekends", "on-call or shift schedules"); the merge summaries do not say this. `true`: a rewritten summary sentence naming a condition marker (`markers.working_conditions`, HR-046, unchanged) that the SOURCE summary does not name is dropped and recorded as an ungrounded item — the HR-269 rule for this section. A summary left empty comes back as the source's. ⚠ The markers also match nouns ("Parking Services Office", "student housing"); those false positives are HR-046's question and are not changed here — this rule can drop such a sentence when the source summary does not name it. REPLAYED (as HR-293): a summary sentence is dropped in 61 drafts; the gate blocks 49 → 13 CUPE and 50 → 30 JDFN drafts (the rest are conditions the SOURCE summary states, or noun matches it also states). Of the 64 sentences dropped, 44 name a condition ("evenings and weekends" 20, "on call"/"on-call" 5 plus 16 that match only through the gate's text fold, shift work 2, holidays 1) and 20 match a noun ("housing" 8, "parking" 6, "relocation" 6) — summary text the gate would block anyway, lost from the summary (not checked here whether a duty states it too). A dropped sentence is cut out in place, so the summary keeps its paragraph breaks (review of 6000ba6).
- **If it changes:** Does NOT move `rules_version`. `false` lets the rewrite import conditions into the summary again. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-298 — When a sentence in an old Word (.doc) job description wraps so that its last word ("duties", "relationships", "education and experience") sits alone on a line, should the parser keep reading it as part of that sentence rather than as the start of a new section?

- **We ship:** `true`
- **Configured in:** `segmentation.yaml` → `segmentation.wrapped_heading_guard`
- **Where the default came from:** we chose it
- **Why it matters:** The parser finds sections by matching a whole line against the heading names, and antiword (the .doc reader) breaks lines at a fixed width. In the old APSA form the Decision Making prompt "Decisions the incumbent is expected to make in carrying out" wraps onto "duties", which opened a DUTIES section: every decision under it, made and referred, was read as a duty, and Decision Making kept the prompt alone. MEASURED over all 14,522 extracted archive files (2026-10-27): 38 heading matches in the APSA/APEX/POLY/legacy reader are all lower case, all 38 read by eye as wraps, in 36 files — 21 the Decision Making prompt, 12 "relationships" and 5 "education and experience" halfway through a qualification (each moved the rest of the qualifications into Relationships or a second Qualifications). None of that reader's real headings is lower case. Parsed before/after over the whole archive: 27 documents change; in 21, Decision Making goes from the prompt alone to its decisions (62 → 364 items, 3,208 words in from Duties). ⚠ In 4 documents the wrapped "education and experience" was the ONLY thing opening their Qualifications (their real heading, "H. Entrance Qualifications", matches no pattern — as in 4,666 other legacy documents), so those 4 now lose 762 qualification words to the Relationships section's 600-character cut, like their siblings. `true` demotes a heading match that is all lower case, carries no "1." / "c)" numbering, and sits directly (no blank line) under a line that does not end in a closer (HR-299). Numbered lower-case headings ("1. position identification", "12. additional information") and every upper/mixed-case heading are never demoted. The CUPE questionnaire reader is not affected (its headings are numbered).
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version`; changes what a parsed JD contains, so it needs a re-parse. `false` restores the wrapped headings. Pinned by `test_parser_v9_wrapped_headings.py`.

##### HR-299 — Which characters at the end of a line mean the sentence has finished, so that a lower-case heading word on the next line is a real heading and not a wrapped word?

- **We ship:** `.:;?!`
- **Configured in:** `segmentation.yaml` → `segmentation.wrapped_heading_line_closers`
- **Where the default came from:** we chose it
- **Why it matters:** The second half of HR-298's test. MEASURED (2026-10-27): every one of the 38 archive wraps sits under a line ending in a letter ("carrying out", "collegial", "combination of"), so any closer set that excludes letters separates them; this set is the sentence- and label-ending marks. A closer here can only KEEP a heading — a wider set demotes less. ")" and "]" are left out on purpose: no wrap in the archive follows one, and a line ending "(print and electronic)" is not a finished sentence.
- **If it changes:** Unhashed (segmentation.yaml); changes what a parsed JD contains — re-parse. Must not be empty (loader-enforced). Pinned by `test_parser_v9_wrapped_headings.py`.

##### HR-300 — In the old (pre-2024) APSA position description, should the parser read the section headed "H. Entrance Qualifications" as the job's Qualifications?

- **We ship:** `(?i)(?:entrance\s+(?:[qo]ualif[a-z]*|qttatjftcattons)(?:\s+to\s+be\s+reviewed)?|qualifications\s+required)\.?`
- **Configured in:** `segmentation.yaml` → `segmentation.legacy_qualifications_heading_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Owner ruling 2026-10-27: fix it before the one full rebuild. The old form's qualifications heading matched no pattern (only "MINIMUM ENTRANCE QUALIFICATIONS" did), so everything after "F. Supervision Received" ran into Relationships and was cut at its 600-character supervisory ceiling — on the LIVE v8 Bank 4,951 of 10,222 non-CUPE parses (48%) have no qualifications. MEASURED over all 14,522 extracted archive files (2026-10-27): the heading in 4,666 lettered files + 87 unlettered (11 with a full stop; misspellings "QUALIFICATIONIONS" 4, OCR "QTTATJFTCATTONS" 3). Whole-archive before/after: 4,730 documents gain qualifications (documents with any: 9,397 → 14,127), +604,599 qualification words; supervisory texts naming "Entrance Qualifications" 436 → 17 (the 17 put the heading on the same line as its text). The approve gates newly fire SFU-APPROVE-KSA-ORDER on documents that now HAVE qualifications (plan §19). Widened 2026-10-29: the review's whole-archive check (docs/audit/2026-10-29-parser-v10-review.md) found 16 files whose heading the pattern missed — "QUALIFICATIONS REQUIRED" 6, OCR "OUALIFICATIONS" 3, "QUALIFIACTIONS" 2, "…TO BE REVIEWED" 1, and 4 with the letter but no period — so their qualifications were set aside as working conditions and they parsed with none. The bare JDFN heading is deliberately not claimed.
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version`; changes what a parsed JD contains, so it needs a re-parse. Pinned by `test_parser_v10_legacy_tail_headings.py`.

##### HR-301 — In the old APSA position description, should the parser read "I. Organizational Relationships" (the reporting chart) as part of the job's Relationships?

- **We ship:** `(?i)organi[sz]ation(?:al)?\s*-?\s*relation(?:ships?|sips)\.?`
- **Configured in:** `segmentation.yaml` → `segmentation.legacy_relationships_heading_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Owner ruling 2026-10-27. The section holds the reporting chart — the form's instruction ("Indicate in the appropriate blocks the title of the position to which this position reports …") then the supervisor's and direct reports' titles, or "See attached". "E. Supervision Exercised" and "F. Supervision Received" already open Relationships; this joins them. MEASURED: 3,254 lettered files + 311 unlettered (ORGANISATIONAL 16 + 4; "RELATIONSIPS" 11; "ORGANIZATION RELATIONSHIPS" 4; run together 4; "-RELATIONSHIPS" 3). ⚠ It lands in the supervisory text, still held to its 600-character contract ceiling, which the E/F form questions already spend: supervisory texts at the cut 6,793 → 5,778 (the qualifications no longer fill it), and 194 words the old parse kept are cut by it now (plan §19).
- **If it changes:** Unhashed; changes what a parsed JD contains — re-parse. Pinned by `test_parser_v10_legacy_tail_headings.py`.

##### HR-305 — The old APSA position description has a "G. Unusual Working Conditions" section the 2024 template has no place for. Should the parser leave it out of the job description and record that it did?

- **We ship:** `(?i)unusu?al\s+working\s+cond(?:itions|tttons)\.?(?:\s*\(?continued\)?\.*)?`
- **Configured in:** `segmentation.yaml` → `segmentation.legacy_working_conditions_heading_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Owner ruling 2026-10-27: drop it from the JD — legacy-form content the 2024 template has no slot for — but RECORD the drop. It is kept on the parse as `set_aside` (kind `legacy_working_conditions`, under its own heading), shown on the source document's page ("Set aside from the source form"), and never carried into a draft. Chosen over `additional_context`, which IS JD content and is exported. MEASURED: 4,569 lettered files + 141 unlettered ("(CONTINUED)" 13; "UNUSAL" 3; OCR "CONDTTTONS" 3). Set aside in 4,725 documents, 239,939 words, the longest 4,749 characters (the record is held only to its 20,000 contract ceiling). Before this, that text sat in the supervisory text or was cut with it.
- **If it changes:** Unhashed; changes what a parsed JD contains — re-parse. Pinned by `test_parser_v10_legacy_tail_headings.py`.

##### HR-306 — Should the signature block at the end of an old position description ("J. Approvals": incumbent's, supervisor's and next level's signatures and dates) be kept out of the job description?

- **We ship:** `(?i)approvals?\.?`
- **Configured in:** `segmentation.yaml` → `segmentation.form_approvals_heading_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Form scaffolding, never content: signature and date lines and "SHOULD YOU REQUIRE FURTHER ASSISTANCE IN COMPLETING THIS POSITION DESCRIPTION …". Without a heading it became Relationships text (or, after HR-300, the tail of the qualifications). Set aside like HR-305 (kind `form_approvals`). MEASURED: 2,791 lettered files + 341 unlettered + "APPROVAL" 19. Set aside in 3,155 documents, 85,079 words, the longest 3,555 characters. A lower-case "approval." that wraps out of a sentence is not read as the heading (HR-298's guard).
- **If it changes:** Unhashed; changes what a parsed JD contains — re-parse. Pinned by `test_parser_v10_legacy_tail_headings.py`.

##### HR-307 — The old position description prints questions for whoever fills it in — under its qualifications heading ("What combination of experience, training and/or formal education do you believe is the minimum required to perform the duties of this position?") and over its Decision Making answers ("Decisions the incumbent is expected to make in carrying out duties"). Should the parser keep those questions out of the job description and record that it did?

- **We ship:** `(?im)what\s+combinations?\s+o[fn]\s+experience[^?]{0,200}?perform\s+the\s+duties\s+(?:of|in)\s+\w+\s+position\s*\?|what\s+are\s+the\s+minimum\s+formal\s+educational\s+qualifications[^?]{0,200}?perform\s+the\s+work\s+of\s+this\s+position\s*\?|^[ \t]*(?:\(?[ivx]{1,4}[.)][ \t]*)?decisions\s+the\s+incumbent\s+is\s+expected\s+to\s+make(?:\s+in\s+carrying\s+out(?:\s+(?:the\s+)?duties(?:\s+and\s+responsibilities(?:\s+of\s+the\s+position)?)?)?)?[ \t]*[.:]?[ \t]*$`
- **Configured in:** `segmentation.yaml` → `segmentation.form_prompt_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Questions to the person filling in the form are not content. Once HR-300 opened the qualifications, the qualifications question led 3,131 of them, and an unbulleted answer fused onto it as one item cut at 400 characters (2,329 of the 4,957 over-long items started with it). The Decision Making question "Decisions the incumbent is expected to make in carrying out duties" (27 parses, 3 more "… the duties and responsibilities") reached 6 v9 deterministic drafts, which strip no instruction. Removed here and recorded as `set_aside` kind `form_prompt` — 3,298 documents, 75,613 words. The Decision Making question is matched as a WHOLE LINE: the longer "Give some typical examples of the most important decisions the incumbent is expected to make …" contains it and stays the rewrite's to strip (HR-275), never cut in half here.
- **If it changes:** Unhashed; changes what a parsed JD contains — re-parse. Pinned by `test_parser_v10_legacy_tail_headings.py`.

##### HR-308 — How many characters of one qualification does the parser keep from an archive job description?

- **We ship:** `null`
- **Configured in:** `segmentation.yaml` → `segmentation.qualification_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** It was the code constant `_MAX_QUAL`, unregistered, and with HR-300 it started to matter: the old form writes its requirements unbulleted, so they run together into one item. MEASURED (v10 segmentation, before any cut): 84,517 items, p50 88 · p99 1,332 · max 3,179 characters; 4,713 over 400 in 4,644 documents. Held at 400 (the `SFUQualification.text` contract, which the Builder's CUPE skill field also reads), and an item over it was SPLIT at its sentence breaks into items that fit, not cut. Items left at the cut: 1,225 (a single sentence over 400); 335 words the old parse kept were cut by it. The parser-v10 review (docs/audit/2026-10-29-parser-v10-review.md §4) re-measured the cut over all 14,522 files: 1,112 items, 308 of them the "or an equivalent combination of education and experience" clause, and recommended 600. ✅ Owner ruling 2026-10-29: "remove the 400 cap" — applied as `null` (every item kept whole; an unbulleted paragraph is ONE item and nothing is split) and RECORDED here rather than ratified, since it is the project owner's call, not an HR signature. Both readers (APSA and CUPE).
- **If it changes:** Unhashed; changes what a parsed JD contains — re-parse. A number restores the split-at-sentences-then-cut reading at that length; the rewrite's fidelity table (HR-287) follows it. The model declares no ceiling, so no value here can fail a parse; the Builder's qualification inputs are bounded by their own form ceiling (`QUAL_INPUT_CEILING`, 20,000), not by this. Pinned by `test_parser_v10_qualification_uncapped.py`.

##### HR-309 — When a harmonized role lacks a department or an employee group, may the Compensation Requisition Form take it from the role's source files instead?

- **We ship:** `department`, `employee_group`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.fill_from_sources_when_role_lacks`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-10-28 over the 2,503 current roles: the harmonized content names a department for 1,746 and an APSA/APEX employee group for 1,077, while the member files' current parse raises those to 1,851 and 1,113. The first form the owner tested (AV Systems Analyst) was one of the gaps: its three source files all say "IT Services" and APSA, and the role said neither, so the PDF came out with only a title. The grade is deliberately NOT in this list: proposing one is the evaluator's job (ADR-007), so it is shown as reference only (HR-314).
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Only facts the prefill knows how to read are allowed (`Literal`); removing one leaves that box blank for the requester.

##### HR-310 — When the source files disagree on a fact (two departments across one role), should the form stay blank, or take the majority?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.sources_must_agree`
- **Where the default came from:** we chose it
- **Why it matters:** 27 of the 2,503 current roles have members in more than one department. A form sent to Compensation with the wrong department typed in is worse than one with the box empty, so a disagreement writes nothing. `false` would take the most frequent value.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Affects only what a downloaded form has typed in; the requester edits it in Acrobat either way.

##### HR-311 — Should the Bank tick the "Type of request" box (A–E) the requester chose, or leave every box for them to tick on the form?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.tick_request_type`
- **Where the default came from:** we chose it
- **Why it matters:** The requester picks the request type on the choices page and the Bank fills that section's position boxes accordingly; a form with the section filled but the type unticked reads as unfinished. The box map (A -> Check Box71, B -> 75, C -> 72, D -> 76, E -> 73) is dictated by the form and lives in the field map.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` leaves the five boxes untouched.

##### HR-312 — When the Bank lists the positions a request is based on (Section A or B), should it also tick that section's "based off of an existing position? Yes" box?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.tick_based_on_existing`
- **Where the default came from:** we chose it
- **Why it matters:** Writing the list without ticking Yes leaves the form contradicting itself. Only the Yes box is ever ticked, and only when a list is written; No is never asserted (a new position based on nothing needs nothing from the Bank).
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` leaves Check Box66 (Section A) and Check Box55 (Section B) untouched.

##### HR-313 — May the Bank type the signed-in requester's name and email into "Contact Name & Position Title" / its Email box, when they leave that choice ticked?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.contact_from_requester`
- **Where the default came from:** we chose it
- **Why it matters:** The contact is the person downloading the form — never an incumbent (the Bank holds no incumbent names, and the prefill model has no field for one). Sign-in gives the Bank only a computing ID (no name, no email: true of every live user on 2026-11-19), so the choices page offers the name-and-title and email boxes prefilled from the session for the requester to complete, and types what they leave there. They can untick it to leave both boxes blank. Nothing typed is stored.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` leaves both contact boxes blank regardless of the page's choice.

##### HR-314 — Should the choices page SHOW the grades the role's source files carry, as reference, while never writing a grade to the form?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.show_source_grades_for_reference`
- **Where the default came from:** we chose it
- **Why it matters:** "Anticipated grade" is the evaluator's call (ADR-007: the Bank does not classify), so no grade is ever typed in. The sources' grades are still useful context for the requester, so they are shown beside the choices, labelled as reference and as coming from the source files.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Affects the choices page only; the PDF is identical either way.

##### HR-315 — Should a self-hosted chat model read what a person types into the Library and Builder search boxes before the title and vector passes run?

- **We ship:** `false`
- **Configured in:** `search.yaml` → `search.query_understanding_enabled`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-10-19 on 22 live queries: guarded, the model lifted the Library from hit@5 20/22 (P@10 0.67) to 21/22 (0.84) and the Builder from 0.72 to 0.87 — it expands "AP clerk", "coop coord", "IT sysadmin". UNGUARDED it invented an employee-group filter on 75–85% of queries and emptied pages, so the guard is code (group only when typed, unit only from the rulebook and only as a suggestion, the words as typed always searched) and the model can only ADD results. Ships OFF: the model choice is HR/ITS's (plan Q8), it adds 3.3 s p50 / 6.1 s p95 to a search, and enabling it makes the live smoke depend on the inference host. With it off no client is built and no call is made.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. On: every non-blank search makes one plan call (bounded by HR-321), the page shows the model's reading, and `make smoke` must make a real plan call before anything ships (Directive #0).

##### HR-324 — How many characters of the supervisory text ("Supervision Exercised" and the relationships it describes) does the parser keep from an archive job description?

- **We ship:** `null`
- **Configured in:** `segmentation.yaml` → `segmentation.supervisory_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** It was the code constant `_MAX_SUPERVISORY` 600, unregistered, and HR-301 (the old form's "I. Organizational Relationships" now read as relationships) made it matter. MEASURED by the parser-v10 review over all 14,522 extracted archive files (docs/audit/2026-10-29-parser-v10-review.md §4): 5,772 documents (58.8%) were over 600 and 2.48 M characters were cut — in 3,421 of them because the form's printed E/F questions use the budget first; prompt-stripped p50 552 · p75 742 · p90 1,016 · p95 1,291 · p99 2,711, max 5,185. ✅ Owner ruling 2026-10-29: "remove the cap" — applied as `null` (the whole text is kept) and RECORDED here rather than ratified, since it is the project owner's call, not an HR signature. The form's printed E/F/I questions are still inside the kept text (the review's recommended prompt strip for the Relationships section is not built).
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version`; changes what a parsed JD contains, so it needs a re-parse. A number cuts the text at that many characters; the rewrite's fidelity table (HR-287) and the model follow it — the model declares no ceiling, so no value here can fail a parse. Pinned by `test_parser_v10_supervisory_uncapped.py`.

##### HR-328 — When does a short or oddly padded number in a file name need confirming before it is treated as a position?

- **We ship:** `unvouched_min_digits` → 3; `seven_digit_00_requires_corroboration` → True
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.corroboration`
- **Where the default came from:** we chose it
- **Why it matters:** A one- or two-digit number (`20200101_14_-_Template_…`) or a seven-digit number starting `00` (`0011878`, one zero short of the usual form) is as likely to be a template number or a typo as a position. Such a number is kept only when the same position appears zero-padded in some file name in the Bank. MEASURED over the whole archive: this holds back 19 numbers in 19 files — the three template numbers (`14`, `14`, `15`) and sixteen seven-digit `00…` numbers no other file confirms.
- **If it changes:** Turn it off and those 19 numbers are offered as positions on the Compensation Requisition Form, some of them wrongly. Make it stricter and real positions written without zeros stop being offered until another file confirms them.

##### HR-331 — Which features use the full file-name position reading (HR-325 … HR-330) instead of only the zero-padded form?

- **We ship:** `crf`, `search`, `source_page`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.consumers`
- **Where the default came from:** we chose it
- **Why it matters:** Three features use it. The Compensation Requisition Form (`crf`) lists the positions a role covers: MEASURED on the live Bank's 2,498 roles, its "we cannot see every position this role covers" warning falls from 371 roles to 75. The source job description page (`source_page`) shows "Position # (from the file name)" beside the number typed in the document: MEASURED on 14,522 parsed files, 3,939 have no number in the document but one in the file name, and on 2,322 the document's number is a different position (often copied from the JD it was based on). Searching the Library or the Builder for a position number (`search`, HR-339) lists the files filed under it: MEASURED, 5,620 positions, up to 19 files each. The archive baseline and duplicate detection deliberately stay on the zero-padded reading (HR-114), so their registered numbers do not move; they are not valid values here.
- **If it changes:** Remove `crf` and the form goes back to the padded reading (371 roles flagged). Remove `source_page` and that page shows only the number typed in the document. Remove `search` and a position number is searched as ordinary words. Other features can be added only once they are built to use it.

##### HR-332 — Should job descriptions people have written in the Builder, and not yet had published, be left out of the Library's normal list and search (shown only when a reader ticks "Include drafts written in the Builder")?

- **We ship:** `true`
- **Configured in:** `search.yaml` → `search.hide_unpublished_builder_drafts`
- **Where the default came from:** we chose it
- **Why it matters:** A submitted Builder draft becomes a role of its own. Listed among the roles the Bank distilled from the archive, it read as one of them ("distilled from 0 source JDs"), and during testing every tester's submission would appear to everyone — found in the 2026-11-19 walkthrough, where live already held five, one titled with a whole paragraph. Once HR publishes one, it is listed like any other role. The Library states how many drafts it is hiding, so its total still reconciles with the Funnel; authors always see their own in My drafts.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` lists every role, Builder drafts included, labelled "Written in the Builder".

##### HR-337 — When the requester picks one position on the form's choices page, should the Department box show where THAT position sits (as its own job description files say), rather than the department of the whole family of similar roles?

- **We ship:** `true`
- **Configured in:** `comp_requisition.yaml` → `comp_requisition.department_follows_chosen_position`
- **Where the default came from:** we chose it
- **Why it matters:** A role in the JD Bank is a family of similar job descriptions, and the family can span departments. Found in the 2026-11-19 walkthrough: for one 58-position role the source files sit in Lifelong Learning, Continuing Studies, Physics, Chemistry and others, yet the form typed "Lifelong Learning" whichever position was picked. The picked position's own files are read only when every one of them that states a department agrees, and only when a request type is chosen (so the position is actually written); otherwise the family's department stands, marked "confirm". This reads the picked position's files whether or not HR-309 lists the department as a fact to read from the sources: HR-309 fills a gap in the family, HR-337 describes one position.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` types the family's department (or the source files' agreed one, HR-309) for every position.

##### HR-338 — When the text of an archive job description has no title we can read, should its page show the title written in its file name instead of "Untitled Position"?

- **We ship:** `true`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.title_when_untitled`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED on 14,522 parsed files: 1,245 read as "Untitled Position", mostly older `.doc` files; 1,138 of them name the job in the file name (`20180720_00001049_Clerk.doc` gives "Clerk"). The file-name title is shown as written — sometimes with a grade or a date in it ("Clerk Gr 7 CU 26Sep08") — and the page says it was taken from the file name. Only that page changes; search, counts and the roles built from these files are unaffected.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `false` shows "Untitled Position" for all 1,245.

##### HR-339 — When someone types only a position number into the Library or Builder search (`61`, `00000061`, `Pos 61`), should it list the archive files filed under that position and the roles built from them, rather than search the digits as words?

- **We ship:** `(?i)^\s*(?:pos(?:n|ition)?\.?\s*)?#?\s*(\d{1,8})\s*$`
- **Configured in:** `search.yaml` → `search.position_query_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** HR works from PeopleSoft position numbers, and the archive's file names carry them (`20200601_61,_30785,_208,_975_JDFN_APSA_20211117.docx`). MEASURED on the live Bank: 5,620 positions, up to 19 files each (median 2); 1,377 positions have files in no role, and 1,298 span more than one role — so the page lists the files themselves, each linked to its role when it has one. Searched as words, a number finds nothing useful. A number no file carries says so and searches the words. Needs `search` in HR-331.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. A narrower pattern (for example padded numbers only) misses the unpadded way most people write them.

##### HR-340 — How many characters of one Decision Making or Problem Solving item, or of one internal or external contact, does the parser keep from an archive job description?

- **We ship:** `null`
- **Configured in:** `segmentation.yaml` → `segmentation.bullet_max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** It was the code constant `_MAX_BULLET` 400, unregistered, in BOTH readers (the APSA/APEX/POLY decision, problem and connection items; the CUPE contacts table) — the third cap of the HR-308 / HR-324 family, missed when those two were lifted. Found by the v9 Bank smoke on 2026-11-20: a CUPE role's contact, exported and read back, came back cut at 400. MEASURED on the v9 Bank (parser v10, all current parses, 14,522): 4,668 documents held 5,716 items at EXACTLY 400 characters, against 160 items at 390–399 — a cut, not a length people write. Items at 400: Decision Making 4,226 (in 3,468 documents), internal contacts 1,106, external contacts 304, Problem Solving 80. ✅ Owner ruling 2026-11-20: "remove the 400 cap" — applied as `null` (every item is kept whole) and RECORDED here rather than ratified, since it is the project owner's call, not an HR signature.
- **If it changes:** Unhashed (segmentation.yaml) — moves `Segmentation.stamp`, not `rules_version`; changes what a parsed JD contains, so it needs PARSER_VERSION bumped and a re-parse (v11 is that bump). A number cuts each item at that many characters in both readers; the rewrite's fidelity table (HR-287) and the export round-trip oracle follow it. The model declares no per-item ceiling and the CUPE Builder's contact row is bounded by a form input ceiling, so no value here can fail a parse or a clone. Pinned by `test_parser_v11_list_items_uncapped.py`.

#### An earlier version of this tool chose it — also unratified

Numbers an earlier version of this software already used, which we kept. SFU has never published a scoring model, so these are **not** SFU rules and **not** industry standards — they are engineering guesses that happen to be older than the rest. They need your ruling exactly as much as the group above.

##### HR-050 — What counts as "a degree requirement" in a JD?

- **We ship:** `\b(bachelor|master|phd|doctorate|degree)\b`
- **Configured in:** `patterns.yaml` → `patterns.degree_mention`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Triggers the check that a stated degree names a discipline and allows related fields (SFU-QUAL-DEGREE-DISCIPLINE, `low`, non-blocking). Matching the bare word "degree" anywhere means "a degree of independent judgement" in a duty trips it.
- **If it changes:** Only score and the checklist; not the approval bar.

##### HR-051 — What wordings count as "allows a related or relevant discipline"?

- **We ship:** `(related|relevant)\s+(discipline|field)|or\s+other\s+relevant`
- **Configured in:** `patterns.yaml` → `patterns.related_discipline`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The other half of HR-050. A JD that says "…or a closely allied field" or "…in a comparable area" satisfies the rulebook in substance but not this pattern. Same shape of problem as the literal "equivalent combination" match (HR-042) — but this one is advisory, not blocking.
- **If it changes:** Only score and the checklist.

##### HR-059 — What are SFU's job-title seniority levels — the ladder every title is classified onto (and, later, compared and de-duplicated by)?

- **We ship:** `vp`, `chief`, `director`, `manager`, `lead`, `associate`, `assistant`
- **Configured in:** `titles.yaml` → `titles.families`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** the earlier build shipped this ladder claiming it as "SFU's official title ladder (Toolkit p18-19)". IT IS NOT IN THE RULEBOOK. docs/rulebook/sfu-jd-standards.txt has no title-family ladder at all: `chief` does not appear anywhere in it, and the only occurrence of "VP" (Part 3.5) lists VP as a RESTRICTED title — a title you may not use — not as a seniority family. So the seven rungs below are an inherited guess, and the guess is load-bearing: the ladder is the seniority dimension of title classification, it will normalize titles for dedup Tier-3 (deciding whether "Manager, Research" and "Research Lead" are the same role), and it drives the composer's facets. A missing rung is not a cosmetic gap — a ladder with no `supervisor` or `coordinator` rung cannot classify those titles at all, and they fall to `unmapped`. This is HR-029's problem (nine coded terms SFU never published, shipped as if it had) in the title dimension.
- **If it changes:** Config only — add, remove or reorder rungs in titles.yaml. Nothing here blocks approval; no gate reads it. But HR should either point us at the real SFU ladder (the Job Titling Guide / Toolkit p18-19, which this repo does not hold), confirm these seven, or replace them. NOTE the SEPARATE functional dimension (assistant / coordinator / analyst / officer / specialist / consultant / manager / associate director / director / executive) IS rulebook-sourced — Part 3.3's Application Table — and is not in question here.

##### HR-061 — Which title words signal each seniority family?

- **We ship:** `vp` → ['vice president', 'associate vice', ' avp ', ' vp ']; `chief` → ['chief', ' cio ', ' cfo ', ' cto ', ' ceo ', ' coo ']; `manager` → ['associate director', 'manager', 'supervisor']; `director` → ['director']; `lead` → ['team lead', ' lead ']; `assistant` → ['assistant']; `associate` → ['associate', 'representative']
- **Configured in:** `titles.yaml` → `titles.family_keywords`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** This is the ladder of HR-059 made operational: a rung with no keyword can never be matched, and a word missing from a rung sends every title carrying it to `unmapped`. The list is small and inherited — `supervisor` is a manager, `representative` is an associate, and nothing here recognises `coordinator`, `officer`, `analyst` or `specialist` as a seniority at all (they are the FUNCTIONAL dimension, HR-063). The space-padded entries (" vp ", " cio ") match a whole word only; the unpadded ones are substrings, so "manager" also matches "Managerial Accountant".
- **If it changes:** Config only. Adding a word makes titles carrying it classify into that family; removing one sends them to `unmapped` (visible, not silent). Advisory — no gate reads it.

##### HR-062 — SFU writes a supervisory title as "Manager, Laboratory Operations" and a non-supervisory one as "Laboratory Operations Manager" (Part 3.4). WHICH families, written first and followed by a comma, actually signal supervision?

- **We ship:** `chief`, `director`, `lead`, `manager`, `vp`
- **Configured in:** `titles.yaml` → `titles.comma_supervisory_families`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The comma FORMAT rule is SFU's (Part 3.4). The set of families it applies to is not: The earlier build chose these five. It is the guard that stops "Software Developer, Platform" reading as a supervisory title, so it must exclude non-role prefixes — but it also decides that a `lead` supervises and an `associate` does not, which is a real HR judgement nobody made. Note `lead` is in the set even though SFU's own ladder does not exist (HR-059), so this compounds an unratified default with another one.
- **If it changes:** Config only; advisory. It sets `TitleClassification.comma_supervisory`, which is surfaced to reviewers and (later) used to sanity-check a JD's Relationships section against its title. No gate reads it.

##### HR-066 — Which words in a JD's education requirement mean "graduate-level"?

- **We ship:** `phd`, `doctora`, `master`
- **Configured in:** `hay_signals.yaml` → `hay_signals.edu_high`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The single biggest contributor to the Know-How signal (HR-073 gives it 3.0 points, more than any other). Matched as substrings of the `education` qualifications only: "doctora" catches doctoral/doctorate, "master" catches master's — and also "Masters of the craft" or a "Mastercard" reconciliation duty, if either ever appeared in an education line.
- **If it changes:** Config only. Advisory: it moves a Hay SIGNAL, never a grade and never a gate.

##### HR-067 — Which words in a JD's education requirement mean "undergraduate"?

- **We ship:** `bachelor`, `undergraduate`, `degree`
- **Configured in:** `hay_signals.yaml` → `hay_signals.edu_mid`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The fallback when no graduate cue is found (2.0 points, HR-073). Note `degree` is deliberately broad and will also match "Master's degree" — harmless only because the graduate cue is tested first. A JD saying "Diploma or equivalent" scores nothing here.
- **If it changes:** Config only; advisory.

##### HR-068 — Which language in the Problem Solving section signals independent, non-routine thinking?

- **We ship:** `independent`, `judgment`, `judgement`, `novel`, `complex`, `ambiguous`, `unprecedented`, `analyze`, `analyse`, `evaluate`, `interpret`, `strategic`, `non-routine`, `creative`
- **Configured in:** `hay_signals.yaml` → `hay_signals.ps_challenge`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Each distinct phrase found adds a full point (HR-076) — more than the entire section is worth for existing — so a JD's Problem-Solving signal is close to a count of how many of these 14 words its author happened to use. It rewards a vocabulary, not a role: "Resolves novel, ambiguous, complex problems requiring independent judgment" scores 5 for one sentence. Both spellings of judgment/judgement and analyze/analyse are listed, so a JD using both would double-count.
- **If it changes:** Config only; advisory. Adding words makes the signal easier to raise.

##### HR-069 — Which language in the Problem Solving section signals routine, closely supervised work — and should it really SUBTRACT?

- **We ship:** `routine`, `defined procedure`, `established procedure`, `under supervision`, `close supervision`, `step-by-step`, `prescribed`, `clearly defined`
- **Configured in:** `hay_signals.yaml` → `hay_signals.ps_routine`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** These are the only NEGATIVE cues in the whole estimator (HR-076 weights each hit -1.0). A JD that accurately describes a junior role — "handles routine issues using established procedure, under close supervision" — is pushed to a low Problem-Solving signal, which is the intent; but the same words in a senior JD ("establishes the procedures others follow") are penalised just as hard, because the match is a bare substring with no sense of who is doing what. Note "under supervision" does NOT match "under close supervision" (the words are not adjacent) — "close supervision" is what catches it.
- **If it changes:** Config only; advisory. Setting the weight to 0 (HR-076) neutralises the list without deleting it.

##### HR-070 — Which language in the Impact of Decision Making section signals freedom to act and magnitude of impact?

- **We ship:** `without approval`, `without prior approval`, `autonomous`, `independently`, `authority`, `approve`, `sign`, `budget`, `strategic`, `organization-wide`, `institution`, `significant impact`, `accountable`, `final decision`, `discretion`
- **Configured in:** `hay_signals.yaml` → `hay_signals.acc_autonomy`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The whole Accountability signal, one point per distinct phrase (HR-079). Known quirks HR should see rather than have hidden: `sign` is a substring, so it also fires on "design" and "significant"; `approve` fires on "requires approval from the Director", which is the OPPOSITE of autonomy; and `without approval` / `without prior approval` overlap, so "without prior approval" scores one, not two ("without approval" is not a substring of it). `institution` fires on the boilerplate word "institution" wherever it appears.
- **If it changes:** Config only; advisory — this can never produce a grade.

##### HR-071 — Which Toolkit skill modifiers count as "advanced" depth for the Know-How signal?

- **We ship:** `advanced`, `expert`
- **Configured in:** `hay_signals.yaml` → `hay_signals.advanced_skill_modifiers`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** SFU's Toolkit defines the skill modifier scale (basic / intermediate / advanced / expert). Which END of it counts as depth is the earlier build's call: `intermediate` scores nothing today, so a JD requiring six intermediate skills reads as no more skilled than one requiring none.
- **If it changes:** Config only; advisory.

##### HR-072 — Which Toolkit knowledge modifiers count as top-level knowledge?

- **We ship:** `excellent`
- **Configured in:** `hay_signals.yaml` → `hay_signals.excellent_knowledge_modifiers`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The knowledge scale is excellent / working / none. Only `excellent` scores (1.0, HR-073) — `working` knowledge contributes nothing at all.
- **If it changes:** Config only; advisory.

##### HR-082 — Are these the education levels JD Bank recognises, in this order — high school < associate < bachelors < masters < phd?

- **We ship:** `high_school`, `associate`, `bachelors`, `masters`, `phd`
- **Configured in:** `comparison.yaml` → `comparison.education_ladder`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** This is the ONE education ladder in the rulebook, and it is an ordinal scale, not a list: a rung's position IS its value. Drift reads an education change off it (HR-100's sibling escalation) and similarity measures how far apart two roles sit on it. The earlier build held the same fact twice — a name->ordinal dict in drift.py and a tuple in similarity.py — with nothing keeping them in step. Re-ordering it, or inserting a rung, silently re-scales both. SFU's rulebook names no education ladder; it requires the minimum education be STATED (Part 5), not that it be graded.
- **If it changes:** Config only, but it re-scales two metrics at once. Adding a rung (e.g. a professional designation) also widens the ladder, which shrinks every education distance in `seniority_closeness` — a JD Bank-wide effect from a one-line edit. Each rung needs a matching cue list (HR-083); the loader refuses a rung with no cues.

##### HR-083 — Which words in a free-text qualification place it on each rung of the education ladder — and is "degree", with no adjective, a bachelors?

- **We ship:** `high_school` → ['high school', 'high-school', 'secondary school']; `associate` → ['associate', 'diploma']; `bachelors` → ['bachelor', 'bsc', 'b.sc', 'undergraduate', 'baccalaureate', 'degree']; `masters` → ['master', 'msc', 'm.sc', 'mba']; `phd` → ['phd', 'ph.d', 'doctora', 'dphil']
- **Configured in:** `comparison.yaml` → `comparison.education_text_cues`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** These substrings are how a written requirement ("Master's degree in a related discipline") becomes a rung. The cues are tried MOST-SENIOR FIRST — derived from the ladder, not written down separately — which is the only reason that example reads as `masters` and not as the generic `degree` -> `bachelors` rung. Two judgement calls are baked in: bare "degree" counts as a bachelors (an SFU JD that says "university degree" gets a rung it never asked for), and "diploma" is an associate (SFU's own usage varies). An unrecognised requirement yields NO level, and drift then never escalates on it — deliberately conservative.
- **If it changes:** Config only. Note the cross-file guard: `hay_signals.yaml`'s education cues (`edu_high` / `edu_mid`) must all appear here, so DELETING a cue that Hay also reads is a LOAD ERROR, not a silent Know-How regression.

##### HR-093 — At what similarity score do we call two JDs a CLONE (identical role, no re-evaluation needed)?

- **We ship:** `0.92`
- **Configured in:** `comparison.yaml` → `comparison.clone_threshold`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The most consequential number in this file, because its verdict goes to Compensation: "clone" means no Hay re-evaluation. SFU's actual cloning rule (Toolkit p10, via sfu-reference.md §4) is an IDENTITY check — identical duties AND supervisor AND title AND qualifications — and the earlier build replaced it with a 0.92 cosine plus same-title plus same-department. A score can be 0.92 while the duties differ. This is an approximation of a rule SFU wrote precisely, and it is ours. ⚠ MEASURED ON THIS CORPUS AND FOUND WRONG (Phase 3.3, HANDOFF 2026-07-13). Over 300 random JDs, EXCLUDING self AND excluding exact-duplicate content (different `text_sha256`, so Tier-1's 1,972 byte-identical files cannot inflate this): the nearest non-identical neighbour's document cosine is min 0.877 · p10 0.953 · median 0.988 — 98% (250/255) sit AT OR ABOVE 0.92. A 0.92 bar declares almost the whole archive a clone of something; document-level cosine barely discriminates at all on a corpus where every JD is written in the same register, the same template, the same vocabulary. Tier-2 (`dedup.yaml`) does NOT use this value — it scores exact shingle Jaccard, never cosine (HR-138) — and its OPTIONAL cosine confirm (HR-139, shipped OFF for the identical reason) is a separate, freshly measured number, not this one. This threshold must be RE-DERIVED against the real vector distribution before Tier-3 (embedding + skill similarity) uses it for anything — carrying the earlier 0.92 forward unexamined would have been exactly the "faithful port, wrong here" trap (CLAUDE.md, the `render.py` lesson).
- **If it changes:** Advisory today (nothing calls it — Tier-2 does not read it, and Tier-3 does not exist yet). Before it is EVER shown to a reviewer, or used to gate anything, the honest fix may be to stop approximating: check the identity conditions SFU actually names, and use the score only to shortlist candidates. At minimum, any future caller must re-derive this against the measured nearest-neighbour distribution above (median 0.988) rather than trust the inherited the earlier build number — 0.92 is below the P10 of ordinary non-duplicate neighbours on this corpus, so it would not merely mis-calibrate, it would invert: it declares typical dissimilar JDs "close" more often than not.

##### HR-097 — Is a pair of near-duplicate JDs already a "cluster", or does it take three?

- **We ship:** `2`
- **Configured in:** `comparison.yaml` → `comparison.min_cluster_size`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** A singleton has nothing to be redundant WITH, so it is not a cluster — that much is definitional. Whether a mere PAIR is worth harmonizing into a canonical JD is not: it is an HR judgement about where the Bank's effort goes, and the earlier build settled it with an inline `>= 2`.
- **If it changes:** Config only. Raising it to 3 hides every two-JD redundancy from the Bank — which may be most of the archive's real duplication (two departments with the same Coordinator role).

##### HR-098 — How much can a posting's skill set diverge from its canonical role before the drift is called MINOR?

- **We ship:** `0.25`
- **Configured in:** `comparison.yaml` → `comparison.drift_minor_at`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** A Jaccard distance of 0.25 — one skill added to a set of three. The earlier build tuned this conservatively (prefer calling a borderline case "minor" over crying "major"). SFU's rulebook has no skill-churn metric at all: it says a JD should be reviewed annually and that "major revisions can trigger re-evaluation" (l.22), and quantifies nothing.
- **If it changes:** Config only; drift is ADVISORY and blocks nothing (it flags a posting worth a second look at review time). Nothing reads it yet — a JD Bank JD has no skill set.

##### HR-099 — And at what divergence is a posting's drift MAJOR — i.e. worth a re-evaluation conversation?

- **We ship:** `0.5`
- **Configured in:** `comparison.yaml` → `comparison.drift_major_at`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Half the skill set changed. It is the number that decides which postings appear on a reviewer's "these have drifted" list, so it sets the review workload. The loader enforces minor < major.
- **If it changes:** Config only; advisory. Same caveat as HR-098 — this is a metric SFU never published.

##### HR-100 — How many years may a posting's experience bar move from its canonical role's before it counts as a change to the technical knowledge required?

- **We ship:** `2`
- **Configured in:** `comparison.yaml` → `comparison.material_years_delta`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** SFU's re-evaluation criteria (as the earlier build recorded them from Toolkit p26 — NOT in the rulebook this repo ships) make "qualifications that change the technical knowledge required" a major trigger in its own right, whatever the skills did. The earlier build keyed that on two signals and QUANTIFIED one of them itself: a >= 2-year move. SFU does not quantify it anywhere. The 2 is ours.
- **If it changes:** Config only; advisory. An escalation fires only when BOTH sides state a number, so a missing requirement never manufactures drift.

##### HR-101 — Is a change of MORE THAN 5 direct reports a material change of supervisory scope?

- **We ship:** `5`
- **Configured in:** `comparison.yaml` → `comparison.material_reports_delta`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** This is the entry most likely to be mistaken for an SFU standard, so: The earlier build cited it to "SFU's explicit supervisory-scope threshold (Toolkit p23-24)", and the rulebook in this repo contains NO such rule — no re-evaluation criteria at all. The only direct-reports number in it is Part 2G's drafting advice to state an "approximate range only (e.g. up to 10 direct reports)". The threshold may well be SFU's; we cannot show it from what we hold, so it is registered as inherited calibration and NOT as a rulebook transcription (the HR-029 / HR-059 rule).
- **If it changes:** Config only; advisory. If SFU confirms the Toolkit rule, this entry becomes `ratified` with a source — that is the win condition, and it needs the Toolkit PDF, not a code change.

#### SFU's published standard — but read the caveats

The value is SFU's own, from the JD Toolkit or the official template — but *what we do about a breach* (whether it merely costs points or actually blocks approval, and how widely we search for it) is still ours. Each entry says which part is which.

##### HR-063 — What are the functional title types — SFU's Job-Title Application Table?

- **We ship:** `assistant`, `coordinator`, `analyst`, `officer`, `specialist`, `consultant`, `manager`, `associate_director`, `director`, `executive`
- **Configured in:** `titles.yaml` → `titles.functions`
- **Where the default came from:** SFU's published standard (Part 3.3)
- **Why it matters:** The SECOND, independent title dimension: what the title *word* means, as against how senior it is. "Data Analyst" has no rung on the seniority ladder (family `unmapped`) but a perfectly clear function (`analyst`). Unlike the ladder of HR-059 this table IS SFU's — it is transcribed from the Total Comp Learning Series' Application Table — so the question for HR is not "is this right" but "is this still current, and is it complete". A missing row means every title using that word falls to `unmapped`.
- **If it changes:** Config plus a one-line type change: `jd_core.models.bank.TitleFunction` is the type mirror of this list and the loader REFUSES TO START if the two disagree, so a row cannot be added to the YAML alone. Advisory — no gate reads it.

##### HR-065 — Which words in a title map it onto each functional type?

- **We ship:** `executive` → ['executive']; `associate_director` → ['associate director']; `director` → ['director']; `manager` → ['manager']; `consultant` → ['consultant']; `specialist` → ['specialist']; `officer` → ['officer']; `analyst` → ['analyst']; `coordinator` → ['coordinator']; `assistant` → ['assistant']
- **Configured in:** `titles.yaml` → `titles.function_keywords`
- **Where the default came from:** SFU's published standard (Part 3.3)
- **Why it matters:** Each function is matched by its own name, so the keywords are a direct transcription of the Application Table's title words — that part is SFU's. What is NOT SFU's is that they are matched as bare substrings anywhere in the title: "Chief Information Officer" therefore reads as function `officer`, and any title containing "Assistant" reads as `assistant` however senior it is. HR should confirm the words; the matching strategy is ours to answer for.
- **If it changes:** Config only; advisory. Every keyword must belong to a function that exists in HR-063 or the rulebook fails to load.

##### HR-248 — What duration scale do the CUPE form's contacts (section 8) and effort (section 10) tables use?

- **We ship:** `< 1 hour`, `1-2 hours`, `> 2 hours`
- **Configured in:** `cupe_form.yaml` → `cupe_form.table_durations`
- **Where the default came from:** SFU's published standard (SFU HR "WJQ Custom Part I" (S13), sections 8 and 10: "less than 1 hour at a time, 1-2 hours at a time, more than 2 hours at a time"; spelled as HR's Dec-2024 sample (S20) prints it ("< 1 hour", "1-2 hours").)
- **Why it matters:** Sections 8 and 10 are TABLES on HR's form — type / duration / frequency — and the Builder collected them as free text, so the export printed the durations blank. The three levels are HR's. The spellings are HR's sample's, except "> 2 hours", which is ours in the same style: the sample has no row at that level.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. A value removed here makes drafts that use it refuse to assemble (visibly, with this id). The parser stores these cells as text, so any spelling re-ingests.

##### HR-249 — What frequency scale do the CUPE form's tables use (contacts, effort, and the working-conditions exposures)?

- **We ship:** `Occasional`, `Frequent`, `Continuous`
- **Configured in:** `cupe_form.yaml` → `cupe_form.table_frequencies`
- **Where the default came from:** SFU's published standard (SFU HR "WJQ Custom Part I" (S13), sections 8, 10 and 11: "occasional, frequent, or continuous"; capitalised as HR's Dec-2024 sample (S20) prints them.)
- **Why it matters:** The same three words on all four of the form's frequency columns. Collected as a choice so the export fills HR's column instead of printing it blank.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. As HR-248.

##### HR-252 — Must a CUPE author who marks the equivalency "not acceptable" give the reason before the draft can be checked?

- **We ship:** `true`
- **Configured in:** `cupe_form.yaml` → `cupe_form.equivalency_rationale_required`
- **Where the default came from:** SFU's published standard (CUPE JD Writing Guide & Glossary (S14), section 13: "If you make this choice, you must describe the rationale." HR's template (S13): "…is not acceptable because: (please explain)".)
- **Why it matters:** Section 13 asks the author to tick whether an equivalent combination of education, certification and experience is acceptable, and to explain if it is not; the Builder had neither. J2 adds the choice, the explanation, the certification / program of study and the NUMBER of years. With this on, "not acceptable" with no explanation is refused with this id rather than exported with a blank where HR requires a reason.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. false lets such a draft export with the explanation line blank. ⚠ PARSER LIMIT: the WJQ parser drops the equivalency OPTION lines as form instructions (`wjq.instruction_markers`: "an equivalent combination of"), so the tick does not survive a re-ingest of the export; the explanation line does. Pinned by `test_not_acceptable_equivalency_needs_its_rationale`.

### Engineering settings — recorded here so they cannot drift

Model names, dimensions, timeouts, retries, text-matching patterns and search index settings. **These are not policy and you should not be asked to rule on them** — a wrong value here is an engineering bug, not a decision. They are listed only because the same build check covers every setting we ship, which is what stops any of them changing quietly.

| ID | Decision | Default | Where the default came from |
|---|---|---|---|
| [HR-026](#hr-026) | How many offending items should a single finding name before it says "and others"? | `5` | an earlier version of this tool |
| [HR-027](#hr-027) | How many rule ids may a blocked-approval reason cite? (A second, independent copy of HR-026.) | `5` | an earlier version of this tool |
| [HR-060](#hr-060) | When a job title carries TWO seniority words — "Associate Director" is both an associate and a director — which one decides the family? | *7 entries — see below* | an earlier version of this tool |
| [HR-064](#hr-064) | "Executive Director" and "Associate Director" both contain "Director". Which functional type wins? | *10 entries — see below* | an earlier version of this tool |
| [HR-073](#hr-073) | How much is each Know-How signal worth? | *7 entries — see below* | an earlier version of this tool |
| [HR-074](#hr-074) | How many advanced skills is "many", and how many qualification kinds is "broad"? | `advanced_skills_for_many` → 3; `qualification_kinds_for_broad` → 4 | an earlier version of this tool |
| [HR-075](#hr-075) | At what Know-How score does a role read as moderate, and at what score high? | `moderate` → 3.0; `high` → 5.0 | an earlier version of this tool |
| [HR-076](#hr-076) | How much is each Problem-Solving signal worth — and how much does routine language cost? | `section_item` → 0.5; `challenge_hit` → 1.0; `routine_hit` → -1.0 | an earlier version of this tool |
| [HR-077](#hr-077) | How many Problem Solving entries are worth scoring before length stops counting? | `section_items_scored` → 3 | an earlier version of this tool |
| [HR-078](#hr-078) | At what Problem-Solving score does a role read as moderate, and at what score high? | `moderate` → 1.5; `high` → 3.0 | an earlier version of this tool |
| [HR-079](#hr-079) | How much is each Accountability signal worth? | `section_item` → 0.5; `autonomy_hit` → 1.0; `supervisory_scope` → 2.0; `external_breadth` → 1.0 | an earlier version of this tool |
| [HR-080](#hr-080) | How many Impact-of-Decision-Making entries are scored, and how many external relationships count as "breadth of impact"? | `section_items_scored` → 3; `external_for_breadth` → 3 | an earlier version of this tool |
| [HR-081](#hr-081) | At what Accountability score does a role read as moderate, and at what score high? | `moderate` → 2.0; `high` → 4.0 | an earlier version of this tool |
| [HR-084](#hr-084) | How much of the JD-similarity score is the summary-embedding cosine? | `0.45` | an earlier version of this tool |
| [HR-085](#hr-085) | How much of the JD-similarity score is idf-weighted skill overlap? | `0.45` | an earlier version of this tool |
| [HR-086](#hr-086) | How much of the JD-similarity score is seniority (experience + education) closeness? | `0.1` | an earlier version of this tool |
| [HR-087](#hr-087) | When two skills are not the same but belong to the same ontology family (postgresql / mysql), what fraction of an exact match do they earn? | `0.5` | an earlier version of this tool |
| [HR-088](#hr-088) | Which ontology families are so generic that sharing one is worth nothing — currently "other" and "domain"? | `domain`, `other` | an earlier version of this tool |
| [HR-089](#hr-089) | Which title words are ignored when two titles are compared for sameness — is "Senior Developer II" the same title as "Developer"? | *21 entries — see below* | an earlier version of this tool |
| [HR-090](#hr-090) | When a JD does not state an experience bar or an education level, how close do we assume the two roles are — currently 0.7 out of 1? | `0.7` | an earlier version of this tool |
| [HR-091](#hr-091) | How many years of experience apart must two roles be before they count as completely different in seniority? | `10.0` | an earlier version of this tool |
| [HR-092](#hr-092) | How similar must two JDs be before we show one as a "similar role" at all (the noise floor)? | `0.6` | an earlier version of this tool |
| [HR-094](#hr-094) | How much DISTINCTIVE skill overlap must two JDs share before they may be merged into one cluster? | `0.3` | an earlier version of this tool |
| [HR-095](#hr-095) | How strong must an edge be to merge two JDs into a redundancy cluster (the floor, independent of the noise floor)? | `0.8` | an earlier version of this tool |
| [HR-096](#hr-096) | DERIVED — the effective cluster threshold: max(sim_threshold, cluster_threshold_floor). Is a derived-not-duplicated threshold the right shape? | `0.8` | an earlier version of this tool |
| [HR-102](#hr-102) | How is a years-of-experience requirement read out of free text — is "3+ years" a 3? | *a text pattern — see below* | an earlier version of this tool |
| [HR-103](#hr-103) | How is a direct-reports count read out of a free-text supervisory statement? | *a text pattern — see below* | an earlier version of this tool |
| [HR-108](#hr-108) | When a document's formatting splits a phrase in two, may a scanner still read it as one phrase — and if so, may it read ACROSS a paragraph break? | `false` | we chose it |
| [HR-112](#hr-112) | A JDFN filename carries TWO dates. Which one says "this is the current version of this position"? | `true` | we chose it |
| [HR-114](#hr-114) | What counts as a position ID in a filename? | *a text pattern — see below* | we chose it |
| [HR-115](#hr-115) | How is a file's date read out of its name? | *a text pattern — see below* | we chose it |
| [HR-116](#hr-116) | A filename can bundle SEVERAL positions into one document. Which position does that document belong to? | `first` | we chose it |
| [HR-117](#hr-117) | How is a JD's REVISION date read out of its name? | *a text pattern — see below* | we chose it |
| [HR-118](#hr-118) | How is the employee group (APSA / APEX / CUPE / POLY) read out of a name? | *a text pattern — see below* | we chose it |
| [HR-123](#hr-123) | When N archive files are BYTE-IDENTICAL, how is that fact recorded — as N-1 edges to one representative file (a star), or as an edge between every pair (a clique)? | `star` | we chose it |
| [HR-124](#hr-124) | Which embedding model turns a parsed JD's text into the vector JD Bank stores and searches on? | `nomic-embed-text` | we chose it |
| [HR-125](#hr-125) | How many dimensions does an embedding have, and does everything that needs to agree on that number actually agree? | `768` | we chose it |
| [HR-126](#hr-126) | How much of a parsed JD's serialized text is actually sent to the embedding model before it is truncated? | `10000` | we chose it |
| [HR-127](#hr-127) | How short can one section's text be before it is not worth giving its own embedding at all? | `40` | we chose it |
| [HR-128](#hr-128) | Does the JD's TITLE become part of the whole-document embedding, or is the document vector title-agnostic like the rest of the similarity score? | `false` | we chose it |
| [HR-129](#hr-129) | Which parts of a parsed JD make up the WHOLE-DOCUMENT text an embedding model sees? | *7 entries — see below* | we chose it |
| [HR-130](#hr-130) | Which sections get their OWN separate embedding (a `JDSection` node), in addition to the whole-document vector? | `position_summary`, `duties`, `qualifications` | we chose it |
| [HR-131](#hr-131) | What TEXT does Tier-2 compare — the raw extracted (incumbent-scrubbed) text, or the parsed JD serialized the way Phase 3.2b embeds it? | `raw_clean` | we chose it |
| [HR-132](#hr-132) | How many consecutive words make up one shingle — the unit Tier-2's Jaccard similarity is computed over? | `5` | we chose it |
| [HR-133](#hr-133) | Is SFU's own mandated boilerplate (About-SFU / territorial acknowledgement / Employment Equity) cut out of a JD's text before it is shingled? | `true` | we chose it |
| [HR-134](#hr-134) | How few shingles can a document have before Tier-2 refuses to build a MinHash signature for it at all? | `20` | we chose it |
| [HR-135](#hr-135) | How many MinHash permutations make up one document's signature? | `128` | we chose it |
| [HR-136](#hr-136) | How many LSH bands is a MinHash signature split into? | `16` | we chose it |
| [HR-137](#hr-137) | How many MinHash values make up one LSH band (the other half of the S-curve, alongside `bands`)? | `8` | we chose it |
| [HR-138](#hr-138) | At what EXACT-Jaccard shingle similarity does a candidate pair become a `DedupEdge` at `tier=NEAR_DUPLICATE`? | `0.85` | we chose it |
| [HR-139](#hr-139) | Does Tier-2 additionally require a minimum DOCUMENT COSINE similarity (Neo4j vectors) before a Jaccard-qualifying candidate becomes an edge? | `null` | we chose it |
| [HR-140](#hr-140) | Does Tier-2 compare DISTINCT CONTENTS (one unit per Tier-1 sha256 group) or every individual FILE? | `content` | we chose it |
| [HR-141](#hr-141) | How do we recognise that a job description is on SFU's CUPE / Weighted Job Questionnaire template rather than the APSA/APEX/POLY one? | `WEIGHTED JOB QUESTIONNAIRE` | we chose it |
| [HR-144](#hr-144) | What are the 14 section headings of the WJQ template, and how is each recognised (numbering, `(CONTINUED)` recurrence, line-wrap)? | *14 entries — see below* | we chose it |
| [HR-146](#hr-146) | How is each WJQ qualification classified as education / experience / skill / ability? | `education` → ['formal education']; `experience` → ['number of years', 'years of minimum experience', 'minimum experience']; `skill` → ['occupational skill']; `ability` → ['occupational requirement'] | we chose it |
| [HR-147](#hr-147) | Which WJQ POSITION IDENTIFICATION field labels supply the JD's title, department, position number and grade? | `title` → ["Department's Position Title", 'Department’s Position Title', 'Departments Position Title', 'Department Position Title', 'Position Title']; `department` → ['Department Name', 'Department Name/Section', 'Department Name/ Section', 'Department Name /Section']; `position_number` → ['Position Number(s)', 'Position Number']; `grade` → ['Classification & Grade Approved', 'Classification and Grade Approved'] | we chose it |
| [HR-148](#hr-148) | What employee group does the WJQ marker imply? | `cupe` | we chose it |
| [HR-150](#hr-150) | Which noise tokens are stripped from the skill keyword-bag? | *20 entries — see below* | we chose it |
| [HR-151](#hr-151) | What is the minimum length of a skill keyword? | `3` | we chose it |
| [HR-152](#hr-152) | Are SPELLED-OUT year counts ("five years") read as an experience bar, and which words map to which numbers? | *20 entries — see below* | we chose it |
| [HR-158](#hr-158) | What blended similarity score must two JDs reach before they are recorded as the SAME ROLE (role-equivalent)? | `0.5` | we chose it |
| [HR-159](#hr-159) | How many nearest neighbours per JD are generated as role-equivalence CANDIDATES? | `25` | we chose it |
| [HR-160](#hr-160) | Should every Tier-2 near-duplicate pair be treated as a guaranteed role-equivalence candidate? | `true` | we chose it |
| [HR-161](#hr-161) | Which dedup tiers (exact, near-duplicate, role-equivalent) may connect two JDs into the same role cluster? | `exact`, `near_duplicate`, `role_equivalent` | we chose it |
| [HR-162](#hr-162) | How strong must a role-equivalence (Tier-3) edge be before it is allowed to MERGE two JDs into the same cluster? | `0.75` | we chose it |
| [HR-171](#hr-171) | At what token-Jaccard similarity should two DUTY statements be treated as the same duty and collapsed onto one representative? | `0.7` | we chose it |
| [HR-176](#hr-176) | Which self-hosted chat model should rewrite a merge draft into cleaner, template-faithful prose? | `gpt-oss:120b` | we chose it |
| [HR-177](#hr-177) | At what sampling temperature should the rewrite model run? | `0.0` | we chose it |
| [HR-178](#hr-178) | What token budget should one rewrite completion get? | `8192` | we chose it |
| [HR-179](#hr-179) | How many times should an invalid-JSON rewrite response be re-requested before the pass gives up? | `1` | we chose it |
| [HR-180](#hr-180) | Which prompt template should the rewrite pass use? | `jd_harmonize_v5` | we chose it |
| [HR-182](#hr-182) | How should the guard decide a rewritten qualification is grounded in the merge draft's vocabulary? | `token_overlap` | we chose it |
| [HR-183](#hr-183) | What fraction of a rewritten qualification's content tokens must be grounded in the merge draft for it to be kept? | `0.5` | we chose it |
| [HR-185](#hr-185) | Which self-hosted chat model should run the nuanced quality audit of a JD? | `gpt-oss:120b` | we chose it |
| [HR-186](#hr-186) | At what sampling temperature should the quality-audit model run? | `0.0` | we chose it |
| [HR-187](#hr-187) | What token budget should one quality-audit completion get? | `2048` | we chose it |
| [HR-188](#hr-188) | How many times should an invalid-JSON audit response be re-requested before the pass gives up? | `1` | we chose it |
| [HR-190](#hr-190) | Which prompt template should the quality-audit pass use? | `jd_quality_v1` | we chose it |
| [HR-191](#hr-191) | How hard should the reasoning model think before rewriting a merge draft — and should we constrain its reasoning effort at all? | `null` | we chose it |
| [HR-192](#hr-192) | How hard should the reasoning model think before running the nuanced quality audit? | `low` | we chose it |
| [HR-193](#hr-193) | When a JD's serialized text is still too long for the embedding model AFTER `max_chars` truncation, what shorter lengths do we retry before giving up? | `8000`, `6000`, `4000` | we chose it |
| [HR-196](#hr-196) | How much must an author have written before the Builder goes looking for existing roles that resemble their draft? | `500` | we chose it |
| [HR-197](#hr-197) | How long should the Builder wait for the "roles SFU already has" panel before giving up on it and showing the compliance result without it? | `5.0` | we chose it |
| [HR-198](#hr-198) | How long should the archive search wait for the search index before it gives up and tells the author to try again? | `10.0` | we chose it |
| [HR-199](#hr-199) | How long should the Builder's "improve my summary" assistant wait for the writing model before it gives the author their page back? | `60.0` | we chose it |
| [HR-233](#hr-233) | What counts as a CUPE numeric pay grade printed on a JD? | *a text pattern — see below* | we chose it |
| [HR-234](#hr-234) | What counts as a filled JDFN "Classification & Grade Approved:" value? | *a text pattern — see below* | we chose it |
| [HR-235](#hr-235) | What counts as the modern JDFN identification-block `Grade:` field? | *a text pattern — see below* | we chose it |
| [HR-236](#hr-236) | Which employee groups record a parsed grade under their OWN scheme name, and which fall back to `unknown`? | `apsa`, `apex`, `poly` | we chose it |
| [HR-237](#hr-237) | When someone types a search into the JD Bank library, how many of the closest roles by MEANING should it consider after the roles whose title matches? | `100` | we chose it |
| [HR-241](#hr-241) | When nobody's job title contains the words someone typed into a search, how closely must a title's spelling match each of those words before we offer it as "similar spelling"? | `0.5` | we chose it |
| [HR-242](#hr-242) | How fast must the Builder's "start from an existing JD" search answer — in the slowest one in twenty searches — before the system check counts it as too slow? | `1.0` | we chose it |
| [HR-273](#hr-273) | How closely must a sentence match SFU's boilerplate (About SFU, the territorial acknowledgement, the Employment Equity statement) for the rewrite to treat it as boilerplate — words that may not support any claim about the role? | `0.8` | we chose it |
| [HR-274](#hr-274) | Which other wordings of SFU's boilerplate, beyond the ones the validator checks, should the rewrite treat as boilerplate? | `We acknowledge the traditional territories of the Coast Salish peoples, on whose lands the SFU campuses reside.` | we chose it |
| [HR-275](#hr-275) | Which of the old job-description questionnaire's own instructions to the person filling it in should the rewrite remove from what it reads? | *33 entries — see below* | we chose it |
| [HR-276](#hr-276) | When a converter has wrapped a long questionnaire instruction over several list lines, how many of its words must one line hold before the rewrite treats that run of lines as the instruction? | `6` | we chose it |
| [HR-277](#hr-277) | Which everyday words ("the", "and", "for", "such" …) should NOT count as evidence when the rewrite checks that a reworded point comes from the source, or that a source point is still in the draft? | *55 entries — see below* | we chose it |
| [HR-285](#hr-285) | Should "monitors" and "monitor", "manages" and "manage" count as the same word when deciding whether the LLM kept a source sentence? | *5 entries — see below* | we chose it |
| [HR-286](#hr-286) | After which abbreviations should the rewrite NOT treat a full stop as the end of a sentence? | *13 entries — see below* | we chose it |
| [HR-287](#hr-287) | Which pieces of source text are FRAGMENTS — lead-ins like "Makes decisions regarding", or continuation lines like "(e.g. lab power supplies, …," — that must never be put back into a draft on their own? | *a text pattern — see below* | we chose it |
| [HR-288](#hr-288) | When the LLM writes a contact together with its duration and frequency ("Graduate Students – < 1 hour, Frequent"), how many neighbouring source lines may that one contact be checked against? | `3` | we chose it |
| [HR-291](#hr-291) | Which text in a source job description is the document's own page header or footer (its position number, page number, "Continued"), to be set aside before the LLM rewrite rather than treated as part of the role? | *a text pattern — see below* | we chose it |
| [HR-302](#hr-302) | How much of a rewritten qualification line must a source line share before the line takes that source line's kind? | `0.5` | we chose it |
| [HR-303](#hr-303) | On a form where a qualification's kind is a reading of its words (the APSA form), which opening words name that kind (Knowledge…, Skills…, Ability…), so that the rewrite does not relabel the line to another kind? | `jdfn` → {'knowledge': ['knowledge'], 'skill': ['skill', 'skills', 'skilled'], 'ability': ['ability', 'able']} | we chose it |
| [HR-304](#hr-304) | How similar must two rewritten duties be before the rewrite merges them to fit the form's duty limit, rather than listing the surplus duty for the reviewer? | `0.2` | we chose it |
| [HR-316](#hr-316) | Which self-hosted chat model should read search queries? | `gpt-oss:20b` | we chose it |
| [HR-317](#hr-317) | At what sampling temperature should the search-query model run? | `0.0` | we chose it |
| [HR-318](#hr-318) | How hard should the search-query model reason before answering? | `low` | we chose it |
| [HR-319](#hr-319) | What reply budget, in tokens, does one search-query plan get? | `300` | we chose it |
| [HR-320](#hr-320) | How many times is an invalid plan reply re-asked with a repair nudge? | `0` | we chose it |
| [HR-321](#hr-321) | How long may the whole search-query plan call take before the page is rendered without it? | `6.0` | we chose it |
| [HR-322](#hr-322) | Which versioned prompt pair does the search-query plan use? | `jd_search_plan_v1` | we chose it |
| [HR-323](#hr-323) | How many title keywords may one search run, including the words as typed? | `4` | we chose it |
| [HR-325](#hr-325) | How are the positions listed at the START of a job description's file name read? | *a text pattern — see below* | we chose it |
| [HR-326](#hr-326) | How is a position LABELLED in a file name ("Pos. 1433", "Position #…") read? | *a text pattern — see below* | we chose it |
| [HR-327](#hr-327) | What is the largest number that can be a position number? | `999999` | we chose it |
| [HR-329](#hr-329) | Is a short number after a `^` in a file name a position, or a suffix? | `3` | we chose it |
| [HR-330](#hr-330) | Should a bare number elsewhere in a file name (not at the start, not labelled) be read as a position? | `false` | we chose it |
| [HR-341](#hr-341) | What is the smallest context window (prompt plus reasoning plus reply, in tokens) the inference host must give the chat model before a rewrite pass runs? | `32768` | we chose it |
| [HR-342](#hr-342) | How long may one request to the writing model, during the background pass that drafts and checks job descriptions, wait for a reply before it counts as failed? | `300.0` | we chose it |
| [HR-343](#hr-343) | How much of the writing model must be loaded on the inference host's graphics card, rather than its ordinary processor, before the background drafting pass may start? | `1.0` | we chose it |

#### We chose it — nobody has ratified these

We picked these because the system needed *a* value. There is no SFU precedent behind any of them. **Start here.**

##### HR-108 — When a document's formatting splits a phrase in two, may a scanner still read it as one phrase — and if so, may it read ACROSS a paragraph break?

- **We ship:** `false`
- **Configured in:** `textnorm.yaml` → `textnorm.collapse_across_paragraph_break`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's rulebook was written for people reading Word documents; our scanners read an `antiword` dump. `antiword` HARD-WRAPS the legacy `.doc` corpus, so a JD that plainly says "…or an equivalent combination of education, training and experience…" reaches the scanner as "equivalent\n      combination" — and was reported as MISSING the equivalency path. MEASURED on the real archive (a random 400-document `.doc` sample, extracted through our own ingest): SFU-QUAL-EQUIVALENT fired 74 times, and 39 of those are this artefact — 9.75% of legacy JDs marked down for text they plainly contain. Exactly the HR-058 defect in a new place: penalising a JD for how a converter wrapped it. So a whitespace RUN collapses to one space and the wrongly-missing text is found (the same sample also GAINS 3 findings the wrap was hiding — 1 leftover "start with an action verb…" template instruction, 2 real "may include" phrases — all three verified genuine). THE DECISION IS HOW FAR THE COLLAPSE GOES. Collapse across a PARAGRAPH break too and normalization starts INVENTING findings out of two unrelated paragraphs. All three of these are real, and none fire under the shipped default: "Decides what" + "By whom is set elsewhere." becomes the placeholder marker "what by", which feeds the NON-OVERRIDABLE no-placeholders gate (HR-047) — a permanently un-approvable JD, no waiver, manufactured by a text transform; "Duties may" + "Include other tasks." becomes the banned phrase "may include" (medium, -10); and "Coordinates on" + "call centre staffing." becomes a working-condition marker. We ship `false`: collapse a wrap, treat a blank line as a boundary a term cannot cross.
- **If it changes:** Set it `true` and a term may match across a paragraph break: a phrase an extraction split across paragraphs is caught, at the price of the three invented findings above (one of them non-overridable). What it does NOT cost today: on the same 400-`.doc` / 599-`.docx` archive samples, `true` and `false` produce BYTE-IDENTICAL findings — no archive document currently has a term straddling a paragraph break. So the boundary costs nothing of the antiword win and is pure insurance against the invented-finding class. That result is NOT vacuous: the boundary is actually exercised on 100% of the `.doc` corpus (498/498 carry blank lines) and on 47% of `.docx` (373/799) — it engages, and still changes nothing. ⚠ SEPARATELY, A PARTIAL GAP AND NOT A DECISION: a paragraph break is detected as a BLANK LINE. `ingest/extract.py` joins `.docx` paragraphs with a single "\n" and drops empty ones — but `if p.text` only drops the TRULY empty ones, so a whitespace-only paragraph (" ") survives and yields "\n \n", which IS a boundary. Measured on 799 archive `.docx`: 101 carry a literal blank line, 329 a whitespace-only paragraph, and 373 (47%) do get a paragraph boundary. The gap is the OTHER ~53%, whose adjacent paragraphs are separated by a single "\n" and are therefore still joined for matching. It protects the legacy `.doc` corpus in full, which is where the wrapping problem actually lives. Closing the `.docx` half means changing the extractor's paragraph separator, which rewrites stored raw text the segmenter reads: a separate change, on the backlog. Note finally what is NOT here. Dropping zero-width characters, soft hyphens and BOMs, and folding smart quotes and ligatures to ASCII, are MECHANICAL text facts, not decisions — there is no defensible rulebook in which "comp<zero-width-space>assionate" escapes a scan for "compassionate" — so they live in code and are not configurable. They also move almost nothing on today's archive: 600 sampled `.docx` carry ZERO such characters. This entry is the part of the fold that actually changes findings.

##### HR-112 — A JDFN filename carries TWO dates. Which one says "this is the current version of this position"?

- **We ship:** `true`
- **Configured in:** `segmentation.yaml` → `segmentation.prefer_revision_date_for_version`
- **Where the default came from:** we chose it
- **Why it matters:** The archive is a revision history, not a set of current JDs: the census (§7b) counts ~8,160 files that are a non-first version of an already-seen position. The `latest_per_position` population exists to recover the CURRENT JD for each position, and "latest" needs a date. A JDFN filename gives two — the leading (original / effective) YYYYMMDD and the trailing `JDFN_<GROUP>_<YYYYMMDD>` revision date. We take the revision date when there is one. MEASURED: 4,494 real files carry a revision token, and on 2,857 of them the revision date DIFFERS from the leading date — so this is not a formality, it re-picks the current JD for thousands of positions. (Measured on the first 1,500 files, this population shifts the median score from 25.3 to 27.8: superseded drafts really are worse than the JDs that replaced them.)
- **If it changes:** Set it `false` and versions are ordered by the leading date alone — for a position whose JD was created in 2018 and revised in 2024, the 2018 file can win, and the baseline reports a superseded draft as the position's current JD. The 143 JDFN files with no revision token, and the 9,928 non-JDFN files, are unaffected either way (they have only one date to use).

##### HR-114 — What counts as a position ID in a filename?

- **We ship:** `(?<![0-9])(0[0-9]{7})(?![0-9])`
- **Configured in:** `segmentation.yaml` → `segmentation.position_id_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** The position ID is what turns 14,565 FILES into POSITIONS, and therefore what the entire `latest_per_position` population rests on. We claim only the ZERO-PADDED 8-digit PeopleSoft number. The zero-padding is what makes it safe: a date (YYYYMMDD) and a JDFN revision date both begin `19` or `20`, so a leading `0` cannot collide with either. Older UNPADDED IDs (e.g. `43353` in `20060411_43353Technician.doc`) are deliberately NOT claimed: a 5-digit matcher would also claim years, grades and percentages, and a wrong position ID silently MERGES two unrelated positions into one revision chain — which would delete a real JD from the current-JD population. MEASURED, by running THIS pattern over all 14,565 real filenames: 13,572 files carry an ID and 993 carry none. ⚠ THE NUMBER OF DISTINCT POSITIONS IS NOT ONE NUMBER — it depends on how a BUNDLED filename is counted (HR-116): 5,327 distinct positions under the shipped `first` grouping, 5,541 counting every ID in every name. THE CENSUS (§7b) REPORTED 5,436, WHICH IS NEITHER — a ~2% divergence from the shipped figure. It is recorded here, unresolved, rather than explained away: the census's own method is not reproducible from its write-up, and an earlier draft of this entry "reconciled" the gap to ~0.2% against a distinct-ID count (5,428) that was an artefact of the measuring command and not a property of this pattern at all. Do not let a number into this register that nobody has re-measured.
- **If it changes:** Loosen it to catch the unpadded legacy IDs and more files gain a position — at the risk of false IDs that merge unrelated positions and drop real current JDs from the population. Tighten it and more files fall to HR-113's "no position ID" bucket. Both change the size and membership of `latest_per_position`; neither changes any score.

##### HR-115 — How is a file's date read out of its name?

- **We ship:** `^((?:19|20)\d{2})(\d{2})(\d{2})`
- **Configured in:** `segmentation.yaml` → `segmentation.file_date_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Era (HR-110 / HR-111) is a function of this date, so a JD whose date cannot be read cannot be placed in an era band. The archive's naming convention (census §3) is `YYYYMMDD_<positionID>_<role-slug>`, and MEASURED, the leading prefix is present on all 14,565 files — so today nothing falls to the `unknown` era. An unparseable or impossible date (`20211301` is not a month) yields no date and an `unknown` era rather than a guess or a crash: the file is still counted, in a segment that says plainly that we could not classify it.
- **If it changes:** A pattern that fails to match sends files to the `unknown` era, where they are counted but excluded from every era comparison — the baseline would quietly narrow without appearing to lose anything. A pattern that matches the WRONG digits (e.g. a trailing revision date) would silently re-band files across eras.

##### HR-116 — A filename can bundle SEVERAL positions into one document. Which position does that document belong to?

- **We ship:** `first`
- **Configured in:** `segmentation.yaml` → `segmentation.position_id_grouping`
- **Where the default came from:** we chose it
- **Why it matters:** Real filenames bundle positions — `20220201_00114560,_00114369,_00132130_JDFN_APSA_20220201.docx` is one document describing three. We ship `first`: the file is attributed to the first ID in its name. ⚠ THE LIMITATION IS THE CENSUS'S OWN, AND IT IS REAL (§7b): grouping by the first ID OVER-counts the first position's revision history and UNDER-counts the others, which lose a version they genuinely have — so a bundled position can be represented in `latest_per_position` by an older standalone JD than the bundle that actually supersedes it. `first` ships because it reproduces the census's method, and the census is the number every other claim in this phase is cross-checked against. The alternative (`all` — the file belongs to every ID it names, and survives if it is the current version for any of them) is IMPLEMENTED, not hypothetical: this is a `Literal`, not a free string, so a data-only switch to a strategy nobody wrote fails loudly instead of silently doing nothing. Every ID in a bundle is recorded on the row (`position_ids`) whichever way this is set, so no evidence is lost.
- **If it changes:** Set it to `all` and each bundled document counts as the current JD of every position it names: the under-count is removed, `latest_per_position` grows, and positions that are only described by a bundle stop being represented by a stale standalone file. It is the more defensible reading of what a bundle IS; it is not the census's, which is the only reason it is not the default. No JD's score changes either way.

##### HR-117 — How is a JD's REVISION date read out of its name?

- **We ship:** `JDFN_[A-Z]+_((?:19|20)\d{2})(\d{2})(\d{2})`
- **Configured in:** `segmentation.yaml` → `segmentation.revision_date_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** This is the date HR-112 chooses to trust, so the two stand or fall together: if this pattern stops matching, `prefer_revision_date_for_version` silently has nothing to prefer and every file falls back to its leading date, with no error and no visible change. MEASURED: it matches 4,494 of the 4,637 JDFN files (143 carry no revision token), and on 2,857 of those the revision date differs from the leading date.
- **If it changes:** Re-picks which file is the current version for thousands of positions, or — if it matches nothing — quietly disables HR-112 altogether. That silent-disable is the failure mode worth watching: the baseline would still run, still stamp itself, and still report a number, computed over a different population than the register says.

##### HR-118 — How is the employee group (APSA / APEX / CUPE / POLY) read out of a name?

- **We ship:** `JDFN_([A-Z]+)`
- **Configured in:** `segmentation.yaml` → `segmentation.employee_group_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** The employee group is recorded on every row so the baseline can be read by bargaining unit — which matters because the CUPE template line genuinely differs from APSA/APEX and, per the census (§4b caveat), does NOT always carry the territorial-acknowledgement footer. Three of twenty modern `.docx` sampled were CUPE and legitimately lacked it. A CUPE JD therefore trips SFU-COMP-TERRITORIAL for following ITS OWN template, and without this field that would be invisible in the aggregate — it would just look like CUPE JDs are worse. MEASURED over all 14,565 filenames, this pattern yields 12 distinct values across 4,536 files: APSA 3,351 / CUPE 771 / APEX 329 / POLY 49 — the four real bargaining units — plus 36 files whose group token is TYPO'D OR TRUNCATED IN THE SOURCE FILENAME (ASPA 26, ASAP 2, D 2, B 2, S 1, CUPS 1, ASPSA 1, APA 1). Those 36 are reported exactly as found. The baseline does not silently repair the archive's own data: `ASPA` is a real transposition in a real filename, and a matcher that quietly "corrected" it would be inventing a fact about SFU's records.
- **If it changes:** Only the group label moves; era, population and score are all unaffected. But losing it would hide a template-line confound inside the headline non-compliance number, which is exactly the class of error Phase 2.5 exists to avoid. Widening the pattern to absorb the 36 typo'd tokens into their intended units would make the by-group numbers tidier and the archive's data-quality problem invisible — which is a decision, not a cleanup, and would belong here.

##### HR-123 — When N archive files are BYTE-IDENTICAL, how is that fact recorded — as N-1 edges to one representative file (a star), or as an edge between every pair (a clique)?

- **We ship:** `star`
- **Configured in:** `comparison.yaml` → `comparison.exact_edge_topology`
- **Where the default came from:** we chose it
- **Why it matters:** This is the shape of the archive's duplication as JD Bank will store it, and it is the first thing Phase 3 writes. It exists as a knob at all because of what it sits on top of — a PROVENANCE FIX, not a preference. THE BUG IT REPLACES. `source_documents.sha256` was UNIQUE and `ingest_document` returned the existing row on a duplicate hash. So the table was a ledger of distinct CONTENT while every consumer read it as a ledger of the ARCHIVE. ✅ MEASURED over all 14,565 files with this repo's own `compute_sha256` (NOT the Phase 0 census's md5+shell toolchain — a different pipeline, so it was re-verified rather than quoted): 1,037 SHA-256 groups hold more than one file, 3,009 files sit in one, and 1,972 of those are byte-for-byte redundant copies. Under the old schema those 1,972 files would have been ingested and their FILENAMES DISCARDED — no row, no record they ever existed. "Which archive files produced this canonical JD?" was unanswerable (non-negotiable #6), and `DedupTier.EXACT` / `dedup_edges` were dead code, because an edge needs two source ids and the duplicate never got one. Migration 0002 makes the ledger one row per FILE; this parameter decides how the duplication is then SAID. ✅ MEASURED, the shape that decides the answer: 616 groups of 2, 207 of 3, 87 of 4, 49 of 5, 32 of 6, 17 of 7, 17 of 8, 6 of 9, 4 of 10, 2 of 11. LARGEST GROUP: 11. star = 1,972 edges; clique = 4,068. Both are affordable TODAY, so the choice is about meaning and growth, not about this corpus:
  * byte-identity is an EQUIVALENCE relation, so the clique's extra 2,096 edges are
    all derivable from the star by transitivity — they state nothing new;
  * `build_clusters` (connected components) recovers the IDENTICAL group from
    either, so no downstream consumer can tell them apart;
  * star grows LINEARLY in group size, clique QUADRATICALLY — and Tiers 2 and 3
    write into this same table with far larger and far messier groups.
⚠ THE LINEARITY IS A PROPERTY OF THE CODE, AND IT HAD TO BE EARNED — do not read it as a mathematical given. The Tier-1 pass is ADDITIVE (it never deletes an edge), so if the representative is re-derived as "first by sort order" on every run, a duplicate arriving with an earlier-sorting path RE-ANCHORS the star and the previous star's edges remain. MEASURED on a group of 6 ingested in reverse order, one pass per arrival: 15 EDGES — THE FULL CLIQUE — across 5 anchors, where a clean star is 5. Every edge true, every edge redundant, and this bullet quietly false. The representative is therefore PINNED: a group keeps the anchor its edges already hang off, so a late arrival adds exactly one edge. Pinned by `test_the_star_stays_linear_under_worst_case_arrival_order`, which fails with exactly 15 edges if the anchor is removed. HR is ratifying the pinned behaviour. `clique` is implemented, not merely named: a knob whose alternative does nothing is exactly the `cluster_algo` landmine this same PR is disarming.
- **If it changes:** No JD's score, grade or approval moves — this decides what the dedup FINDING looks like in the database, never what any JD is worth. What moves is the cost and the addressability of the edge table: `clique` makes every pair of identical files answerable by a single row lookup instead of by graph traversal (2.1x the rows here; on a group of 100 it would be 50x). Flipping it does not invalidate existing rows — both topologies orient every edge by the SAME total order (the archive path, never "from the representative"), so a star's edges are a strict subset of the clique's, and re-running Tier-1 after the flip simply ADDS the missing pairs. ⚠ THAT SUBSET PROPERTY IS EARNED, AND IT IS NOT WHAT THE DATABASE ENFORCES. The `uq_dedup_pair_tier` constraint is on the ORDERED pair, so it would happily accept `(b, a)` alongside `(a, b)`. Only the orientation rule prevents it — and the first cut of the star-stability fix broke exactly this by orienting star edges FROM the pinned representative, which points backwards for every member that sorts before it. MEASURED on 6 duplicates arriving in reverse order: 4 of the 5 star edges reversed, and a subsequent flip to `clique` produced 19 EDGES WITH 4 MIRRORED PAIRS (a clean clique on 6 is 15, with none) — i.e. this very paragraph was false of the code. WHO the representative is and WHICH WAY AN EDGE POINTS are now strictly separate questions. Pinned by `test_tier1_never_writes_both_directions_of_a_pair` (which now runs AFTER a re-anchor — on a fresh pass the two coincide, so a fresh pass cannot catch a violation) and by `test_flipping_to_clique_after_a_re_anchor_writes_no_mirrored_pairs`. ⚠ WHAT THIS IS *NOT* A DECISION ABOUT: whether the duplicates get collapsed. They do not, at any setting. Nothing in this knob can delete an archive file's row.

##### HR-124 — Which embedding model turns a parsed JD's text into the vector JD Bank stores and searches on?

- **We ship:** `nomic-embed-text`
- **Configured in:** `embeddings.yaml` → `embeddings.model`
- **Where the default came from:** we chose it
- **Why it matters:** ✅ VERIFIED live from inside the `gates` container (ADR-003, amended 2026-07-13): `aria-gb10-2` is reachable, `nomic-embed-text` is present, and it returns 768-dim vectors matching the Neo4j vector index `core/db/migrations/002_jd_vectors.cypher` already mandates. ✅ MEASURED: the SAME text returns a BYTE-IDENTICAL vector across repeated calls, and a batched call returns the identical vectors to one-at-a-time — which is what makes `text_sha256`-keyed idempotency (the store's skip-first pass, the runner's in-run memo) sound, and what makes batch size an OPERATIONAL setting (`settings.embed_batch_size`) rather than a rulebook decision: it cannot change the output, only the throughput.
- **If it changes:** Moves `embeddings.stamp` (`embed_stamp`), which is what the store's skip-first comparison keys on — so swapping the model forces a full re-embed of the archive, MERGEd in place onto the same `(source_document_id | source_document_id:section)` node ids, no orphans. It must also return `embeddings.dimensions`-dim vectors (HR-125) or every write to the Neo4j vector index fails outright.

##### HR-125 — How many dimensions does an embedding have, and does everything that needs to agree on that number actually agree?

- **We ship:** `768`
- **Configured in:** `embeddings.yaml` → `embeddings.dimensions`
- **Where the default came from:** we chose it
- **Why it matters:** This number lives in THREE homes that cannot see each other: the model's own output, `core/db/migrations/002_jd_vectors.cypher`'s `vector.dimensions` on BOTH `jd_document_embeddings` and `jd_section_embeddings` (hardcoded — Cypher cannot read this YAML), and here. The loader validates YAML, not a live Neo4j instance or a live Ollama call, so nothing at LOAD time can catch the three drifting apart — only the opt-in, local-only live golden test (`tests/live`, never in `make gates` / CI — ADR-003: CI cannot reach `aria-gb10-2`) asserts `len(vector) == rules.embeddings.dimensions` against the real endpoint, and only an integration test's `SHOW VECTOR INDEXES` assertion catches the migration drifting from this value.
- **If it changes:** A mismatch between this value and the model's REAL output dimensionality makes every Neo4j write to the vector index fail (or, worse, silently index a vector of the wrong length if Neo4j ever stopped enforcing it). A mismatch between this value and the CYPHER migration's `vector.dimensions` requires a NEW migration (Neo4j vector indexes are not alterable in place) — this YAML value alone changes nothing in the already-applied index.

##### HR-126 — How much of a parsed JD's serialized text is actually sent to the embedding model before it is truncated?

- **We ship:** `10000`
- **Configured in:** `embeddings.yaml` → `embeddings.max_chars`
- **Where the default came from:** we chose it
- **Why it matters:** ⚠️ RE-MEASURED 2026-07-21 over the v2 (post-WJQ) corpus — the ORIGINAL basis for 10,000 is now FALSIFIED. The original numbers (median 2,559 · p99 5,993 · p99.9 8,870 · MAX 8,987 · ZERO exceed 10,000, "10,000 truncates nothing") were measured BEFORE the WJQ template parser + docx table/content-control recovery pulled dense real text back into the serialization. Re-measured over all 14,522 v2 parsed JDs: median 3,909 · p99 11,816 · p99.9 12,825 · MAX 13,486 — and **1,400 documents (~9.6%) now exceed 10,000 and are TRUNCATED** (whole-unit, so their document vector is built on partial text). The server still 400s at 8,192 tokens; dense WJQ text runs closer to ~1.1–1.2 chars/token, so ~11 of those 1,400 are so dense that even the 10,000-char-TRUNCATED text still exceeds 8,192 tokens → a live 400 → the runner skips them (0 doc vector; `bad_requests=11` in the last embed run).
- **If it changes:** ⚠️ There is NO single `max_chars` that both avoids truncation AND avoids the 400: many WJQ docs are genuinely longer than the model's 8,192-token window (MAX 13,486 chars ≈ ~11k tokens). Lowering `max_chars` reduces 400s but truncates EVEN MORE of the 1,400 (worse information loss). Raising it truncates fewer but 400s more of the dense tail. This is now an OPEN DESIGN DECISION, not a knob tweak — options to weigh at the post-run session (each needs the Ollama host on `aria-gb10-2`, so it waits until the full canonical run frees the GPU, and every claim must be re-measured against the archive): (a) keep truncating + add a progressive re-truncation on a single-item 400 so the ~11 densest still get a (shorter) vector instead of none; (b) chunk long docs into multiple embeddings and pool/mean them for the document vector (no loss, real design change); (c) lean on the already- present SECTION vectors for long docs and treat the doc vector as best-effort; (d) lower `max_chars` to a token-safe floor and accept the wider truncation. The runner today catches a 400, isolates it (re-issues the batch ONE TEXT AT A TIME so one over-long JD costs only itself, not the up-to-63 batched with it), and records `bad_requests` — but the over-long JD then silently has no document vector, so this is not a free lunch. See HANDOFF "post-run" + `docs/embeddings/summary.json`. ✅ RESOLVED 2026-07-22 (design, pre-re-embed): `max_chars` is KEPT at 10,000 and the decision is (a)+(c) — a `max_chars_fallback` ladder (HR-193) rescues the ~11 over-window docs into best-effort shorter vectors, and the doc vector is treated as best-effort for the long tail (per-section vectors carry the role signal). (b) and (d) rejected. Full rationale + the re-embed/verify command: `docs/embeddings/max-chars-decision.md`. The re-embed itself waits on `aria-gb10-2` (busy with the full canonical run) and every count must be re-measured after.

##### HR-127 — How short can one section's text be before it is not worth giving its own embedding at all?

- **We ship:** `40`
- **Configured in:** `embeddings.yaml` → `embeddings.min_section_chars`
- **Where the default came from:** we chose it
- **Why it matters:** A near-empty section (one word, or a stray period the segmenter left behind) produces a vector cosine similarity treats unreliably, and an unhelpfully "close" neighbour is worse than an honest gap. ✅ MEASURED over all 14,522 parsed JDs: this threshold excludes exactly 1 position-summary and 6 duty-blocks — a guard-rail nobody trips much, not a filter that trims real content out of the corpus.
- **If it changes:** Raising it starts excluding genuinely short-but-real sections from getting a `JDSection` node (a real, if terse, position summary loses its own embedding and falls back to being findable only via the whole-document vector). Lowering it to 0 disables the guard-rail outright and lets a near-empty section get a vector.

##### HR-128 — Does the JD's TITLE become part of the whole-document embedding, or is the document vector title-agnostic like the rest of the similarity score?

- **We ship:** `false`
- **Configured in:** `embeddings.yaml` → `embeddings.include_title_in_document`
- **Where the default came from:** we chose it
- **Why it matters:** `jd_core.bank.similarity`'s module docstring promises the overall score is "title-agnostic BY CONSTRUCTION" — "Software Engineer", "Developer II" and "Applications Programmer" can score as the same role because titles are not a term of the score. If the title were folded into the document text, that guarantee would be broken through the back door: `weight_vector` would now be scoring title similarity too, silently. `false` keeps the promise true at the vector layer, not just at the maths layer.
- **If it changes:** Flipping to `true` smuggles the title back into "title-agnostic" similarity and moves EVERY document embedding (a full re-embed via `embeddings.stamp`) plus every downstream similarity ranking and Tier-3 dedup edge that reads it. Pinned by mutation in `test_embed_text.py`: flip it via `model_copy` and the title appears in the serialized text; the shipped default omits it.

##### HR-129 — Which parts of a parsed JD make up the WHOLE-DOCUMENT text an embedding model sees?

- **We ship:** `position_summary`, `duties`, `decision_making`, `problem_solving`, `relationships`, `qualifications`, `additional_context`
- **Configured in:** `embeddings.yaml` → `embeddings.document_sections`
- **Where the default came from:** we chose it
- **Why it matters:** This IS what "this JD's content" means for retrieval, dedup Tier-3 and search — the vector is only as good as what it was computed over. `identification` is deliberately excluded (structured columns — department, grade, position number — not prose a similarity search should match on), and the three boilerplate blocks (`about_sfu` / territorial-ack / EDI footer) are excluded because they are presence BOOLEANS on the parsed model with no text at all: serializing the PARSED JD (never raw extracted text) keeps SFU's mandated, byte-identical boilerplate out of every JD's vector for free, with no exemption list to maintain (unlike HR-058's coded-term scan, which has to redact it explicitly because it scans raw text).
- **If it changes:** Adding or removing a section moves `embeddings.stamp` and forces a full re-embed. A section name outside `jd_core.rules.loader._CONTENT_SECTIONS` fails to load — the rulebook refuses a section `embed_text.py` has no producer for, the same "a gate that can never fire" failure applied to a section that could never serialize anything.

##### HR-130 — Which sections get their OWN separate embedding (a `JDSection` node), in addition to the whole-document vector?

- **We ship:** `position_summary`, `duties`, `qualifications`
- **Configured in:** `embeddings.yaml` → `embeddings.section_vectors`
- **Where the default came from:** we chose it
- **Why it matters:** These are the three sections with a NAMED downstream consumer TODAY: `comparison.yaml`'s own docstring calls the similarity term "the summary embedding" (`position_summary`); `duties` is the clearest single role signal a parsed JD carries; `qualifications` is the proposed skill source for Tier-3 dedup / `skill_overlap` once a skill ontology exists (2.4c's similarity module, currently unwired). `decision_making` / `problem_solving` / `relationships` / `additional_context` are in the DOCUMENT vector (HR-129) but have no named per-section consumer yet, so they get no separate node.
- **If it changes:** Adding a section here creates a new class of `JDSection` node (storage cost, more retrieval surface, one more embed call per affected JD) and moves `embeddings. stamp`. REMOVING one DELETES every `JDSection` node of that kind on the next run — the pass reconciles, it does not only MERGE. That is deliberate and it is load-bearing: a MERGE-only pass would leave the orphaned vectors LIVE IN THE QUERYABLE INDEX, so `db.index.vector.queryNodes` would go on returning a section this rulebook no longer says exists, and Tier-3 dedup / search (3.3, 3.4) would retrieve it. Pinned by `test_dropping_a_section_vector_prunes_its_nodes`. Every member MUST also be a member of `document_sections` (HR-129, loader-enforced) — a section vector for content the document text does not include would embed something the document vector cannot be compared against.

##### HR-131 — What TEXT does Tier-2 compare — the raw extracted (incumbent-scrubbed) text, or the parsed JD serialized the way Phase 3.2b embeds it?

- **We ship:** `raw_clean`
- **Configured in:** `dedup.yaml` → `dedup.text_source`
- **Where the default came from:** we chose it
- **Why it matters:** ✅ MEASURED: raw extracted text is available for 14,452 of 14,565 archive files; the PARSED/serialized text (`jd_core.bank.embed_text.serialize_document`) is available for only 9,517, because 34.5% of parsed JDs (5,012 of 14,522) serialize to EMPTY — the WJQ-template gap HANDOFF already documents (a different document template the segmenter cannot read; `transition` era is 52.7% unparseable). `raw_clean` rescues 98.6% of those 5,012 files for shingling. Scoring on `serialized` text alone would silently run Tier-2 over roughly two-thirds of the archive and bias the finding against the eras most likely to actually contain duplicates — precisely the "metrics computed on a corpus quietly missing a third of itself" trap 2.6 already caught once (HOW-WHY, HR-121). Both branches are IMPLEMENTED (`ArchiveTextSource` / `SerializedTextSource`, `jd_bank.dedup.near.text`) — a knob whose alternative does nothing is the `cluster_algo` landmine HR-123 already fixed once, in a new place.
- **If it changes:** Moves `dedup.stamp`, forcing a full Tier-2 re-run (the reconcile prunes every edge the new config no longer implies and inserts/updates the rest — see `dedup/near/runner.py`). Switching to `serialized` would silently drop Tier-2 coverage on the WJQ-heavy eras until a WJQ parser lands (already tracked as a blocker for Phase 3.5 clustering, HANDOFF "THE BIG NEW FINDING").

##### HR-132 — How many consecutive words make up one shingle — the unit Tier-2's Jaccard similarity is computed over?

- **We ship:** `5`
- **Configured in:** `dedup.yaml` → `dedup.shingle_size`
- **Where the default came from:** we chose it
- **Why it matters:** ✅ MEASURED all-pairs median Jaccard by word-gram width k: k=4 -> 0.0039, k=5 -> 0.0022 (the widest separation from the nearest-neighbour median of 0.126), k=7 -> 0.0009 but the nearest-neighbour median ALSO falls to 0.10 at k=7 — i.e. k=7 starts losing true near-duplicate pairs, not just random ones. k=5 is the measured sweet spot. Character n-grams were ruled out without a separate measurement run: every SFU JD shares the same vocabulary and template, so character grams would collide constantly and discriminate nothing — the same failure mode document cosine has on this corpus (see HR-138).
- **If it changes:** Moves `dedup.stamp` and every shingle set in the corpus — forces a full Tier-2 re-run. A smaller k raises Jaccard scores across the board (more coincidental overlap) and would require `jaccard_min` (HR-138) to be re-derived, not just re-read at the old value; a larger k risks losing true near-duplicates the way k=7 measurably does. Pinned by `test_shingles.py`: changing `shingle_size` from 5 to 4 changes the shingle SET for the same text, not merely its size.

##### HR-133 — Is SFU's own mandated boilerplate (About-SFU / territorial acknowledgement / Employment Equity) cut out of a JD's text before it is shingled?

- **We ship:** `true`
- **Configured in:** `dedup.yaml` → `dedup.redact_boilerplate`
- **Where the default came from:** we chose it
- **Why it matters:** SFU's mandated text (`boilerplate.yaml`) is byte-identical across thousands of JDs — reusing HR-058's exact mechanism (`jd_core.quality.boilerplate. redact_passages`, never a second redactor) keeps it from inflating every pair's shingle overlap by a constant unrelated to whether the two JDs describe the same role. ✅ MEASURED effect on this corpus is small but real: all-pairs p90 Jaccard is 0.0311 redacted vs 0.036 raw — the boilerplate is contributing real, if modest, coincidental overlap. `false` would let two otherwise-unrelated JDs share only the mandated paragraphs and still register meaningful shingle overlap.
- **If it changes:** Moves `dedup.stamp`, forcing a full Tier-2 re-run. `false` raises Jaccard scores slightly for every pair that carries the mandated text (the growing share of the archive with the acknowledgement/EDI footer — HANDOFF's adoption curve), which would also need `jaccard_min` re-derived rather than merely re-read. Pinned by mutation: two JDs sharing ONLY SFU's mandated text score near-zero Jaccard redacted, and a large positive Jaccard unredacted (`test_shingles.py`).

##### HR-134 — How few shingles can a document have before Tier-2 refuses to build a MinHash signature for it at all?

- **We ship:** `20`
- **Configured in:** `dedup.yaml` → `dedup.min_shingles`
- **Where the default came from:** we chose it
- **Why it matters:** A document with almost no shingles produces a signature LSH will bucket almost randomly — not a genuine similarity signal, just noise that happens to collide. ✅ MEASURED over the archive's raw-clean text: this threshold excludes 70 of 14,522 parsed JDs (0.48%) — a guard-rail nobody trips much, not a filter that trims real content, mirroring `embeddings.min_section_chars`'s "excludes 7" shape and register entry (HR-127).
- **If it changes:** A document below this threshold is COUNTED (`documents_below_min_shingles`), never silently dropped — visible in `docs/dedup/near-dup-summary.json`. Lowering it lets near-empty documents into the candidate pool (noisy, low-precision matches); raising it excludes more of the legitimately short/legacy corpus from Tier-2 entirely. Moves `dedup.stamp`.

##### HR-135 — How many MinHash permutations make up one document's signature?

- **We ship:** `128`
- **Configured in:** `dedup.yaml` → `dedup.num_perm`
- **Where the default came from:** we chose it
- **Why it matters:** The MinHash estimator's standard error is sqrt(J(1-J)/num_perm) — at 128 that is sigma ~= 0.088 in the worst case (J=0.5), far too coarse to threshold a similarity DECISION on. That is exactly why `jd_core.bank.minhash` never scores on the estimate: MinHash is only the CANDIDATE INDEX, and the actual score is always exact Jaccard recomputed on the two shingle sets. ✅ MEASURED: pure Python (no `numpy` — not needed, see `jd_core.bank.minhash`'s module docstring) computes MinHash signatures for the whole corpus in ~3.5 minutes at this value.
- **If it changes:** Moves `dedup.stamp`, forcing a full Tier-2 re-run. Must stay a multiple that `bands * rows` can factor exactly (loader-enforced — the rulebook FAILS TO LOAD otherwise, `test_dedup_rules.py`). Lowering it speeds up signature computation but widens the estimator's error (irrelevant to the SCORE, since that is always exact Jaccard, but it widens which candidates the LSH banding surfaces in the first place). Raising it slows computation for no benefit to precision, since the score is never the estimate.

##### HR-136 — How many LSH bands is a MinHash signature split into?

- **We ship:** `16`
- **Configured in:** `dedup.yaml` → `dedup.bands`
- **Where the default came from:** we chose it
- **Why it matters:** Together with `rows` (HR-137), this decides the LSH "S-curve" — the probability that two documents become a CANDIDATE (worth an exact-Jaccard comparison) as a function of their true Jaccard similarity. The curve's 50% midpoint is `(1/bands)^(1/rows)` — DERIVED, never a stored key (`Dedup.s_curve_threshold`), so it cannot drift from `bands`/`rows` the way a hand-maintained third number could. ✅ MEASURED at bands=16/rows=8: midpoint 0.707, 23,705 candidate pairs -> 15,080 near-dup edges over the whole corpus. CHANGED from bands=32/rows=4 (midpoint 0.420) after the docx extraction fix (PR #30) + WJQ parser (PR #32) recovered ~20.7M chars dominated by SFU's shared WJQ template scaffolding, near-identical across ~4,300 WJQ files: at the loose 0.420 midpoint those collided into mega-buckets and blew past `max_candidate_pairs` (98,193+ candidates, the valve fired). 0.707 filters that low-Jaccard boilerplate noise WITHOUT losing edges (15,080 vs 15,082 — a 2-edge / 0.01% difference), 4x fewer candidates. The boilerplate never became an edge at `jaccard_min` = 0.85 (HR-138) anyway — it was pure candidate-generation waste.
- **If it changes:** Moves `dedup.stamp`. Must satisfy `bands * rows == num_perm` (HR-135/HR-137, loader-enforced — the rulebook fails to load otherwise). More bands / fewer rows per band raises the candidate-generation recall (more true near-duplicates surfaced as candidates) at the cost of more candidate pairs to exact-Jaccard-score — bounded by `max_candidate_pairs`, the safety valve (trivial exemption, below).

##### HR-137 — How many MinHash values make up one LSH band (the other half of the S-curve, alongside `bands`)?

- **We ship:** `8`
- **Configured in:** `dedup.yaml` → `dedup.rows`
- **Where the default came from:** we chose it
- **Why it matters:** See HR-136 — `bands` and `rows` are a single decision (the LSH banding) split across two registered fields because both are independently meaningful numbers a reviewer could ask about, not because they are two separate policy calls. The measured basis (midpoint 0.707, 23,705 candidates -> 15,080 edges, and why it was changed from 32/4 after the corpus grew) is recorded once, on HR-136, rather than duplicated here.
- **If it changes:** Identical mechanism to HR-136: moves `dedup.stamp`, must satisfy `bands * rows == num_perm` (loader-enforced), and retunes the S-curve midpoint together with `bands`.

##### HR-138 — At what EXACT-Jaccard shingle similarity does a candidate pair become a `DedupEdge` at `tier=NEAR_DUPLICATE`?

- **We ship:** `0.85`
- **Configured in:** `dedup.yaml` → `dedup.jaccard_min`
- **Where the default came from:** we chose it
- **Why it matters:** THE most consequential number in this file — it is the line between "these two files are the same JD, lightly re-saved or reformatted" and "these two files happen to share some template language". ✅ MEASURED edge counts over the whole corpus at several thresholds: 0.9 -> 11,398 edges * 0.85 -> 14,312 edges (SHIPPED) * 0.8 -> 15,877 * 0.7 -> 19,110. ✅ MEASURED random-pair Jaccard p99.9 is 0.30, so 0.85 sits far into the tail of what an unrelated pair could plausibly reach by chance. ⚠ THE LABEL SET DOES NOT CALIBRATE THIS NUMBER. `fixtures/labels/ pairs.csv` (101 pairs, 12 near-dup positives, `best_guess_label`, authored in Phase 0 citing a census this repo later found wrong) measures same-position "negative" pairs at median Jaccard 0.30 and cross-position LSH "candidate" pairs at median Jaccard 0.58 — the negatives are MORE similar than the candidates, at every threshold tried the hard-negative rate exceeds the weak-positive rate, and 69-73% of near-dup edges this pass would write are cross-position (Tier-1 found the identical shape: 77% of exact-duplicate groups span more than one position — SFU's redundancy is cross-position CLONING, not within-position revision). This is THE number a human reviewer with real JD-reading judgement must ultimately rule on, not a percentage optimised against a label set that measures the wrong thing.
- **If it changes:** Moves `dedup.stamp`. THE RECONCILE, not mere addition, is what makes this safe to retune: raising it DELETES every existing NEAR_DUPLICATE edge that no longer qualifies (`dedup/near/runner.py`'s plan/present/insert/update/prune shape, mirroring 3.2b's embedding reconcile) rather than leaving a database full of edges a config that no longer exists produced. Lowering it surfaces more edges for human adjudication (`docs/dedup/near-dup-adjudication-sample.csv`) at lower average precision.

##### HR-139 — Does Tier-2 additionally require a minimum DOCUMENT COSINE similarity (Neo4j vectors) before a Jaccard-qualifying candidate becomes an edge?

- **We ship:** `null`
- **Configured in:** `dedup.yaml` → `dedup.cosine_confirm_min`
- **Where the default came from:** we chose it
- **Why it matters:** ✅ MEASURED (HANDOFF 2026-07-13, and the basis of the amended HR-093): over 300 random JDs excluding self and byte-identical content, nearest-neighbour document cosine is min 0.877, p10 0.953, median 0.988 — 98% (250/255) sit AT OR ABOVE the inherited `comparison.clone_threshold` of 0.92. A cosine confirm at any realistic bar would confirm almost every Jaccard-qualifying pair — "a filter that can never reject", the same failure shape as HR-121's `SFU-STRUCT-HOW-WHY` (a finding that could never NOT fire), inverted into a gate that could never NOT pass. It is also UNAVAILABLE for 34.5% of the corpus (no vectors for documents that serialize to empty — the WJQ gap, HR-131), so turning it on would silently run a DIFFERENT policy on WJQ files (Jaccard alone) than on JDFN files (Jaccard + cosine) with no flag distinguishing the two in the data. The code path IS implemented and tested (`jd_bank.dedup.near.runner`, reading Neo4j vectors directly — it never constructs an embed client) so the knob is real the day HR turns it on; it ships `null` (OFF) because turning it on today would not filter anything real.
- **If it changes:** Moves `dedup.stamp`. A non-null value vetoes a Jaccard-qualifying candidate pair whose cosine sits below it; a pair with a missing vector on either side is accepted on Jaccard alone (its `method` string says so, e.g. `minhash+jaccard@<stamp>` with no `+cosine` suffix) rather than silently excluded — a cosine-blind policy for a third of the corpus is a real and visible state, not a silent gap.

##### HR-140 — Does Tier-2 compare DISTINCT CONTENTS (one unit per Tier-1 sha256 group) or every individual FILE?

- **We ship:** `content`
- **Configured in:** `dedup.yaml` → `dedup.edge_scope`
- **Where the default came from:** we chose it
- **Why it matters:** ✅ MEASURED consequence: two 11-member Tier-1 exact-duplicate groups that are near-duplicates of each other would emit 121 `DedupEdge` rows under `file` scope (11 x 11, since NONE of the internal pairs carry an EXACT edge under Tier-1's default `star` topology — only 5 of the 11 members' 15 possible pairs, in a 6-member group, hub on the representative) and exactly 1 under `content` scope. `content` scope is ALSO what makes the EXACT/NEAR ladder correct BY CONSTRUCTION: a sha256 group is a single node, so a byte-identical pair can never even become a candidate for a spurious NEAR edge. The naive alternative — "skip a pair if it already carries an EXACT edge" — is WRONG and quietly so, because Tier-1's `star` topology means most of a large identical group's internal pairs carry NO EXACT edge at all; a 6-member byte-identical group under `star` has only 5 of 15 pairs covered. Pinned by `test_a_six_member_exact_duplicate_group_gets_zero_near_edges` — a pair-sized test cannot catch this, because `star` and `clique` coincide on a pair of two. Both scopes are IMPLEMENTED — a knob whose alternative does nothing is the `cluster_algo` landmine (HR-123) in a new place.
- **If it changes:** Moves `dedup.stamp`, forcing a full Tier-2 re-run. `file` scope produces dramatically more edges for large exact-duplicate groups (quadratic in group size) with zero new information over `content` scope's one edge per group pair — Tier-1's `redundant_files` count already says how many files that is. `file` scope would ALSO require re-introducing the "already has an EXACT edge" check this design deliberately avoids, and getting it right for a non-star topology (HR-123's `clique` alternative) is exactly the kind of quiet correctness trap this decision exists to close off.

##### HR-141 — How do we recognise that a job description is on SFU's CUPE / Weighted Job Questionnaire template rather than the APSA/APEX/POLY one?

- **We ship:** `WEIGHTED JOB QUESTIONNAIRE`
- **Configured in:** `wjq.yaml` → `wjq.marker_primary`
- **Where the default came from:** we chose it
- **Why it matters:** Detection is whole-document, case-insensitive, and MARKER-based, never filename-based (the `JDFN_CUPE` filename token covers only ~771 files, so trusting the name would miss ~85% of the WJQ corpus). It is also TWO-TIER: this DEFINITIVE title phrase alone routes a document to WJQ, because a JDFN JD would never carry it; the looser union markers (`LOCAL 3338` / `C.U.P.E`, `wjq.marker_corroborating`) route only in pairs, because each ALSO appears when a JDFN JD merely cites the union in a duty. ✅ MEASURED: a bare `LOCAL 3338` misrouted 69 real JDFN JDs (old 7 / transition 51 / new 11) — emptying their rich parse and stamping them `wjq`, which excluded the 11 `new`-era ones from the very cohort HR ratifies the bar against. Under the shipped two-tier rule ~29% of the archive routes to WJQ. The title phrase SURVIVES antiword on legacy `.doc`.
- **If it changes:** Moves `rules_version` (this file is hashed). Dropping the primary phrase (or loosening the corroboration to 1) re-admits the union-citation misroute; adding a too-common phrase would pull JDFN JDs onto the WJQ path (they parse to ~nothing). Pinned by mutation (`test_parser_wjq.py`: remove the marker from a WJQ fixture -> it routes JDFN; a JDFN doc citing "CUPE, Local 3338" routes `jdfn`, not `wjq`).

##### HR-144 — What are the 14 section headings of the WJQ template, and how is each recognised (numbering, `(CONTINUED)` recurrence, line-wrap)?

- **We ship:** `position_identification` → ['POSITION IDENTIFICATION']; `position_summary` → ['POSITION SUMMARY']; `major_functions` → ['MAJOR FUNCTIONS']; `minor_functions` → ['MINOR FUNCTIONS']; `level_of_independence` → ['LEVEL OF INDEPENDENCE', 'LEVEL OF']; `training_exercised` → ['TRAINING EXERCISED']; `direction_exercised` → ['DIRECTION EXERCISED']; `internal_external_contacts` → ['INTERNAL AND EXTERNAL CONTACTS']; `impact_of_errors` → ['IMPACT OF ERRORS']; `effort` → ['EFFORT']; `working_conditions` → ['WORKING CONDITIONS']; `continuing_education` → ['CONTINUING EDUCATION']; `qualifications` → ['QUALIFICATIONS']; `approval_review` → ['APPROVAL AND REVIEW']
- **Configured in:** `wjq.yaml` → `wjq.section_headings`
- **Where the default came from:** we chose it
- **Why it matters:** This vocabulary is how a WJQ document is cut into sections, so it directly decides which text becomes a JD's `position_summary` / `duties` / `qualifications` — which is why the whole file is hashed. ✅ MEASURED heading counts (e.g. POSITION IDENTIFICATION 2,109 · MAJOR FUNCTIONS 2,091 · QUALIFICATIONS present in nearly every file). `LEVEL OF` is the wrap variant of `LEVEL OF INDEPENDENCE`; a repeated heading with a `(CONTINUED)` suffix concatenates onto the same section.
- **If it changes:** Moves `rules_version`. A heading that stops matching drops its whole section's text from the parse. Pinned by mutation (`test_wjq_rules.py`: rename a heading and a WJQ parse test goes red; `test_rules_version.py` proves the hash moved).

##### HR-146 — How is each WJQ qualification classified as education / experience / skill / ability?

- **We ship:** `education` → ['formal education']; `experience` → ['number of years', 'years of minimum experience', 'minimum experience']; `skill` → ['occupational skill']; `ability` → ['occupational requirement']
- **Configured in:** `wjq.yaml` → `wjq.qualification_cues`
- **Where the default came from:** we chose it
- **Why it matters:** The WJQ QUALIFICATIONS section is a sequence of instruction-led blocks; a cue line switches the `kind` of the qualifications that follow it (`SFUQualification.kind`). Grounded in the real form's wording ("Formal education qualifications…", "Occupational Skills…", "Occupational Requirement(s)…", "the number of years of minimum experience…"). `kind` feeds the KSA-order gate, so it is on the hashed surface.
- **If it changes:** Moves `rules_version`. Pinned by mutation (`test_parser_wjq.py`: qualifications get the expected kinds).

##### HR-147 — Which WJQ POSITION IDENTIFICATION field labels supply the JD's title, department, position number and grade?

- **We ship:** `title` → ["Department's Position Title", 'Department’s Position Title', 'Departments Position Title', 'Department Position Title', 'Position Title']; `department` → ['Department Name', 'Department Name/Section', 'Department Name/ Section', 'Department Name /Section']; `position_number` → ['Position Number(s)', 'Position Number']; `grade` → ['Classification & Grade Approved', 'Classification and Grade Approved']
- **Configured in:** `wjq.yaml` → `wjq.id_labels`
- **Where the default came from:** we chose it
- **Why it matters:** These inline labels are read to populate `title` / `department` / `position_number` / `grade`. `_extract_label` matches a cell EXACTLY (case-insensitive, colon-stripped), so a spelling missing from this list matches NOTHING — the field is not degraded, it is absent. 🔴 CORRECTED 2026-08-29, and the correction was large. This entry previously said "many `.doc` renders omit it, so `title` falls back to `Untitled Position`". That was an ASSUMPTION about the archive and it was wrong. MEASURED against the raw source files: **47.6% of CUPE documents (2,046 of 4,300) had no title at all**, against **0.0% for every other bargaining unit** — so it was never a general title problem, it was this list. The label was not omitted; it was spelled POSSESSIVELY ("Department's Position Title", plus the curly-apostrophe and apostrophe-less variants), which this list did not carry. Of 500 placeholder documents read from disk, 17.4% carry a title under a spelling now listed, with the value correctly in its own next cell. ⚠ 1,395 of those placeholders were ALREADY inside drafts. 🔴 EXTENDED 2026-08-29 (P3d), and the same shape a second time — a field absent because its spelling was missing, not because the archive is silent. MEASURED in the PARSER'S OWN SCOPE (`--identification-only`, FINDINGS §9g): of 680 unreadable department labels inside the identification block, **~667 are `Department Name/Section`** in some spacing — 654 exactly, plus 9 `Name/ Section`, 3 `Name /Section`, 1 lower-cased. `id_labels.department` held ONE spelling. ⚠ A whole-document probe had reported this as a READ FAILURE on 726 documents, because the WJQ cover page repeats `Department Name:` where the parser never looks; re-scoped, `readable` (2,956) lands on `parser_has` (2,958) and the real defect is this list. ⚠ `Department Mane/Section` (a TYPO, 2 documents) is deliberately NOT listed: encoding a source typo makes this a record of the archive's mistakes rather than its form. The 7 prefixed names are the antiword LINE-WRAP, not spellings. Comparison now also COLLAPSES internal whitespace (P3e), which the render stretches apart across every field.
- **If it changes:** Moves `rules_version` AND `PARSER_VERSION`, so it requires an archive re-parse in the same change. Pinned by mutation (`test_parser_wjq.py`: rename the title label and `title` becomes `Untitled Position` — proving it reads the data, not a hardcode), and by a spelling-matrix test over all five accepted forms. ⚠ ADDING a spelling is not free. A further 26.2% of placeholders carry the label and its value in ONE cell (antiword's fixed-width render), which `_extract_label` cannot read because it takes the value from the NEXT cell — and that population is where the risk lives: the adjacent column is sometimes a department, a bled neighbouring label, or an INCUMBENT'S NAME. It is deliberately NOT fixed here. Measured with the filename as an independent oracle, recovered values agree with the filename 45.1% of the time against a CONTROL of 40.4% on titles the parser already accepts — i.e. as good as the status quo on aggregate, but not safe value-by-value. Recovering that half needs a guard and a decision, not a bigger label list.

##### HR-148 — What employee group does the WJQ marker imply?

- **We ship:** `cupe`
- **Configured in:** `wjq.yaml` → `wjq.employee_group`
- **Where the default came from:** we chose it
- **Why it matters:** CUPE 3338 is the WJQ bargaining unit (the JDFN template covers APSA/APEX/POLY, which are Hay-graded). Set on the parsed JD's `employee_group` so the two templates cannot cross-apply. Held as data and validated against the `SFUEmployeeGroup` vocabulary at load, rather than hardcoded in `parser/wjq.py`.
- **If it changes:** Moves `rules_version`. Pinned by mutation (`test_parser_wjq.py`: a parsed WJQ JD has `employee_group == "cupe"`).

##### HR-150 — Which noise tokens are stripped from the skill keyword-bag?

- **We ship:** `ability`, `accuracy`, `applications`, `degree`, `education`, `equivalent`, `excellent`, `experience`, `good`, `high`, `knowledge`, `level`, `management`, `related`, `skills`, `training`, `with`, `word`, `work`, `years`
- **Configured in:** `comparison.yaml` → `comparison.skill_stopwords`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED: these are the 20 most frequent tokens across the archive's 5,584-token skill vocabulary, and they dominate it — `ability, excellent, knowledge, skills, with, experience, work, degree, good, related, ...`. Without stripping them the bag is meaningless (every JD "overlaps" on `ability` and `experience`). ⚠ HONEST CONSEQUENCE: genuinely contentful tokens like `management` and `applications` are stripped too. That is acceptable ONLY because this is a keyword bag, not an ontology, and idf-weighting (Phase 3.4b) is what will actually separate distinctive skills from ubiquitous ones — a stopword list is the crude stand-in until then. Do NOT read this as a curated skill vocabulary.
- **If it changes:** Moves `rules_version`. Emptying it re-floods the bag with the top-20 noise (pinned by mutation in `test_bank_signals.py`: a CUPE skill-list JD's bag gains `experience` / `knowledge` once the list is emptied). A real fix is idf, not a longer list.

##### HR-151 — What is the minimum length of a skill keyword?

- **We ship:** `3`
- **Configured in:** `comparison.yaml` → `comparison.skill_min_token_len`
- **Where the default came from:** we chose it
- **Why it matters:** Tokens shorter than this are dropped before they reach the bag, removing 1-2 char noise (`a`, `of`, stray list-numbering). 3 keeps `hr`, `it`, `qa`? — no, those are length 2 and are dropped; a genuinely 2-letter skill acronym would be lost, which is the cost of a blunt length cut and another reason the bag is a stopgap for idf.
- **If it changes:** Moves `rules_version`. Raising it drops more short tokens; lowering it to 1 lets single characters in. Pinned by mutation in `test_bank_signals.py`.

##### HR-152 — Are SPELLED-OUT year counts ("five years") read as an experience bar, and which words map to which numbers?

- **We ship:** `eight` → 8; `eighteen` → 18; `eleven` → 11; `fifteen` → 15; `five` → 5; `four` → 4; `fourteen` → 14; `nine` → 9; `nineteen` → 19; `one` → 1; `seven` → 7; `seventeen` → 17; `six` → 6; `sixteen` → 16; `ten` → 10; `thirteen` → 13; `three` → 3; `twelve` → 12; `twenty` → 20; `two` → 2
- **Configured in:** `comparison.yaml` → `comparison.experience_word_numbers`
- **Where the default came from:** we chose it
- **Why it matters:** A real, MEASURED bug in the digit-only `experience_years_pattern` (HR-102): SFU's JDFN template WRITES YEARS OUT — "five years of related experience", "(one|two|…|ten) years" — so the digit regex matched only 226 JDFN JDs where 4,585 of 4,888 are derivable. The number words are DATA (non-negotiable #2 — NOT hardcoded in `drift.py`); `Comparison.experience_word_year_pattern` derives the matcher from these keys (single source of truth), requiring the count be followed by "year" exactly as the digit path does, so a bare determiner never reads as a year count. `a`/`an` are deliberately EXCLUDED — an unmeasured call, and mapping determiners to 1 risks false counts; flagged for review.
- **If it changes:** Moves `rules_version`. Emptying the map turns word support off (digits still work) — pinned by mutation in `test_bank_drift.py` / `test_bank_signals.py`: a JDFN blob "five years of related experience" yields None once the map is emptied, proving the fix is load-bearing.

##### HR-158 — What blended similarity score must two JDs reach before they are recorded as the SAME ROLE (role-equivalent)?

- **We ship:** `0.5`
- **Configured in:** `comparison.yaml` → `comparison.role_equiv_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** The threshold on the blended `score_job_similarity` (vector + idf-weighted skill overlap + seniority). MEASURED: on real pairs, Tier-2 near-dup weak-positives vs random-same-function negatives separate at 0.5 -> 99.2% positive / 3.0% negative. ⚠ HONEST CAVEAT (the SAME lesson as 3.3's `jaccard_min`, HR-138): the positives are Tier-2 near-dup WEAK LABELS and are vector-dominated; genuinely-different-text same-role pairs lean on skill overlap, and there is NO honest precision/recall oracle — so this ships with a pinned behavioural fixture + a stratified adjudication sample (`docs/dedup/role-equiv-adjudication-sample.csv`), and CI is NOT gated on P/R. The blended score is BIMODAL: 41% of JDs have empty skills and floor ~0.52 on vector+seniority alone; skill-overlapping pairs reach 0.9+. Honest, not a bug.
- **If it changes:** Moves `rules_version` AND re-reconciles every Tier-3 edge (the threshold rides in the edge `method` stamp, so a retune UPDATES or PRUNES existing rows, never leaves them stale). Raising it demands more agreement; lowering it merges more aggressively. Pinned by mutation in `test_dedup_role_pure.py` (0.5 in / 0.4999 out at the default; raising the threshold drops a boundary pair) and by the integration reconcile test.

##### HR-159 — How many nearest neighbours per JD are generated as role-equivalence CANDIDATES?

- **We ship:** `25`
- **Configured in:** `comparison.yaml` → `comparison.candidate_k`
- **Where the default came from:** we chose it
- **Why it matters:** Candidate generation buckets JDs by their functional title `function` and, within a bucket, takes each JD's top-`candidate_k` cosine neighbours as candidate pairs (plus the Tier-2 near-dup seeds, HR-160). This is a candidate-GENERATION knob (recall vs cost), NOT a decision about whether a given pair is the same role — the veto (HR-155) and threshold (HR-158) decide that. ⚠ A STARTING VALUE, not a measured optimum: cosine is saturated on this corpus (98% of JDs have a neighbour >= 0.92), so k-NN alone returns a dense blob and 25 is a first cut to be TUNED by the adjudication sample once a human has labelled candidates.
- **If it changes:** Moves `rules_version`. Larger = more candidates surfaced (more recall, more scoring cost); it does not change any surviving edge's score. Pinned by the pure candidate test. ⚠ PERF FOLLOW-UP (not a 3.4b blocker): candidate generation is O(bucket²) — Python all-pairs cosine within each `function` bucket. The largest real bucket is `unmapped` (~8,215 docs) -> ~44 min for that bucket, ~1 hour whole-archive; it COMPLETES (candidates are k-bounded, no overflow). The 3.5-era optimization is to use the existing Neo4j 768-dim cosine vector index for true top-k retrieval instead of the all-pairs scan.

##### HR-160 — Should every Tier-2 near-duplicate pair be treated as a guaranteed role-equivalence candidate?

- **We ship:** `true`
- **Configured in:** `comparison.yaml` → `comparison.seed_from_near_dup`
- **Where the default came from:** we chose it
- **Why it matters:** When `true`, every existing `DedupEdge(tier=NEAR_DUPLICATE)` pair is admitted as a candidate in addition to the cosine k-NN — a near-dup IS role-equivalent, so it must not be missed. It also lets a pair reach Tier-3 when one side has NO document vector (118 empty-serialization + 11 token-limit JDs): such a pair cannot be a cosine neighbour, but it can be a near-dup seed, and it scores with `vector_score` 0.0 on skill + seniority alone.
- **If it changes:** Moves `rules_version`. `false` restricts candidates to cosine k-NN and silently drops the vector-less near-dups. Pinned by the pure candidate test (a near-dup-seeded pair with no vector still scores).

##### HR-161 — Which dedup tiers (exact, near-duplicate, role-equivalent) may connect two JDs into the same role cluster?

- **We ship:** `exact`, `near_duplicate`, `role_equivalent`
- **Configured in:** `comparison.yaml` → `comparison.cluster_tiers`
- **Where the default came from:** we chose it
- **Why it matters:** Clustering runs connected-components over the `dedup_edges` graph. EXACT (byte- identical, score 1.0) and NEAR (MinHash/Jaccard >= 0.85) are always-in: they are strong, well-scaled evidence of the same role. ROLE_EQUIVALENT edges are additionally gated by `cluster_role_equiv_min` (HR-162), because the raw Tier-3 score is bimodal and clustering over it at the Tier-3 bar collapses the archive into one blob. Dropping a tier here removes a whole class of evidence; adding a tier JD Bank does not write is inert (no such edge exists).
- **If it changes:** Moves `rules_version`. Report-only — persists nothing. Pinned by mutation in the pure admit tests (an EXACT edge is dropped when `exact` is removed from the set) and by the integration clustering test.

##### HR-162 — How strong must a role-equivalence (Tier-3) edge be before it is allowed to MERGE two JDs into the same cluster?

- **We ship:** `0.75`
- **Configured in:** `comparison.yaml` → `comparison.cluster_role_equiv_min`
- **Where the default came from:** we chose it
- **Why it matters:** THE load-bearing clustering decision, and it is ABOVE the Tier-3 `role_equiv_threshold` (0.5, HR-158) BY DESIGN: Tier-3 records a same-role PAIR, clustering takes the TRANSITIVE CLOSURE, so the bar to merge must be higher than the bar to record one edge. MEASURED sweep of the ROLE gate against the largest resulting cluster: 0.5->8884-JD blob (61% of the archive), 0.6->1940, 0.65->1302, 0.7->696, 0.75->132, 0.8->61. 0.75 is the knee — the first gate at which no cluster exceeds ~200 members and the archive-wide blob breaks apart. ⚠ The Tier-3 ROLE score is BIMODAL (41% skill-empty pairs floor ~0.52 on vector+seniority alone), which is exactly why a low gate over-merges. ⚠ Note that once the runner calls `build_clusters(threshold=0.0)` on the admitted edges, the DERIVED `cluster_threshold` (HR-096) / `cluster_threshold_floor` (HR-095) no longer gate this path — this knob replaces them for clustering.
- **If it changes:** Moves `rules_version`. Report-only. THE blob lever: lower it and clusters merge into a giant blob (0.5 -> 8,884 JDs in one), raise it and the Bank finds less redundancy to harmonize. Pinned by mutation in the "blob guard" test — a fixture whose low-score ROLE edges transitively merge a blob at 0.5 but NOT at 0.75; setting this knob to 0.5 makes the blob reappear (red).

##### HR-171 — At what token-Jaccard similarity should two DUTY statements be treated as the same duty and collapsed onto one representative?

- **We ship:** `0.7`
- **Configured in:** `harmonization.yaml` → `harmonization.duty_dedup_jaccard_min`
- **Where the default came from:** we chose it
- **Why it matters:** Duties are unioned across members and near-identical statements deduped so the draft carries each real duty once (coverage-ordered). Also reused for near-identical QUALIFICATION-text dedup (one Jaccard threshold, one home). Too low welds distinct duties; too high leaves obvious paraphrases as separate duties and burns the `max_duties` budget. CALIBRATED (1,801 JDFN clusters): the pairwise duty-Jaccard distribution is strongly BIMODAL — a "distinct" mass below 0.15 (>900k pairs) and a "near-identical" mode from 0.85 rising to 109,797 pairs at 0.95–1.00 — separated by a broad flat valley from 0.45 to 0.80 (every bin <=628 pairs) whose GLOBAL MINIMUM is the 0.70–0.75 bin (288 pairs). 0.7 sits on the valley floor, and the outcome is nearly threshold-insensitive there: total deduped duties 9,419 (at 0.5) -> 9,660 (0.7) -> 9,786 (0.8). Kept at 0.7 — valley-floor placement, and merging is the destructive direction.
- **If it changes:** Does NOT move `rules_version`. Pure, report-only. Pinned by a BOUNDARY mutation in the duty-dedup test: a duty pair whose exact token-Jaccard is 0.75 collapses to one representative at the shipped 0.7 and splits into two when the knob is raised past it (0.8) — the deduped duty count goes 1 -> 2 (red).

##### HR-176 — Which self-hosted chat model should rewrite a merge draft into cleaner, template-faithful prose?

- **We ship:** `gpt-oss:120b`
- **Configured in:** `rewrite.yaml` → `rewrite.model`
- **Where the default came from:** we chose it
- **Why it matters:** The rewrite pass asks the model to reword the grounded 4.1 draft and return the SFUJobDescription schema as JSON, so JSON-schema adherence matters most. `gpt-oss:120b` is the strongest general instruct on `aria-gb10-2` today (available alternatives: gpt-oss:20b, qwen3.5:latest, gemma4:26b, llama4:latest). It is a RULEBOOK decision, NOT `settings.agent_model` (the harness's own coder-agent model) — the two are free to diverge, and reading the setting would make a JD Bank rewrite silently follow a change nobody made to the JD Bank rulebook. PROVISIONAL — pick the model that best holds the schema at the 4.5 pilot; no comparative measurement exists yet.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed). Changes only which model words the draft; the anti-fabrication guard + validator still bound the result. Pinned by mutation in the client model-source test (rules.rewrite.model and settings.agent_model are DISTINCT strings; the call must carry the rules value).

##### HR-177 — At what sampling temperature should the rewrite model run?

- **We ship:** `0.0`
- **Configured in:** `rewrite.yaml` → `rewrite.temperature`
- **Where the default came from:** we chose it
- **Why it matters:** A rewrite is a TRANSFORM of a grounded draft, not a brainstorm, so determinism is what makes a re-run reproducible and an audit trail meaningful. `0.0` picks the greedy decode. Raising it trades reproducibility for phrasing variety — a decision to make deliberately, not a default to drift. PROVISIONAL.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the client discipline test (the temperature passed to the chat API is `rules.rewrite.temperature`; a fake asserts the exact value flows through, so a hardcoded temperature goes red).

##### HR-178 — What token budget should one rewrite completion get?

- **We ship:** `8192`
- **Configured in:** `rewrite.yaml` → `rewrite.max_tokens`
- **Where the default came from:** we chose it
- **Why it matters:** Raised again to 8192 on 2026-10-21. MEASURED on the second rewrite pilot (20 size-stratified clusters on the rebuilt v9 Bank, prompt v4, at 4096): 4 of 20 first calls stopped on `length` with an EMPTY reply, every one in the REASONING phase (22.7k–25.1k reasoning characters, no content yet); three were saved by the repair retry and one (d2c41bc7) failed both attempts and kept its deterministic draft. Re-run at 8192, all four stopped on the first call; peak reasoning ~5,900 tokens (72% of the budget), peak content 3,742 (46%). Still `open` — four re-runs. Earlier history follows. The whole SFUJobDescription JSON must fit in one completion; too small truncates the JSON (which then fails to parse and burns a retry). Was 2048, the earlier build's harmonize value. MEASURED 2026-10-20 on the rewrite pilot (22 size-stratified clusters on the v9 Bank, gpt-oss:120b on aria-gb10-2): Ollama caps the reasoning stream and the content SEPARATELY at this number, and at 2048 four of 22 first calls stopped on `length` with an EMPTY reply — every one a WJQ or larger-than-p90 draft — saved only by the single repair retry (HR-179); one success used 1,912 of 2,048 content tokens. At 4096 all six re-run clusters (the four that truncated and the two largest) finished on the first call; the largest reply used 2,025 content tokens (~49%). Raised to 4096 on that evidence, still `open`: six clusters is a pilot, not a calibration, and the v4 prompt (HR-180) asks for longer duties (merged areas fold into how/why). Watch `rewrite_failed` and the `length` rate in the producer pass.
- **If it changes:** Does NOT move `rules_version`. Operational headroom, not a policy lever on the output content. Pinned by mutation in the rewrite consumer test (the value the consumer reads from `rules.rewrite.max_tokens` is the one passed to `chat_json`).

##### HR-179 — How many times should an invalid-JSON rewrite response be re-requested before the pass gives up?

- **We ship:** `1`
- **Configured in:** `rewrite.yaml` → `rewrite.max_retries`
- **Where the default came from:** we chose it
- **Why it matters:** When the model returns JSON that does not parse or does not match the schema, the client re-asks once with a terse repair nudge before raising LLMOutputInvalidError. Transient network/5xx retries are SEPARATE (fixed in the client, and a 400 is NEVER retried). 1 mirrors the earlier build. Higher spends more inference on a model that keeps missing the schema; 0 makes the first miss fatal. PROVISIONAL.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the client discipline test (invalid JSON is retried exactly `max_retries` times, then LLMOutputInvalidError — the call count is asserted, so changing the budget without the register goes red on drift).

##### HR-180 — Which prompt template should the rewrite pass use?

- **We ship:** `jd_harmonize_v5`
- **Configured in:** `rewrite.yaml` → `rewrite.prompt_version`
- **Where the default came from:** we chose it
- **Why it matters:** Names the versioned template pair under `jd_bank/llm/templates/` (`jd_harmonize_v2.system.j2` + `.user.j2`). The loaded template's own version is what stamps `RewrittenDraft.prompt_version`, so provenance traces to the exact wording. Swapping this selects a different template version. PROVISIONAL — the prompt is refined at the 4.5 pilot, and each refinement is a new versioned template, not an in-place edit (v1 stays on disk unedited: every draft in the archive today carries its stamp, and a stamp you cannot read back is not provenance). 🔴 WHY v2 EXISTS, and it is a defect rather than a refinement: v1 INLINED SFU's JDFN guidance as prompt text — "Write 3–5 major duties", "Position Summary: 100–150 words". Those are rulebook numbers (HR-020…HR-022) hardcoded in a prompt, which was harmless only while JDFN was the one form the producer ever drafted. On a CUPE draft it is destructive: the WJQ form has twelve duty slots and 77.4% of CUPE JDs fill all twelve, so a rewrite asked for three-to-five duties DELETES most of the role — and the anti-fabrication guard cannot catch it, because that guard exists to stop the model ADDING content. Nothing downstream would have flagged the loss either, since the WJQ profile's `duties_min` is 3 (HR-203): a five-duty CUPE draft passes its own bar while missing seven duties its sources stated. v2 takes both numbers as variables resolved from `thresholds_for(template_of(draft))` — one rulebook fact, one home — and adds the instruction not to write a section the input does not have. v3 (parser v9, owner ruling 2026-10-20) exists because duties now CARRY how/why clauses: the input shows each duty with its clauses indented under it (`jd_text.outline_jd`) and rule 3 tells the model to keep that shape, and the rewrite restores a matched duty's clauses if the model returns it without them. v4 (rewrite fidelity, 2026-10-20) exists because the pilot's model met the JDFN five-duty cap by DROPPING whole duty areas: rule 3 now says to MERGE related duties and keep every area, rule 5 to keep every distinct qualification, rule 8 to reword Decision Making / Problem Solving / Relationships only from that same section, rule 9 not to introduce names or expansions. Its input is the merge draft minus the questionnaire's instructions and SFU boilerplate (HR-273…HR-276). The guard (HR-269…HR-272) is what holds each of these; the prompt only asks. v5 (FINDINGS §13e fix 3, owner ruling 2026-11-20) exists because v4 ORDERED the "or an equivalent combination…" sentence (rule 5) while its schema block said only `"modifier": string|null`: the model filed the sentence as a modifier, failed `SFUQualification.modifier`'s 20-character ceiling and the whole rewrite was discarded (FINDINGS §13c class A, reproduced 2/2). v5 says the sentence is a qualification's `text`, a modifier is one level word, and `kind` is one of the six literals (class B, "certification"). Wording only — no new template variable, so reverting to v4 still loads. Drafts already written keep their v4 stamp.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the prompt-loader test (the loaded prompt's `.version` is stamped onto `RewrittenDraft.prompt_version`; a missing template variable RAISES rather than shipping a `{{ x }}` in the prompt), and by a test asserting the rendered prompt carries the DRAFTED FORM's numbers — 12 duties for a CUPE draft, 5 for a JDFN one. Reverting to `jd_harmonize_v1` still loads and still runs; it silently reinstates the JDFN numbers for both forms, which is exactly the failure mode above and is why the test reads the rendered text rather than the knob.

##### HR-182 — How should the guard decide a rewritten qualification is grounded in the merge draft's vocabulary?

- **We ship:** `token_overlap`
- **Configured in:** `rewrite.yaml` → `rewrite.skill_grounding_policy`
- **Where the default came from:** we chose it
- **Why it matters:** `token_overlap` keeps a qualification iff the fraction of its content tokens present in the draft's vocabulary (built from the draft's own text + its member-derived skill-frequency names) reaches `skill_grounding_threshold` — tolerant of rephrasing, strict about wholly new content. `all_grounded` keeps it only if EVERY content token is in the vocabulary (the threshold is inert under it — a documented coupling, mirroring security_policy/core_skill_min_fraction), which is stricter and would scrub a legitimate synonym. PROVISIONAL — calibrate against real rewrites at the 4.5 pilot.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the anti-fabrication test (a qualification that is partially grounded is KEPT under `token_overlap` at the shipped threshold and SCRUBBED under `all_grounded`).

##### HR-183 — What fraction of a rewritten qualification's content tokens must be grounded in the merge draft for it to be kept?

- **We ship:** `0.5`
- **Configured in:** `rewrite.yaml` → `rewrite.skill_grounding_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** Under `token_overlap`, a qualification is KEPT iff at least this fraction of its content tokens (stopword/short-token filtered, the same filter the skill signals use) appear in the draft's vocabulary; below it the qualification is SCRUBBED and recorded. Too high scrubs legitimate rephrasings; too low lets fabricated content through. 0.5 is a provisional midpoint. NOT backed by measured evidence — calibrate at the 4.5 pilot.
- **If it changes:** Does NOT move `rules_version`. Pinned by a BOUNDARY mutation in the anti-fabrication test (a qualification whose grounded-token fraction sits just at 0.5 is kept at the shipped threshold and scrubbed when the knob is raised past it).

##### HR-185 — Which self-hosted chat model should run the nuanced quality audit of a JD?

- **We ship:** `gpt-oss:120b`
- **Configured in:** `quality.yaml` → `quality.model`
- **Where the default came from:** we chose it
- **Why it matters:** The audit pass asks the model to return the JDQualityFindings schema as JSON, each finding backed by a verbatim JD quote, so JSON-schema adherence and quote fidelity matter most. `gpt-oss:120b` is the strongest general instruct on `aria-gb10-2` today (available alternatives: gpt-oss:20b, qwen3.5:latest, gemma4:26b, llama4:latest). It is a RULEBOOK decision, NOT `settings.agent_model` (the harness's own coder-agent model), and a SEPARATE decision from the rewrite model (`rewrite.model`, HR-176) — a rewrite-policy change must not silently move the audit model, which is why this is its own file. PROVISIONAL — pick the model that best holds the schema and grounds its quotes at the 4.5 pilot; no comparative measurement exists yet.
- **If it changes:** Does NOT move `rules_version` (quality.yaml is unhashed). Changes only which model audits the JD; the audit is advisory and the anti-fabrication guard still drops ungrounded findings. Pinned by mutation in the client model-source test (quality.model, rewrite.model and settings.agent_model are THREE DISTINCT strings; the audit's call must carry quality.model).

##### HR-186 — At what sampling temperature should the quality-audit model run?

- **We ship:** `0.0`
- **Configured in:** `quality.yaml` → `quality.temperature`
- **Where the default came from:** we chose it
- **Why it matters:** An audit should be REPRODUCIBLE — the same JD yields the same findings on a re-run, so an audit trail is meaningful — not a brainstorm. `0.0` picks the greedy decode. Raising it trades reproducibility for finding variety, a decision to make deliberately, not a default to drift. PROVISIONAL.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the client generalization test (the temperature passed to the chat API is the audit override `quality.temperature`; a fake asserts the exact value flows through, so a hardcoded temperature goes red).

##### HR-187 — What token budget should one quality-audit completion get?

- **We ship:** `2048`
- **Configured in:** `quality.yaml` → `quality.max_tokens`
- **Where the default came from:** we chose it
- **Why it matters:** The nuanced findings list must fit in one completion; too small truncates the JSON (which then fails to parse and burns a retry). Was 1024, the earlier build's value for this pass. MEASURED 2026-10-20 on the rewrite pilot (22 v9 clusters): 2 of 22 audit calls stopped on `length` at 1024 and were saved only by the repair retry (HR-188), whose replies then used 1,003 and 965 of the 1,024 — no headroom. Ollama caps reasoning and content separately at this number (the rewrite's HR-178 finding), so a larger budget costs nothing on a call that finishes early. Raised to 2048 on that evidence; still `open` — 22 calls is a pilot, not a calibration.
- **If it changes:** Does NOT move `rules_version`. Operational headroom, not a policy lever on the findings content. Pinned by mutation in the audit consumer test (the value the consumer reads from `quality.max_tokens` is the one passed to `chat_json`).

##### HR-188 — How many times should an invalid-JSON audit response be re-requested before the pass gives up?

- **We ship:** `1`
- **Configured in:** `quality.yaml` → `quality.max_retries`
- **Where the default came from:** we chose it
- **Why it matters:** When the model returns JSON that does not parse or does not match the JDQualityFindings schema, the client re-asks once with a terse repair nudge before raising LLMOutputInvalidError. Transient network/5xx retries are SEPARATE (fixed in the client, and a 400 is NEVER retried). 1 mirrors the earlier build. Higher spends more inference on a model that keeps missing the schema; 0 makes the first miss fatal. PROVISIONAL.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the audit consumer test (the value the consumer reads from `quality.max_retries` is the one passed to `chat_json`), and the reused client's own discipline test asserts the retry/400 behaviour.

##### HR-190 — Which prompt template should the quality-audit pass use?

- **We ship:** `jd_quality_v1`
- **Configured in:** `quality.yaml` → `quality.prompt_version`
- **Where the default came from:** we chose it
- **Why it matters:** Names the versioned template pair under `jd_bank/llm/templates/` (`jd_quality_v1.system.j2` + `.user.j2`, ported faithfully from the earlier build). Its only variable is `{{ jd_text }}` (the flattened JD). The loaded template's own version is what stamps `QualityAudit.prompt_version`, so provenance traces to the exact wording. Swapping this selects a different template version. PROVISIONAL — the prompt is refined at the 4.5 pilot, and each refinement is a new versioned template, not an in-place edit.
- **If it changes:** Does NOT move `rules_version`. Pinned by mutation in the prompt-loader test (the loaded prompt's `.version` is stamped onto `QualityAudit.prompt_version`; a missing `jd_text` variable RAISES rather than shipping a `{{ jd_text }}` in the prompt).

##### HR-191 — How hard should the reasoning model think before rewriting a merge draft — and should we constrain its reasoning effort at all?

- **We ship:** `null`
- **Configured in:** `rewrite.yaml` → `rewrite.reasoning_effort`
- **Where the default came from:** we chose it
- **Why it matters:** gpt-oss is a reasoning model: it produces a reasoning stream (separate from the JSON content) whose length dominates latency — measured ~6x the output tokens, and `reasoning_effort: low` cuts it ~5x. But the rewrite produces PROSE, and prose quality benefits from full reasoning, so unlike the audit (HR-192, which ships `low`) the rewrite leaves this UNSET (`null`): the client sends no `reasoning_effort` and the model runs at its own default, exactly as it did before 4.6. Setting it to `low`|`medium`|`high` is a deliberate speed/quality trade to make at the 4.5 pilot, not a default to drift. PROVISIONAL. NB `high` can exhaust the token budget with reasoning and return empty content (observed live), so raising it must be sized against `max_tokens`.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed). `null` -> the parameter is omitted from the chat request entirely (pre-4.6 behaviour); a level flows straight through to the API. Pinned by mutation in the client test (the effort the client sends is `rules.rewrite.reasoning_effort`; unset omits the kwarg, a value passes it verbatim).

##### HR-192 — How hard should the reasoning model think before running the nuanced quality audit?

- **We ship:** `low`
- **Configured in:** `quality.yaml` → `quality.reasoning_effort`
- **Where the default came from:** we chose it
- **Why it matters:** The audit reports nuanced findings, each quoted VERBATIM from the JD — it does not need deep chain-of-thought. But gpt-oss's reasoning stream dominates latency: MEASURED ~1000 reasoning tokens vs ~164 output tokens per audit (~6x), and `reasoning_effort: low` cuts the reasoning ~5x (to ~194) with no loss of schema adherence in testing. So `low` is the disciplined, far cheaper default. It is SEPARATE from the rewrite's effort (HR-191, unset): a rewrite-policy change must not silently move the audit's, which is why each pass owns its own knob in its own file. PROVISIONAL — confirm the quality/speed trade at the 4.5 pilot.
- **If it changes:** Does NOT move `rules_version` (quality.yaml is unhashed). `low` flows through to the chat API; set it to `null` and the parameter is omitted (the model runs at full default effort — slower). Pinned by mutation in the client generalization test (the effort the audit sends is the override `quality.reasoning_effort`; a fake asserts the exact value flows through, and that `null` omits the kwarg).

##### HR-193 — When a JD's serialized text is still too long for the embedding model AFTER `max_chars` truncation, what shorter lengths do we retry before giving up?

- **We ship:** `8000`, `6000`, `4000`
- **Configured in:** `embeddings.yaml` → `embeddings.max_chars_fallback`
- **Where the default came from:** we chose it
- **Why it matters:** This is the resolution of HR-126's open design decision (see `docs/embeddings/max-chars-decision.md`). Re-measured over the v2 corpus, ~11 dense WJQ documents exceed the model's 8,192-token window even after `max_chars=10000` truncation, so the server 400s and — before this knob — they got NO document vector at all (`bad_requests=11`). The runner now re-cuts such a text (on whole-line boundaries, mirroring the primary path's whole-unit truncation) to each of these caps in turn and embeds the first the server accepts, so the document gets a best-effort SHORTER vector rather than a gap. The rungs are token-safe: 8,000 chars ≈ ~7.3k tokens even at the densest measured ~1.1 chars/token (under the 8,192 window with margin); 6,000/4,000 are backstops. `max_chars` itself is deliberately KEPT at 10,000 (HR-126) so the 1,389 truncated-but-servable docs keep their fuller vector — this ladder only ever runs for the tail the window physically cannot hold. The whole-document vector is a retrieval/dedup substrate, never the approval bar, and for these long docs the per-section vectors (duties/summary/quals, HR-130) carry the role signal in full regardless (option (a)+(c) in the decision doc; chunk-and-pool (b) rejected as disproportionate, lowering `max_chars` (d) as strictly worse).
- **If it changes:** On the register but NOT in `rules_version` (embeddings.yaml is unhashed) — it does move `embeddings.stamp`, so changing it forces a full re-embed, MERGEd in place. Empty list `[]` restores the exact pre-HR-193 behavior: an over-window text is written off to `bad_requests` with no vector. The loader REJECTS a ladder that does not strictly descend (a rung ≥ its predecessor buys nothing) or that contains a non-positive rung — but it is deliberately NOT coupled to `max_chars` (the two are independent knobs; a rung ≥ `max_chars` is harmlessly skipped at runtime). NOTE the one accepted imprecision: a backed-off document's vector is memoised under its ORIGINAL `max_chars` text_sha256, which KEEPS skip-first idempotent (an unchanged corpus re-embeds nothing — the ~11 are skipped like every other node), at the price that for those ~11 nodes the stored sha is the text we intended to embed, not the shorter bytes we actually embedded (`truncated=True` flags them partial). Bounded and deliberate, not a bug. Pinned by mutation in `test_embeddings_rules.py` (ladder moves the stamp; descend/positive validators) and the runner's backoff integration tests, incl. the idempotent-second-run assertion (`test_embeddings_store.py`).

##### HR-196 — How much must an author have written before the Builder goes looking for existing roles that resemble their draft?

- **We ship:** `500`
- **Configured in:** `dedup.yaml` → `dedup.authoring_guard.min_draft_chars`
- **Where the default came from:** we chose it
- **Why it matters:** Below this length the guard does not run at all — no advice, and no embedding round trip. 500 characters is roughly one Position Summary, and MEASURED against the live role index a 500-character draft retrieves its own twin BETTER than the full document does (14 of 20 in the top 5, versus 11 of 20 for the whole JD); a summary retrieves its parent role at 0.968-0.987. Below ~500 retrieval degrades but does not collapse, so this is the point at which the answer starts being worth asking for, not a quality bar on the draft. Set it lower to advise earlier (and more noisily); higher to stay quiet until the draft is substantial. ⚠ READ THIS BEFORE ASKING FOR A SIMILARITY THRESHOLD OR A PERCENTAGE. There is deliberately no cutoff and no number shown on any row, because the measurement says neither can be honest here: same-title role pairs (2,618 genuine duplicates) sit at a MEDIAN cosine of 0.9335, while a role's nearest UNRELATED neighbour sits at 0.9604 — the unrelated neighbour scores HIGHER than the real twin. At a 0.90 cutoff the guard would fire on 99.2% of drafts at 22% precision; at 0.97 it would still fire on 24% and lose most true duplicates; a top1-vs-top2 margin rule fails the same way (0.0065 for a true sibling vs 0.0052 for noise). Ranking works, the absolute number does not, so the panel ranks and shows no number. A percentage here would repeat the defect this project already fixed once in title search, where a 0.013 spread across the whole result page rendered as "81%" on every row.
- **If it changes:** Does NOT move `rules_version` (dedup.yaml is unhashed); it does move `Dedup.stamp`. It gates ONE embedding call per compliance check, so lowering it costs GPU time on drafts too thin to match anything, and raising it means an author can get a long way into a duplicate before being told. It is a length floor and NOT the empty-draft guard: a draft whose serialized text is empty or whitespace is refused unconditionally at any setting, because the embedding model turns "" into a constant vector that is a plausible nearest neighbour to everything (measured: every empty query returned the same role at exactly 0.8038), and the empty check runs FIRST so no setting of this floor can switch it off. The rulebook refuses to LOAD a value of 0 or below: a floor is a length, not an on/off flag. Pinned by mutation (`test_composer_duplicates.py`: the same draft embeds at a low floor and does not at 500; and a whitespace-only draft LONGER than the floor still never embeds).

##### HR-197 — How long should the Builder wait for the "roles SFU already has" panel before giving up on it and showing the compliance result without it?

- **We ship:** `5.0`
- **Configured in:** `dedup.yaml` → `dedup.authoring_guard.timeout_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** This is a trade between an author's time and the university's. The panel is ADVISORY — it never blocks a submission and never changes a compliance verdict — so it is worth a couple of seconds of waiting, and it is NOT worth a held connection. It exists because the ordinary "if it breaks, carry on without it" handling cannot cover every failure: it catches an error, and an inference host that is switched off does produce an error quickly (the connection is refused in about 5 seconds). What it cannot catch is a host that ACCEPTS the request and then never answers — a graphics card wedged by another job, or a network rule that silently drops traffic after the connection is made. In that case the underlying client would keep waiting, with retries, for the better part of an hour, holding both the author's page and one of a small pool of database connections. A handful of authors clicking "Check compliance" would then stop the Builder serving anyone. 5 seconds is chosen as roughly a page load: a working lookup takes well under a second, so it is far above normal operation and far below the point where an author concludes the Builder is broken.
- **If it changes:** Does NOT move `rules_version` (dedup.yaml is unhashed); it does move `Dedup.stamp`. It bounds ONE call — the near-duplicate panel on the Builder's Check — and nothing else: raising it makes an author wait longer before the panel is silently omitted; lowering it may drop the panel on a slow-but-healthy day. When the budget is spent the panel is ABSENT, never rendered as "no duplicates found" (an unverified all clear is exactly the wrong thing to show). Deliberately NOT the embedding client's global timeout, which the archive embedding runs share and may legitimately want long. Pinned by mutation in `test_compose_ui.py` (a guard that never returns leaves the compliance panel intact and the duplicate panel absent).

##### HR-198 — How long should the archive search wait for the search index before it gives up and tells the author to try again?

- **We ship:** `10.0`
- **Configured in:** `embeddings.yaml` → `embeddings.interactive_timeout_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** The same failure the authoring guard's budget exists for (HR-197), on the page where it costs more. The ordinary "if it breaks, carry on" handling catches an error, and a switched-off inference host does produce one quickly — the connection is refused in about five seconds. What it cannot catch is a host that ACCEPTS the request and then never answers: a graphics card wedged by another job, or a network rule that silently drops traffic after the connection is made. The underlying client would then keep waiting, with retries, for the better part of an hour — holding both the author's page and one of a small pool of database connections. A handful of searches in that state would stop the Builder serving anyone at all. Ten seconds is deliberately longer than the guard's five: the guard is advisory, so giving up costs a suggestion panel, whereas this IS the search page, and giving up costs the author their result. A working search takes well under a second.
- **If it changes:** Longer means a stalled search host holds a page and a database connection for longer before the author is told anything, and fewer simultaneous searches are needed to exhaust the connection pool. Shorter risks abandoning a search that would have succeeded — most likely the first search after a quiet period, when the model is still loading. Nothing about a job description's score, grade or approvability changes either way.

##### HR-199 — How long should the Builder's "improve my summary" assistant wait for the writing model before it gives the author their page back?

- **We ship:** `60.0`
- **Configured in:** `rewrite.yaml` → `rewrite.interactive_timeout_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** Same protection as HR-198, for the one place the Builder waits on the WRITING model rather than the search index, and set higher for an honest reason: writing a new summary legitimately takes tens of seconds, where looking something up does not. Without a limit, a model that accepts the request and then stalls would hold the author's page for the better part of an hour and, worse, the author would have no way back to the words they had already typed. When the limit is reached the draft is returned to them intact with an explanation — losing half-written work to a wedged graphics card is a far worse outcome than not getting a suggestion. This is the INTERACTIVE limit only; the offline harmonization rewrite, which works through clusters in the background, is deliberately left unbounded by it.
- **If it changes:** Longer means an author waits longer, staring at a loading page, before being told the assistant is unavailable. Shorter risks cutting off a suggestion that was about to arrive — most likely on a large model's first request after a quiet period. The suggestion is advisory in either case: it is applied to the summary box for the author to review, never published, and the validator scores the result regardless.

##### HR-233 — What counts as a CUPE numeric pay grade printed on a JD?

- **We ship:** `(?i)\b(?:gr\.?|grade)\s*[:#]?\s*(\d{1,2})\b`
- **Configured in:** `classification.yaml` → `classification.cupe_grade_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** CUPE is the one group that PRINTS its pay grade on the JD, inline in a classification line ("Secretary, grade 8") rather than as a labelled field — so this matcher is deliberately NOT line-anchored, because anchoring it would recover almost nothing. It is applied only to documents already routed as `cupe`, and only to the identification block. 🔴 KNOWN LOOSE, and registered rather than quietly tightened (CLAUDE.md's standing rule). FINDINGS §9e measured it from one direction: parser 465 against readable 98, because it finds a grade anywhere in the block, including prose like "Secretary, Grade 6" that carries no grade LABEL for a probe to see. Probed from the other direction, the leading `\b` does its job — "upgrade 9" and "photograph 3" are correctly refused — but NO SEPARATOR IS REQUIRED between the word and the number, so the bare token `GR8` reads as grade 8. Tightening it is a real candidate; it needs a measurement over the archive first, not a regex improved on a sample.
- **If it changes:** Does NOT move `rules_version` — no validator reads `classification` (`_UNHASHED_FILES`). ⚠ DOES move `PARSER_VERSION` and requires an archive re-parse in the SAME change: it decides what the parser WRITES. Loosening it manufactures a grade the document never stated, which is strictly worse than the absent grade this field usually holds. Pinned by mutation (`test_classification_rules.py`: retune the pattern and the extracted grade follows the YAML, proving the parser reads the data and not a constant).

##### HR-234 — What counts as a filled JDFN "Classification & Grade Approved:" value?

- **We ship:** `(?i)grade\s+approved\s*[:#]?\s*((?:PG\s*)?\d{1,2})\b`
- **Configured in:** `classification.yaml` → `classification.jdfn_grade_approved_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** The OLDER JDFN template's grade field. It is captured only when it holds a plausible grade token — one or two digits, optionally `PG`-prefixed — because the field is routinely present and BLANK: a JDFN grade is typically assigned after authoring and lives in the HRIS. A matcher that accepted whatever followed the label would read the NEXT FIELD'S LABEL as a grade, which is exactly the legacy failure this replaced (430 garbage `grade` strings).
- **If it changes:** Does NOT move `rules_version`. ⚠ DOES move `PARSER_VERSION` and requires a re-parse in the same change. Widening the accepted token (dropping the `\d{1,2}` shape) is how a blank field becomes an invented grade. Pinned by mutation and by a failing-fixture test (a blank `Classification & Grade Approved:` must stay `None`).

##### HR-235 — What counts as the modern JDFN identification-block `Grade:` field?

- **We ship:** `(?im)^[ \t]*(?:pay )?grade[ \t]*[:#][ \t]*((?:PG[ \t]*)?\d{1,2})\b`
- **Configured in:** `classification.yaml` → `classification.jdfn_grade_field_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** 🔴 THE LINE ANCHOR IS THE WHOLE RULE, and it is load-bearing. The point is that this is a labelled FIELD, not the word "grade" occurring somewhere in prose — a JDFN JD reading "Supports grade 12 students in the program" must not acquire grade 12. MEASURED: before the docx-header fix (`_docx_identification_block`) these documents had no identification block at all, `text` was the whole document, and an unanchored match there produced the 430 garbage `grade` strings the audit found. After the fix, 876 archive documents state a JDFN grade in the header — a field the same audit had reported "not extracted anywhere", having looked only at body text. ⚠ The `(?m)` flag is what makes `^` mean start-of-LINE rather than start-of-string; without it this finds the field only on a block that begins with it. The flag is written INLINE, not as an `ignore_case` key, precisely so this register entry can see it: `normalize_config_value` renders a regex as its pattern source alone, so a flag held in a separate key is a behaviour-changing knob the drift check is blind to.
- **If it changes:** Does NOT move `rules_version`. ⚠ DOES move `PARSER_VERSION` and requires a re-parse in the same change. Dropping the `^` anchor or the `(?m)` flag re-opens the exact defect that produced 430 garbage grades. Pinned by mutation and by a failing-fixture test (the "grade 12 students" case must stay `None`).

##### HR-236 — Which employee groups record a parsed grade under their OWN scheme name, and which fall back to `unknown`?

- **We ship:** `apsa`, `apex`, `poly`
- **Configured in:** `classification.yaml` → `classification.jdfn_schemes`
- **Where the default came from:** we chose it
- **Why it matters:** `JobClassification.scheme` exists because EACH GROUP HAS ITS OWN SCALE — a CUPE grade 8 is not an APSA grade 8 — so a grade recorded under the wrong scheme is not a cosmetic error, it is a wrong pay band. A grade read for a group not on this list is recorded as `unknown` rather than attributed to a scale we cannot name. `excluded` is deliberately ABSENT: an excluded position has no bargaining-unit grade ladder to belong to. `cupe` is absent because it never reaches this branch — it is handled by HR-233 and stamped `scheme: cupe` directly. The loader refuses a name that is not an `SFUEmployeeGroup`, and refuses an empty list: a scheme table nothing can be parsed into is a table that silently does nothing, which is this rulebook's standing objection to a gate that can never fire.
- **If it changes:** Does NOT move `rules_version`. ⚠ DOES move `PARSER_VERSION` and requires a re-parse in the same change. Removing a group here does not lose the grade — it downgrades its `scheme` to `unknown`, which is the honest failure. Pinned by mutation (`test_classification_rules.py`: drop `apex` and an APEX grade comes back `unknown`).

##### HR-237 — When someone types a search into the JD Bank library, how many of the closest roles by MEANING should it consider after the roles whose title matches?

- **We ship:** `100`
- **Configured in:** `embeddings.yaml` → `embeddings.library_vector_k`
- **Where the default came from:** we chose it
- **Why it matters:** The library used to find a role only when the typed words appeared in its title, so "someone who processes invoices" returned nothing (17 of 22 test searches came back empty). It now lists title matches first and then the roles closest in meaning. The library is a paged list, so the meaning-based tail needs a fixed depth that does not change with the page size; this is that depth. It is a count of candidates, never a similarity cut-off: on the live Bank an unrelated role can score higher than a true twin of the same title, so any "close enough" threshold would be a constant dressed as a measurement, and no similarity is shown to the reader. 100 is the depth the search measurement used (a relevant role in the top 10 for 20 of 22 test searches).
- **If it changes:** Lower: a long-tailed search shows fewer "related by meaning" roles and runs out of pages sooner. Higher: more loosely related roles appear at the end of a search and the page count grows, since roles are ranked and never filtered by closeness. Does NOT move `rules_version`, any JD's score, grade or approvability, and does not change a stored vector (outside the embed stamp, so no re-embed).

##### HR-241 — When nobody's job title contains the words someone typed into a search, how closely must a title's spelling match each of those words before we offer it as "similar spelling"?

- **We ship:** `0.5`
- **Configured in:** `embeddings.yaml` → `embeddings.title_typo_min_similarity`
- **Where the default came from:** we chose it
- **Why it matters:** A search for "labratory techician" or "adminstrative cordinator" used to find nothing by title — no title contains those letters — and fell through to the search by meaning, which returned unrelated roles. Both the JD Bank library and the Builder's "start from an existing JD" search now fall back, only in that case, to titles whose every word is spelled close to a word typed. This number (0 to 1) is how close is close enough. It is used to put the closest spellings first and to decide which titles qualify; it is never shown. Measured over the live titles on 2026-10-19: a one-letter slip scores between 0.50 and 0.77 ("labratory" against "laboratory" 0.62, "cordinator" 0.77, "manger" 0.50), while abbreviations score far lower ("coord" 0.39, "coop" 0.21, "dev" 0.27). At 0.5 the typos are recovered and abbreviations are left to the meaning search, which handles them better.
- **If it changes:** Lower: more two-letter slips are caught, but short abbreviations start matching unrelated titles ("coord" would match every "Coordinator" role), and those would be listed ahead of the meaning-based results. Higher: fewer typos are recovered; at about 0.62 "labratory techician" stops finding Laboratory Technician. Does NOT move `rules_version`, any JD's score, grade or approvability, and changes no stored vector, so it never requires a re-embed.

##### HR-242 — How fast must the Builder's "start from an existing JD" search answer — in the slowest one in twenty searches — before the system check counts it as too slow?

- **We ship:** `1.0`
- **Configured in:** `embeddings.yaml` → `embeddings.builder_search_p95_budget_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** The end-to-end system check (`make smoke`) times a fixed set of 24 searches through the Builder and fails if the slowest one in twenty takes longer than this. It is an acceptance bar, not a timeout: no search is ever cut off at this number (how long a search waits for the inference host is HR-198). Measured on 2026-10-19: before this change the search took 3.1 seconds typically and 3.6 seconds at that slow end, almost all of it one scan of every archive document's title in every version ever parsed; after it, 0.2 seconds at the slow end. One second leaves about five times that for a busy server, and fails well before the old 3.6 seconds could quietly return.
- **If it changes:** Lower: the check fails more readily — on a busy inference host, or the first search after a quiet period — so it may block a release over something users would not notice. Higher: a real slowdown can return without the check noticing. Changes nothing a person sees and nothing about any JD; it only decides when the system check calls search too slow.

##### HR-273 — How closely must a sentence match SFU's boilerplate (About SFU, the territorial acknowledgement, the Employment Equity statement) for the rewrite to treat it as boilerplate — words that may not support any claim about the role?

- **We ship:** `0.8`
- **Configured in:** `rewrite.yaml` → `rewrite.grounding_boilerplate_threshold`
- **Where the default came from:** we chose it
- **Why it matters:** The parser reads the EE statement and the territorial acknowledgement into the QUALIFICATIONS of many archive documents, so they reach the merge draft as qualification lines. MEASURED on the rewrite pilot (1d68c603): the model fused the two into "Commitment to employment equity and respect for Indigenous territories and cultures", and the boilerplate's own words grounded it. A source sentence at least this fraction of whose content tokens belong to ONE boilerplate passage is now left out of the rewrite's input, out of what can ground anything, and out of what HR-270 restores (recorded in `stripped_source_text`). Fuzzy on purpose: the archive spells the nations in their own orthography ("xʷməθkʷəy̓əm") where `boilerplate.yaml` folds to ASCII, so a verbatim match misses it. Measured exposure, distinct v9 drafts: the EE sentence as a qualification 482, the acknowledgement 212, the Coast Salish wording (HR-274) 377.
- **If it changes:** Does NOT move `rules_version`. Lower treats more ordinary sentences as boilerplate (they then cannot ground and are not restored); higher lets variant wordings of the boilerplate ground claims again. Pinned by `test_rewrite_fidelity.py`.

##### HR-274 — Which other wordings of SFU's boilerplate, beyond the ones the validator checks, should the rewrite treat as boilerplate?

- **We ship:** `We acknowledge the traditional territories of the Coast Salish peoples, on whose lands the SFU campuses reside.`
- **Configured in:** `rewrite.yaml` → `rewrite.grounding_extra_boilerplate`
- **Where the default came from:** we chose it
- **Why it matters:** An older territorial acknowledgement, carried as a qualification line by 377 of the 2,446 v9 merge drafts (measured 2026-10-20). It is kept HERE and not in `boilerplate.yaml` because that file is hashed — the validator reads it to decide whether a JD carries the acknowledgement (HR-105) — and which wording counts there is HR's call, not a rewrite setting. This list only decides what may not ground a rewritten claim.
- **If it changes:** Does NOT move `rules_version`. Adding a wording keeps its words from grounding a claim and keeps it out of what is restored. Pinned by `test_rewrite_fidelity.py`.

##### HR-275 — Which of the old job-description questionnaire's own instructions to the person filling it in should the rewrite remove from what it reads?

- **We ship:** `Starting with those you consider the most important, list and describe the main duties and responsibilities of the position.`, `For each item start with an action verb and briefly describe WHAT is done, HOW it is done and WHY it is done.`, `Indicate in the right hand column the percentage of time spent on each particular task.`, `Give some typical examples of the most important decisions the incumbent is expected to make in carrying out the duties and responsibilities of the position.`, `Decisions the incumbent is expected to make in carrying out duties.`, `To what extent can the incumbent rely on established policies or advice from others in making these decisions?`, `Give some examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to her/his supervisor.`, `Give some examples of the types of decisions the incumbent would refer to his or her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to the supervisor.`, `Give some typical examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Give some typical examples of the most important decisions the incumbent would refer to his/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to this/her supervisor.`, `Give some examples of the types of decisions the incumbent would refer to his I her supervisor.`, `Examples of the types of decisions the incumbent would refer to his/her supervisor.`, `Examples of the types of decisions the incumbent would refer to her/his supervisor.`, `Examples of decisions the incumbent would refer to his/her supervisor.`, `Examples of the types of decisions referred to the supervisor.`, `Examples of decisions the incumbent is expected to refer.`, `Examples of decisions referred to supervisor.`, `Types of decisions the incumbent would refer to his/her supervisor.`, `Decisions the incumbent would refer to the Associate Director, Clinical Services.`, `Decisions the incumbent would refer to the Director.`, `Decisions the incumbent would refer to his/her supervisor.`, `Briefly describe the primary function and purpose of the position in one or two sentences.`, `Explain the nature of guidance received and how often work is checked or reviewed.`, `Describe the extent to which the supervisor determines the day to day work load of the position and assists in the completion of duties.`, `Describe the extent to which the supervisor determines the day-to-day workload of the position and assists in the completion of duties.`, `Indicate the number of continuing employees for whom the position is responsible.`, `Indicate the number of employees for whom the position is responsible.`, `List internal and external contacts (i.e., specific positions within own department, other departments, students, faculty, on/off campus vendors, etc.), the duration of each contact (i.e. less than 1 hour at a time, 1-2 hours at a time, more than 2 hours at a time), and the frequency of each contact (i.e. occasional, frequent, or continuous).`, `List internal and external contacts (i.e. specific positions within own department, other departments; students; faculty; on/off campus vendors; etc.), the duration of each contact (i.e. less than 1 hour at a time; 1-2 hours at a time; more than 2 hours at a time) and the frequency of each contact (occasional; frequent; continuous).`, `Type of Contact Duration Frequency`
- **Configured in:** `rewrite.yaml` → `rewrite.form_instructions`
- **Where the default came from:** we chose it
- **Why it matters:** The parser reads the old questionnaire's instructions into duties, Decision Making, the summary and Relationships, so they reach the merge draft. MEASURED over the 2,446 v9 drafts (distinct drafts carrying each): 745 / 732 / 731 for the three Decision Making questions, 537 (guidance received), 534 (the summary instruction), 484 / 475 / 397 (the three duty instructions), 279 (the contact instruction), 173 + 139 (supervision). On the pilot's 22994d3a they sat at the head of every source duty, and the guard scrubbed all 15 of the model's clauses. The rewrite now removes them from its input, matched on the word sequence so a punctuation variant matches too: the model never sees them, they cannot ground anything, and no restore puts them back (`stripped_source_text`). ⚠ The deterministic draft — kept when the rewrite fails, or with `--no-llm` — still carries them: removing them at the PARSER is the real fix, and it moves `PARSER_VERSION` and changes the placeholder gate (HR-047 reads "action verb" / "how and why", which the duty instruction contains). That is a separate decision. 2026-10-27 (the v9 full pass): fourteen more wordings of the refer question — its other editions and typos — are listed, each also a referral marker (HR-282, which gives the archive counts). And the older edition's MAKE prompt, "Decisions the incumbent is expected to make in carrying out duties": parser v9 cut it at the wrapped "duties" line (21 parses, stripped here as a fragment of the long make prompt); parser v10 joins the wrap, so 27 v10 parses (21 from that fix, 6 already; measured on feat/v9-parser-wrap @ e05fe61) carry it whole as a Decision Making item. ⚠ The deterministic draft keeps it (6 v9 merge drafts carry the phrase): the merge strips no instruction. It belongs with the parser's own instruction handling, in the same v10 change.
- **If it changes:** Does NOT move `rules_version`. Adding an instruction removes it from the rewrite's input. Pinned by `test_rewrite_fidelity.py`.

##### HR-276 — When a converter has wrapped a long questionnaire instruction over several list lines, how many of its words must one line hold before the rewrite treats that run of lines as the instruction?

- **We ship:** `6`
- **Configured in:** `rewrite.yaml` → `rewrite.form_instruction_fragment_min_tokens`
- **Where the default came from:** we chose it
- **Why it matters:** The .doc converter hard-wraps the WJQ's contact instruction ("List internal and external contacts (i.e., specific positions within own department…") and the parser makes each line a Relationships item — "(i.e. specific positions within own department, other departments;", …, "continuous).". A run of consecutive items each a piece of an instruction's word sequence is dropped when ONE of them holds at least this many of its words; a short tail goes with it. The run rule exists because the instruction's own words are also real WJQ table cells — "1 hour", "Occasional", "Frequent", "Faculty" — which must never be taken for it.
- **If it changes:** Does NOT move `rules_version`. Lower risks dropping a run of real duration / frequency cells; higher leaves wrapped instruction lines in the rewrite's input (and restorable). Pinned by `test_rewrite_fidelity.py`.

##### HR-277 — Which everyday words ("the", "and", "for", "such" …) should NOT count as evidence when the rewrite checks that a reworded point comes from the source, or that a source point is still in the draft?

- **We ship:** `all`, `also`, `and`, `any`, `are`, `been`, `being`, `both`, `can`, `each`, `either`, `etc`, `for`, `from`, `had`, `has`, `have`, `her`, `his`, `how`, `include`, `includes`, `including`, `into`, `its`, `may`, `onto`, `other`, `others`, `our`, `such`, `than`, `that`, `the`, `their`, `them`, `then`, `these`, `they`, `this`, `those`, `upon`, `via`, `was`, `well`, `were`, `what`, `when`, `where`, `which`, `who`, `whom`, `why`, `will`, `within`
- **Configured in:** `rewrite.yaml` → `rewrite.grounding_stopwords`
- **Where the default came from:** we chose it
- **Why it matters:** Every "at least half of its words" bar the rewrite uses (HR-183, HR-267, HR-269, and the coverage checks of HR-270/271) counted words with the skill-comparison filter (HR-150), a 20-word noise list that removes "management" and "training" but keeps "and", "the", "for" and "such" as if they were content. So those words counted as evidence in BOTH directions. MEASURED in review (replaying the 22 pilot replies, and adversarial cases): an invented Decision Making point "Terminates the employment of the staff and the volunteers for the orientation." was kept at 4 of 8 words against a source point about session order, and on b13e6321 the source duty sentence "Marketing services on the Web and in print media, with posters and brochures, …" was counted as still present at exactly 10 of 20 words by a duty that never mentions marketing — it left the draft and no record listed it. These words are now ignored by the rewrite's checks only; the skill-comparison list is unchanged. Negations ("not", "no", "never", "without") are deliberately NOT listed, because they are the words a reversed claim changes.
- **If it changes:** Does NOT move `rules_version` (rewrite.yaml is unhashed). Removing words makes the checks more lenient again in both directions (more paraphrase and invention kept, more loss counted as covered); adding content words would make faithful rewording fail more often (its source wording then comes back through HR-270/271). Pinned by `test_rewrite_fidelity_review.py`.

##### HR-285 — Should "monitors" and "monitor", "manages" and "manage" count as the same word when deciding whether the LLM kept a source sentence?

- **We ship:** `ies`, `ing`, `ed`, `es`, `s`
- **Configured in:** `rewrite.yaml` → `rewrite.coverage_stem_suffixes`
- **Where the default came from:** we chose it
- **Why it matters:** Every token test here compares exact words, so a sentence the model kept in another inflection read as LOST and was folded back beside its rewording (second pilot: "Monitors possible copyright infringement." under "monitor copyright issues"). For fold-back's PIECE and RESTORED-sentence coverage tests (HR-284), a light stemmer strips the first listed suffix that leaves at least four letters ("s" never after "s"; "ies" -> "y"), then a final "e". NOT the whole-duty test: MEASURED on the round-2 replay, stemming a whole merged duty let its generic words "cover" about 8 of 30 sentences that were in fact lost ("allocating centrally managed classrooms and other academic spaces" by "Determine records needs, priorities…"). The GROUNDING tests (rewrite -> source: may this claim stay?) are not stemmed, so nothing new can ground a claim. An empty list switches stemming off.
- **If it changes:** Does NOT move `rules_version`. A longer list merges more word forms (fewer duplicates, and a little more risk of a different word reading as the same). Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-286 — After which abbreviations should the rewrite NOT treat a full stop as the end of a sentence?

- **We ship:** `e.g.`, `i.e.`, `vs.`, `approx.`, `incl.`, `dept.`, `no.`, `dr.`, `mr.`, `mrs.`, `ms.`, `st.`, `ph.d.`
- **Configured in:** `rewrite.yaml` → `rewrite.sentence_abbreviations`
- **Where the default came from:** we chose it
- **Why it matters:** The guard works sentence by sentence: what is covered, what is folded back, what is listed. On the second pilot "Collaborates with V. P. Advancement on fundraising initiatives." was cut at "V." and "Collaborates with V." went back into the draft as a duty point of its own. A full stop after a listed abbreviation, after a single letter ("V."), or in a dotted acronym ("B.C.", "e.g.") no longer ends a sentence. "etc." is deliberately not listed: it ends a sentence as often as not.
- **If it changes:** Does NOT move `rules_version`. A missing abbreviation splits a sentence in two (a fragment can be restored on its own); an extra one joins two sentences (coverage is then judged on both). Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-287 — Which pieces of source text are FRAGMENTS — lead-ins like "Makes decisions regarding", or continuation lines like "(e.g. lab power supplies, …," — that must never be put back into a draft on their own?

- **We ship:** `(?i)(?:^\s*[\(\[,;])|(?:(?:[,:(]|\b(?:and|or|by|to|of|for|with|the|a|an|regarding|concerning|including|related to|responsible for|such as|involves|following))\s*$)`
- **Configured in:** `rewrite.yaml` → `rewrite.fragment_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Restores put text back verbatim, and on the second pilot some of that text was not a whole statement: the template lead-in "Makes decisions regarding" restored as a decision, "Collaborates with V." (see HR-286), and "(e.g. lab power supplies, analog and digital multimeters, …, curve tracers," as a qualification. A source item or sentence that starts with a bracket or comma, or ends on a comma, colon or lead-in word, is now never put back on its own: it is listed for the reviewer (fold-back's `dropped_duty_content`; sections' and qualifications' lost-and-not- restored list) — unless a duty headline ending "by" comes back as the HEADING of its own duty. Separately (no knob: the parser's own limits), an item exactly at the parser's character cap for its field was cut by the parser, so its unterminated last sentence ("…Partners with a wide circle of contacts and involves", a 400-character contacts item) is listed, and the item returns up to it. Section items are restored WHOLE, never sentence by sentence. A lowercase start is NOT a fragment: contact labels and the parser's split clause pieces are real content. MEASURED (round-2 replay, 23 replies): restored items that were a lead-in, cut-off or continuation line 32 -> 0; 18 duty pieces newly listed instead of folded, each a headline ending "by" / "such as" or a table cut-off. Review of c873b13: an item 2026-10-27 (the v9 full pass, 82e5c2d0): an item the parser cut that is a ";" LIST loses only its last entry — "Makes annual budget recommendations…; …; hires continuing and temporary staff, t" returns its five whole decisions and lists the cut one, where the whole list used to be listed and none restored (43 rewritten drafts carry such a list-and-not-restored item). Review of c873b13: an item ending ";" is NOT a fragment — ";" ends a list item ("Hiring of staff;", "Signing authority up to $5,000;") far more often than it wraps one.
- **If it changes:** Does NOT move `rules_version`. A broader pattern lists more source text instead of restoring it (visible, not lost); a narrower one restores more partial text. Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-288 — When the LLM writes a contact together with its duration and frequency ("Graduate Students – < 1 hour, Frequent"), how many neighbouring source lines may that one contact be checked against?

- **We ship:** `3`
- **Configured in:** `rewrite.yaml` → `rewrite.relationships_row_window`
- **Where the default came from:** we chose it
- **Why it matters:** The WJQ contact table reaches the merge one CELL per item — "Graduate Students", "< 1 hour", "Frequent" — and prompt v4 asks the model to keep each contact's duration and frequency WITH it. Grounded one source item at a time (HR-269), no single cell holds half of such a line. MEASURED (second-pilot replay): of 30 contacts scrubbed, 7 were WJQ contacts written with their own duration and frequency; 11 were the 0a75edf1 "Engineering Science" contacts a different member states (correctly scrubbed); 8 would be grounded in the duties and 2 only in the summary — those stay scrubbed, since Relationships keeps same-section grounding (a duty-derived "contact" on that list was "First Nations territories on which SFU campuses are situated"). A contact is now grounded in ONE window of up to this many consecutive items of the same list; its names must still be in the section (HR-272), so the Engineering Science contacts stay out. Scrubbed contacts in the replay: 30 -> 19.
- **If it changes:** Does NOT move `rules_version`. 1 restores the item-only rule; larger windows let a contact draw on more neighbouring lines (more stitching possible). Pinned by `test_rewrite_fidelity_r3.py`.

##### HR-291 — Which text in a source job description is the document's own page header or footer (its position number, page number, "Continued"), to be set aside before the LLM rewrite rather than treated as part of the role?

- **We ship:** `(?:(?:Continued\s+)?Administrative/Professional\s+Position\s*#\s*:?\s*(?:(?:\d+(?![\d%])|_+|\[contact redacted\])[\d_.]*\s*,?\s*#?\s*)*(?:,?\s*[Pp]age\s*\d+(?:\s*of\s*\d+)?(?![\d%]))?)|(?:Position\s*#\s*\d+\s*,?\s*[Pp]age\s*\d+(?![\d%]))|(?:(?:Continued\s+)?Position\s+(?:[Nn]umbers?\)?(?:\(s\)|\^)?|[Nn]o\.?)\s*[:#]?\s*#?[^A-Za-z]{0,80}?(?:\[contact redacted\][^A-Za-z]{0,20})?(?:-?NEW|New_*|\(FT\)|N\d[A-Z]\d?[A-Z]?|i\s*\d+)?[^A-Za-z]{0,30}?\(?(?i:continued)\)?(?:\s*Page\s*\d+)?(?:\s*(?:[A-J]\.\s+)?[A-Z][A-Z &]{3,}\s*\(?(?i:continued)\)?)?)|(?:(?:Continued\s+)?Position\s*(?:#|Numbers?(?:\(s\))?)\s*:\s*(?:\d+(?:\s*(?:,|&|and)\s*\d+)*)?(?:\s+\d{1,2}(?![\d%]))?(?=\s|$))|(?:Position\s+Number\s+\d+(?=\s*$))`
- **Configured in:** `rewrite.yaml` → `rewrite.page_header_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** The parser reads a page break's header or footer into the text around it — "…and donor recognition events). Position Number 31160 (Continued) C. DUTIES AND RESPONSIBILITIES (continued) Participates as a member of…". MEASURED (the v9 full pass): fold-back (HR-271) restored four such pieces as how/why clauses of their own, the export printed each at the start of a line, and the parser re-read it as the role's position number — 4 of 1,810 JDFN roles failed the export round trip (23a58c9c's line also split a duty in two). Over the 2,446 merge drafts, 198 "Position Number / # / No" occurrences sit in role-content text in 120 drafts; this pattern takes the page-header shapes ("Administrative/Professional Position # ______ Page 2", "Position Number(s): 30218 Continued", "Position #: 00117368 2") and never a reference to another position ("the Tech Clerk (position # 79167)", lower case, in brackets). Set aside like a questionnaire instruction (HR-275): the model does not see it, nothing restores it, and the review page lists it as a page header. Review of 6000ba6 (summaries too): a lower-case "Position number(s): __01110___Continued" (5e1fe119) and a trailing "Position Number 07514" (43409115) are headers as well. The deterministic draft (rewrite failed) is untouched — the real fix is in the parser and moves `PARSER_VERSION`.
- **If it changes:** Does NOT move `rules_version`. Broader sets aside more text (a reference to a position number in a duty could go); narrower lets headers back into restored text and into the export. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-302 — How much of a rewritten qualification line must a source line share before the line takes that source line's kind?

- **We ship:** `0.5`
- **Configured in:** `rewrite.yaml` → `rewrite.qualification_kind_min_overlap`
- **Where the default came from:** we chose it
- **Why it matters:** HR-294 took the kind of whichever source line shared the most words, however few. Review of 6000ba6 (measured over the replay): 42 relabels shared less than a third of their words with the line they took a kind from — "Project Management Professional (PMP) certification" became `knowledge` from a project-management knowledge line. Held at the qualification grounding bar (HR-183, 0.5): below it the model's kind stands. Replay after the fix (and the reviewer's replay): 6,546 CUPE relabels, none sharing less than half its words with the line it took a kind from; 0 JDFN (HR-294 is off there).
- **If it changes:** Does NOT move `rules_version`. Lower relabels on weaker evidence; higher leaves more CUPE lines in the section the model chose. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-303 — On a form where a qualification's kind is a reading of its words (the APSA form), which opening words name that kind (Knowledge…, Skills…, Ability…), so that the rewrite does not relabel the line to another kind?

- **We ship:** `jdfn` → {'knowledge': ['knowledge'], 'skill': ['skill', 'skills', 'skilled'], 'ability': ['ability', 'able']}
- **Configured in:** `rewrite.yaml` → `rewrite.qualification_kind_lead_words`
- **Where the default came from:** we chose it
- **Why it matters:** A line that OPENS by naming its kind ("Ability to process a high volume of information") was relabelled from a source line that does not ("Diploma in Business Administration…", review of 6000ba6). On the APSA form such a line keeps its kind — unless the source line opens with the same word. Only the first word is read; a line with no kind word in its lead is bound by HR-302 alone. PER FORM since the round-2 review: on the WJQ the kind is the FORM SECTION (skill = Occupational Skills, ability = Occupational Requirements), so a lead word there is only a reading of a choice the form already made, and the guard kept the model's `ability` on 65 lines in 45 CUPE drafts whose source line is a `skill` line ("Ability to comprehend foreign languages" from "Skill in comprehension of foreign languages") — exporting them under Requirements, the defect HR-294 fixes. The WJQ is therefore not listed. HR-294 is off for JDFN as shipped, so this guard binds only if that is turned on. REPLAY (2,396 drafts, before → after making it per form): the 65 CUPE "Ability to…" lines now take their source's `skill` (65 → 0 kept as `ability`); 109 CUPE "Knowledge of…" lines, which the guard had also kept as `knowledge`, a kind no CUPE merge carries, take their source's kind too (CUPE drafts with a `knowledge` line 84 → 32). 93 CUPE drafts change, all in qualification kind/order only; no blocking set and no approvable count moves (CUPE 7, JDFN 742); JDFN relabels stay 0.
- **If it changes:** Does NOT move `rules_version`. Listing `wjq` moves CUPE lines out of the form section their source was printed in; removing a word lets APSA lines opening with it be relabelled. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-304 — How similar must two rewritten duties be before the rewrite merges them to fit the form's duty limit, rather than listing the surplus duty for the reviewer?

- **We ship:** `0.2`
- **Configured in:** `rewrite.yaml` → `rewrite.duty_merge_min_similarity`
- **Where the default came from:** we chose it
- **Why it matters:** HR-290 merged the closest pair whatever its similarity, and preferred any pair that fitted the clause cap to a more similar one (review of 6000ba6). Now the most similar pair is merged only if its token Jaccard reaches this; below it the model's LAST duty is listed whole (`over_form_limit`) and fold-back still puts back any source sentence it carried. Held at HR-184's 0.2, the guard's own "same duty" overlap. A merge keeps a frequency both duties agree on and records one they dispute (`merged_duty_frequency_conflicts`); a flagged duty merged away is flagged by the duty it went under. Replay: the one over-limit draft (0cd5db26) has its closest pair below 0.2 ("work summaries and create detailed work orders" / "name‑change requests and update displays…"), so its 13th duty is listed, not merged; no other draft has more duties than its form holds.
- **If it changes:** Does NOT move `rules_version`. 0 merges any pair; higher lists more model duties instead of merging them. Pinned by `test_rewrite_postpass_v9.py`.

##### HR-316 — Which self-hosted chat model should read search queries?

- **We ship:** `gpt-oss:20b`
- **Configured in:** `search.yaml` → `search.query_model`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-10-19: gpt-oss:20b matched 120b on guarded quality (Builder P@10 0.868 vs 0.859, Library 0.836 vs 0.827), answered about 1.4 s faster warm and cold-loaded 2.5x faster — and a search is interactive, so latency is the cost that matters. A rulebook decision, never `settings.agent_model`, and separate from the rewrite's model (HR-176).
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. The model must exist on the inference host; a missing one is "no plan" on every search (the page still renders), visible in the API log.

##### HR-317 — At what sampling temperature should the search-query model run?

- **We ship:** `0.0`
- **Configured in:** `search.yaml` → `search.query_temperature`
- **Where the default came from:** we chose it
- **Why it matters:** 0 makes the same search read the same way every time, which is what a person re-running a search expects. Same per-pass knob shape as HR-177.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`.

##### HR-318 — How hard should the search-query model reason before answering?

- **We ship:** `low`
- **Configured in:** `search.yaml` → `search.query_reasoning_effort`
- **Where the default came from:** we chose it
- **Why it matters:** The plan is four small fields and every second is a second the person waits; `low` is the measured spike setting. Same per-pass knob shape as HR-191.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. `null` sends nothing (the model's own default); higher effort costs latency against HR-321's budget.

##### HR-319 — What reply budget, in tokens, does one search-query plan get?

- **We ship:** `300`
- **Configured in:** `search.yaml` → `search.query_max_tokens`
- **Where the default came from:** we chose it
- **Why it matters:** The plan is a tiny JSON object; 300 is roomy and bounds a runaway reply.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Too small truncates the JSON, which reads as "no plan".

##### HR-320 — How many times is an invalid plan reply re-asked with a repair nudge?

- **We ship:** `0`
- **Configured in:** `search.yaml` → `search.query_max_retries`
- **Where the default came from:** we chose it
- **Why it matters:** Interactive: a bad reply means "no plan" and the page renders from the words as typed, rather than the person waiting for a second attempt. The reply is schema-constrained, which the spike found never failed in 44 calls.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. Each retry spends part of HR-321's budget.

##### HR-321 — How long may the whole search-query plan call take before the page is rendered without it?

- **We ship:** `6.0`
- **Configured in:** `search.yaml` → `search.query_timeout_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED warm p95 6.1 s on gpt-oss:20b (7.4 s on 120b); cold load about 10 s. Past the budget the plain search is shown — never a blank page, never a 500.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. The worst-case wait a person sees on a search with the feature on.

##### HR-322 — Which versioned prompt pair does the search-query plan use?

- **We ship:** `jd_search_plan_v1`
- **Configured in:** `search.yaml` → `search.query_prompt_version`
- **Where the default came from:** we chose it
- **Why it matters:** The prompt tells the model to expand abbreviations, never guess a group, and name a unit only from the rulebook list it is handed. The `_v1` suffix is the version stamped onto every reading shown on the page.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. A new prompt is a new `jd_search_plan_vN` pair under jd_bank/llm/templates/.

##### HR-323 — How many title keywords may one search run, including the words as typed?

- **We ship:** `4`
- **Configured in:** `search.yaml` → `search.query_max_title_keywords`
- **Where the default came from:** we chose it
- **Why it matters:** Each keyword is one more title scan over roles and documents (and, in the Builder, both). 4 bounds the cost at the three expansions the spike found useful; the words as typed are always the first and are never dropped.
- **If it changes:** Does NOT move `rules_version` or `PARSER_VERSION`. 1 means "no added keywords" (the plan still rewrites the vector query).

##### HR-325 — How are the positions listed at the START of a job description's file name read?

- **We ship:** `^(?:19|20)\d{6}_+((?:\d+\^?\d*(?:(?:,_*|_+|\^|,| )+|(?=[A-Za-z(.]|$)))+)`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.leading_list_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Archive file names start with the PeopleSoft as-of date and then, very often, the positions the description covers, frequently without the leading zeros (`20200601_61,_30785,_208,_975_JDFN_APSA_20211117.docx` covers positions 00000061, 00030785, 00000208 and 00000975). The zero-padded reading used by the archive baseline (HR-114) misses all of these. This pattern reads the run of numbers right after the date, joined by commas, underscores, `^` or spaces, and stops at the first letter, so a grade or a year later in the name is never read. A second 8-digit date straight after the first (`20110525_20070810_01038_…`) is treated as a date. MEASURED over all 14,565 archive file names: together with HR-326 it raises the number of files with a readable position from 13,572 to 14,379, and 1,284 of the 1,322 new file-to-position links (counted before HR-328's check) come from this list.
- **If it changes:** Used only by the features named in HR-331 (today the Compensation Requisition Form); the baseline and duplicate detection keep the padded reading, so no baseline number moves. Loosen it and numbers that are not positions can be offered on the form; tighten it and more roles fall back to "we cannot see every position". Does NOT move `rules_version` or `PARSER_VERSION`; nothing is stored, so no re-run is owed.

##### HR-326 — How is a position LABELLED in a file name ("Pos. 1433", "Position #…") read?

- **We ship:** `(?i)(?<![a-z])Pos(?:n|ition)?\.?[_#\s]*((?:\d+(?:(?:,_*|_+)(?=\d))?)+)`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.labelled_position_pattern`
- **Where the default came from:** we chose it
- **Why it matters:** Older file names sometimes put the position after a label instead of at the start: `20090601_Secretary,_gr_6,_Pos.__1433.doc` is position 00001433 (and the `6` is a grade, which is never read). MEASURED: 38 file-to-position links over the whole archive come only from a label; 30 of them name a position that also appears zero-padded in another file name.
- **If it changes:** Same reach as HR-325 (only the features in HR-331). Dropping it loses those 38 links; widening it beyond a `Pos`-style label risks reading other numbers.

##### HR-327 — What is the largest number that can be a position number?

- **We ship:** `999999`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.max_position_id`
- **Where the default came from:** we chose it
- **Why it matters:** A number above this in a file name is not read as a position. MEASURED: the largest zero-padded position in the archive is 00138592, so 999999 leaves room for growth while refusing tokens such as `001354781` (a mistyped or run-together number).
- **If it changes:** Lower it below the real range and genuine positions stop being offered; raise it and long stray numbers can be read as positions. Zero-padded 8-digit ids are always read whatever this is set to, exactly as the archive baseline reads them.

##### HR-329 — Is a short number after a `^` in a file name a position, or a suffix?

- **We ship:** `3`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.caret_tail_min_digits`
- **Where the default came from:** we chose it
- **Why it matters:** Some names join positions with `^` (`20260624_00126035^00138583_JDFN_APSA_20260624.docx` covers both), but a short number after `^` is a suffix: in `…_11083^1_JDFN_CUPE_…` the `1` is not position 00000001. MEASURED: two such suffixes in the archive; both are refused at 3 digits.
- **If it changes:** Lower it to 1 and those suffixes can be read as positions such as 00000001.

##### HR-330 — Should a bare number elsewhere in a file name (not at the start, not labelled) be read as a position?

- **We ship:** `false`
- **Configured in:** `segmentation.yaml` → `segmentation.filename_positions.bare_trailing_ids`
- **Where the default came from:** we chose it
- **Why it matters:** Names such as `20060612_Clerk,_gr_7,_64368,_Res___Housing.doc` hold a number that may be a position, but the same place holds grades, years and other numbers. This reading was measured as a report only and is NOT built: the rulebook refuses to load if it is switched on, so the setting can never claim a behaviour the system lacks.
- **If it changes:** None today: `true` is refused at load. Building it is a separate change that would have to be measured and registered on its own.

##### HR-341 — What is the smallest context window (prompt plus reasoning plus reply, in tokens) the inference host must give the chat model before a rewrite pass runs?

- **We ship:** `32768`
- **Configured in:** `rewrite.yaml` → `rewrite.min_context_tokens`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-11-21: the host served gpt-oss:120b at a 4,096-token context (the model's own is 131,072). A ~6k-token probe came back `prompt_tokens: 4096` — cut, with no error. A rewrite needs the prompt (~1k system plus the parse: median ~2.6k, p99 ~7–8k tokens) AND up to `max_tokens` (HR-178, 8,192; reasoning alone peaked ~5,900) in ONE window, ~16.5k at p99; 32,768 is that with headroom, as the power of two `OLLAMA_CONTEXT_LENGTH` is set to. Drafts record no token usage, so a rewrite of a truncated prompt looks normal in the Bank. Nothing checked it before: the v11 full pass sat 61 minutes on its first cluster and was stopped. Whether earlier passes ran at 4,096 is not known.
- **If it changes:** Does NOT move `rules_version`; decides no JD's content or score, only whether a pass may start. The producer reads the loaded model's `context_length` from Ollama's `/api/ps` (loading the model with a one-token request if it is not running) before any database work and again after every checkpoint commit; a smaller window, or none readable, refuses the pass (exit 2) with the work so far committed. A full-window test prompt was tried first and dropped: on the shared host a ~33k-token probe did not finish in 15 minutes. Too high refuses a host that would have been fine; too low lets truncation through. Pinned by `test_context_window_guard.py` and the live smoke `test_the_inference_host_holds_a_full_rewrite_window`.

##### HR-342 — How long may one request to the writing model, during the background pass that drafts and checks job descriptions, wait for a reply before it counts as failed?

- **We ship:** `300.0`
- **Configured in:** `rewrite.yaml` → `rewrite.request_timeout_seconds`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-11-21: with the model running on the host's CPU instead of its GPU, every request waited the client library's full 600 seconds, and the library quietly retried twice inside each of the client's own three attempts, so one draft could wait nine times 600 seconds. The pass produced nothing for 80 minutes and raised no error. On a healthy host (the same log: ~930 tokens/s reading the prompt, ~44 tokens/s writing) the longest request, a p99 prompt (~8k tokens, ~9 s) plus a reply that runs to the full `max_tokens` (HR-178, 8,192, ~186 s), is about 195 seconds; 300 is about 1.5 times that, with room for the model to load on the first request. The library's hidden retries are switched off with it: the client's own retry loop is the only one. Connecting stays capped at 5 seconds, so a host that refuses the connection still fails at once. The Builder's assistant keeps its own, shorter limit (HR-199); the audit and query-reading clients use this value too, and query reading is also cut short by its own limit.
- **If it changes:** Does NOT move `rules_version`; decides no JD's content or score, only how long a stalled request is waited on. When every attempt times out, the rewrite fails: the cluster's draft is refreshed with the deterministic merge and recorded as a rewrite failure, REPLACING any prose an earlier pass wrote (the no-downgrade guard covers `--no-llm` runs only). Too low therefore throws away long but healthy rewrites; too high lets a crawling host hold the pass longer before anything is reported. Either way a pass on a CPU-bound host fails clusters rather than stalling: about three times this value per cluster (15 minutes at 300) where it was about 90 minutes. A request the client gives up on may keep running on the shared host. Pinned by `test_rewrite_client.py` (the client's timeout is the rulebook's, connect stays 5 s, and the SDK never retries) and by the live smoke `test_the_inference_host_holds_a_full_rewrite_window`.

##### HR-343 — How much of the writing model must be loaded on the inference host's graphics card, rather than its ordinary processor, before the background drafting pass may start?

- **We ship:** `1.0`
- **Configured in:** `rewrite.yaml` → `rewrite.min_vram_fraction`
- **Where the default came from:** we chose it
- **Why it matters:** MEASURED 2026-11-21: the host loaded gpt-oss:120b entirely on its processor (`size_vram: 0`). It still answered, only far too slowly, so nothing reported a fault and the v11 pass produced nothing for 80 minutes. Fully on the graphics card the same log measured ~44 tokens/s. Since HR-342 a slow request gives up instead of waiting, so a pass on such a host would no longer stall: every rewrite would fail, and a failed rewrite refreshes the draft from the deterministic merge, replacing prose an earlier pass wrote. The pass therefore checks, before any database work and again after every checkpoint commit, that at least this share of the model (`size_vram / size` from Ollama's `/api/ps`, a metadata call) is on the graphics card. 1.0, all of it, is the only placement measured to work.
- **If it changes:** Does NOT move `rules_version`; decides no JD's content or score, only whether a pass may start or continue. Lower admits a model partly on the processor, which is unmeasured and may fail rewrites wholesale as above. A share that cannot be read refuses the pass, as an unreadable context window does (HR-341). Refusal is exit 2 with the work so far committed. Pinned by `test_gpu_placement_guard.py` and the live smoke `test_the_inference_host_holds_a_full_rewrite_window`.

#### An earlier version of this tool chose it — also unratified

Numbers an earlier version of this software already used, which we kept. SFU has never published a scoring model, so these are **not** SFU rules and **not** industry standards — they are engineering guesses that happen to be older than the rest. They need your ruling exactly as much as the group above.

##### HR-026 — How many offending items should a single finding name before it says "and others"?

- **We ship:** `5`
- **Configured in:** `thresholds.yaml` → `thresholds.max_listed`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Presentation, but not nothing: a JD with twelve non-approved action verbs shows the reviewer five of them. The reviewer sees a partial list and may not realise it is partial.
- **If it changes:** Purely what the reviewer reads; changes no decision. Judged low-stakes, but registered rather than waved through because it shapes what a human sees before pressing approve.

##### HR-027 — How many rule ids may a blocked-approval reason cite? (A second, independent copy of HR-026.)

- **We ship:** `5`
- **Configured in:** `gates.yaml` → `gates.max_listed`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** FOUND WHILE BUILDING THIS REGISTER: `max_listed` exists TWICE — once in thresholds.yaml (used by the validators, HR-026) and once in gates.yaml (used by the gate runner). They are independent knobs that happen to hold the same number, and NOTHING keeps them in step. Registering both at least makes a divergence visible.
- **If it changes:** Presentation only, but the duplication is a maintenance trap: an editor who changes "the" cap will likely change one of the two.

##### HR-060 — When a job title carries TWO seniority words — "Associate Director" is both an associate and a director — which one decides the family?

- **We ship:** `vp`, `chief`, `manager`, `director`, `lead`, `assistant`, `associate`
- **Configured in:** `titles.yaml` → `titles.family_match_order`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The classifier tries the families in THIS order and the first keyword that matches wins. That makes the order a policy statement, not an implementation detail, and it is deliberately NOT the seniority ladder of HR-059: `manager` is tried before `director`, which is the *entire* reason "Associate Director, Advancement" classifies as a manager rather than a director. Likewise `assistant` before `associate`. Shuffle two rungs and real titles change family with no other edit anywhere. The earlier build buried this ordering in a Python tuple with a one-line comment; SFU has never been asked whether an Associate Director is a manager.
- **If it changes:** Config only. Reordering changes which family a *multi-keyword* title lands in — it cannot change a title that carries only one family keyword. Nothing blocks approval on it (no gate reads the family); it feeds titling advice, and will feed title normalization for dedup Tier-3 and the composer's facets.

##### HR-064 — "Executive Director" and "Associate Director" both contain "Director". Which functional type wins?

- **We ship:** `executive`, `associate_director`, `director`, `manager`, `consultant`, `specialist`, `officer`, `analyst`, `coordinator`, `assistant`
- **Configured in:** `titles.yaml` → `titles.function_match_order`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The Application Table (HR-063) is SFU's; the ORDER its rows are tried in is not — the earlier build chose it, and it is what resolves the overlaps. `executive` is tried first, so "Executive Director" is an executive (consistent with SFU reserving that title for APEX roles, Part 3.5 / SFU-AUTH-TITLE-EXEC-DIR); then `associate_director`, so "Associate Director" is not a director. Both readings are defensible and neither is written down by SFU. Reorder and titles change function.
- **If it changes:** Config only, and only for titles carrying two function words. Advisory.

##### HR-073 — How much is each Know-How signal worth?

- **We ship:** `education_graduate` → 3.0; `education_undergraduate` → 2.0; `many_advanced_skills` → 2.0; `some_advanced_skills` → 1.0; `excellent_knowledge` → 1.0; `supervisory_scope` → 1.0; `broad_qualifications` → 1.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.know_how_points`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The weights that turn a JD into a Know-How score, which HR-075 then turns into low/moderate/high. Education dominates: a graduate degree alone (3.0) is worth as much as supervising staff PLUS excellent knowledge PLUS a broad qualification set (1.0 each), and it alone reaches the `moderate` cutoff. SFU has published no weighting at all — these seven numbers are somebody else's judgement about what makes a job senior.
- **If it changes:** Config only; advisory. Changing a weight re-levels every JD's Know-How signal. Nothing blocks approval on it and no grade is ever derived from it.

##### HR-074 — How many advanced skills is "many", and how many qualification kinds is "broad"?

- **We ship:** `advanced_skills_for_many` → 3; `qualification_kinds_for_broad` → 4
- **Configured in:** `hay_signals.yaml` → `hay_signals.know_how_counts`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The two counting cliffs inside Know-How. 3 advanced/expert skills scores 2.0; 2 scores 1.0 — a one-skill difference halves the contribution. 4 distinct qualification kinds (of the six the template has: education, experience, knowledge, skill, ability, security) scores 1.0 for "breadth", which rewards a JD for filling in more sections as much as for the role being broader.
- **If it changes:** Config only; advisory.

##### HR-075 — At what Know-How score does a role read as moderate, and at what score high?

- **We ship:** `moderate` → 3.0; `high` → 5.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.know_how_levels`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The cutoffs that turn the score into the only thing a human sees. With HR-073's weights, `moderate` (3.0) is reached by a graduate degree ALONE, and `high` (5.0) needs roughly a graduate degree plus three advanced skills. Below 3.0 the role reads `low`. The earlier build hardcoded these as `_level(score, mod=3, hi=5)` in a Python default argument.
- **If it changes:** Config only; advisory — a Hay SIGNAL, never a Hay grade. Two levels may not share a cutoff, and every level except `low` (the floor) must have one, or the rulebook does not load.

##### HR-076 — How much is each Problem-Solving signal worth — and how much does routine language cost?

- **We ship:** `section_item` → 0.5; `challenge_hit` → 1.0; `routine_hit` → -1.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.problem_solving_points`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** A single challenge word (HR-068) is worth twice as much as an entire written Problem Solving entry, and a single routine word (HR-069) cancels a challenge word outright. That makes the Problem-Solving signal mostly a word count. The NEGATIVE weight is the only one in the estimator and is the strongest claim it makes: that describing supervision honestly is evidence of a less demanding role.
- **If it changes:** Config only; advisory. Set `routine_hit` to 0.0 to keep the routine lexicon as evidence while removing its penalty.

##### HR-077 — How many Problem Solving entries are worth scoring before length stops counting?

- **We ship:** `section_items_scored` → 3
- **Configured in:** `hay_signals.yaml` → `hay_signals.problem_solving_counts`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Credit for merely HAVING a section, capped at 3 entries (1.5 points) so a JD cannot inflate its signal by padding the list. Length is not depth — but the cap also means the 4th genuinely distinct problem a role solves counts for nothing.
- **If it changes:** Config only; advisory.

##### HR-078 — At what Problem-Solving score does a role read as moderate, and at what score high?

- **We ship:** `moderate` → 1.5; `high` → 3.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.problem_solving_levels`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** With HR-076's weights, a JD with three Problem Solving entries and no challenge vocabulary at all scores exactly 1.5 and reads `moderate` — the signal can be earned by writing three sentences. `high` needs three challenge words net of any routine language. The earlier build hardcoded these as `mod=1.5, hi=3`.
- **If it changes:** Config only; advisory.

##### HR-079 — How much is each Accountability signal worth?

- **We ship:** `section_item` → 0.5; `autonomy_hit` → 1.0; `supervisory_scope` → 2.0; `external_breadth` → 1.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.accountability_points`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Supervising staff is worth 2.0 — twice any single autonomy phrase, and twice what supervision is worth to Know-How (HR-073 gives it 1.0). Whether "freedom to act" should be dominated by headcount at all is a real Hay question, and this answers it by default. External breadth (HR-080) adds a point for having enough external contacts listed.
- **If it changes:** Config only; advisory. The Accountability signal never becomes an Accountability grade.

##### HR-080 — How many Impact-of-Decision-Making entries are scored, and how many external relationships count as "breadth of impact"?

- **We ship:** `section_items_scored` → 3; `external_for_breadth` → 3
- **Configured in:** `hay_signals.yaml` → `hay_signals.accountability_counts`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** `external_for_breadth: 3` says a role dealing with three external parties has institution-scale impact and one dealing with two does not. It counts LIST ENTRIES, so a JD that writes "Vendors, government, and peer institutions" as a single line scores 0 while one that writes three lines scores 1 — the same role, formatted differently.
- **If it changes:** Config only; advisory.

##### HR-081 — At what Accountability score does a role read as moderate, and at what score high?

- **We ship:** `moderate` → 2.0; `high` → 4.0
- **Configured in:** `hay_signals.yaml` → `hay_signals.accountability_levels`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** With HR-079's weights, supervising staff alone (2.0) reaches `moderate` with no decision-making language whatsoever, and `high` (4.0) is two autonomy phrases away. The earlier build hardcoded these as `mod=2, hi=4`.
- **If it changes:** Config only; advisory.

##### HR-084 — How much of the JD-similarity score is the summary-embedding cosine?

- **We ship:** `0.45`
- **Configured in:** `comparison.yaml` → `comparison.weight_vector`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** `sim = 0.45*vector + 0.45*skills + 0.10*seniority`. The earlier build rebalanced the embedding DOWN to parity with skills because on real JDs the summary embedding mostly captures generic institutional tone — every "university admin" JD reads alike — so an embedding-led score over-merges. That was a judgement about the earlier corpus, made against a skill graph JD Bank does not have; it has never been checked against SFU's archive.
- **If it changes:** The three weights must sum to 1.0 (the loader enforces it), so moving one means moving another. Every threshold below (HR-092, HR-093, HR-095) is calibrated against THIS mix — retuning the weights invalidates them.

##### HR-085 — How much of the JD-similarity score is idf-weighted skill overlap?

- **We ship:** `0.45`
- **Configured in:** `comparison.yaml` → `comparison.weight_skill`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Skills carry EQUAL weight to the embedding — the deliberate anti-over-merge choice (see HR-084). In JD Bank this weight currently multiplies a number nothing can compute: a parsed SFU JD has no skill set, no skill ontology and no idf corpus. Phase 3 has to build all three before this weight means anything, and whatever it builds them from will change what "skill overlap" IS.
- **If it changes:** Must be re-decided WITH the Phase-3 skill representation, not before it. Weights must sum to 1.0.

##### HR-086 — How much of the JD-similarity score is seniority (experience + education) closeness?

- **We ship:** `0.1`
- **Configured in:** `comparison.yaml` → `comparison.weight_seniority`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The tie-break term: 10% of the score. It is what stops a Coordinator and a Director with identical skill vocabulary scoring as the same role — and at 0.10 it barely does. SFU cares a great deal about level (the whole Hay method is about level), so a 10% weight may be far too low; it is also the term whose inputs are most often missing, and a missing input scores 0.7 (HR-090) rather than 0.
- **If it changes:** Raising it makes the score more level-sensitive and less likely to merge a junior and a senior variant of one role — probably desirable for SFU, and testable against the archive in Phase 3. Weights must sum to 1.0.

##### HR-087 — When two skills are not the same but belong to the same ontology family (postgresql / mysql), what fraction of an exact match do they earn?

- **We ship:** `0.5`
- **Configured in:** `comparison.yaml` → `comparison.family_weight`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Half credit. It decides how generously the scorer treats "similar but not the same" expertise, which for JDs is precisely the interesting case (a JD asking for Tableau vs one asking for Power BI). Too generous and unrelated roles merge; too strict and genuinely redundant JDs never cluster.
- **If it changes:** Config only. Meaningless until Phase 3 supplies a skill ontology — and the ontology's own granularity will matter more than this number.

##### HR-088 — Which ontology families are so generic that sharing one is worth nothing — currently "other" and "domain"?

- **We ship:** `domain`, `other`
- **Configured in:** `comparison.yaml` → `comparison.non_matchable_families`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The catch-all families. Without this exclusion every skill pair that fell into the ontology's junk drawer would earn HR-087's partial credit, and the skill component would drift towards "everything overlaps a bit".
- **If it changes:** Config only. The names must match the Phase-3 ontology's own family names — a typo silently re-enables credit for the junk drawer, which is why the value is pinned here rather than left as a set literal in Python.

##### HR-089 — Which title words are ignored when two titles are compared for sameness — is "Senior Developer II" the same title as "Developer"?

- **We ship:** `1`, `2`, `3`, `4`, `5`, `assistant`, `associate`, `i`, `ii`, `iii`, `intern`, `iv`, `jr`, `junior`, `lead`, `principal`, `senior`, `sr`, `staff`, `trainee`, `v`
- **Configured in:** `comparison.yaml` → `comparison.title_stopwords`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Yes, today: every one of these tokens is DISCARDED before titles are compared, so "Senior Developer II" and "Developer" are one title, and a cluster of them reports one distinct title, not three. That is exactly what SFU's harmonization wants for the *skills* comparison — and exactly wrong for reporting, because SFU's own Part 3.6 says "Senior" is reserved for roles supervising junior roles in the same area. The word carries meaning; the normalizer throws it away.
- **If it changes:** Config only, but it moves BOTH the same-title flag in the clone verdict and the `distinct_titles` metric a cluster reports. Dropping `principal` (or adding `head`) silently re-groups every title in the archive. Note this list is NOT the seniority ladder in titles.yaml (HR-059) — different vocabulary, different job: discarded here, classified there.

##### HR-090 — When a JD does not state an experience bar or an education level, how close do we assume the two roles are — currently 0.7 out of 1?

- **We ship:** `0.7`
- **Configured in:** `comparison.yaml` → `comparison.unknown_signal_closeness`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** A pure guess, and it fires constantly: a JD Bank JD has NO structured education level or years bar at all, so on today's data every seniority comparison would take this default on both halves and score exactly 0.7. High enough not to punish a JD for what it does not say; low enough not to reward it. Nobody has validated that 0.7 is the right neutral.
- **If it changes:** Config only, but it is the most-taken branch in `seniority_closeness`. Setting it to 0.0 would treat silence as maximum distance (punishing terse JDs); 1.0 would treat silence as agreement (merging everything).

##### HR-091 — How many years of experience apart must two roles be before they count as completely different in seniority?

- **We ship:** `10.0`
- **Configured in:** `comparison.yaml` → `comparison.experience_span_years`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** the earlier build divided the year gap by a hardcoded 10.0, so a 2-year role and a 12-year role score ZERO on experience closeness, while 2 and 7 score 0.5. Ten years is a whole career stage; for SFU's grade structure the meaningful distance may be far shorter.
- **If it changes:** Config only. Narrowing it makes experience a sharper discriminator (fewer merges across levels); widening it makes it nearly inert.

##### HR-092 — How similar must two JDs be before we show one as a "similar role" at all (the noise floor)?

- **We ship:** `0.6`
- **Configured in:** `comparison.yaml` → `comparison.sim_threshold`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** Two jobs: it is the floor below which a neighbour is not surfaced to a human, AND it is one of the two inputs to the derived cluster threshold (HR-096) — raise it above 0.80 and clustering tightens with it. It is also the score above which a different-title/different-department match is called a NEW JOB needing Hay evaluation (`clone_verdict`), which is a recommendation to Compensation.
- **If it changes:** Too low and reviewers drown in weak matches; too high and real redundancy is never surfaced. This is the number Phase 2.5's archive baseline should be used to calibrate — it cannot be judged in the abstract.

##### HR-094 — How much DISTINCTIVE skill overlap must two JDs share before they may be merged into one cluster?

- **We ship:** `0.3`
- **Configured in:** `comparison.yaml` → `comparison.min_cluster_skill_overlap`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The gate that stops JDs merging on generic tone alone: sharing only ubiquitous skills (communication, MS Office — low idf) falls below it; sharing distinctive skills clears it. Without it, connected-components clustering on embedding-led similarity collapses into one giant blob.
- **If it changes:** Config only, and NOTHING READS IT YET — the Phase-3 edge builder will. It is registered now precisely so it does not arrive as an undeclared default inside that PR. It depends entirely on an idf corpus that does not exist yet.

##### HR-095 — How strong must an edge be to merge two JDs into a redundancy cluster (the floor, independent of the noise floor)?

- **We ship:** `0.8`
- **Configured in:** `comparison.yaml` → `comparison.cluster_threshold_floor`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** A precision call: cluster only on STRONG edges, well above the per-JD "show me similar" floor of 0.60, because clustering merges roles and a false merge produces a canonical JD that describes two different jobs. Connected components is transitive, so one bad edge can chain two clusters together — the threshold is the only thing holding that back (with HR-094).
- **If it changes:** This is THE lever on how much of the archive gets harmonized. Lower it and clusters grow (and over-merge); raise it and the Bank finds no redundancy to consolidate. Phase 3 must justify it against the real corpus, not inherit it. ⚠ RETIRED FOR THE PHASE-3.5 CLUSTER PATH: the clustering runner calls `build_clusters(threshold=0.0)` on edges already gated by tier + `cluster_role_equiv_min` (HR-162), so this floor no longer decides which JDs cluster. It remains live for any OTHER `build_clusters` caller that relies on the derived `cluster_threshold`.

##### HR-096 — DERIVED — the effective cluster threshold: max(sim_threshold, cluster_threshold_floor). Is a derived-not-duplicated threshold the right shape?

- **We ship:** `0.8`
- **Configured in:** `comparison.yaml` → `comparison.cluster_threshold`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** the earlier build wrote `CLUSTER_THRESHOLD = max(SIM_THRESHOLD, 0.80)`: the cluster threshold is never allowed below the noise floor. Shipping the ANSWER (0.80) as a third YAML key would be two knobs holding one value with nothing keeping them in step — the exact `max_listed` landmine on the backlog. So it is computed, and this entry pins the computed value: raise HR-092 (the noise floor) above 0.80 and the effective cluster threshold moves with it, and this register entry breaks the build until HR is told.
- **If it changes:** Not directly settable — it changes only when HR-092 or HR-095 changes. It is on the register because the number REVIEWERS care about is the effective one, and because it is the tripwire proving the two knobs stayed in step. ⚠ RETIRED FOR THE PHASE-3.5 CLUSTER PATH: that runner passes `threshold=0.0` to `build_clusters` and gates ROLE edges upstream via `cluster_role_equiv_min` (HR-162), so this derived value no longer gates clustering. It survives only for any other caller that omits an explicit threshold.

##### HR-102 — How is a years-of-experience requirement read out of free text — is "3+ years" a 3?

- **We ship:** `(\d{1,2})\s*\+?\s*year`
- **Configured in:** `comparison.yaml` → `comparison.experience_years_pattern`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The regex takes the FIRST year-count it finds, so "3 to 5 years" reads as 3 (the minimum — defensible) and "5 years in a role requiring 2 years of supervision" reads as 5 (the first, not the relevant one). It is capped at two digits. This is the DIGIT primitive only: SFU's JDFN template spells years out ("five years"), and those are handled by the sibling `experience_word_numbers` (HR-152, added Phase 3.4a), which the reader searches in parallel and merges by first-position. This is a heuristic feeding HR-100's escalation, and it is data so that fixing it is a config change, not a code change.
- **If it changes:** Config only; advisory. Text that names no number yields no signal and never escalates.

##### HR-103 — How is a direct-reports count read out of a free-text supervisory statement?

- **We ship:** `\b(\d{1,3})\b`
- **Configured in:** `comparison.yaml` → `comparison.supervisory_reports_pattern`
- **Where the default came from:** an earlier version of this tool
- **Why it matters:** The first small integer ANYWHERE in the supervisory statement. "Supervises 4 coordinators" -> 4; "manages a team of 8" -> 8; "supervises 2 FTE across 3 campuses" -> 2 (right, by luck); "supervises staff in 3 buildings" -> 3 (wrong). the earlier build documented it as a heuristic and so do we. It feeds HR-101's escalation, which is the drift signal that maps most directly to an SFU re-evaluation trigger — so its false positives matter.
- **If it changes:** Config only; advisory. A qualitative statement ("supervises the comms team") names no number and never escalates, which is the conservative half of the design.

## Ratified by SFU HR

### Your decisions — these set the bar a job description must meet

**This is the ask.** Every entry below changes whether a job description passes, fails, is blocked or is scored — or it is SFU's own published wording. Until you rule on these, the approval bar is unsigned. If you read one section of this document, read this one.

| ID | Decision | Default | Where the default came from |
|---|---|---|---|
| [HR-042](#hr-042) | Must a JD contain the literal phrase "equivalent combination" — or is any equivalency wording acceptable? | `equivalent combination` | SFU's published standard |
| [HR-052](#hr-052) | Qualifications must run Knowledge -> Skills -> Abilities. This mapping IS that order. Is it right? | `knowledge` → 0; `skill` → 1; `ability` → 2 | SFU's published standard |

#### SFU's published standard — but read the caveats

The value is SFU's own, from the JD Toolkit or the official template — but *what we do about a breach* (whether it merely costs points or actually blocks approval, and how widely we search for it) is still ours. Each entry says which part is which.

##### HR-042 — Must a JD contain the literal phrase "equivalent combination" — or is any equivalency wording acceptable?

- **We ship:** `equivalent combination`
- **Configured in:** `qualifications.yaml` → `qualifications.equivalent_combination`
- **Where the default came from:** SFU's published standard (Part 2H)
- **Why it matters:** SFU requires an equivalency path so the bar does not exclude equivalently-qualified applicants — a genuine equity requirement, and it BLOCKS approval. But the check is a literal case-folded substring: a JD that says "or an equivalent mix of education and experience" is blocked despite satisfying the requirement in substance.
- **If it changes:** Accepting more wordings means either a list of accepted phrases or a regex — both are config, no code change. Leaving it strict means reviewers waive it by hand on correctly-written JDs. ⚠ NEW IN 2.6, AND IT IS A QUESTION FOR HR ABOUT THE *OTHER* QUALIFICATIONS GATE: `SFU-APPROVE-QUAL-MINIMUM` was made **waivable** for one stated reason — its rule matched the whole document, so it falsely blocked JDs whose DUTIES mentioned "capital assets". HR-120 fixed that scope, and the gate now blocks ZERO current-practice JDs (was 104). **The justification for its waivability has therefore evaporated.** We did NOT quietly harden it — tightening a gate off the back of a bug fix, with nobody's ratification, is exactly what this register exists to stop — so it still ships `overridable: true` (the un-waivable set is pinned by HR-005). But HR should now decide deliberately whether a JD whose QUALIFICATIONS genuinely advertise desired extras may still be waived through, because that — and no longer a false positive — is all the override now buys. ✅ MEASURED (Phase 2.5): the **#3 operative approval bar**. On the current-practice cohort (HR-001), SFU-APPROVE-QUAL-EQUIVALENT blocks 42 of the 246 unapprovable JDs (17.1%) — again more than eight times what the score floor (HR-001) turns away. A literal-substring test for one phrase is therefore a real gate on real JDs, not a formality, and every wording SFU's own authors chose that is not the exact words "equivalent combination" is being blocked by it. Note this is AFTER the line-wrap fix of PR #17, which already removed ~50% of this rule's legacy false positives — so these 42 are not an extraction artefact.
- **Decided by:** ITS (captured and logged the ruling) on 2026-08-29 — RATIFIED AS SHIPPED — the literal-phrase requirement STANDS and no value changed. ⚠ Read what that does and does not do. It settles WHO IS ANSWERABLE for this bar, not where the bar sits: the gate blocks exactly the JDs it blocked yesterday, so no count moves and CUPE does not become approvable. What changes is the remedy — a draft failing this gate is now non-compliant with a signed standard, to be fixed by rewording the JD, rather than evidence of an unratified rule that might yet be relaxed. `SFU-APPROVE-QUAL-EQUIVALENT` was the #3 operative approval bar (42 of 246 unapprovable current-practice JDs, 17.1%) and that is now deliberate. ⚠ THIS ENTRY IS ATTRIBUTION-LIGHT BY INSTRUCTION, NOT BY ACCIDENT. ITS captured and logged the decision; the ruling's wording, the individuals and the rationale were withheld from this repository. So this records the FACT of ratification and not its substance — a later reader can see THAT the bar was signed and cannot see WHY. Do not cite it as precedent for a related call, and do not let its existence imply the reasoning was reviewed here. If the detail is ever released, replace this note rather than adding a side file.

##### HR-052 — Qualifications must run Knowledge -> Skills -> Abilities. This mapping IS that order. Is it right?

- **We ship:** `knowledge` → 0; `skill` → 1; `ability` → 2
- **Configured in:** `qualifications.yaml` → `qualifications.ksa_rank`
- **Where the default came from:** SFU's published standard (Part 5.4)
- **Why it matters:** The order is SFU's (Part 5.4) and it BLOCKS approval (SFU-APPROVE-KSA-ORDER). Registered because it is the one place where the *values* of a config mapping are the policy: permuting the ranks would silently invert what a blocking gate enforces. Note it says nothing about education or experience items, which are unranked and therefore never out of order.
- **If it changes:** Changing a rank re-points a blocking gate. Ranking education/experience too would extend the gate to items it ignores today.
- **Decided by:** ITS (captured and logged the ruling) on 2026-08-29 — RATIFIED AS SHIPPED — the Knowledge -> Skills -> Abilities order STANDS and no value changed. This is the one entry where the VALUES of a config mapping are the policy, so ratifying it pins the ranks themselves: permuting them would silently invert what `SFU-APPROVE-KSA-ORDER` enforces, and that is now a signed order rather than a transcription of Part 5.4 nobody had confirmed. ⚠ It settles who is answerable, not where the bar sits — the gate blocks exactly what it blocked yesterday and no count moves. It still says nothing about education or experience items, which are unranked and therefore never out of order. ⚠ THIS ENTRY IS ATTRIBUTION-LIGHT BY INSTRUCTION, NOT BY ACCIDENT. ITS captured and logged the decision; the ruling's wording, the individuals and the rationale were withheld from this repository. So this records the FACT of ratification and not its substance — a later reader can see THAT the bar was signed and cannot see WHY. Do not cite it as precedent for a related call, and do not let its existence imply the reasoning was reviewed here. If the detail is ever released, replace this note rather than adding a side file.

## Trivial — on the decision surface, deliberately not a decision

The build requires every parameter on the decision surface to be either a decision above or an exemption here **with a reason**. Nothing can be silently skipped. `Covered by` means the parameter *is* a decision — just one that is pinned by the entry named, so changing it still breaks the build.

| Configured in | Why it is not a decision | Covered by |
|---|---|---|
| `apsa_form.banner` | The two banner lines of HR's 2024 template header ("SIMON FRASER UNIVERSITY", "JOB DESCRIPTION"), verbatim; part of the header-fidelity question HR-258 asks. | HR-258 |
| `comparison.cluster_algo` | The same stamp for clustering: which algorithm produced a cluster (`connected_components`; Louvain is the documented fallback if it over-merges on the real archive). Still not a decision for HR — the numbers that decide what actually merges are HR-094 … HR-097 — but the REASON has changed, and the old one was the loophole. ⚠ CORRECTED IN PHASE 3.1. The old exemption said "naming the algorithm in data does not SELECT it", and treated that as harmless. It was the opposite of harmless: the field accepted ANY non-empty string, so writing `louvain` here would have STAMPED every persisted cluster `louvain` while `build_clusters` went right on running connected components — a provenance falsehood (CLAUDE.md non-negotiable #6) baked into whatever Phase 3 persists, and the same class of landmine as a gate that cannot fire. It was on the backlog with a deadline: "fix before Phase 3 writes a cluster row." It now names a CLOSED set of the algorithms we implement (`ClusterAlgorithm`), and `build_clusters` DISPATCHES on it — so the stamp genuinely selects the algorithm, and a data-only "switch" to an unimplemented one fails the rulebook to LOAD rather than silently mislabelling clusters. Adding Louvain is now a code change and this stamp, together, which is the honest cost a bare string was hiding. | — |
| `comparison.sim_version` | An IDENTITY stamp, not a decision: what a persisted neighbour/cluster was scored BY, so an old row stays reconcilable after the formula moves. It decides nothing about a JD — every parameter it stamps (the weights, the thresholds) is its own register entry, HR-084 … HR-096. It lives in this file rather than in Python precisely because bumping it is the same edit as retuning what it describes. | — |
| `cupe_form.approval_employee_labels` | Section 14's employee name / signature / date labels, verbatim; values blank. | HR-238 |
| `cupe_form.approval_employee_statement` | Section 14's employee statement, verbatim; its sign-off lines are always blank. | HR-238 |
| `cupe_form.approval_supervisor_labels` | Section 14's supervisor name / signature / date labels, verbatim; values blank. | HR-238 |
| `cupe_form.approval_supervisor_statement` | Section 14's supervisor statement, verbatim; its sign-off lines are always blank. | HR-238 |
| `cupe_form.blank_rows` | How many empty rows each table offers, counted off HR's form; a table with more modelled rows grows to fit, so this can never drop content. | HR-238 |
| `cupe_form.checkbox_glyph` | The empty box printed beside each checkbox option — the form's shape, not a choice of content. Part of the form-fidelity question HR-238 asks. | HR-238 |
| `cupe_form.checkbox_options` | The option text of sections 5, 6, 7 and 12, verbatim from HR's form, lettered A… in printed order as HR's form refers to them. Ticked only for an authored draft's stored choice (HR-250); a parsed role's print unticked (HR-239 says why). | HR-238 |
| `cupe_form.completed_by_label` | HR's own wording for the "Part 1 is being completed by" line, verbatim. | HR-238 |
| `cupe_form.completed_by_options` | HR's own two "completed by" choices, verbatim; always printed unticked. | HR-238 |
| `cupe_form.contacts_columns` | Section 8's column headings, verbatim from HR's form. | HR-238 |
| `cupe_form.decision_making_section` | Where decision-making prose prints on the CUPE form (empty on every live CUPE role). A placement decided with the rest in HR-239. | HR-239 |
| `cupe_form.effort_columns` | Section 10's column headings, verbatim from HR's form. | HR-238 |
| `cupe_form.font_name` | HR's template sets its text in Arial; formatting transcribed from the form, part of the form-fidelity question HR-238 asks. | HR-238 |
| `cupe_form.font_size_pt` | HR's template sets its text at 10 pt; formatting transcribed from the form, part of the form-fidelity question HR-238 asks. | HR-238 |
| `cupe_form.hr_box_heading` | The heading of HR's own box on the form, verbatim; the box's blankness is HR-240. | HR-238 |
| `cupe_form.id_labels` | The identification labels, verbatim from HR's form. The three the model carries must be parser spellings (`test_the_modelled_id_labels_are_ones_the_parser_reads`). | HR-238 |
| `cupe_form.impact_of_errors_common_prompt` | Section 9's "Common Errors" prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.impact_of_errors_uncommon_prompt` | Section 9's "Uncommon Errors" prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.instructions` | The instruction line under each numbered heading, verbatim from HR's form. | HR-238 |
| `cupe_form.problem_solving_section` | Where problem-solving prose prints on the CUPE form (empty on every live CUPE role). A placement decided with the rest in HR-239. | HR-239 |
| `cupe_form.qualifications_certification_prompt` | Section 13's certification prompt, verbatim; since J2 an authored draft's certification lines print under it. | HR-238 |
| `cupe_form.qualifications_education_prompt` | Section 13's formal-education prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.qualifications_equivalency_heading` | Section 13's "Check one:" line, verbatim from HR's form. | HR-238 |
| `cupe_form.qualifications_equivalency_options` | Section 13's two equivalency choices, verbatim; printed unticked because the model has no equivalency choice yet (J2). | HR-238 |
| `cupe_form.qualifications_experience_prompt` | Section 13's minimum-experience prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.qualifications_experience_unit` | The "Years" unit cell beside the experience number on HR's form, verbatim. | HR-238 |
| `cupe_form.qualifications_requirements_prompt` | Section 13's "Occupational Requirement(s)" prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.qualifications_skills_prompt` | Section 13's "Occupational Skills" prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.single_choice_sections` | Transcribed from HR's form instruction, not chosen: section 5 says "Check one box", the other checkbox sections say "check each description that applies". | HR-238 |
| `cupe_form.supervisory_section` | Where the Relationships section's supervisory scope prints on the CUPE form (it has no Relationships section). A placement decided with the rest in HR-239. | HR-239 |
| `cupe_form.working_conditions_hazards_columns` | Section 11's third table's column headings, verbatim from HR's form. | HR-238 |
| `cupe_form.working_conditions_hazards_prompt` | Section 11's third prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.working_conditions_location_columns` | Section 11's first table's column headings, verbatim from HR's form. | HR-238 |
| `cupe_form.working_conditions_location_prompt` | Section 11's first prompt, verbatim from HR's form. | HR-238 |
| `cupe_form.working_conditions_uncomfortable_columns` | Section 11's second table's column headings, verbatim from HR's form. | HR-238 |
| `cupe_form.working_conditions_uncomfortable_prompt` | Section 11's second prompt, verbatim from HR's form. | HR-238 |
| `dedup.max_candidate_pairs` | A safety valve that fails LOUDLY; it cannot change a result, only refuse to produce one. If the LSH banding (`bands`/`rows`, HR-136/HR-137) would generate more candidate pairs than this, the pass RAISES rather than silently truncating the candidate list — which would silently under-report edges with no record that it happened, the exact failure shape CLAUDE.md's provenance rule exists to close off. MEASURED 70,752 candidates at the shipped banding; the ceiling (250,000) sits comfortably above that so it only trips on a genuine misconfiguration (a banding tuned so loosely that most of the corpus becomes a candidate of most of the rest), never on a normal run. No JD's score, grade, approval, or even which DedupEdge rows get written depends on this value — it either lets a normal run through unchanged, or stops an abnormal one before it does something expensive and probably wrong. | — |
| `gates.SFU-APPROVE-DUTY-ALLOCATION.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-DUTY-ALLOCATION.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-EDI-FOOTER.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-EDI-FOOTER.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-GRADE-FLOOR.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-KSA-ORDER.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-KSA-ORDER.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-MANDATORY-SECTIONS.overridable` | A member of the un-waivable gate set, which is pinned as a whole. | HR-005 |
| `gates.SFU-APPROVE-NO-PLACEHOLDERS.overridable` | A member of the un-waivable gate set, which is pinned as a whole. | HR-005 |
| `gates.SFU-APPROVE-QUAL-EQUIVALENT.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-QUAL-EQUIVALENT.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-QUAL-MINIMUM.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-QUAL-MINIMUM.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-SCORE-FLOOR.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SENIOR-TITLE.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SENIOR-TITLE.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-SEVERITY-FLOOR.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SUMMARY-CONDITIONS.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SUMMARY-CONDITIONS.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-SUMMARY-INCUMBENT.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SUMMARY-INCUMBENT.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.SFU-APPROVE-SUMMARY-LENGTH.overridable` | Overridable; flipping it would move the un-waivable set pinned by HR-005. | HR-005 |
| `gates.SFU-APPROVE-SUMMARY-LENGTH.rule_ids` | Which overridable gate a blocking rule is filed under determines only the reason copy shown to the reviewer. | HR-004 |
| `gates.grade_order` | The ranking of the grade literals from worst to best. F < D < C < B < A is not a policy choice; where the floor sits on it is HR-002. | — |
| `gates.severity_order` | The ranking of the severity literals from least to most severe. Any other order would be incoherent (it is not a policy choice that `high` outranks `low`); the choice of WHERE the floor sits on this ranking is HR-003. | — |
| `hay_signals.evidence_cap` | How many evidence phrases one Hay factor's signal may CITE. Presentation only: the score is computed from every hit and the level is decided before the evidence list is truncated, so this cannot move a signal from low to high — it only shortens the "why". It is bounded by what `HayFactorSignal.evidence` accepts (the rulebook refuses to load if it exceeds that), and the substantive calls — which phrases count and what they are worth — are HR-066 … HR-081. | — |
| `org_units.campus_services.children` | Empty — no configured sub-units. Its membership is HR-232's. | HR-232 |
| `org_units.facilities_services.children` | Facilities Services has no sub-units; the list is empty and the rollup it belongs to is HR-227's. | HR-228 |
| `org_units.finance.children` | Empty — Finance has no configured sub-units. Its membership is HR-230's. | HR-230 |
| `org_units.its.children` | Empty — ITS has no configured sub-units. Its membership is HR-229's. | HR-229 |
| `org_units.safety_risk.children` | Empty — no configured sub-units. Its membership is HR-231's. | HR-231 |
| `org_units.vpfa.children` | WHICH units roll up into VPFA is the same decision as which departments do — it is the portfolio, expressed one level up — and HR-227 states it in full, including who was named and who was deliberately not. Listing it twice would let the two drift. | HR-227 |
| `rule_catalog.SFU-AUTH-ABILITIES-OBSERVABLE.default_severity` | A `low` drafting nudge (an ability should read "Ability to <observable behaviour>"). The prefixes are HR-054; severity-floor promotion is pinned by HR-057. | HR-054 |
| `rule_catalog.SFU-AUTH-SUMMARY-CONDITIONS.default_severity` | `medium`, and blocking by name (HR-004). The substantive question is the working-conditions word list (HR-046); severity-floor promotion is pinned by HR-057. | HR-046 |
| `rule_catalog.SFU-AUTH-SUMMARY-INCUMBENT.default_severity` | `low`, but blocking by name (HR-004). The regex it fires on is HR-048; severity-floor promotion is pinned by HR-057. | HR-048 |
| `rule_catalog.SFU-AUTH-TITLE-EXEC-DIR.default_severity` | DEAD CONFIG — never read. A restricted-title finding always takes its severity from titles.yaml (HR-030). Flagged for removal. | — |
| `rule_catalog.SFU-AUTH-TITLE-HR.default_severity` | DEAD CONFIG — never read. Severity comes from titles.yaml (HR-033). Flagged for removal. | — |
| `rule_catalog.SFU-AUTH-TITLE-REGISTRAR.default_severity` | DEAD CONFIG — never read. Severity comes from titles.yaml (HR-032). Flagged for removal. | — |
| `rule_catalog.SFU-COMP-ABOUT.default_severity` | Missing "About SFU" boilerplate — `low`, and boilerplate the composer restores. Score cost HR-008..HR-011; blocking by name HR-004; by severity floor HR-057. (What that boilerplate then does to the coded-term lexicon IS a decision — HR-058.) | HR-058 |
| `rule_catalog.SFU-COMP-DUTIES.default_severity` | Definitional: a document with no duties is not a job description. `high` tier membership is pinned by HR-057; the un-waivable gate by HR-006. | HR-057 |
| `rule_catalog.SFU-COMP-EDI.default_severity` | Missing Employment Equity statement — `low`, and it DOES block, via the EDI-footer gate (pinned by HR-004). Its sibling, the territorial acknowledgement, is registered as HR-039 because its WORDING is an open publish blocker. Severity-floor promotion pinned by HR-057. | HR-004 |
| `rule_catalog.SFU-COMP-QUALS.default_severity` | Definitional: a document with no qualifications is not a job description. `high` tier membership is pinned by HR-057; the un-waivable gate by HR-006. | HR-057 |
| `rule_catalog.SFU-COMP-RELATIONSHIPS.default_severity` | Its score cost is pinned by HR-008..HR-011, its blocking-by-name by HR-004, and its blocking-by-severity-floor by HR-057. A `low` completeness nudge. | HR-057 |
| `rule_catalog.SFU-COMP-SUMMARY.default_severity` | Definitional: a document with no Position Summary is not a job description. `high` is what makes the severity floor (HR-003) and the un-waivable mandatory-sections gate (HR-006) agree about it. Membership of the `high` tier — the tier that trips the floor — is pinned by HR-057. | HR-057 |
| `rule_catalog.SFU-GATE-DUTY-PCT.default_severity` | `medium`, and blocking by name (HR-004) — an explicit SFU never-approve condition. The substantive questions are the rounding window (HR-023/HR-024), the minimum count (HR-025) and the pattern (HR-045). | HR-004 |
| `rule_catalog.SFU-GATE-KSA-ORDER.default_severity` | `low`, but blocking by name (HR-004). The ordering it enforces is HR-052; severity-floor promotion is pinned by HR-057. | HR-052 |
| `rule_catalog.SFU-GATE-REL-HEADER.default_severity` | A `low` nudge for the standardized Relationships header — boilerplate the composer restores. The header text is HR-056; severity-floor promotion is pinned by HR-057. | HR-056 |
| `rule_catalog.SFU-GATE-SENIOR-TITLE.default_severity` | `low`, but blocking by name (HR-004). The pattern it fires on is HR-049; severity-floor promotion is pinned by HR-057. | HR-049 |
| `rule_catalog.SFU-LANG-CODED.default_severity` | DEAD CONFIG — never read. A coded-term finding always takes its severity from the coded_terms.yaml tier the term sits in (HR-028 / HR-029), so this default cannot affect any outcome. Flagged for removal. | — |
| `rule_catalog.SFU-QUAL-BANNED-PHRASE.default_severity` | `medium`, and blocking by name (HR-004). The substantive question is the whole-document match scope (HR-041); severity-floor promotion is pinned by HR-057. | HR-041 |
| `rule_catalog.SFU-QUAL-DEGREE-DISCIPLINE.default_severity` | A `low` drafting nudge (a degree requirement should name a discipline and allow related fields). The patterns are HR-050 / HR-051; severity-floor promotion is pinned by HR-057. | HR-050 |
| `rule_catalog.SFU-QUAL-EQUIVALENT.default_severity` | `low`, but blocking by name (HR-004). The substantive question is the literal-phrase match (HR-042); severity-floor promotion is pinned by HR-057. | HR-042 |
| `rule_catalog.SFU-QUAL-MODIFIER-VOCAB.default_severity` | A `low` drafting nudge (use the Toolkit's modifier vocabulary). The vocabularies are HR-040 and HR-053; severity-floor promotion is pinned by HR-057. | HR-040 |
| `rule_catalog.SFU-QUAL-SKILL-MODIFIER.default_severity` | A `low` drafting nudge (skills should carry a proficiency modifier). The vocabulary itself is HR-053; severity-floor promotion is pinned by HR-057. | HR-053 |
| `rule_catalog.SFU-STRUCT-ACTION-VERB.default_severity` | A `low` drafting nudge (duties should be action-verb led). THIS is the rule the reviewer used to prove the severity-floor hole: promoting it to `high` used to make a non-approved verb block a JD with no register change. It now moves HR-057 and breaks the build. The glossary itself is HR-055 / HR-043 / HR-044. | HR-057 |
| `rule_catalog.SFU-STRUCT-PLACEHOLDER.default_severity` | `medium`, and un-waivably blocking (HR-007). The substantive question is the marker list (HR-047); severity-floor promotion is pinned by HR-057. | HR-047 |
| `rule_catalog.SFU-STRUCT-SUMMARY-TOO-LONG.default_severity` | `low`, but blocking by name (HR-004, HR-020). All three effects of the severity are pinned: cost HR-008..HR-011, name HR-004, floor HR-057. | HR-004 |
| `scoring.fallback_grade` | The grade awarded below the lowest band. Definitional given the bands (HR-013..HR-016): F is what sits under D. The loader already refuses a fallback_grade that duplicates a band. | — |
| `segmentation.evidence_max_chars` | How much of a finding's verbatim JD quote is carried into the baseline artifacts before truncation. It cannot move a score, a grade, a gate or a segment — the findings are complete either way; this only bounds how much JD text a derived artifact reproduces. A cap, not a policy call. | — |
| `segmentation.score_histogram_bin` | The width of a score-distribution bucket in the baseline's summary. It changes how the SAME scores are drawn, never what any of them is: no JD's score, grade, gate decision or segment membership depends on it, and the min / median / mean / max are computed from the raw scores, not from the bins. Presentation. | — |
| `thresholds.evidence_context_window` | Characters of surrounding text quoted either side of a match in an evidence snippet. Pure presentation: it changes how much context a reviewer reads, and no decision whatsoever. | — |
| `titles.human_resources.reserved_for_employee_group` | Null by design: the Human Resources restriction is not checkable from the JD alone. The decision is HR-033. | HR-033 |
| `titles.registrar.reserved_for_employee_group` | Null by design: it records that the Registrar restriction is NOT checkable from the JD alone (it needs organisational context). The decision — whether to say anything at all, and at what severity — is HR-032. | HR-032 |
| `wjq.continued_marker` | The fixed `(CONTINUED)` suffix a WJQ section repeats its heading with on a later page. Definitional given HR-144 (the heading vocabulary): it is stripped before a heading is matched so the continuation concatenates onto the same section, exactly like the JDFN duplicate-heading rule. A property of SFU's form, not a policy call. | HR-144 |
| `wjq.corroborating_min` | How many corroborating markers must co-occur to route a document with no primary phrase — 2, so a single union mention never routes. Definitional given HR-141's two-tier detection: it is loader-checked to be reachable (never more than the number of corroborating markers) and is the knob that makes the misroute guard bite. | HR-141 |
| `wjq.frequency_headings` | The SAME frequency decision as HR-142, in its OTHER surface form: duties grouped under a bare `DAILY` / `WEEKLY` heading rather than tagged per-duty with `(D)`/`(W)`. The meanings and the field they populate (`SFUDuty.frequency`) are HR-142's; this table only recognises the group-heading spelling of the same tags. | HR-142 |
| `wjq.instruction_markers` | The verbatim template-instruction cruft the form prints for its author ("List the duties...", "Check one:", "Occupational Requirement(s): Identify..."). Dropping these lines is definitional given the section mapping (HR-144): they are the form's own guidance, never a JD's content, so removing them is data cleaning, not a policy call. | HR-144 |
| `wjq.marker_corroborating` | The looser second tier of the SAME detection decision as HR-141: the union name/local (`LOCAL 3338` / `C.U.P.E`) that on their own are too loose to route (each also appears when a JDFN JD merely cites the union), so they only route in combination. HR-141's `marker_primary` is the decision a reviewer rules on; this is its corroboration list. | HR-141 |

