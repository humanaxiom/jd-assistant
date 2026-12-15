# CURRENT — where the truth lives

**The authoritative index for humans and agents. Read this before stating any fact about
this project.**

🔴 **This file deliberately contains almost no facts.** Facts rot; pointers and commands
do not. Every row below names **where the answer lives** and **how to check it yourself**.
If you find a count, a version or a status written *here*, that is a bug — delete it and
leave the pointer.

> **The rule this file exists to enforce:** *do not repeat a fact you have not checked.*
> Five figures once agreed with each other across four documents and all five were wrong —
> they agreed **because** they came from one unchecked source. Agreement between documents
> is a correlated failure, not corroboration. **Only the system and the archive are second
> opinions.**

---

## What is true now

| Question | Authoritative source | Check it yourself |
|---|---|---|
| How many documents, roles, drafts, published? Where does the archive drop out? | 🥇 **`/jd-bank/ui/funnel`** — computed from the DB at request time | open it; `docker compose port api 8000` gives the real port |
| What has been measured about the archive, and the working behind it | [`docs/FINDINGS.md`](docs/FINDINGS.md) | each finding names its command |
| Which parser version is in force | the constant, not a doc | `grep '^PARSER_VERSION' core/src/jd_core/parser/segmenter.py` |
| How many decisions are open / ratified, and what HR still owes | the generated register's **own header** | `sed -n '5,7p' docs/decisions/HR-DECISION-REGISTER.md` |
| Is the tree clean? Is anything unmerged? | git and GitHub, never a document | `git status && git fetch && gh pr list` |
| Is the stack up? On which ports? | Docker, never a document | `docker ps` · `docker compose port api 8000` |
| **Which Bank does this checkout act on?** There are two: live (`jd-bank`, 25xxx) and v9 (`jd-bank-v9`, 26xxx) | the checkout's own `.env` and compose project | `make bank-target` · `git -C C:/repos/JD-Assistant-v9 branch --show-current` (must say `bank/v9`) |
| Is sign-in actually on? | the box-local `.env`, never the compose default (which is off) | `grep -c '^CAS_ENABLED=true' .env`, then `curl` the LAN address's `/jd-bank/ui/queue`: you must get a 303 to login |
| What is the next free HR register id? | the register YAML on **`main` and `origin/bank/v9`** | `grep -oE '^  - id: HR-[0-9]+' core/src/jd_core/rules/decision_register.yaml \| sort -t- -k2 -n \| tail -1`, on both |
| **Does the system actually WORK end to end?** | 🔴 the LIVE smoke — fixtures cannot be stale, so only this counts | `make smoke` — **run it; do not read its status off this page.** ⚠ This row said "currently RED on two known gaps" for three days after smoke went GREEN (2026-09-12), which is exactly the bug the header of this file forbids: a STATUS written here instead of a pointer |
| **Is the inference host fit for a model pass?** Two silent failures: prompts cut at a small window, and the model running on CPU | the host's own status, never a document | `curl -s http://aria-gb10.local:11434/api/ps`: `context_length` ≥ `rewrite.min_context_tokens` (HR-341) **and** `size_vram` = `size` (HR-343: the producer refuses a pass on either). Never probe it with large prompts |
| Is the archive itself as claimed? | **the source files** — `C:\repos\hris\fixtures\SFU_JDs` (read-only) | `make field-audit` · `make singletons` |
| What we do next | [`docs/plan.md`](docs/plan.md) | — |
| What is half-finished right now | [`HANDOFF.md`](HANDOFF.md) | verify against `gh pr list` before trusting it |

⚠ **A document is never the authority for a number.** If a doc and the funnel disagree,
the funnel is right and the doc is a bug.

### The loop

⚠ **The loop ends at a LIVE check, not a green suite.** Directive #1 item 5: only claim
completion after `make smoke` — and only if smoke actually covers what you changed. Unit
and integration tests run on fixtures, and **a fixture cannot be stale**; that is exactly
how 703 roles came to be missing from search while six smoke tests passed.

**reflect → check the Bank → document → act → reflect.** Every real finding in this repo
came out of that cycle, and every wrong one came from skipping a step — usually
**document**, because writing the claim down is what exposes that it is two claims.

**Reflect** is not optional politeness. It is the step where you ask *what would make this
wrong*, and it belongs BOTH before acting and after.

### 🔴 Check the Bank, not the counter

**A run's output reports what the RUN DID. The Bank holds what is TRUE.** Those are
different readings, and they drift apart silently — a receipt is not a balance, and only
the balance is money.

Measured 2026-08-29: a rewrite pass printed `refreshed=95` while the Bank gained prose on
**84**. Eleven rewrites had failed, kept their deterministic draft, and were still counted
as refreshed. Its progress line said `failures=0` — because that counter tracks CLUSTER
failures, not rewrite failures — and "zero failures" was reported four times while eleven
accumulated. **The counter was not lying. It was answering a different question.**

> **So: never report an outcome from a run's summary.** Query the Bank for the property
> you actually claim, using the code's own predicate rather than a hand-written one, and
> compare before against after. If you cannot express the claim as a query, you do not yet
> know what you are claiming.


### 🔴 A failed measurement may be a failed MEASUREMENT

When a result contradicts a **structural argument** — something you can point at in the
code — the result is a suspect too, not automatically the winner.

Measured 2026-08-29: `name/section` was in `_NEXT_LABEL_RX` (a label the parser stops
*at*) and absent from `id_labels.department` (labels it reads *from*). That asymmetry is
an argument from the code, not a hunch. The first probe said the spelling barely mattered;
that was accepted and written up as *"the hypothesis did not survive"*. Re-scoped to the
parser's own reading, it was **~667 of 680 — essentially the whole defect.**

