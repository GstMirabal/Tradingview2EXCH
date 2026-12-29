# Global Roadmap: Tradingview2EXCH

**Last Updated Sprint**: #005
**Last Updated Date**: 2026-12-29

The single forward-looking plan for this repository (`agents.md §0 Hierarchy`:
`roadmaps/` is the Future). Completed work is summarized here only as a pointer;
its record is the Master Ledger (`CHANGELOG.md`) and each sprint's `SPRINT_LOG.md`.

---

## 1. Completed

| Sprint | Stack / Layer | Outcome | Record |
| :--- | :--- | :--- | :--- |
| #000 | global / onboarding | Scenario C reverse engineering; legacy tree flagged | `docs/active_state.json` `onboarding` |
| #001 | backend / remediation | Legacy unauthenticated project deleted; leaked `SECRET_KEY` purged from history | `CHANGELOG.md` Sprint #001 |
| #002 | backend / re-audit | Independent re-audit before publishing; CI and community files | `CHANGELOG.md` Sprint #002 |
| #003 | backend / hardening | Ten-finding audit; rejected orders retryable; `LIVE_TRADING` replaces `DEBUG` | `docs/sprints/003-backend-hardening/SPRINT_LOG.md` |
| #004 | backend / dependencies | 13 Dependabot alerts closed; `.agents` pinned to `v4.39.1` | `docs/sprints/004-backend-dependencies/SPRINT_LOG.md` |
| #005 | backend / dependencies | Django `6.0.11`; duplicate-order race and undetermined outcomes fixed; `.agents` pinned to `v4.46.0` | `docs/sprints/005-backend-dependencies/SPRINT_LOG.md` |

---

## 2. Queue

Ordered by risk. Each item names its source and its done-criterion.

| # | Item | Source | Done when |
| :--- | :--- | :--- | :--- |
| 1 | Confirm that `Analyze (python)` reports on dependency-only PRs now that CodeQL runs from `.github/workflows/codeql.yml` | Sprint #004 KI-004-1; workflow added in Sprint #005 | A Dependabot PR that changes only `requirements.txt` reaches `mergeStateStatus: CLEAN` without `--admin` |
| 2 | Send `order_id` to Binance as `newClientOrderId`, a second defence against duplicate orders at the exchange itself | Sprint #005 plan, Out of scope | A repeated id is refused by the exchange in a dry run, or the reason not to send it is recorded |
| 3 | Django 6.1 with DRF `3.18.3`, `drf-yasg` `1.21.18` and `asgiref` `3.13.0`. PR #31 proposes Django `6.1.2`, which still carries 11 advisories: require `6.1.4` or later | Dependabot, 2026-12-29 | Merged with the suite green and no OSV advisory for the target version, or closed with the reason recorded |
| 4 | Python 3.15 (PR #30), in Docker, CI and the local environment together, so that T-011 does not reopen | Dependabot, 2026-12-29 | The three run the same version with the suite green |
| 5 | Decide whether to pin the shared CI workflow, used from `@main`, to a commit | Sprint #005 plan, Out of scope | Pinned, or the decision recorded in `ci.yml` |
| 6 | Reduce nesting in the 13 functions that `quality_audit.py backend/apps` reports: 2 in `services.py`, 11 in test code | Sprint #005 KI-005-7 | `python3 .agents/scripts/quality_audit.py backend/apps` exits 0 |

Removed in Sprint #005: the tooling and runtime bumps and the
`pythonjsonlogger` import are done. The C4 Level 3 sections of `core` and `Webhook_Receiver` are written, but
`docs-freshness-check` prints its `WARN` whether or not the section exists; the
defect is drafted for the framework in `docs/audits/AGENTS_UPSTREAM_FINDINGS.md`.
