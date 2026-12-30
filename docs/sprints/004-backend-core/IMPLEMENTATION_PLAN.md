# Implementation Plan: Sprint 004 — Django 6.1, dependencias mayores, Python 3.14 y cliente Redis

**Canonical path**: `docs/sprints/004-backend-core/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/004` · **Base**: `main` at `55a4277`
**Status**: `APPROVED`

---

## Context

El sprint aplica las actualizaciones de Dependabot pendientes y cierra `R-006` y `R-007` de `docs/roadmaps/GLOBAL_ROADMAP.md`. Ninguna actualización corrige un aviso de seguridad: OSV devuelve 0 avisos para los pins actuales y para los propuestos.

| Origen | Problema medido el 2026-12-30 | Terminado cuando |
| :--- | :--- | :--- |
| Ramas de Dependabot | Hay 15 paquetes por detrás de las propuestas, tres de ellas mayores | Los pins están en las versiones de la tabla siguiente |
| Hallazgo de esta planificación | `Dockerfile` repite `gunicorn==26.0.0` y `whitenoise==6.12.0` en su `pip install`. Con gunicorn `27.0.1` en `requirements.txt`, pip sale con `1` (`ResolutionImpossible`) y la imagen no se construye. Ningún job de CI construye la imagen, así que el PR de Dependabot no lo mostraría | `requirements.txt` es la única fuente de versiones y la CI construye la imagen |
| Rama `docker-minor-and-patch` | La imagen usa Python 3.13. El `Dockerfile` borra pip por rutas con `python3.13` escritas a mano: al cambiar solo `FROM`, `rm -rf` no encuentra nada y no avisa, y pip queda en la imagen | La imagen usa Python 3.14, sin pip y sin versión en las rutas |
| `R-006` | Con `REDIS_URL` definida, crear el cliente de caché lanza `ModuleNotFoundError: No module named 'redis'` | `redis` está en `requirements.txt` y una prueba falla si falta |
| `R-007` | Dos comentarios citan `docs/DEPLOYMENT.md`, que no existe | Citan `docs/guides/CORE_DEPLOYMENT_GUIDE.md` |

### Versiones

Fuente: `https://pypi.org/pypi/<paquete>/json` para versión y fecha; `https://api.osv.dev/v1/query` para avisos.

| Paquete | Pin actual | Pin del plan | Publicado | Unidad |
| :--- | :--- | :--- | :--- | :--- |
| anyio | `4.14.2` | `4.16.0` | Versión de Dependabot; `4.17.0` salió el 2026-12-29 (D8) | U2 |
| typing_extensions | sin pin | `4.16.0` | Lo exige anyio `4.16.0` | U2 |
| asgiref | `3.12.1` | `3.14.0` | 2026-12-15 | U2 |
| certifi | `2026.10.19` | `2026.11.20` | 2026-11-20 | U2 |
| dj-database-url | `3.1.2` | `3.2.0` | 2026-12-18 | U2 |
| django-permissions-policy | `4.32.0` | `4.35.0` | 2026-12-09 | U2 |
| httpx | `0.28.1` | `0.29.0` | 2026-11-26 | U2 |
| idna | `3.18` | `3.22` | 2026-12-10 | U2 |
| psycopg2-binary | `2.9.12` | `2.9.13` | 2026-09-09 | U2 |
| pycparser | `3.0` | `3.12` | 2026-10-22 | U2 |
| python-json-logger | `4.1.0` | `4.2.0` | 2026-08-15 | U2 |
| Django | `6.0.11` | `6.1.4` | 2026-12-02 | U3 |
| **django-axes** (mayor) | `8.3.1` | `9.1.1` | 2026-12-20 | U4 |
| **gunicorn** (mayor) | `26.0.0` | `27.0.1` | 2026-11-12 | U5 |
| **argon2-cffi-bindings** (mayor) | `25.1.0` | `26.2.0` | 2026-11-13 | U6 |
| redis (nuevo) | — | `8.2.1` | 2026-12-14 | U7 |
| pytest (desarrollo) | `9.1.1` | `9.2.0` | 2026-10-27 | U8 |

Las ramas de Dependabot de cffi, pytest-django y ruff están superadas: `main` ya fija esas versiones o posteriores.

### Qué cambia con las versiones mayores y con Django 6.1

