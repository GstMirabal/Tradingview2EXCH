# 📝 Sprint Log: #005 — Backend / Dependencies
**Session Tracker**: d7551239-31ea-4569-b23d-b0ec898d1c2e
**Role Active**: principal_agent

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | backend |
| **Strategic Goal** | Django security, framework pin and technical debt |
| **Intelligence State** | Framework graph rebuilt by the human on 2026-12-29 (15101 nodes) |
| **Start Time** | 2026-12-29T06:22:29Z |

---

## 🏁 Sprint Progression

Unit status lives in `task_scope.md`.

- [x] **Phase 1**: plan drafted; technical-debt search added at the human's request
- [x] **Phase 3**: sprint opened with `session_state.py open-sprint --id 5`
- [x] **Phase 4**: assignments and rule audit
- [x] **Phase 5**: human approval, 2026-12-29
- [x] **Phase 6**: 27 units landed, 2026-12-29
- [x] **Phase 7**: QA 2 rounds and Tester 1 round, all `RECORD`; every finding remediated
- [x] **Phase 8**: closeout documents written. `host_term_scan`: not run: no outbox. `NOTICE.md`: not applicable, no vendored third-party content. Heuristic Pulse Gate approved by the human on 2026-12-29:
  - `host`, indexed in `memory_index.json`: KI-005-2, KI-005-6, KI-005-8
  - `nucleus`, drafted in `docs/audits/AGENTS_UPSTREAM_FINDINGS.md`: KI-005-1, KI-005-4
  - `discard`: KI-005-3, KI-005-5, KI-005-7 (roadmap item 6)
  - `memory_wipe`: `memory/telemetry/raw_errors.json` deleted; it held three commit messages the hooks refused, each corrected at once
  - `rules_optimization`: skipped, no governance rule changed. `model_ledger_regen`: skipped, it writes inside the submodule (KI-004-5)

---

## 🧠 Rule Amendments & Heuristic Harvest

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| `docs_freshness_check.py` warns `C4 Level 3 required for` whenever a container qualifies, without checking that the section exists, so roadmap item 5's done-criterion cannot be met from a host | Unit U10 drafts the upstream finding; the criterion is corrected at close | KI-005-1 |
| Dependabot group PR #31 raises Django to `6.1.2`, which still carries the critical advisory `GHSA-c7wh-8726-4mmj` | Query OSV for the target version, not only for the current one, before accepting a bump | KI-005-2 |
| `task_scope.md` marks a session suspension after U18, from estimates | Not suspended: `session_cost.py --bound` printed `OK context=300316 first_turn=81997 ratio=3.7`, below the 5x soft bound the mark exists to protect | KI-005-3 |
| `check_fix_reproduces.py` counts no source in the U17 commit (`settings_test.py` matches the test-path pattern) and skips it | The failure on the parent (`True is not False`) and the pass were observed by hand before the commit | KI-005-4 |
| The U12 constant `UNKNOWN_OUTCOME_MESSAGE` lives in `services.py`, not in the unit's subject | Landed in its own commit `253a4ec` before U12 | KI-005-5 |
| `$TMPDIR` is shared by concurrent sessions, and another session overwrote a script there | Use the session scratchpad directory for scripts | KI-005-6 |
| `quality_audit.py backend/apps` reports 13 functions one level too deep: 2 predate the sprint (`client`, `execute_order`), 11 are test functions | The production functions this sprint wrote comply; the 13 go to the roadmap at close | KI-005-7 |
| The code of this sprint made `Webhook_Receiver` the densest container, which moved the C4 Level 3 requirement away from `core`; it showed only after the graph was rebuilt at close | C4 Level 3 section added to `WEBHOOK_RECEIVER_BLUEPRINT.md`. Rebuild the graph before writing density claims | KI-005-8 |

### Worker timeout reproduction

QA measured it in Gate 1 (finding R1-2). `timeout=10` applies to each connection attempt and to
each read: with 4 unreachable addresses, one `execute_order` took 4 attempts of
10 s, 40 s in total. `entrypoint.sh` left gunicorn at its default of 30 s. No unit
test covers it: the defect lies in the worker's launch arguments.

### PENDING label reproduction

QA read it in Gate 1 round 2 (finding R2-1): `grep -n "not yet called" backend/apps/Webhook_Receiver/models.py`
printed the label `Received, exchange not yet called`, while `_record_outcome`
leaves an accepted order `PENDING` when its status cannot be stored. A test would
only compare the wording, which `R-8` does not accept as a reproduction.

---

## 🚦 Quality Gate

Transcribed here by `orchestrator` from the gate agents' emissions at **Phase 7**
(`workflows/pipeline_workflow.md`; gates emit, they do not write). Leave the table
with **no data rows until Phase 7** — `scripts/check_gate_log.py` (run by `make
verify` and `config/template_gates.json`) rejects any placeholder verdict token,
and a fabricated row would teach authors to invent verdicts
(`config/template_gates.json` `gate_exceptions`).

