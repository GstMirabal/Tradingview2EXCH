# Task Scope — Sprint 005 (Django security, framework pin and technical debt)

Phase 4.3 of `workflows/pipeline_workflow.md`. `jurisdictional_lock` and
`no_interference` read this table: one structural subject per unit, units run in
series in the order listed. A `fix` unit also stages its paired test file, named in
the plan's Work row; units that share a file never overlap in time.

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U3 | `.agents` | checkout | medium | `devops_agent` | haiku | low | 10101 |  | ✅ `bddbb35` |
| U1 | `requirements.txt` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `0655231` |
| U2 | `requirements.txt` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `d35de47` |
| U27 | `requirements.txt` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `8df6cfa` |
| U23 | `backend/apps/Binance_Connector/services.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `1848234` |
| U11 | `backend/apps/Webhook_Receiver/views.py` | modify | high | `implementer_agent` | opus | high | 66204 |  | ✅ `9f0abb7` |
| U12 | `backend/apps/Webhook_Receiver/views.py` | modify | high | `implementer_agent` | opus | high | 66204 |  | ✅ `958df82` |
| U13 | `backend/apps/core/permissions.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `d8e429c` |
| U14 | `backend/apps/Binance_Connector/services.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `4e2e4eb` |
| U15 | `backend/apps/Binance_Connector/services.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `2484971` |
| U16 | `backend/apps/Binance_Connector/views.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `a18eabf` |
| U17 | `backend/config/settings_test.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `140b880` |
| U18 | `docker/DockerFile` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `90117bb` |
| U4 | `docs/0_SYSTEM_OVERVIEW.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `c7a0fff` |
| U5 | `requirements.txt` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | ✅ `abbeaeb` |
| U6 | `requirements-dev.txt` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `e82752e` |
| U7 | `backend/config/settings.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `4f80ac4` |
| U8 | `.github/workflows/codeql.yml` | create | medium | `implementer_agent` | sonnet | medium | 17087 |  | ✅ `313cdd2` |
| U9 | `docs/architecture/CORE_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `f5897e2` |
| U10 | `docs/audits/AGENTS_UPSTREAM_FINDINGS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `a8364a7` |
| U19 | `.ruff.toml` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | ✅ `e89daab` |
| U20 | `README.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `c1419ff` |
| U21 | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `2cfa06c` |
| U22 | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `481f9c9` |
| U24 | `docs/contracts/CORE_CONTRACT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `a34cf09` |
| U25 | `docs/architecture/WEBHOOK_RECEIVER_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `018fa52` |
| U26 | `docs/architecture/BINANCE_CONNECTOR_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | ✅ `f8e7e97` |

`Est. cost` comes from `.agents/config/unit_cost_estimates.json`: `modify/script/<risk>`,
`modify/doc` and `create/script`. U11 and U12 use the gate tier (`opus`, `high`)
because they decide whether a real order is sent twice.

## Audit rounds

### Round 1

Audited: `IMPLEMENTATION_PLAN.md` at `cb0bfb0` and the assignment files at `1b64791`
(`git diff main..1b64791`). `check_task_scope.py --current-sprint` exit 0;
`check_sprint_refs.py --current-sprint` exit 0 (skipped: sprint 5 predates 59).

| Finding | Severity | Resolution in the plan |
| :--- | :--- | :--- |
| R1: Gate 1 replay has no `config.toml` | S1 | Verification row with `BASE_DIR`; environment proven in a clean clone |
| R2: the U17 test would pass on the parent | S1 | U17 states how the test forces `LIVE_TRADING` |
| R3: a lone surrogate still answers `500` | S2 | D11 |
| R4: position of the retry claim unspecified | S2 | D6 |
| R5: the staff endpoint reports an unknown outcome as rejected | S2 | D7, D10, U16, U23 |
| R6: the staged pin would enter another commit | S2 | U3 runs first |
| R7: four stale documents not listed | S2 | U9, U24, U25, U26 |
| R8: stale `DEBUG` comment in `settings.py` | S2 | U7 |
| R9: no code scanning if U8 is reverted | S2 | Abort criterion 3 |
| R10: the D5 check cannot discriminate | S3 | D5 check replaced |
| R11: failure must be `is None` | S3 | D9 |
| R12: one criterion is only measurable after merge | S3 | Moved to a post-merge check |

**Round result**: opened R1 S1, R2 S1, R3 S2, R4 S2, R5 S2, R6 S2, R7 S2, R8 S2, R9 S2, R10 S3, R11 S3, R12 S3; highest S1; next round 2

### Round 2

Audited: `git diff 1b64791..aacbcf0`. `check_task_scope.py --current-sprint` exit 0;
`check_sprint_refs.py --current-sprint` exit 0 (skipped: sprint 5 predates 59).

| Finding | Severity | Resolution in the plan |
| :--- | :--- | :--- |
| R13: the webhook's HTTP answer to an unknown outcome is unspecified | S2 | D7, U12, U21 |
| R14: a failed `save()` leaves the claimed row `PENDING` | S2 | D6, U11 |
| R15: `requests` imported but not pinned | S3 | U27 |
| R16: Swagger `responses` omit the new codes | S3 | U12, U16 |
| R17: the D5 check still cannot discriminate | S3 | D5 cites the lines |

**Round result**: opened R13 S2, R14 S2, R15 S3, R16 S3, R17 S3; highest S2; next round 3

### Round 3

Audited: `git diff aacbcf0..16898a1`. `check_task_scope.py --current-sprint` exit 0;
`check_sprint_refs.py --current-sprint` exit 0 (skipped: sprint 5 predates 59).

| Finding | Severity | Resolution in the plan |
| :--- | :--- | :--- |
| R18: the D5 check (`sed`) exits 0 whatever the lines contain | S3 | Applied at approval: D5 check is now behavioural |

**Round result**: opened R18 S3; highest S3; next human approval

**Human decision**: 2026-12-29; approval
