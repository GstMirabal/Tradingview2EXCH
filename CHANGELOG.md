# Changelog

All notable changes to Tradingview2EXCH. This file is the **Master Ledger** (agents.md §0): every Sprint Closeout appends its sprint entry under `[Unreleased]`; every deployment seals that section as `[vX.Y.Z] - date` immediately before tagging.

Format: [Keep a Changelog](https://keepachangelog.com/) · Versioning: [SemVer](https://semver.org/).

> Jurisdiction note: framework changes live in `.agents/CHANGELOG.md`, never here. When the `.agents` pin is updated, this ledger records only the bump (e.g. `chore(deps): pin .agents to v4.2.1 #000`).

## [Unreleased]

## [0.2.0] - 2026-12-29

### Sprint #005 — Backend / Dependencies

#### Security
- **`Django` 6.0.8 carried 15 advisories**, one critical (SQL injection,
  GHSA-c7wh-8726-4mmj). Raised to `6.0.11`. `0655231`
- **`sqlparse` 0.6.0 carried one advisory** (GHSA-xmww-55xg-h3vc). Raised to
  `0.6.1`. `d35de47`

#### Fixed
- **Two simultaneous retries of a rejected alert sent two orders.** Only one
  request can now claim the retry; the other gets `409`. `9f0abb7`
- **An order whose outcome was undetermined could be stored as `REJECTED`**, and
  so be retried. It is stored as `UNKNOWN` and answered `504`. `958df82`, `a18eabf`
- Calls to Binance had no time limit. Each address tried, and the answer, now get
  10 seconds, and the gunicorn worker 120. `4e2e4eb`, `651ea77`
- An order accepted by Binance was answered `500` when its status could not be
  stored afterwards. `341eb1c`
- `GET /binance-connector/status/` answers `503` when the exchange cannot be
  reached (audit finding T-008). `2484971`, `a18eabf`
- Malformed passphrases, bodies and `order_id` values answered `500`. `d8e429c`,
  `eff89b8`
- The admin described every `PENDING` alert as an order not yet sent. Migration
  `0005` changes the label only. `665322e`
- The test suite inherited `LIVE_TRADING` from `config.toml`. `140b880`

#### Changed
- The Docker image creates the `data/` directory as `appuser`. `90117bb`
- CodeQL runs from a workflow on every pull request to `main`. `313cdd2`
- `requests` pinned to `2.34.2`; eight runtime packages and three development
  tools raised. `8df6cfa`, `abbeaeb`, `e82752e`
- `JsonFormatter` imported from `pythonjsonlogger.json`. `4f80ac4`
- `chore(deps): pin .agents to v4.46.0 #005` — from `v4.39.1`. `bddbb35`

## [0.1.0] - 2026-10-26

First tagged release. Seals Sprints #001 through #004.

### Sprint #004 — Backend / Dependencies

#### Security
- **`certifi` bundled root CAs with compromised intermediate keys** (critical,
  GHSA-6q48-6c7w-9gw2). Raised to `2026.10.19`. `4eaf86a`
- **`djangorestframework` 3.17.1 carried five advisories**, including a
  `TokenProxy.delete()` that revoked nothing and an attacker-named codec in
  `JSONParser`. Raised to `3.18.2`. `7bfc82f`
- **`Django` 6.0.7 carried two GeoDjango advisories.** Raised to `6.0.8`. `95a2e63`
- **`sqlparse` 0.5.5 carried five advisories**, four of them CPU denial of
  service. Raised to `0.6.0`. `f93a8e0`

#### Changed
- `chore(deps): pin .agents to v4.39.1 #004` — from `v4.3.0-5-g763fe54`. `e222bd8`

### Sprint #003 — Backend / Hardening

> [!WARNING]
> **Breaking: nothing trades by default.** `[binance].LIVE_TRADING` replaces the
> `DEBUG`-derived switch and is `false` unless set. A deployment that relied on
> `DEBUG=false` to place real orders must set it before upgrading, or it stops
> trading. `manage.py check` reports `binance.W001` while it is off.

#### Fixed
- **The container ran Python 3.12 while everything was tested on 3.13.** Every
  verification in Sprint #003 — the suite, the production boot, gunicorn
  serving — ran on a runtime the deployment does not use. Surfaced by a
  Dependabot proposal to move to 3.14, which would have widened the gap rather
  than closing it. Recorded as audit finding T-011, which that audit missed.
- **A rejected order could never be retried.** The alert was persisted before
  the exchange call and never rolled back, and `order_id` is unique, so the
  retry TradingView sent was refused as a duplicate. Any transient exchange
  condition lost the trade permanently while reporting it as processed.
  `Webhook.execution_status` now records the outcome, and only `REJECTED`
  reopens an alert — a timeout stays blocked, because it may have filled with
  the response lost.
- **`DEBUG` decided whether an order was real**, binding a Django presentation
  flag to capital movement in both directions.
- **Only one of four entrypoints loaded `.env`**, and its loader assigned
  rather than using `setdefault`, so the file overwrote the real environment.
  `wsgi` and `asgi` — how this project is served — started without it, and
  `DEBUG=false` exported by a shell was read back as true.
- Thirteen logging calls built their message with an f-string; three discarded
  the traceback with `str(e)`.

#### Added
- `docs/contracts/` — three contracts for four REST endpoints and two internal
  interfaces that had none.
- `docs/audits/AUDIT_003_TRADING_RELAY.md` — ten findings, both capital-risk
  ones closed.
- pytest harness: `pytest.ini`, `config/settings_test.py`, `requirements-dev.txt`.
- `CACHES` declared explicitly. DRF keeps throttle counters there, and the
  `webhook` cap of 20/min is the only limit between a caller holding the
  passphrase and unbounded orders — on a per-process backend that cap is per
  worker.
- `.github/dependabot.yml`, grouping `binance-connector` on its own.
- `binance.W001` system check.

#### Changed
- CI calls `Django-Pro-Template`'s reusable workflow instead of maintaining its
  own copy.
- Eight scaffolding dependencies raised to match that template. The trading
  dependencies needed nothing — each was already the latest published.
- `ruff` selects `S` and `G`. Under `S`, the production code came back clean.
- Repository topics: `flask` replaced with `django`.

#### Removed
- `toml==0.10.2`. `envtoml` 0.4 parses through the standard library's
  `tomllib`, which also required opening `config.toml` in binary mode.

### Sprint #002 — Independent re-audit before publishing

An independent second-pass audit (fresh code re-read + a background subagent that actually built and ran the Docker image, not just validated it statically) found real gaps Sprint #001 left behind.

#### Fixed
- **Critical — `DEBUG`/`EMAIL_USE_TLS` were never real booleans in any real deployment.** `envtoml` substitutes an unset/text `$DEBUG` into a quoted TOML string, so `config['django_settings']['DEBUG']` always resolved to the Python string `'True'`/`'False'`, never a boolean — and any non-empty string is truthy, so `DEBUG="False"` in `.env` silently behaved as `DEBUG=True`. The entire production-only security block (HSTS, CSP, `SECURE_SSL_REDIRECT`, secure cookies, `X_FRAME_OPTIONS`) never activated in any real deployment, `ALLOWED_HOSTS` stayed pinned to `localhost`/`127.0.0.1` (production would be unreachable from its real domain), and Django would show full debug error pages on a 500 to any public visitor. Existing tests never caught it because they set `DEBUG` via `override_settings` (a native Python bool), bypassing the exact code path that broke. Found and confirmed via real end-to-end HTTP testing against a running server driven through the actual `config.toml` + `envtoml` pipeline, not mocks. Added `_config_bool()` plus regression tests that mock the config layer to return strings, matching real behavior.
- `SECURE_SSL_REDIRECT=True` with no `SECURE_PROXY_SSL_HEADER` meant any deployment behind a reverse proxy (gunicorn itself never terminates TLS) would infinite-redirect-loop.
- **Docker never actually worked**: `config.toml` wasn't `COPY`'d into the image and was excluded via `.dockerignore` — the container crashed on `manage.py migrate` with `ImproperlyConfigured`. Verified by building and running the container end-to-end, before and after the fix.
- `config.toml` was still git-tracked despite Sprint #001's CHANGELOG entry claiming otherwise — untracked for real this time, verified with `git ls-files config.toml` immediately before the commit.
- Bare `except Exception` handlers in both views leaked `str(e)` to API clients — now a generic message; detail stays server-side in the log.
- `SQLITE_NAME` empty-string bug (envtoml substitutes an unset `$VAR` with `''`, not a missing key, so `dict.get(key, default)` never fell back) — fixed with an `or` fallback; the same pattern was applied proactively to the new `TIME_ZONE` setting.
- `CORE_BLUEPRINT.md` was never updated in Sprint #001 — still described the `config['security']` `KeyError` bug and the old `webhookReceived` name as current fact.

#### Added
- Community health files required for a public repository: `CONTRIBUTING.md` (setup, the three local checks, and warnings about the areas that have repeatedly bitten this project), `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1), and an expanded `SECURITY.md` with a "Deploying this safely" section plus an explicit financial-liability disclaimer — this software places real trades and previously said nothing about that.
- `.github/workflows/ci.yml`: lint, format check, missing-migrations check, the test suite, a `DEBUG=False` `check --deploy` run, and a separate Docker build job. The last two are deliberately the gates that would have caught the two worst bugs of this audit (the django-csp production-boot failure and `config.toml` never reaching the image).

#### Changed
- Last camelCase route: `binanceParams/` → `binance-params/` (internal, `IsAdminUser`-gated endpoint).
- Removed the dead `USE_SQLITE` toggle (documented, never read by `settings.py`).
- `TIME_ZONE` moved from hardcoded to config-driven (defaults to `UTC`).
- Added DRF `ScopedRateThrottle` (20/min) on `WebhookReceivedView` — internet-facing, previously gated only by a static passphrase with no rate limit.
- Fixed ~20 stale `docs.djangoproject.com/en/5.2` links left over from the Django 6.0 upgrade.
- `identity.config.json` (blank since the `.agents` bridge install) completed with real project identity.
- `sqlparse` 0.5.3 → 0.5.5, closing the last open Dependabot alert. The Sprint 001/002 dependency work took the repo from 24 open alerts to zero.

#### Removed
- `memory/telemetry/raw_errors.json` (ephemeral hook-violation log) purged per `agents.md`'s zero-tolerance memory rule.
- `.prettierrc` — JS/CSS formatter config in a pure-Python project, leftover from the original template.

#### Published
- Rewritten history force-pushed to `origin/main`, and all four version tags (`0.0.1`–`0.0.4`) deleted and re-pushed at their rewritten SHAs. The old tags still pointed at pre-rewrite commits, which would have kept the leaked `SECRET_KEY` reachable from GitHub despite the `main` purge. Verified afterwards: zero commits containing `tradingview2exch/settings.py` are reachable from any published ref.

### Sprint #001 — Full security & quality remediation

#### Fixed
- **Production could not start at all**: `settings.py` used pre-4.0 `django-csp` syntax (`CSP_DEFAULT_SRC`), which the installed `django-csp==4.0` treats as a hard system-check `Error`, blocking Django whenever `DEBUG=False`. Migrated to `CONTENT_SECURITY_POLICY`.
- **Docker/production deploy booted the wrong, unauthenticated project**: `entrypoint.sh`/`Dockerfile` resolved `manage.py` to the dead legacy `tradingview2exch/` project (no passphrase gate, hardcoded `SECRET_KEY` public since the first commit), not the hardened `backend/` one. Corrected to `backend/manage.py` + `gunicorn`.
- `HasWebhookPassphrase` raised `KeyError` on every request (`WEBHOOK_PASSPHRASE` was looked up under a nonexistent `[security]` section) — the webhook endpoint's auth gate never actually worked. Also replaced the `==` passphrase comparison with `hmac.compare_digest` (timing attack).
- `Binance_Connector`'s order-execution endpoint was `AllowAny` — now `IsAdminUser`.
- `entrypoint.sh` echoed `API_KEY`/`API_SECRET`/`EMAIL_HOST_PASSWORD` to container logs on every start — removed.
- `exchange` validation was case-sensitive (rejected real-world lowercase TradingView values) — now case-insensitive.
- Test suite was completely uncollectable (`manage.py test` crashed at import due to the legacy app) and several tests exercised dead/mocked-wrong code paths — rewritten, 59 tests passing.

#### Changed
- **Breaking**: renamed `binanceParams`/`webhook`/`webhookReceived`/`orderId`/`marketPosition`/`marketPrevPosition`/etc. to governance-compliant PascalCase/snake_case — see `docs/decisions/ADR-0001-governance-casing-rename.md`. Any TradingView alert already configured needs its field names updated.
- Simplified `DATABASES` to SQLite-only — the Postgres code path was template boilerplate never actually adopted (confirmed against the real `db.sqlite3`). `docker-compose.yml` now has a single `web` service instead of an unused `postgres` one.
- Upgraded Django 5.2.7 → 6.0.7, DRF 3.16.1 → 3.17.1, `binance-connector` 3.12.0 → 3.13.0, `drf-yasg` 1.21.10 → 1.21.15.
- Swagger/Redoc now only served when `DEBUG=True`.
- Added `order_id` uniqueness (idempotency against TradingView webhook retries) and a `GET /binance-connector/status/` health endpoint.

#### Removed
- Legacy dead code: `tradingview2exch/`, root-level `Binance_Connector/`/`Webhook_Receiver/`, root `manage.py`, `src/`.
- Unused dependencies: `httpx`, `httpcore`, `h11`, `anyio`, `sniffio`, `psycopg2-binary`, `dj-database-url`, `requests`.

#### Security
- `config.toml` and `logs/project.json` were tracked in git despite `.gitignore` — untracked (kept locally).
- **Git history rewritten** (`git filter-repo --path tradingview2exch/settings.py --invert-paths`) to purge the historically-public `SECRET_KEY` from every commit — confirmed via `git log --all -- tradingview2exch/settings.py` returning nothing. Every commit SHA on every local branch changed as a result. A full pre-rewrite bundle backup was taken before running it. `origin` was removed by `git filter-repo` as a safety default (standard behavior) — a force-push to re-establish the remote is a separate, explicitly-confirmed step, not run automatically. A fresh `SECRET_KEY`/`WEBHOOK_PASSPHRASE` must be set in `.env` — see the sprint close report.

### Added
- Adopted Token-Optimized Agent Pipeline governance (`.agents` v4.2.1) — onboarding scenario: C (mature project, no prior docs, zero prior agentic traces; Full Reverse Engineering per `standardization_workflow.md` Phase 6). Physical `docs/` topology scaffolded, `docs/active_state.json` seeded as Zero Coordinate, `docs/0_SYSTEM_OVERVIEW.md` materialized. #000

## [v0.0.0-legacy] - 2026-07-27
_Seed entry: audited state of the project at governance adoption (Scenario C — summarized, not itemized line-by-line)._

- Backend-only Django trading webhook relay: TradingView alerts -> `Webhook_Receiver` -> `Binance_Connector` -> Binance API, under `backend/config/` (settings, urls) and `backend/apps/` (`core`, `Binance_Connector`, `Webhook_Receiver`).
- Prior undocumented history migrated the project onto a Django-Pro template, introduced a Service Layer, and hardened security (commit `48bad3b`), followed by ruff linting fixes and explicit `.env` loading in `manage.py` (commit `ddd7b14`), predating this governance adoption.
- **Known cleanup candidate (flagged, not actioned)**: root-level `Binance_Connector/` and `Webhook_Receiver/` directories are pre-migration duplicates of the now-active `backend/apps/` versions — confirmed dead code, not referenced in `settings.py`/`urls.py`. Left in place pending an explicit human deletion decision; tracked as `legacy_flags` in `docs/active_state.json`.
- Containerization present at `docker/DockerFile` + `docker-compose.yml`; app-level runtime config at root `config.toml` (distinct from Django settings).