| Paquete | Revisado | Efecto en la plantilla |
| :--- | :--- | :--- |
| Django 6.1 | [Notas de la versión](https://docs.djangoproject.com/en/6.1/releases/6.1/), cambios incompatibles | Exige PostgreSQL 15 o posterior: Compose usa `15.10` y la CI usa `15`. Un proyecto derivado con PostgreSQL 14 debe actualizarlo antes. Los ajustes `EMAIL_*` quedan obsoletos en favor de `MAILERS`: siguen funcionando con un aviso |
| django-axes 9 | Diferencias del código instalado entre `8.3.1` y `9.1.1` | Añade niveles de bloqueo y cabecera `Retry-After`, los dos desactivados por defecto. Si no encuentra el campo de usuario configurado, ahora prueba `USERNAME_FIELD`. No trae migraciones nuevas |
| gunicorn 27 | Lista de ficheros cambiados y diferencias de `config.py` | Los cambios de `config.py` afectan a HTTP/2 y al modo de recarga, que la plantilla no usa. También cambian el worker `sync` y el lector HTTP; esas diferencias **no se han revisado** |
| argon2-cffi-bindings 26 | Prueba con un hash creado por `25.1.0` | `26.2.0` lo verifica; una contraseña incorrecta falla |

`Django-Users-App`, que la CI instala sobre la plantilla, declara `Django>=5.2.20,<7.0` y `django-axes>=8.3`: los rangos admiten los pins del plan.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Quitar `gunicorn` y `whitenoise` del `pip install` del `Dockerfile`: ya están en `requirements.txt` | Cambiar las dos versiones a la vez en cada actualización: Dependabot solo edita una y la imagen deja de construirse | `git grep -c "gunicorn==" -- Dockerfile` → exit 1 |
| D2 | Un commit por cada versión mayor y otro para Django | Un solo commit: un fallo de axes, que controla el bloqueo de acceso, obligaría a revertirlo todo | `git log --oneline 55a4277..HEAD -- requirements.txt` → exit 0, 6 commits |
| D3 | Python `3.14` en la imagen, en `.python-version` y en la CI de este repositorio | Python `3.15`, que propone Dependabot: Django `6.1.4` lo admite, pero no hay intérprete 3.15 local y este plan no pudo probarlo. Con 3.14 pasan todas las comprobaciones | `git grep -c "python:3.14-slim" -- Dockerfile` → exit 0, 2 líneas |
| D4 | Rutas `python3.*` al borrar pip del `Dockerfile` | Escribir `python3.14`: el siguiente cambio de versión repetiría el fallo silencioso | Job de D6: `command -v pip` dentro de la imagen → exit distinto de 0 |
| D5 | Incluir `redis` en `requirements.txt` | Dejarlo como paso manual de la guía: el servicio `redis` de Compose y `REDIS_URL` ya existen y fallan al usarlos. El paquete es Python puro y sin dependencias en 3.14 | `pytest -q -k redis_client` → exit 0 |
| D6 | Job `image` en `ci.yml`: construye la imagen, importa las dependencias y comprueba que no hay pip | Construirla a mano en cada sprint: así llegó sin detectar el conflicto de D1 | Job `image` del PR en `success` |
| D7 | Mantener `3.13` como valor por defecto de `django-ci.yml`; `ci.yml` pasa `3.14` | Cambiar el valor por defecto: cambiaría al instante la CI de los repositorios que llaman a ese workflow desde `main` | `git diff --quiet 55a4277 -- .github/workflows/django-ci.yml` → exit 0 |
| D8 | anyio `4.16.0` | `4.17.0`: tiene un día de vida y llegará en el siguiente PR agrupado | `git grep -c "anyio==4.16.0" -- requirements.txt` → exit 0 |

---

## Work

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| U1 | `Dockerfile` | modify: D1 | low | `devops_agent` |
| U2 | `requirements.txt` | modify: diez actualizaciones menores y el pin de typing_extensions | low | `devops_agent` |
| U3 | `requirements.txt` | modify: Django `6.1.4` | medium | `devops_agent` |
| U4 | `requirements.txt` | modify: django-axes `9.1.1` | high | `devops_agent` |
| U5 | `requirements.txt` | modify: gunicorn `27.0.1` | medium | `devops_agent` |
| U6 | `requirements.txt` | modify: argon2-cffi-bindings `26.2.0` | medium | `devops_agent` |
| U7 | `requirements.txt` | modify: redis `8.2.1` (`fix(deps)`), con su prueba en `backend/apps/core/tests.py` en el mismo commit | low | `implementer_agent` |
| U8 | `requirements-dev.txt` | modify: pytest `9.2.0` | low | `devops_agent` |
| U9 | `Dockerfile` | modify: Python 3.14 y rutas de D4 | medium | `devops_agent` |
| U10 | `.python-version` | modify: `3.14` | low | `devops_agent` |
| U11 | `.github/workflows/ci.yml` | modify: `sprint-id: "4"`, Python 3.14 en los dos jobs y job `image` de D6 | medium | `devops_agent` |
| U12 | `docker-compose.yml` | modify: ruta de la guía en el comentario | low | `devops_agent` |
| U13 | `docker-entrypoint.sh` | modify: ruta de la guía en el comentario | low | `devops_agent` |
| U14 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: `redis` viene incluido, en el paso 4 y en la tabla de problemas; PostgreSQL 15 como mínimo | low | `doc_orchestrator` |
| U15 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Django 6.1.4 y 30 pruebas; hoy dice 6.0.11 y 21 | low | `doc_orchestrator` |
| U16 | `docs/0_SYSTEM_OVERVIEW.md` | modify: Django 6.1, 30 pruebas y el job `image` | low | `doc_orchestrator` |
| U17 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: cerrar `R-006` y `R-007`; actualizar `R-004`; añadir `R-008`, `R-009` y `R-010` | low | `doc_orchestrator` |
| U18 | `CHANGELOG.md` | modify: entradas bajo `[Unreleased]` con los SHA de U1 a U14 | low | `doc_orchestrator` |

**Orden**: aprobación → fases 4.1 a 4.3 → U1 a U8, con V1 a V5 tras cada unidad de U2 a U8 → U9 a U18 → QA y Tester → push y PR → V8 y V9 → cierre → merge.

**Orden de las fases**: la norma sitúa las fases 4.1 a 4.3 antes de la aprobación. Este plan las escribe después, igual que los Sprints 002 y 003. Aprobarlo acepta ese cambio de orden.

**Impacto en el grafo**: `python3 .agents/scripts/graph_query.py --root . --graph graphify-out/graph.json`, con `impact` y `dependents`, devuelve `[]` para `docker-compose.yml`, `docker-entrypoint.sh`, `ci.yml` y la guía. Sale con `2` para `requirements.txt`, `requirements-dev.txt` y `Dockerfile`: el grafo no los contiene. Los consumidores de `requirements.txt` son `Dockerfile`, `ci.yml` y `django-ci.yml`. El plan no consultó el resto de ficheros de la tabla.

**Entorno local**: el `venv` del repositorio usa Python 3.13. Después de U10 hay que recrearlo con Python 3.14. Lo hace el humano o lo autoriza de forma expresa, porque borra el `venv` actual.

**Push, PR y merge** piden autorización por separado. El MCP de GitHub no está autorizado en esta sesión.

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| redis | `8.2.1` | `django.core.cache.backends.redis.RedisCache` lo importa. La plantilla ya ofrece `REDIS_URL` y un servicio Redis que no funcionan sin él |
| typing_extensions | `4.16.0` | Dependencia transitiva de anyio `4.16.0`. pip la instala de todos modos; el pin fija la versión |

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| Prueba de D5 | Determinista: prueba de `pytest` | Paso `Run tests` de `.github/workflows/django-ci.yml` |
| Job `image` de D6 | Determinista: `docker build` y dos `docker run` | `.github/workflows/ci.yml`, en cada PR y en cada push a `main` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 18 | Filas de la tabla Work |
| Subagents dispatched | 0 hasta ahora; 2 previstos (QA y Tester) | Recuento al cierre |
| Prior session ratio | 3.8 (sesión `94bebd0e`, la anterior) | `python3 .agents/scripts/session_cost.py --from-anchor --json` |

---

## Tests

La base es una copia `git archive` de `main` con los pins actuales. La propuesta es otra copia con todos los pins del plan, en Python 3.13 y en Python 3.14. Cada copia tiene su entorno virtual temporal; el `venv` del repositorio no cambió.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Prueba de D5: `RedisCache('redis://localhost:6379/0', {})._cache` crea el cliente | **Yes** — es el defecto de `R-006` | Prototipo: `pytest -q` → exit 1, `ModuleNotFoundError: No module named 'redis'`. Con redis `8.2.1` → exit 0, 1 passed |
| Instalación del `Dockerfile` con gunicorn `27.0.1` | **Yes** — es el defecto de D1, que aparece al cambiar el pin | `pip install --dry-run` con los argumentos del `Dockerfile` → exit 0 con el pin actual; exit 1 con `27.0.1` |
| Suite actual, incluidas las pruebas de bloqueo `AxesLockoutTest` | **No** — regresión que proteger | `pytest -q` → exit 0, 29 passed |

---

## Verification

V1 a V5 usan las variables de `.github/workflows/django-ci.yml` y `config.toml.example` copiado a `config.toml`, sobre una copia temporal. `manage.py` se ejecuta desde `backend/`. «Propuesta» son las dos copias, en Python 3.13 y 3.14.

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| V1 `ruff check .` | exit 0 | Base y propuesta: exit 0 | No se provocó un fallo en esta planificación |
| V2 `pytest -q` | exit 0, 30 passed | Base y propuesta: exit 0, 29 passed. El prototipo de D5 pasó aparte | Prototipo de D5 sin `redis`: exit 1 |
| V3 `python manage.py check --fail-level WARNING` | exit 0 | Base y propuesta: exit 0 | No se provocó un fallo en esta planificación |
| V4 `python manage.py check --deploy --fail-level WARNING` | exit 0 | Base y propuesta: exit 0 | No se provocó un fallo en esta planificación |
| V5 `python manage.py makemigrations --check --dry-run` | exit 0, `No changes detected` | Base y propuesta: exit 0 | Medido en el Sprint 003: un modelo nuevo da exit 1 |
| V6 `git grep -n "docs/DEPLOYMENT.md" -- docker-compose.yml docker-entrypoint.sh` | exit 1, sin salida | Hoy: exit 0, 2 líneas | El propio árbol actual: 2 líneas |
| V7 `python3 .agents/scripts/docs_freshness_check.py . 4` | exit 0 | exit 0 antes de escribir este plan, con dos avisos | No se provocó un fallo de esta puerta |
| V8 CI del PR hacia `main` | Todos los jobs en `success`, incluido `image`; `Lint and tests (app)` en `skipped` | run at close: exige push y PR | n/a |
| V9 `docker compose --profile cache up --build` con `REDIS_URL` definida, y petición a `/health/` | HTTP 200 con base de datos y caché en `UP` | run at close: lo ejecuta el humano, porque Docker y el `.env` no están disponibles para el agente | n/a |

**Sin medir**: gunicorn `27.0.1` sirviendo peticiones, porque el sandbox no permite abrir puertos; solo pasó `gunicorn --check-config`. Tampoco la construcción de la imagen, un servidor Redis real, los estados intermedios entre U2 y U8, ni la combinación con `Django-Users-App`. V8 y V9 cubren los cuatro primeros casos salvo los estados intermedios, que cubre V1 a V5 tras cada unidad; V8 cubre también el último.

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | Redis incluido y versión mínima de PostgreSQL |
| `docs/walkthroughs/CORE_WALKTHROUGH.md` | Versión de Django y número de pruebas |
| `docs/0_SYSTEM_OVERVIEW.md` | Versión de Django, número de pruebas y job `image` |
| `docs/roadmaps/GLOBAL_ROADMAP.md` | Dos entradas cerradas, una actualizada y tres nuevas |
| `CHANGELOG.md` | Entradas de U1 a U14, con el requisito de PostgreSQL 15 |
| `docs/sprints/004-backend-core/` | Asignaciones, `task_scope.md`, `SPRINT_LOG.md` y `PHASE_REGISTER.md` |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| Python 3.15 | D3. `R-008`, creado por U17. Dependabot volverá a proponerlo |
| Migrar `EMAIL_*` a `MAILERS` | Cambia la configuración de los proyectos derivados. `R-009`, creado por U17 |
| `pythonjsonlogger.jsonlogger` en `settings.py`, obsoleto en favor de `pythonjsonlogger.json` | Funciona con un aviso, antes y después del sprint. `R-010`, creado por U17 |
| Sustituto de sqlparse | Django `6.1.4` todavía exige `sqlparse>=0.5.0`. U17 lo anota en `R-004` |
| Activar los niveles de bloqueo o `Retry-After` de axes 9 | Función nueva; la política de bloqueo no cambia en este sprint |

---

## Abort criterion

1. V1 a V5 dan un resultado distinto del esperado tras una unidad de U2 a U8: se revierte esa unidad y el sprint sigue sin ella. Si es U5, U1 se mantiene.
2. `AxesLockoutTest` falla tras U4 o en la CI: se revierte U4. No se modifica la prueba para que pase.
3. El job `image` o V9 falla con Python 3.14: se revierten U9 y U10, y el cambio a 3.14 de U11.
4. OSV devuelve un aviso para una versión del plan antes del merge: se detiene el sprint, se revisa la versión y se vuelve a pedir aprobación.

---

## Amendment 1 — 2026-12-30

Tester rechazó Python 3.14 (hallazgo T1 en `SPRINT_LOG.md`): las respuestas de error que escribe gunicorn salen mal formadas. El humano decidió volver a Python 3.13.

| Parte del plan | Queda así |
| :--- | :--- |
| D3, U9, U10 y U11 | Python `3.13` en la imagen, `.python-version` y la CI. Se mantienen las rutas de D4 y el job de D6 |
| D7 | Sin efecto: `ci.yml` usa el valor por defecto, `3.13` |
| Entorno local | No hay que recrear el `venv` por la versión de Python; sí hay que instalar los pins nuevos |
| `R-008` | Registra el fallo de Python 3.14 y la comprobación previa a cualquier cambio de versión |

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal, en el chat de la sesión |
| **Date** | 2026-12-30 |
| **Plan commit at approval** | `afbfafa` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
