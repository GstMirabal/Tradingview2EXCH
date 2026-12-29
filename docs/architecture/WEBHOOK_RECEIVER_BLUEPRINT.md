# Blueprint: WEBHOOK_RECEIVER
**File**: `docs/architecture/WEBHOOK_RECEIVER_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `RATIFIED`
**Sprint of origin**: #000
**Last Audit Sprint**: #005
**Last Audit Date**: 2026-12-29
**Last Audit Commit SHA**: eff9723

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

## 1. Introduction & Goals
`apps.Webhook_Receiver` (`backend/apps/Webhook_Receiver/`) is the external-facing intake boundary for TradingView alerts. It exposes one REST endpoint that authenticates the caller via a shared passphrase, persists the raw alert, and — for `exchange == 'BINANCE'` — forwards it directly to `apps.Binance_Connector`'s Service Layer for execution, in the same request/response cycle.

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | `apps.core.permissions.HasWebhookPassphrase` (authentication boundary); `apps.Binance_Connector.services.binance_service` (direct in-process import, not an HTTP call to `Binance_Connector`'s own endpoint) |
| **Downstream consumers** | External: TradingView (or any client sending alert webhooks over HTTP). No internal app imports from `Webhook_Receiver`. |

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `backend/apps/Webhook_Receiver/` (`models.py`, `serializers.py`, `views.py`, `urls.py`, `admin.py`, `apps.py`, `migrations/`, `test/`) |
| **Must not touch** | `backend/apps/Binance_Connector/` internals beyond importing `binance_service`, `outcome_is_unknown` and `UNKNOWN_OUTCOME_MESSAGE` from `services`; `backend/apps/core/` internals beyond importing `permissions.HasWebhookPassphrase` |

Contracts (formal interfaces this module exposes):

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `POST /webhook-receiver/webhook/` (`WebhookReceivedView`) | REST | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` |

### C4 Level 3 — Component

| Component | Defined in | Responsibility | Uses | Used by |
| :--- | :--- | :--- | :--- | :--- |
| `WebhookReceivedView.post` | `views.py` | Runs one alert from request to response, and calls the exchange outside any transaction | `_find_alert`, `WebhookSerializer`, `_persist_alert`, `binance_service.execute_order`, `_record_outcome`, `_failed_order_response` | `urls.py` |
| `_find_alert` | `views.py` | Looks up the stored alert by `order_id`, in the form it is stored | `Webhook` | `post` |
| `_persist_alert` | `views.py` | Commits the alert as `PENDING` before the exchange is called | `_claim_retry`, `WebhookSerializer` | `post` |
| `_claim_retry` | `views.py` | Lets one request move a `REJECTED` alert to `PENDING` | `Webhook` | `_persist_alert` |
| `_record_outcome` | `views.py` | Stores the outcome, or logs it when the database refuses it | `Webhook` | `post`, `_failed_order_response` |
| `_failed_order_response` | `views.py` | Maps an exchange error to a stored status and an HTTP response | `outcome_is_unknown`, `_record_outcome` | `post` |
| `WebhookSerializer` | `serializers.py` | Validates the payload and the exchange name | `Webhook` | `post`, `_persist_alert` |
| `Webhook` | `models.py` | One row per alert, with its `execution_status` | none | every component above |

Data model (summary only):
- `Webhook`: one persisted raw TradingView alert — `symbol`, `exchange`, `time` (`DateTimeField`, `db_index=True`), `interval` (`DecimalField`), `size` (`DecimalField`), `side` (`CharField`), `price` (`DecimalField`), `order_id` (`CharField`, `unique=True`), `market_position` (`DecimalField`), `market_prev_position` (`DecimalField`), `type` (`CharField`).

