# Implementation Plan: Sprint 005 — Django security, framework pin and technical debt

**Canonical path**: `docs/sprints/005-backend-dependencies/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/005` · **Base**: `main` at `bd55b66`
**Status**: `APPROVED`

---

## Context

Medido el 2026-12-29 sobre `bd55b66`:

1. **Django `6.0.8` acumula 15 avisos en OSV: 1 crítico, 1 alto, 12 moderados y 1 bajo.** El crítico es `GHSA-c7wh-8726-4mmj` (inyección SQL en los lookups `range` e `in` con alias o key transforms que contienen `%`). `6.0.11` no tiene ninguno. Los avisos se leen con la consulta a `api.osv.dev` de la tabla Verification.
2. **`sqlparse` `0.6.0` tiene 1 aviso moderado** (`GHSA-xmww-55xg-h3vc`), corregido en `0.6.1`.
3. **La PR de grupo #31 no sirve como corrección**: sube Django a `6.1.2`, que conserva 11 avisos, incluidos el crítico y el alto.
4. **El pin de `.agents` está en stage sin commit**: `v4.39.1` (`5851b18`) → `v4.46.0` (`d8feaa6`).
5. **`Analyze (python)` es un check obligatorio de `main` que no se reporta** en ninguna de las 5 PR abiertas (#30 a #34). Los otros tres obligatorios pasan en todas.
6. **La suite emite 1 `DeprecationWarning`** por `pythonjsonlogger.jsonlogger` (`backend/config/settings.py:552`).

7. **Siete defectos propios, reproducidos con pruebas que fallan en la base** (búsqueda de deuda técnica pedida por el humano el 2026-12-29):

| Defecto | Observado en la base | Consecuencia |
| :--- | :--- | :--- |
| Dos reintentos simultáneos de una alerta `REJECTED` | `execute_order` se llama 2 veces; ambas respuestas son `201` | Orden real duplicada. Con el `entrypoint.sh` actual (gunicorn sin `--workers`) las peticiones se atienden en serie; el defecto se activa al usar más de un worker |
| Error `-1007` de Binance ("execution status unknown") entregado como `ClientError` | La alerta queda `REJECTED`, reintentable | Un reintento puede duplicar una orden que sí se ejecutó |
| Cliente de Binance sin `timeout` | `client.timeout` es `None` | Una llamada colgada bloquea el worker, y la alerta puede quedarse en `PENDING` |
| `GET /binance-connector/status/` sin conexión con Binance | `500` | Falla justo cuando se consulta si hay una caída (amplía T-008) |
| `passphrase` con caracteres no ASCII | `500` en lugar de `403` | Un cliente sin autenticar provoca errores internos |
| Cuerpo JSON que no es un objeto | `500` en lugar de `400` o `403` | Igual que el anterior |
| `settings_test.py` no fija `BINANCE_LIVE_TRADING` | Vale `True` si el `config.toml` local lo activa | La suite queda a un mock mal puesto de una orden real |

8. **El volumen de `docker-compose.yml` se monta en `/opt/tradingview2exch/data`, que la imagen no crea.** Docker crea ese punto de montaje como `root` y el proceso corre como `appuser`, que no podría escribir la base de datos. Deducido de la configuración, no reproducido: la sesión no tiene acceso a Docker.
9. **Textos desfasados**: `.ruff.toml` apunta a `py312` y `README.md` pide Python 3.12+, pero CI y Docker usan 3.13; `WEBHOOK_RECEIVER_CONTRACT.md` aún dice que `DEBUG` elige entre orden real y simulada, igual que el comentario de `backend/config/settings.py:51-53`.

Exposición al aviso crítico: el código propio no usa los lookups `range` ni `in`; su única consulta filtrada es `Webhook.objects.filter(order_id=order_id)`, de igualdad exacta (`backend/apps/Webhook_Receiver/views.py:121`). El admin de Django sí está publicado en `admin/`. La exposición conocida es baja, y la actualización es obligatoria igualmente.

Impacto en el grafo (`python3 .agents/scripts/graph_query.py impact <file>` y `dependents <file>`):

| Subject | `impact` | `dependents` |
| :--- | :--- | :--- |
| `requirements.txt` | exit 2, desconocido para el grafo | exit 2, desconocido para el grafo |
| `requirements-dev.txt` | exit 2, desconocido para el grafo | exit 2, desconocido para el grafo |
| `backend/config/settings.py` | 6 ficheros: `services.py`, `test/tests.py`, `urls.py` y `views.py` de `Binance_Connector`; `core/permissions.py`; `config/tests.py` | 3 ficheros: `Binance_Connector/services.py`, `core/permissions.py`, `config/tests.py` |
| `docs/architecture/CORE_BLUEPRINT.md` | vacío, exit 0 | vacío, exit 0 |

Los ficheros de código de U11 a U17 se consultan en el grafo antes de editarlos (`callers` y `callees`, Phase 6).

Terminado cuando: las pruebas de los siete defectos pasan, la consulta OSV de `Django` y `sqlparse` no devuelve avisos, la suite pasa sin `DeprecationWarning`, y la PR del sprint reporta los 4 checks obligatorios. Tras la fusión se comprueba además que una PR que solo cambia `requirements.txt` reporta `Analyze (python)`; ese criterio no bloquea el cierre.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Subir Django a `6.0.11` dentro de la serie 6.0 | PR #31 (`6.1.2`): conserva el aviso crítico y es un salto de versión menor | `grep -qx "Django==6.0.11" requirements.txt` → exit 0 |
| D2 | Aplicar las subidas como commits de `ai-sprint/005`, no fusionando las PR de Dependabot | Fusionar cada PR en `main` con `--admin`, como en el Sprint #004: salta un check obligatorio e incumple `RA-12` | `git merge-base --is-ancestor bd55b66 HEAD` → exit 0 |
| D3 | Sustituir la configuración por defecto de CodeQL por `.github/workflows/codeql.yml`, ejecutado en toda PR, con jobs `Analyze (python)` y `Analyze (actions)` | Quitar `Analyze (python)` de los checks obligatorios: `main` perdería ese control | `test -f .github/workflows/codeql.yml` → exit 0 |
| D4 | Escribir el C4 Level 3 de `backend/core` | Registrar que no aplica: `rules/documentation_standard.md` §2.1 punto 6 dice que el contenedor de mayor densidad califica siempre; el blueprint afirma lo contrario | `grep -q "C4 Level 3 — Component" docs/architecture/CORE_BLUEPRINT.md` → exit 0 |
| D5 | Corregir el criterio del punto 5 del roadmap al cierre | Mantener "prints no WARN": `docs_freshness_check.py` emite el aviso siempre que un contenedor califica, sin mirar si el Level 3 existe, así que el criterio es inalcanzable desde el host | Tras U9, `python3 .agents/scripts/docs_freshness_check.py . 5` sigue imprimiendo `C4 Level 3 required for:` aunque la sección exista; si deja de imprimirlo, D5 es falsa y U10 no se envía |
| D6 | Reclamar el reintento con un `UPDATE` condicional (`REJECTED` → `PENDING`), después de `serializer.is_valid()` y antes de `serializer.save()`, y responder `409` si no afecta exactamente 1 fila. Un reintento con datos inválidos deja la fila en `REJECTED`. La reclamación y `save()` van en un mismo `transaction.atomic()`: si `save()` falla, la fila vuelve a `REJECTED`. La llamada a Binance queda fuera de la transacción, e `IntegrityError` se captura fuera del bloque | `select_for_update()`: SQLite, la única base soportada, lo ignora | `python -m pytest -q -k concurrent_retry` → exit 0 |
| D7 | Definir en `services.py` la función `outcome_is_unknown(error)`: verdadera para `ServerError`, para `requests.RequestException` y para un `ClientError` con código `-1000`, `-1006` o `-1007`, o con HTTP 408. El webhook guarda esos casos como `UNKNOWN`, los registra con `logger.exception` y responde `504` con el texto "order outcome unknown; reconcile before resubmitting". Las demás excepciones inesperadas siguen en `UNKNOWN` con `500` | Tratar todo `ClientError` como `UNKNOWN`: volvería a bloquear los rechazos legítimos que T-001 liberó | `python -m pytest -q -k undetermined_client_error` → exit 0 |
| D8 | `timeout=10` segundos en el cliente de Binance; el agotamiento cae en `UNKNOWN`, como ya hace toda excepción que no es `ClientError` | Dejarlo sin límite: supera el límite de 30 s del worker de gunicorn, que lo mata sin registrar el resultado | `python -m pytest -q -k client_timeout` → exit 0 |
| D9 | `GET /binance-connector/status/` responde `503` si falla alguna de las dos consultas y conserva el cuerpo con `null` en la que falló. El fallo se detecta con `is None`: una lista de activos vacía es un éxito | Mantener `200`: no distingue una caída de una cuenta vacía (T-008). Cambia el contrato del endpoint | `python -m pytest -q -k status_outage` → exit 0 |
| D10 | `POST /binance-connector/binance-params/` responde `504` con el texto "order outcome unknown; reconcile before resubmitting" cuando `outcome_is_unknown` es verdadera | Mantener `400` o `500` genérico: el contrato define `400` como orden rechazada e invita a reenviarla. Cambia el contrato del endpoint | `python -m pytest -q -k staff_unknown_outcome` → exit 0 |
| D11 | Comparar la passphrase con `encode('utf-8', 'surrogatepass')` en ambos lados y denegar todo cuerpo que no sea `Mapping` | `encode()` simple: `"\ud800"` es JSON válido y lanza `UnicodeEncodeError`, es decir, otro `500` | `python -m pytest -q -k passphrase` → exit 0 |

---

## Work

Las unidades se ejecutan en serie, en este orden: U3, U1, U2, U27, U23, U11 a U18, U4 a U10, U19 a U22, U24 a U26. U3 va primero porque el pin ya está en stage y entraría en el commit de otra unidad. Las de tipo `fix` (U11 a U17) llevan su prueba en el mismo commit, con el trailer `Repro:`.

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| U1 | `requirements.txt` | modify — `Django` `6.0.8` → `6.0.11` | medium | `implementer_agent` |
| U2 | `requirements.txt` | modify — `sqlparse` `0.6.0` → `0.6.1` | low | `implementer_agent` |
| U3 | `.agents` | modify — pin `v4.46.0` | medium | `devops_agent` |
| U4 | `docs/0_SYSTEM_OVERVIEW.md` | modify — versión del pin y afirmación sobre C4 Level 3 | low | `doc_orchestrator` |
| U5 | `requirements.txt` | modify — `argon2-cffi-bindings` `26.1.0`, `certifi` `2026.10.23`, `cffi` `2.1.1`, `envtoml` `0.5.0`, `gunicorn` `26.2.0`, `packaging` `26.3`, `pycparser` `3.12`, `python-json-logger` `4.2.0` | medium | `implementer_agent` |
| U6 | `requirements-dev.txt` | modify — `ruff` `0.17.3`, `pytest` `9.2.0`, `pytest-django` `4.14.0` | low | `implementer_agent` |
| U7 | `backend/config/settings.py` | modify — `pythonjsonlogger.jsonlogger.JsonFormatter` → `pythonjsonlogger.json.JsonFormatter`, y corregir el comentario de las líneas 51-53 sobre `DEBUG` (commit `refactor`) | low | `implementer_agent` |
| U8 | `.github/workflows/codeql.yml` | create — CodeQL en `push` a `main` y en toda `pull_request`, sin filtro de rutas | medium | `devops_agent` |
| U9 | `docs/architecture/CORE_BLUEPRINT.md` | modify — añadir la sección `C4 Level 3 — Component`, corregir el pie y actualizar la sección 4 con D11 | low | `doc_orchestrator` |
| U10 | `docs/audits/AGENTS_UPSTREAM_FINDINGS.md` | modify — añadir el hallazgo de D5 sobre `docs_freshness_check.py` | low | `doc_orchestrator` |
| U11 | `backend/apps/Webhook_Receiver/views.py` | modify — reclamación atómica del reintento (D6); pruebas de concurrencia, de reintento inválido y de fallo de `save()` en `backend/apps/Webhook_Receiver/test/test_sprint_005_fixes.py` | high | `implementer_agent` |
| U12 | `backend/apps/Webhook_Receiver/views.py` | modify — guardar `UNKNOWN` y responder `504` cuando `outcome_is_unknown` es verdadera (D7), y añadir `504` a `responses` de Swagger; la prueba comprueba estado y código HTTP, en `backend/apps/Webhook_Receiver/test/test_sprint_005_fixes.py` | high | `implementer_agent` |
| U13 | `backend/apps/core/permissions.py` | modify — denegar cuerpos que no son `Mapping` y comparar la passphrase en bytes (D11); prueba en `backend/apps/core/tests.py` | medium | `implementer_agent` |
| U14 | `backend/apps/Binance_Connector/services.py` | modify — `timeout=10` (D8) y corregir el docstring que cita `DEBUG`; prueba en `backend/apps/Binance_Connector/test/tests.py` | medium | `implementer_agent` |
| U15 | `backend/apps/Binance_Connector/services.py` | modify — `get_system_status` y `get_user_assets` registran con traceback toda excepción y devuelven `None`; prueba en `backend/apps/Binance_Connector/test/tests.py` | low | `implementer_agent` |
| U16 | `backend/apps/Binance_Connector/views.py` | modify — `503` en `status/` (D9) y `504` en `binance-params/` (D10), y añadir ambos a `responses` de Swagger; prueba en `backend/apps/Binance_Connector/test/tests.py` | medium | `implementer_agent` |
| U17 | `backend/config/settings_test.py` | modify — fijar `BINANCE_LIVE_TRADING = False` y corregir el comentario sobre `DEBUG`; la prueba, en `backend/config/tests.py`, sustituye `envtoml.load` por uno con `LIVE_TRADING` a `True`, recarga `config.settings` y `config.settings_test`, y restaura ambos | low | `implementer_agent` |
| U18 | `docker/DockerFile` | modify — crear `/opt/tradingview2exch/data` antes del `chown` (commit `build`) | medium | `devops_agent` |
| U19 | `.ruff.toml` | modify — `target-version` `py313` | low | `implementer_agent` |
| U20 | `README.md` | modify — requisito Python 3.13 | low | `doc_orchestrator` |
| U21 | `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | modify — fila de `DEBUG`, códigos `400`, `409` y `504`, y resultados indeterminados (D7) | low | `doc_orchestrator` |
| U22 | `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` | modify — `503` de `status/` (D9), `504` de `binance-params/` (D10) y `timeout` (D8) | low | `doc_orchestrator` |
| U23 | `backend/apps/Binance_Connector/services.py` | modify — función `outcome_is_unknown` (D7), con prueba en `backend/apps/Binance_Connector/test/tests.py` (commit `feat`) | medium | `implementer_agent` |
| U24 | `docs/contracts/CORE_CONTRACT.md` | modify — condiciones de `HasWebhookPassphrase` (D11) | low | `doc_orchestrator` |
| U25 | `docs/architecture/WEBHOOK_RECEIVER_BLUEPRINT.md` | modify — secciones 4 y 6: reclamación atómica (D6) y `UNKNOWN` (D7) | low | `doc_orchestrator` |
| U26 | `docs/architecture/BINANCE_CONNECTOR_BLUEPRINT.md` | modify — sección 4: `timeout`, `503` y `504` (D8 a D10) | low | `doc_orchestrator` |
| U27 | `requirements.txt` | modify — fijar `requests==2.34.2`, ya instalado como dependencia de `binance-connector` | low | `implementer_agent` |

Pasos que ejecuta el humano:

| Tras | Acción | Motivo |
| :--- | :--- | :--- |
| U18 | Levantar `docker compose` y comprobar que se crea `data/db.sqlite3` | La sesión no tiene acceso a Docker |
| U3 | Reinstalar el puente `.claude/` con el instalador de `.agents` | El sandbox deniega la escritura en `.claude/skills` y `.claude/hooks` |
| U8, antes de abrir la PR | Desactivar CodeQL default setup en los ajustes del repositorio | GitHub rechaza los resultados del workflow mientras default setup está activo; es un ajuste de seguridad de la plataforma |

---

## Dependencies

El commit de U27 lleva el trailer `Dependency:`. No se instala ningún paquete nuevo.

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| `requests` | `2.34.2` | `outcome_is_unknown` (D7) importa `requests.RequestException`, la excepción que lanza el SDK de Binance. Hoy llega solo como dependencia transitiva, sin versión fijada |

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| `.github/workflows/codeql.yml` | Deterministic — GitHub Actions workflow | Eventos `push` a `main` y `pull_request` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 27 | Count of rows in Work table |
| Subagents dispatched | 3 | `rule_validator`, `qa_agent`, `tester_agent`; las Fases 4.1 y 4.2 y la ejecución, en la sesión principal |
| Prior session ratio | n/a | El Sprint #004 no registró una transcripción medida |

---

## Tests

La suite no puede ejecutarse en el árbol de trabajo desde el sandbox (KI-004-4). Se ejecuta en una copia temporal con `config.toml.example` y valores ficticios para cada `$VAR`.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Consulta OSV de `Django` en la versión fijada | **Yes** — this is the defect | `6.0.8` devuelve 15 avisos |
| `python -m pytest -q -W error::DeprecationWarning` | **Yes** — this is the defect | exit 1, `Unable to configure formatter 'json'` |
| Dos reintentos simultáneos producen 1 orden | **Yes** — this is the defect | exit 1, `2 != 1` |
| `-1007` deja la alerta en `UNKNOWN` | **Yes** — this is the defect | exit 1, `'REJECTED' != 'UNKNOWN'` |
| El cliente de Binance tiene `timeout` | **Yes** — this is the defect | exit 1, `unexpectedly None` |
| `status/` sin conexión no responde `500` ni `200` | **Yes** — this is the defect | exit 1, `500 unexpectedly found` |
| `passphrase` no ASCII responde `403` | **Yes** — this is the defect | exit 1, `500 != 403` |
| Cuerpo JSON de tipo lista responde `400` o `403` | **Yes** — this is the defect | exit 1, `500 not found in (400, 403)` |
| La suite nunca activa `BINANCE_LIVE_TRADING` | **Yes** — this is the defect | exit 1, `True is not False`, con `LIVE_TRADING = true` en el `config.toml` de la copia |
| Escritura de SQLite en el volumen de Docker | **Yes** — this is the defect | unverified — la sesión no tiene acceso al socket de Docker |
| `python -m pytest -q` | **No** — this is a regression to protect | exit 0, 71 passed, 1 warning |
| `ruff check .` | **No** — this is a regression to protect | exit 0 con `ruff 0.16.0` |
| `ruff format --check backend/` | **No** — this is a regression to protect | exit 0, 46 files already formatted |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `curl -s https://api.osv.dev/v1/query -d '{"version":"6.0.11","package":{"name":"Django","ecosystem":"PyPI"}}'` | no output con `GHSA` | Ningún `GHSA` en la respuesta | La misma consulta con `6.0.8` devuelve avisos `GHSA` |
| `python -m pytest -q -W error::DeprecationWarning` | exit 0 | exit 1 (defecto presente) | La ejecución base falló con exit 1 |
| `grep -n "pythonjsonlogger.jsonlogger" backend/config/settings.py` | no output | Línea 552 (defecto presente) | La ejecución base imprimió la línea 552 |
| `python -m pytest -q` | exit 0, con más de 71 pruebas | exit 0, 71 passed | Las siete pruebas de defecto fallaron en la base con exit 1 |
| `grep -n "DEBUG. set deliberately" docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | no output | 1 línea (defecto presente) | La ejecución base imprimió la línea |
| `ruff check .` | exit 0 | exit 0 | run at close — reason: se repite con `ruff 0.17.3` tras U6 |
| `git -C .agents describe --tags` | `v4.46.0` | `v4.46.0` | `git ls-tree HEAD .agents` muestra `5851b18`, el pin anterior |
| `python3 .agents/scripts/check_fix_reproduces.py --range main..HEAD --python venv/bin/python`, con `BASE_DIR` apuntando a una carpeta temporal que contiene `config.toml` y valores ficticios para cada `$VAR` | exit 0 | run at close — reason: todavía no hay commits `fix`. El entorno sí se probó: en un clon limpio, `backend/config/tests.py` da 8 passed | Sin `BASE_DIR`, el mismo clon falla con `ImproperlyConfigured` |
| Checks de la PR de `ai-sprint/005` en GitHub | `success` en los 4 obligatorios | run at close — reason: la PR no existe todavía | Las PR #30 a #34 no reportan `Analyze (python)` |
| Checks de una PR posterior que solo cambie `requirements.txt` | reporta `Analyze (python)` | run at close — reason: exige U8 fusionada en `main` | Las PR #31 a #34 no lo reportan |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `CHANGELOG.md` | Entrada Sprint #005 en `[Unreleased]` |
| `docs/0_SYSTEM_OVERVIEW.md` | Versión del pin y afirmación sobre C4 Level 3 |
| `docs/architecture/CORE_BLUEPRINT.md` | Sección C4 Level 3 y pie corregido |
| `docs/contracts/CORE_CONTRACT.md` | Condiciones del permiso (D11) |
| `docs/architecture/WEBHOOK_RECEIVER_BLUEPRINT.md` | Reclamación atómica y `UNKNOWN` |
| `docs/architecture/BINANCE_CONNECTOR_BLUEPRINT.md` | `timeout`, `503` y `504` |
| `docs/contracts/WEBHOOK_RECEIVER_CONTRACT.md` | Códigos de respuesta, resultados indeterminados y fila de `DEBUG` |
| `docs/contracts/BINANCE_CONNECTOR_CONTRACT.md` | `503` de `status/`, `504` de `binance-params/` y `timeout` |
| `docs/audits/AUDIT_003_TRADING_RELAY.md` | T-008 pasa a `Fixed` al cierre |
| `README.md` | Requisito de Python |
| `docs/audits/AGENTS_UPSTREAM_FINDINGS.md` | Hallazgo nuevo sobre `docs_freshness_check.py` |
| `docs/roadmaps/TRADINGVIEW2EXCH_ROADMAP.md` | Puntos 1, 3, 4 y 5 resueltos; punto 2 actualizado; Python 3.15 añadido a la cola |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| Django 6.1 y el resto de la PR #31 (`djangorestframework` `3.18.3`, `drf-yasg` `1.21.18`, `asgiref` `3.13.0`) | Salto de versión menor; exige `6.1.4` o superior. Punto 2 del roadmap |
| Python `3.15` en Docker (PR #30) | Docker, CI y el entorno local están en 3.13; subir solo Docker reabre el hallazgo T-011. Punto nuevo del roadmap |
| Enviar `order_id` a Binance como `newClientOrderId` | Sería una segunda defensa contra duplicados, en el propio exchange, pero cambia lo que se envía y exige validarlo contra Binance. Punto nuevo del roadmap |
| Permisos `644` de `config.toml` y `.env` (T-006) | Son propiedad del equipo, no del repositorio. El humano ejecuta `chmod 600` |
| CI con el workflow compartido en `@main`, sin fijar a un commit | `ci.yml` lo justifica como decisión deliberada. Punto nuevo del roadmap para revisarla |

---

## Abort criterion

1. `python -m pytest -q` termina con exit distinto de 0 tras U1, U2, U5, U7, U23, U27 o cualquiera de U11 a U17, y la causa no se corrige en un intento: se revierte el commit de esa unidad y se reabre la planificación.
2. El job `ci / Production boot simulation` de la PR concluye `failure`: no se fusiona.
3. `Analyze (python)` no se reporta en la PR del sprint: U8 se revierte, el humano reactiva CodeQL default setup y D3 vuelve a decisión humana.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal (chat, "Apruebo el plan") |
| **Date** | 2026-12-29 |
| **Plan commit at approval** | `a010313` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