<!--
Verdict vocabulary (`rules/qa_and_testing.md §4`, `RA-17`):
  Verdict ∈ APPROVED | REJECTED | RECORD
  APPROVED  → Class cell empty
  REJECTED  → Class ∈ charter | instructing   (more than 3 consecutive REJECTED
              of one logic block → workflows/remediation_workflow.md Phase 0)
  RECORD    → Class = testifying               (does NOT count toward remediation)
Gate cell: Gate 1 row starts with "QA"; Gate 2 row starts with "Tester".
Severity cell ∈ S0 | S1 | S2 | S3 | none. Scale and definitions: `rules/qa_and_testing.md §4`
  (not restated here). Write the highest severity found in that round; write
  `none` for a round with no findings.
escape token: write the literal lowercase word `escape` in the Notes cell of a
  row when that round reports an S0 or S1 finding that is new in round 2 or later
  AND sits on material an earlier round of the same gate already reviewed
  (`rules/qa_and_testing.md §4` convergence rule 2; an S2 or S3 carries no token). Write it
  once per row, with no other use of the word `escape` in Notes. Rows without
  such a finding carry no token.
Example (do not uncomment — Phase 7 writes the real rows):
  | QA Agent (Gate 1)     | 1 | REJECTED | instructing | S2 | 1 finding in scripts/x.py. |
  | QA Agent (Gate 1)     | 2 | APPROVED |  | none | ruff + lint clean; structure verified. |
  | Tester Agent (Gate 2) | 1 | RECORD   | testifying | S3 | 701 passed, zero regression; N items recorded. |
  | Tester Agent (Gate 2) | 2 | REJECTED | instructing | S1 | escape: new failure in a module round 1 reviewed. |
-->

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA Agent (Gate 1) | 1 | RECORD | testifying | S2 | 5 findings, R1-1 to R1-5; no path sends an order twice. Replay, remediation chain, graph battery, ruff check, ruff format and check_task_scope exit 0; quality_audit exit 2 (R1-4). |
| QA Agent (Gate 1) | 2 | RECORD | testifying | S2 | 3 text findings, R2-1 to R2-3; R1-1 to R1-5 closed. Replay (9 fixes, 0 violations), remediation chain (1), graph battery, ruff check, ruff format and check_gate_log exit 0. |
| Tester Agent (Gate 2) | 1 | RECORD | testifying | S2 | 91 passed, zero regression (71 base ids kept). 2 missing tests, T1-1 and T1-2, added in `b15c07a` (93 passed, both mutants killed). 27 of 30 mutants killed. Real concurrency: 1 exchange call in each of 520 rounds. |

The Notes cell holds at most 400 characters: commands and exits, finding ids,
counts. Each S0-S2 finding gets one row below, whose `Check` is the command that
reproduces it; `scripts/check_sprint_refs.py` exits 2 on a longer Notes cell or a
cited finding id with no row.

### Gate findings

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |
| 1 | R1-1 | S2 | `backend/apps/Webhook_Receiver/views.py:257` | `python -m pytest -q -k UnrecordedOutcomeTests` |
| 1 | R1-2 | S2 | `entrypoint.sh:15` | `grep -n "timeout 120" entrypoint.sh` |
| 1 | R1-3 | S2 | `backend/apps/Webhook_Receiver/views.py:173` | `grep -n "409:" backend/apps/Webhook_Receiver/views.py` |
| 1 | R1-4 | S3 | `backend/apps/Webhook_Receiver/views.py:25` | `python3 .agents/scripts/quality_audit.py backend/apps` |
| 1 | R1-5 | S3 | `backend/apps/Webhook_Receiver/views.py:204` | `python -m pytest -q -k OrderIdLookupTests` |
| 2 | R2-1 | S2 | `backend/apps/Webhook_Receiver/models.py:20` | `grep -n "no outcome recorded" backend/apps/Webhook_Receiver/models.py` |
| 2 | R2-2 | S3 | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md:54` | `grep -n "was being validated" docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` |
| 2 | R2-3 | S3 | `docs/sprints/005-backend-dependencies/SPRINT_LOG.md:40` | `python3 .agents/scripts/quality_audit.py backend/apps` |
| 1 | T1-1 | S2 | `backend/apps/Webhook_Receiver/views.py:237` | `python -m pytest -q -k ExchangeCallTransactionTests` |
| 1 | T1-2 | S2 | `backend/apps/Webhook_Receiver/views.py:285` | `python -m pytest -q -k NewAlertRaceTests` |

### Remediation notes

The remediator fills this table before re-sending a REJECTED round to its gate, one
row per command run; `scripts/check_gate_log.py` (sprint ids >= 58) exits 2 when a
Quality Gate row of Round N >= 2 has no row here for the same Gate and Round N-1.
Leave it with **no data rows** until a gate emits a REJECTED round.

<!--
Gate: repeats the Gate cell of the Quality Gate table (compared case-insensitively).
Round: the REJECTED round being remediated.
Command: at least one backticked command.
Exit: a non-negative integer, read with `$?` on that command alone, never through a pipe.
Example (do not uncomment):
  | QA Agent (Gate 1) | 1 | `python3 -I -m pytest tests/test_x.py` | 0 |
-->

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA Agent (Gate 1) | 1 | `check_fix_reproduces.py --range main..HEAD` | 0 |
| QA Agent (Gate 1) | 1 | `check_remediation_chain.py --range main..HEAD` | 0 |
| QA Agent (Gate 1) | 1 | `graph_battery.py` | 0 |
| QA Agent (Gate 1) | 1 | `ruff check .` | 0 |
| QA Agent (Gate 1) | 1 | `ruff format --check backend/` | 0 |
| QA Agent (Gate 1) | 1 | `check_task_scope.py --current-sprint` | 0 |

---

## 🛑 Abort Criteria

`principal_agent` measures each numbered item of the plan's `## Abort criterion` at
every phase boundary and appends one row per measurement; `scripts/check_plan_closure.py`
reads it at close (`workflows/close_workflow.md` Phase 2.6) and requires at least one
row per criterion. Leave it with **no data rows** until the first measurement.