## 4. Runtime View
1. Client sends `POST /webhook-receiver/webhook/` with `symbol`, `exchange`, `time`, `interval`, `size`, `side`, `price`, `order_id`, `market_position`, `market_prev_position`, `type`.
2. `HasWebhookPassphrase.has_permission` (owned by `apps.core`) denies the request if the method is not `POST`, if `WEBHOOK_PASSPHRASE` is not configured (`config.toml`'s `[django_settings]` section), or if the request body's `passphrase` field does not match the configured value (constant-time comparison).
3. `WebhookSerializer` validates the payload; `validate_exchange` accepts `'BINANCE'` case-insensitively.
4. `WebhookReceivedView.post()` looks up any existing row for this `order_id`. One whose `execution_status` is `EXECUTED`, `PENDING` or `UNKNOWN` is refused with `HTTP 409` before Binance is called — this is what stops a TradingView redelivery placing a second real order. One marked `REJECTED` is retried on the same row, because the exchange answered and refused, so it provably did not execute. A race between two concurrent requests is settled at the DB level, and the loser gets `HTTP 409`: for a new alert by the `order_id` UNIQUE constraint, for a retry by a conditional UPDATE from `REJECTED` to `PENDING` that only one request can win (`_persist_alert`). Claim and save share a transaction, so a failed save leaves the alert `REJECTED`.
5. The view calls `apps.Binance_Connector.services.binance_service.execute_order(...)` directly — this does not create or touch a `Binance_Connector.BinanceParams` row; it calls straight into the Service Layer, bypassing `Binance_Connector`'s own model/serializer/view. Only `'BINANCE'` is currently a supported exchange (enforced by the serializer); multi-exchange routing is not implemented.
6. The Binance response is returned as JSON with `HTTP 201`. On failure, `_failed_order_response` records the outcome: a refusal is stored as `REJECTED` (`HTTP 400`); an outcome that `apps.Binance_Connector.services.outcome_is_unknown` reports as undetermined is stored as `UNKNOWN` (`HTTP 504`); any other error is stored as `UNKNOWN` (`HTTP 500`). When the outcome cannot be stored, `_record_outcome` logs it, the response still reports it, and the alert stays `PENDING`.

## 5. Crosscutting Concepts
- Authentication boundary: the passphrase check (`HasWebhookPassphrase`, owned by `apps.core`) is this app's only access control; there is no per-caller identity, only a shared secret.
- Logging: `logging.getLogger('project')`.

## 6. Non-negotiable Constraints
| Constraint | Verification |
| :--- | :--- |
| Only `exchange == 'BINANCE'` (case-insensitive) is routed to order execution | `backend/apps/Webhook_Receiver/serializers.py::validate_exchange` |
| A `WebhookReceivedView` request never populates `Binance_Connector`'s `BinanceParams` table — the call path goes straight to `BinanceService`, not through `Binance_Connector`'s own view/serializer | `backend/apps/Webhook_Receiver/views.py` (imports `services.binance_service`, never `Binance_Connector.serializers` or `Binance_Connector.models`) |
| Passphrase validation runs before the request body is deserialized (DRF evaluates `permission_classes` ahead of `post()`) | `backend/apps/Webhook_Receiver/views.py`; `backend/apps/core/permissions.py` |
| `order_id` is unique, and a repeated value is only re-sent to the exchange when the previous attempt was `REJECTED` — never after `EXECUTED`, `PENDING` or `UNKNOWN` | `backend/apps/Webhook_Receiver/views.py`; `models.py::Webhook.execution_status` |
| Of several concurrent retries of one `REJECTED` alert, exactly one reaches the exchange | `backend/apps/Webhook_Receiver/views.py::_persist_alert`; `test/test_sprint_005_fixes.py::RetryClaimTests` |

## 7. Decisions
- `docs/decisions/ADR-0001-governance-casing-rename.md`: renamed `webhook`→`Webhook`, `webhookSerializer`→`WebhookSerializer`, `webhookReceived`→`WebhookReceivedView`, `orderId`→`order_id`, `marketPosition`→`market_position`, `marketPrevPosition`→`market_prev_position`, and the `webhook_Received`→`webhook_received` URL name.

## 8. Glossary
| Term | Meaning in this module |
| :--- | :--- |
| `Webhook` | Django model persisting one raw TradingView alert. |
| `passphrase` | Shared secret field expected in the POST body; validated by `apps.core`'s `HasWebhookPassphrase` against `config.toml`'s `[django_settings].WEBHOOK_PASSPHRASE`. |
| Alert | A single TradingView-originated payload describing a trade signal (symbol/side/size/price/etc.). |

---
*A module without a ratified Blueprint cannot enter Execution (agents.md §0). C4 Level 3 is required: with fewer than 5 containers under `backend/apps/`, the one with the highest density always qualifies (`rules/documentation_standard.md §2.1` point 6), and since Sprint #005 that is `Webhook_Receiver`.*