**The probe was wrong, not the argument.** A null result from a probe you have not
validated is not evidence of absence.

> **The validation that settles it: make the probe reproduce a number the system already
> knows.** Here, `readable ≈ parser_has`. A probe that cannot reproduce the audited
> quantity is not yet measuring the audited thing — whatever else it reports.

⚠ This is not "trust your instinct over data". It is: when a measurement and a structural
argument disagree, **you have two hypotheses and have tested one.**
---

## Which document is which

| Document | Status | It is for |
|---|---|---|
| [`CURRENT.md`](CURRENT.md) | 🟢 **live** | this index — read first |
| [`HANDOFF.md`](HANDOFF.md) | 🟢 **live** | state and traps at the start of a session |
| [`docs/plan.md`](docs/plan.md) | 🟢 **live** | what we do next, in order |
| [`docs/ORAL-HISTORY.md`](docs/ORAL-HISTORY.md) | 🔵 **narrative** | how the project got here and why the rules exist; numbers in it are dated history |
| [`CLAUDE.md`](CLAUDE.md) | 🟢 **live** | invariants and the change workflow |
| [`docs/FINDINGS.md`](docs/FINDINGS.md) | 🟢 **live** | everything measured, with its working |
| [`docs/OPERATOR-GUIDE.md`](docs/OPERATOR-GUIDE.md) | 🟢 **live** | using and running the system (served in-app at 📖 Guide) |
| [`DEVELOPER_GUIDE_1.md`](DEVELOPER_GUIDE_1.md) | 🟢 **live** | onboarding, workflow, `PARSER_VERSION` contract |
| [`docs/NETWORK-SETUP.md`](docs/NETWORK-SETUP.md) | 🟢 **live** | network-admin guide: ports, egress, DNS/TLS, proxy headers — and the CAS **origin allowlist**, which a network design can silently violate |
| [`docs/decisions/`](docs/decisions/) | 🟢 **live** | the register (generated) + what HR must decide |
| [`docs/adr/`](docs/adr/) | 🟢 **live** | architecture decisions |
| [`deploy/README.md`](deploy/README.md) | 🟢 **live** | the offline bundle + install, and running a second Bank beside the live one |
| [`docs/plans/`](docs/plans/) | 🟢 **live designs** | one file per track; each says at its top what is built. Tracks I·J·K, G (upload), F (currency), H (combine roles) |
| [`docs/plans/VPFA-SPINOFF-PLAN.md`](docs/plans/VPFA-SPINOFF-PLAN.md) | 🟢 **live proposal** | the engineering plan for a separate VPFA app (Bank, Builder, funnel, CRF) built on snapshots of this Bank; [`VPFA-SPINOFF-BRIEF.md`](docs/plans/VPFA-SPINOFF-BRIEF.md) is its policy/risk briefing |
| [`docs/JD-BUILDER-MANAGER-EXPLAINER.md`](docs/JD-BUILDER-MANAGER-EXPLAINER.md) | 🟢 **live** | the Builder explained for a hiring manager |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | 🟠 **superseded** | the 2026-08-13 review, as a record |
| [`docs/STATUS-2026-08-24.md`](docs/STATUS-2026-08-24.md) | 🟠 **diagnosis stands, prescription superseded** | why priorities were reset |
| [`CodeX/`](CodeX/) | 🟠 **superseded in its numbers** | the 2026-08-07 design critique |
| [`docs/baseline/`](docs/baseline/), [`docs/audit/`](docs/audit/) | 🔵 **dated records** | measurements at the version each names |
| [`docs/archive/`](docs/archive/) | 🔵 **history** | the build record, and earlier handoffs verbatim |

**🔵 dated records are not stale — they are evidence.** Each is stamped with the version it
measured. Do not "refresh" one; take a new measurement and add it.

---

## Three rulings that override older wording anywhere you find it

0. **Directive #0, 2026-09-11 — ship only after a full end-to-end smoke test.** Merging to
   `main` or deploying needs `make smoke` GREEN, even when you are sure your change did not
   cause the red. "Pre-existing and unrelated" is not a reason to ship. See
   [`CLAUDE.md`](CLAUDE.md).
1. **Owner ruling, 2026-08-29 — the measure is DRAFTS.** Nothing is blocked on policy, and
   publishing happens in the **final deployment**, not in pilot/dev/MVP. Any document
   asking *"does this change the number of PUBLISHED JDs?"* is out of date. Ask instead:
   **does this give a role a draft, or make an existing draft truer to its sources?**
2. **Directive #1 — tested, and deployable without the assistant.** `make gates` green,
   the failing test written first, the guard broken once to prove it can go red, and it
   ships through the scripts. See [`CLAUDE.md`](CLAUDE.md).

---

## For agents

- **Two different things are called "agents" here.** `core/src/agents/` is a live Python
  pipeline in the app (`run_pipeline` arq job). `harness-claude-code/.claude/agents/*.md`
  are Claude Code definitions that are **vendored, not installed** — no session dispatches
  them. Details in [`CLAUDE.md`](CLAUDE.md).
- **You are the reviewer.** Every "a subagent's claim of green is not evidence" rule binds
  when the claim is your own; the second opinion is a re-run, not another model.
- **Before you state a number, run the command in the table above.** Before you follow a
  rule you read in a document, check it here — the rule may be one of the superseded ones.
