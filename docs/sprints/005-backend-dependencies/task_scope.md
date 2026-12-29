# Task Scope — Sprint 005 (Django security, framework pin and technical debt)

Phase 4.3 of `workflows/pipeline_workflow.md`. `jurisdictional_lock` and
`no_interference` read this table: one structural subject per unit, units run in
series in the order listed. A `fix` unit also stages its paired test file, named in
the plan's Work row; units that share a file never overlap in time.

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U1 | `requirements.txt` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | pending |
| U2 | `requirements.txt` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U11 | `backend/apps/Webhook_Receiver/views.py` | modify | high | `implementer_agent` | opus | high | 66204 |  | pending |
| U12 | `backend/apps/Webhook_Receiver/views.py` | modify | high | `implementer_agent` | opus | high | 66204 |  | pending |
| U13 | `backend/apps/core/permissions.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | pending |
| U14 | `backend/apps/Binance_Connector/services.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | pending |
| U15 | `backend/apps/Binance_Connector/services.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U16 | `backend/apps/Binance_Connector/views.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | pending |
| U17 | `backend/config/settings_test.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U18 | `docker/DockerFile` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | pending |
| U3 | `.agents` | checkout | medium | `devops_agent` | haiku | low | 10101 |  | pending |
| U4 | `docs/0_SYSTEM_OVERVIEW.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |
| U5 | `requirements.txt` | modify | medium | `implementer_agent` | sonnet | medium | 10101 |  | pending |
| U6 | `requirements-dev.txt` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U7 | `backend/config/settings.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U8 | `.github/workflows/codeql.yml` | create | medium | `implementer_agent` | sonnet | medium | 17087 |  | pending |
| U9 | `docs/architecture/CORE_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |
| U10 | `docs/audits/AGENTS_UPSTREAM_FINDINGS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |
| U19 | `.ruff.toml` | modify | low | `implementer_agent` | sonnet | medium | 4717 |  | pending |
| U20 | `README.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |
| U21 | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |
| U22 | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 3753 |  | pending |

`Est. cost` comes from `.agents/config/unit_cost_estimates.json`: `modify/script/<risk>`,
`modify/doc` and `create/script`. U11 and U12 use the gate tier (`opus`, `high`)
because they decide whether a real order is sent twice.
