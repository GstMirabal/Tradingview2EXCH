# Skill Assignment — Sprint 005 (Django security, framework pin and technical debt)

Source: `docs/sprints/005-backend-dependencies/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`.

Mode: **claude-code**, `delegation_mode: native`.

---

## 1. Priority ladder (record every rung)

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | existing skills suffice | `django-tdd`, `django-security` and `contract-writer` are listed in the manifest |
| P2 | Three-File Standard at Destination | not reached | P1 resolved every unit |

---

## 2. Per-unit tool resolution

| Unit | Skill / tool | Destination | P1–P2 trail |
| :--- | :--- | :--- | :--- |
| U3 | none | N/A | P1 |
| U1 | none | N/A | P1 |
| U2 | none | N/A | P1 |
| U27 | none | N/A | P1 |
| U23 | django-tdd | N/A | P1 |
| U11 | django-tdd | N/A | P1 |
| U12 | django-tdd | N/A | P1 |
| U13 | django-security, django-tdd | N/A | P1 |
| U14 | django-tdd | N/A | P1 |
| U15 | django-tdd | N/A | P1 |
| U16 | django-tdd | N/A | P1 |
| U17 | django-tdd | N/A | P1 |
| U18 | none | N/A | P1 |
| U4 | none | N/A | P1 |
| U5 | none | N/A | P1 |
| U6 | none | N/A | P1 |
| U7 | none | N/A | P1 |
| U8 | none | N/A | P1 |
| U9 | none | N/A | P1 |
| U10 | none | N/A | P1 |
| U19 | none | N/A | P1 |
| U20 | none | N/A | P1 |
| U21 | contract-writer | N/A | P1 |
| U22 | contract-writer | N/A | P1 |
| U24 | contract-writer | N/A | P1 |
| U25 | none | N/A | P1 |
| U26 | none | N/A | P1 |

---

## Candidates

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Isolated suite runner (copy without `.env`, dummy `$VAR` values) | U1, U2, U5, U6, U7, U27, U11 to U17, U23 | a | `grep -c "KI-004-4" memory_index.json` returns 1: same operation in Sprint 004 | none | No A/B measured; reconsider at close if a third sprint repeats it |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `django-tdd` | Units U11 to U17 pair a fix with its regression test; U23 pairs a function with its test |
| `django-security` | U13 changes an authentication check |
| `contract-writer` | U21, U22 and U24 update API contracts |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `python-quality-auditor` | `ruff` and `make quality-audit` already cover the gate |
| `readme-standardizer` | U20 changes one line |

## 5. Gaps

None
