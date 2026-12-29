# Agent Assignment — Sprint 005 (Django security, framework pin and technical debt)

Source: `docs/sprints/005-backend-dependencies/IMPLEMENTATION_PLAN.md` (`## Work`).
Phase 4.1 of `workflows/pipeline_workflow.md`. This file is the staffing
authority: it may overwrite the plan's `Assignee (proposed)` column.

Mode: **claude-code**, `delegation_mode: native` — units run in the main session, in
series; the `Assignee` column names which profile's ruleset governs each write.

## Staffing

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U3 | `.agents` | checkout | sequential / ruleset | `devops_agent` | N/A | `agents/devops_agent.md` |
| U1 | `requirements.txt` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U2 | `requirements.txt` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U27 | `requirements.txt` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U23 | `backend/apps/Binance_Connector/services.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U11 | `backend/apps/Webhook_Receiver/views.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U12 | `backend/apps/Webhook_Receiver/views.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U13 | `backend/apps/core/permissions.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U14 | `backend/apps/Binance_Connector/services.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U15 | `backend/apps/Binance_Connector/services.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U16 | `backend/apps/Binance_Connector/views.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U17 | `backend/config/settings_test.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U18 | `docker/DockerFile` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U4 | `docs/0_SYSTEM_OVERVIEW.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U5 | `requirements.txt` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U6 | `requirements-dev.txt` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U7 | `backend/config/settings.py` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U8 | `.github/workflows/codeql.yml` | create | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U9 | `docs/architecture/CORE_BLUEPRINT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U10 | `docs/audits/AGENTS_UPSTREAM_FINDINGS.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U19 | `.ruff.toml` | modify | sequential / ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U20 | `README.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U21 | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U22 | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U24 | `docs/contracts/CORE_CONTRACT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U25 | `docs/architecture/WEBHOOK_RECEIVER_BLUEPRINT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U26 | `docs/architecture/BINANCE_CONNECTOR_BLUEPRINT.md` | modify | sequential / ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

## Candidates

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Dependency-bump profile | U1, U2, U5, U6, U27 | a | `grep -c "requirements" docs/sprints/005-backend-dependencies/task_scope.md` counts the 5 bump units; Sprint 004 had 4 more | reuse | Each bump is a one-line edit; no A/B shows 30 % fewer `fresh` tokens |

## Disagreements with the plan

- U8 and U18: the plan proposed `devops_agent`, whose profile declares no `Write`/`Edit`.
  Overwritten to `implementer_agent`.
- U3: stays with `devops_agent`, with operation `checkout`: the pin moves with a git
  command, not with a file edit.
