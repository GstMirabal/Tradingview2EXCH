# Blueprint: BINANCE_CONNECTOR
**File**: `docs/architecture/BINANCE_CONNECTOR_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `RATIFIED`
**Sprint of origin**: #000
**Last Audit Sprint**: #005
**Last Audit Date**: 2026-12-29
**Last Audit Commit SHA**: eff9723

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

## 1. Introduction & Goals
`apps.Binance_Connector` (`backend/apps/Binance_Connector/`) exposes a REST endpoint that accepts order parameters, persists them, and executes the corresponding order against the Binance API through a `services.py` Service Layer (`BinanceService`) wrapping the `binance-connector` Python SDK (`binance.spot.Spot`).

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | `binance.spot.Spot` / `binance.error.ClientError` (external SDK), `config.settings.config` (`[binance]` section: `API_KEY`, `API_SECRET`, `LIVE_TRADING`), `django.conf.settings.BINANCE_LIVE_TRADING` |
| **Downstream consumers** | `apps.Webhook_Receiver.views` imports `apps.Binance_Connector.services.binance_service` directly (in-process function call, not an HTTP call to this app's own endpoint) |

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `backend/apps/Binance_Connector/` (`models.py`, `serializers.py`, `services.py`, `views.py`, `urls.py`, `admin.py`, `apps.py`, `migrations/`, `test/`) |
| **Must not touch** | `backend/apps/Webhook_Receiver/`, `backend/apps/core/` |

Contracts (formal interfaces this module exposes):

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `POST /binance-connector/binance-params/` (`BinanceParamsView`) | REST | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` |
| `GET /binance-connector/status/` (`BinanceStatusView`) | REST | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` |
| `BinanceService.execute_order(symbol, side, order_type, quantity)` | Function (Service Layer) | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md`, *Service layer* |

Data model (summary only):
- `BinanceParams`: one submitted order-parameter record — `exchange`, `symbol`, `side`, `type` (all `CharField`, uppercased on `save()`), `size` (`DecimalField`, max_digits=12, decimal_places=6).

## 4. Runtime View
1. Client sends `POST /binance-connector/binance-params/` with `exchange`, `symbol`, `side`, `type`, `size`, authenticated as a Django staff user (`IsAdminUser`).
2. `BinanceParamsSerializer` validates the payload; `validate_exchange` accepts `'BINANCE'` case-insensitively.
3. `BinanceParamsView.post()` persists the validated record via `serializer.save()`.
4. The view calls `binance_service.execute_order(...)`. `BinanceService.client` lazily instantiates a `binance.spot.Spot` client from `config['binance']['API_KEY']` / `API_SECRET`, raising `ValueError` if either is missing. An SDK call waits `REQUEST_TIMEOUT_SECONDS` (10) for each address it tries to connect to, and again for the answer.
5. If `settings.BINANCE_LIVE_TRADING` is `True`, `execute_order` calls `client.new_order(**params)` (a live order against `https://api1.binance.com`). Otherwise it calls `client.new_order_test(**params)` (dry-run validation, no real order). The setting is `False` unless `[binance].LIVE_TRADING` says otherwise, and `binance.W001` reports the key being absent altogether.
6. The Binance response is returned to the caller as JSON. On failure, `outcome_is_unknown` separates an order that may have executed (`HTTP 504`) from a refusal (`HTTP 400`); any other error is `HTTP 500`.
7. `GET /binance-connector/status/` (`BinanceStatusView`, also `IsAdminUser`) returns `BinanceService.get_system_status()` and `get_user_assets()` for operational checks. Either is `None` when its call failed, for any reason, and the endpoint then answers `HTTP 503`.

## 5. Crosscutting Concepts
- Service Layer: a single module-level instance `binance_service = BinanceService()` (bottom of `services.py`) is imported and reused by both this app's view and `apps.Webhook_Receiver.views` — a de facto singleton, not a Django-managed one.
- Logging: `logging.getLogger('project')`, used for both request tracing and error capture.

## 6. Non-negotiable Constraints
| Constraint | Verification |
| :--- | :--- |
| Only `exchange == 'BINANCE'` (case-insensitive) is accepted by the serializer | `backend/apps/Binance_Connector/serializers.py::validate_exchange` |
| `execute_order` only places a real, capital-risking order when `settings.BINANCE_LIVE_TRADING` is `True`; otherwise it uses the SDK's `new_order_test` dry-run call. Keyed to `DEBUG` until Sprint #003 (audit T-002) | `backend/apps/Binance_Connector/services.py` |
| `BinanceParamsView`/`BinanceStatusView` require `IsAdminUser` (authenticated Django staff session) | `backend/apps/Binance_Connector/views.py` |

## 7. Decisions
- `docs/decisions/ADR-0001-governance-casing-rename.md`: renamed `binanceParams`→`BinanceParams`, `binanceParamsserializers`→`BinanceParamsSerializer`, view/admin classes, and the `binanceParams`→`binance_params` URL name to governance-compliant casing.

## 8. Glossary
| Term | Meaning in this module |
| :--- | :--- |
| `BinanceParams` | Django model persisting one submitted order-parameter record (exchange/symbol/side/type/size). |
| `BinanceService` | Service-layer class encapsulating all `binance-connector` SDK interaction; lazily initializes its client, exposes `execute_order`, `get_system_status`, `get_user_assets`. |
| `new_order_test` vs `new_order` | Binance SDK's dry-run order-validation call vs. its live order-placement call; selected by `settings.BINANCE_LIVE_TRADING`. |

---
*A module without a ratified Blueprint cannot enter Execution (agents.md §0). C4 Level 3 not required — with fewer than 5 containers under `backend/apps/` only the one with the highest density qualifies (`rules/documentation_standard.md §2.1` point 6), and since Sprint #005 that is `Webhook_Receiver`.*