<!--
Criterion: the integer of a numbered item in the plan's `## Abort criterion`.
Command: at least one backticked command.
Exit: an integer.
Observation: what the command showed. A criterion closes only on the observation it
  names; "met by arithmetic" leaves it open.
Example (do not uncomment):
  | 1 | `make verify` | 0 | verify passes at the Phase 3 boundary. |
-->

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `python -m pytest -q` | 0 | Passed after every named unit; 93 passed at the Phase 8 boundary. |
| 2 | `git ls-files .github/workflows/ci.yml` | 0 | Open: `ci / Production boot simulation` is not measurable yet: no pull request exists. Measure it before the merge. |
| 3 | `git ls-files .github/workflows/codeql.yml` | 0 | Open: `Analyze (python)` is not measurable yet: no pull request exists. Measure it before the merge. |

---

## ✅ Plan Results

`principal_agent` fills this table at close; `scripts/check_plan_closure.py` reads it
and requires exactly one row per data row of the plan's Tests table and per data row
of its Verification table, each with a non-empty Result. Leave it with **no data rows**
until close.

<!--
Section: `Tests` or `Verification`.
Row: the 1-based index of a data row in that plan table.
Check: the check that row names.
Result: non-empty; the observed outcome.
Example (do not uncomment):
  | Tests | 1 | tests/test_x.py passes | 12 passed, exit 0. |
  | Verification | 1 | make verify | exit 0. |
-->

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | Django OSV query | `6.0.11` returns 0 advisories. |
| Tests | 2 | DeprecationWarning run | 93 passed, exit 0, with `-p no:anyio`: `anyio` is a local package outside the requirements that warns under pytest 9.2. |
| Tests | 3 | simultaneous retries | 1 order; replayed red on the parent of `9f0abb7`. Also 1 call per round in 260 rounds with real threads. |
| Tests | 4 | -1007 stored UNKNOWN | Passes; replayed red on the parent of `958df82`. |
| Tests | 5 | client timeout | Passes; replayed red on the parent of `4e2e4eb`. |
| Tests | 6 | status/ without connection | Answers `503`; replayed red on the parents of `2484971` and `a18eabf`. |
| Tests | 7 | non-ASCII passphrase | Answers `403`; replayed red on the parent of `d8e429c`. |
| Tests | 8 | list JSON body | Denied; replayed red on the parent of `d8e429c`. |
| Tests | 9 | LIVE_TRADING pin | Passes; red observed by hand (KI-005-4). |
| Tests | 10 | SQLite in the Docker volume | Not verified: the session has no Docker access. The human runs it. |
| Tests | 11 | full suite | 93 passed, exit 0. |
| Tests | 12 | ruff check | exit 0 with `ruff 0.17.3`. |
| Tests | 13 | ruff format | 48 files already formatted, exit 0. |
| Verification | 1 | OSV for Django 6.0.11 | 0 advisories; the positive control `6.0.8` returns 15. |
| Verification | 2 | DeprecationWarning run | exit 0, with `-p no:anyio`. |
| Verification | 3 | old JsonFormatter import | No output. |
| Verification | 4 | full suite | 93 passed, exit 0. |
| Verification | 5 | stale DEBUG row | No output. |
| Verification | 6 | ruff check | exit 0. |
| Verification | 7 | .agents tag | `v4.46.0`. |
| Verification | 8 | fix replay | exit 0: 10 `fix(` commits, 0 violations, 2 of them `Repro: manual`. |
| Verification | 9 | checks of the sprint PR | Not measurable yet: no pull request exists. Observe before the merge. |
| Verification | 10 | checks of a later dependency-only PR | Not measurable until the workflow is on `main`. Roadmap item 1. |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: Sprint 005 closed on `ai-sprint/005`.
**Next Phase**: `/agents:deployment` for `ai-sprint/005`. Before the pull request the human disables CodeQL default setup; before the merge, the Docker volume check and abort criteria 2 and 3

<!-- A superseded Next Phase stays, reduced to one line naming what superseded it. -->

*Certified under conventional commit standard: feat(scope): message #005*
