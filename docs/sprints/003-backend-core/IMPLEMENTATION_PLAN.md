# Implementation Plan: Sprint 003 — Mantenimiento de CI, Dependabot, guía de despliegue y dependencias

**Canonical path**: `docs/sprints/003-backend-core/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/003` · **Base**: `main` at `8c138c5`
**Status**: `EXECUTING`

---

## Context

El sprint cierra tres entradas abiertas de `docs/roadmaps/GLOBAL_ROADMAP.md` y cinco actualizaciones de Dependabot aplazadas en el Sprint 002. Ninguna corrige un aviso de seguridad.

| Origen | Problema medido el 2026-12-26 | Terminado cuando |
| :--- | :--- | :--- |
| `R-005` | Con un modelo nuevo en `apps.core`, `makemigrations --check --dry-run` sale con `0`: la app no tiene paquete `migrations/`. Con el paquete sale con `1` | El paquete existe y una prueba falla si una app local no lo tiene |
| `F-008` | `.github/dependabot.yml` no declara `groups` ni `open-pull-requests-limit`: abre un PR por paquete | Las actualizaciones menores y de parche llegan en un PR por ecosistema |
| `R-001` | `CORE_DEPLOYMENT_GUIDE.md` no menciona `/health/`, `CACHES` ni `REDIS_URL` | La guía explica cómo sondear `/health/` y cuándo hace falta Redis |
| PR 21, 23, 24, 25 y 26 | Cinco pins desactualizados | Los cinco pins están en la versión de D4 |

### Versiones

Fuente: PyPI para versión y fecha; `https://api.osv.dev/v1/query` para avisos. Control positivo de la consulta a OSV: `django` `6.0.7` devuelve 21 identificadores.

| Paquete | Pin actual | Propone Dependabot | Pin del plan | Avisos en OSV |
| :--- | :--- | :--- | :--- | :--- |
| envtoml | `0.4.0` | `0.5.0` (PR 24) | `0.5.0` | 0 |
| cffi | `2.1.0` | `2.1.1` (PR 25) | `2.1.1` | 0 |
| packaging | `26.2` | `26.3` (PR 23) | `26.4`, del 2026-11-23 | 0 |
| ruff (desarrollo) | `0.15.8` | `0.16.1` (PR 21) | `0.17.8`, del 2026-12-17 | 0 |
| pytest-django (desarrollo) | `4.10.0` | `4.13.0` (PR 26) | `4.14.0`, del 2026-08-10 | 0 |

### Hallazgos para la guía de despliegue

Medidos con el cliente de pruebas de Django, `DEBUG=false` y `ALLOWED_HOSTS=localhost,127.0.0.1`.

| Petición a `/health/` | Respuesta |
| :--- | :--- |
| HTTP, `Host` permitido | `301` a `https://`. La sonda no llega a comprobar nada |
| `Host` fuera de `ALLOWED_HOSTS`, por ejemplo la IP de un pod | `400` |
| `X-Forwarded-Proto: https` con `TRUST_PROXY_SSL_HEADER=true` y `Host` permitido | Ejecuta la comprobación: `503` en la medición, porque no había base de datos |

Además, **`REDIS_URL` no funciona solo con definirla**: el paquete `redis` no está en `requirements.txt`, y el primer uso de la caché lanza `ModuleNotFoundError: No module named 'redis'`. La guía lo documenta y el roadmap lo registra como `R-006`.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Crear `backend/apps/core/migrations/__init__.py` vacío | Generar una migración inicial: `apps.core` no tiene modelos | `test -f backend/apps/core/migrations/__init__.py` → exit 0 |
| D2 | Añadir a `backend/apps/core/tests.py` una prueba que falla si una app situada en `backend/apps/` no tiene paquete `migrations/`. Cubre las apps futuras de un proyecto creado desde la plantilla | Pasar etiquetas de app a `makemigrations` en `django-ci.yml`: también detecta el caso (exit `1`), pero cambia al instante la CI de los repositorios que llaman a ese workflow desde `main` | `pytest -q -k migrations_package` → exit 0 |
| D3 | En `dependabot.yml`, un grupo por ecosistema para `minor` y `patch`, y `open-pull-requests-limit: 5`. Las versiones mayores siguen llegando en PR separados | Agrupar también las mayores: un salto incompatible bloquearía el grupo entero | `grep -c "open-pull-requests-limit: 5" .github/dependabot.yml` → exit 0, `3` |
| D4 | Usar la última versión de los cinco paquetes, que ya se probó en conjunto | Fusionar los cinco PR: tres proponen versiones ya superadas y Dependabot abriría otros | `grep -x "envtoml==0.5.0" requirements.txt` → exit 0 |
| D5 | envtoml en su propio commit: lee `config.toml` en cada arranque y así se puede revertir solo | Un commit para los tres pins de `requirements.txt`: un fallo de arranque obligaría a revertir los tres | `git log --oneline 8c138c5..HEAD -- requirements.txt` → exit 0, 2 commits |
| D6 | Documentar la falta del cliente `redis` y registrarla como `R-006`, sin añadir el paquete | Añadirlo ahora: es una dependencia nueva que no estaba en el alcance aprobado | `grep "R-006" docs/roadmaps/GLOBAL_ROADMAP.md` → exit 0 |

---

## Work

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| U1 | `backend/apps/core/migrations/__init__.py` | create: paquete vacío (`fix(core)`), con su prueba en `backend/apps/core/tests.py` en el mismo commit | low | `implementer_agent` |
| U2 | `requirements.txt` | modify: envtoml `0.5.0` | medium | `devops_agent` |
| U3 | `requirements.txt` | modify: cffi `2.1.1` y packaging `26.4` | low | `devops_agent` |
| U4 | `requirements-dev.txt` | modify: ruff `0.17.8` y pytest-django `4.14.0` | low | `devops_agent` |
| U5 | `.github/dependabot.yml` | modify: grupos y límite de D3 en `pip`, `github-actions` y `docker` | low | `devops_agent` |
| U6 | `.github/workflows/ci.yml` | modify: `sprint-id` de `"2"` a `"3"` | low | `devops_agent` |
| U7 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: sondas de `/health/`, elección de caché, instalación del cliente `redis` y dos filas de solución de problemas | low | `doc_orchestrator` |
| U8 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: 21 pruebas; hoy dice 20 | low | `doc_orchestrator` |
| U9 | `docs/0_SYSTEM_OVERVIEW.md` | modify: 21 pruebas; hoy dice 20 | low | `doc_orchestrator` |
| U10 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: cerrar `R-005`, `F-008` y `R-001`; añadir `R-006` y `R-007` | low | `doc_orchestrator` |
| U11 | `CHANGELOG.md` | modify: entradas bajo `[Unreleased]` con los SHA de U1 a U7 | low | `doc_orchestrator` |

**Orden**: aprobación → fases 4.1 a 4.3 → U1 → U2 → U3 → U4 → V1 a V6 → U5 a U11 → QA y Tester → push y PR → V7 → cierre y sello → merge → V8.

**Orden de las fases**: la norma sitúa las fases 4.1 a 4.3 (`agent_assignment.md`, `skill_assignment.md` y `task_scope.md`) antes de la aprobación. Este plan las escribe después, igual que el Sprint 002. Aprobarlo acepta ese cambio de orden.

**Impacto en el grafo**: `python3 .agents/scripts/graph_query.py --root . --graph graphify-out/graph.json`, con `impact` y `dependents`, devuelve `[]` (sin dependientes) para `dependabot.yml`, `ci.yml`, `CORE_DEPLOYMENT_GUIDE.md` y `tests.py`. Para `requirements.txt` y `requirements-dev.txt` sale con `2`: el grafo no los contiene. Sus consumidores conocidos son `Dockerfile`, solo del primero, y `django-ci.yml`, de los dos.

**Push, PR y merge** piden autorización por separado. El MCP de GitHub no está autorizado en esta sesión.

---

## Dependencies

None. El sprint cambia la versión de cinco paquetes existentes y no añade ninguno.

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| Prueba de D2 | Determinista: prueba de `pytest` | Paso `Run tests` de `.github/workflows/django-ci.yml` |
| Agrupación de D3 | Determinista: configuración de Dependabot | Programación semanal de Dependabot |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 11 | Filas de la tabla Work |
| Subagents dispatched | 0 hasta ahora; 2 previstos (QA y Tester) | Recuento al cierre |
| Prior session ratio | 2.7 (medido durante la planificación) | `python3 .agents/scripts/session_cost.py --from-anchor --json` |

---

## Tests

La base es una copia `git archive` de `8c138c5` con los pins actuales. La propuesta es otra copia con los cinco pins de D4. Cada una tiene su entorno virtual temporal; el `venv` del repositorio no cambió.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Prueba de D2 sin el paquete `migrations/` | **Yes** — es el defecto de `R-005` | Prototipo de la prueba, en la copia con los pins propuestos: `pytest -q` → exit 1, `['apps.core'] != []`, 20 passed. Con el paquete → exit 0, 21 passed |
| Suite actual | **No** — regresión que proteger | `pytest -q` → exit 0, 20 passed |
| Arranque de producción | **No** — regresión que proteger | `manage.py check --deploy --fail-level WARNING` → exit 0 |

---

## Verification

V1 a V5 usan las variables de `.github/workflows/django-ci.yml` y `config.toml.example` copiado a `config.toml`, sobre una copia temporal. `manage.py` se ejecuta desde `backend/`.

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| V1 `ruff check .` | exit 0 | Base: exit 0. Propuesta: exit 0 | Prototipo con una línea de más de 88 caracteres: exit 1 con ruff `0.15.8` y con `0.17.8` |
| V2 `pytest -q` | exit 0, 21 passed | Base: exit 0, 20 passed. Propuesta con U1: exit 0, 21 passed | Sin el paquete `migrations/`: exit 1 |
| V3 `python manage.py check --fail-level WARNING` | exit 0 | Base: exit 0. Propuesta: exit 0 | El de V4, que usa el mismo cargador de configuración |
| V4 `python manage.py check --deploy --fail-level WARNING` | exit 0 | Base: exit 0. Propuesta: exit 0 | Sin `EMAIL_USE_TLS`: exit 1, en la base y en la propuesta |
| V5 `python manage.py makemigrations --check --dry-run` | exit 0, `No changes detected` | Base: exit 0. Propuesta con U1: exit 0 | Con un modelo nuevo y el paquete: exit 1 |
| V6 `python3 .agents/scripts/docs_freshness_check.py . 3` | exit 0 | exit 0 antes de escribir este plan, con dos avisos | No se provocó un fallo de esta puerta |
| V7 CI del PR hacia `main` | Todos los jobs en `success`; `Lint and tests (app)` en `skipped` | run at close: exige push y PR | n/a |
| V8 Dependabot tras el merge | GitHub acepta `dependabot.yml` sin error; PR 21, 23, 24, 25 y 26 cerrados | run at close: GitHub valida ese fichero en `main` | n/a |

**Sin medir**: la combinación de estas versiones con `Django-Users-App`, que cubre V7, y la construcción de la imagen Docker, que ningún job de CI ejecuta.

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | `/health/`, `CACHES`, `REDIS_URL` y cliente `redis` |
| `docs/walkthroughs/CORE_WALKTHROUGH.md` | Número de pruebas |
| `docs/0_SYSTEM_OVERVIEW.md` | Número de pruebas |
| `docs/roadmaps/GLOBAL_ROADMAP.md` | Tres entradas cerradas y dos nuevas |
| `CHANGELOG.md` | Entradas de U1 a U7 |
| `docs/sprints/003-backend-core/` | Asignaciones, `task_scope.md`, `SPRINT_LOG.md` y `PHASE_REGISTER.md` |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| Django 6.1 | Cambio de rama. Requiere su propio plan |
| Sustituto de sqlparse | Depende de Django. Sigue abierto como `R-004` |
| Añadir el paquete `redis` | Dependencia nueva. `R-006`, creado por U10 |
| `docker-compose.yml` y `docker-entrypoint.sh` citan `docs/DEPLOYMENT.md`, que ya no existe | Solo son comentarios. `R-007`, creado por U10 |
| Control de migraciones en el workflow reutilizable | Afecta a otros repositorios. Alternativa descartada en D2 |
| Tag `v0.2.0`, ausente en local y en el remoto | Pertenece al despliegue del Sprint 002. Lo decide el humano |
| `current_sprint.slug` conserva el valor del Sprint 001 | La norma prohíbe editar `current_sprint` a mano y `open-sprint` no lo actualiza. Candidato a hallazgo para el framework en el cierre |

---

## Abort criterion

1. V1 a V5 dan un resultado distinto del esperado tras U2, U3 o U4: se revierte esa unidad y el sprint sigue sin ella.
2. La CI del PR falla por incompatibilidad entre `Django-Users-App` y una versión de D4: se detiene el sprint y se revierte la unidad que la introduce.
3. OSV devuelve un aviso para una versión de D4 antes del merge: se detiene el sprint, se revisa la versión y se vuelve a pedir aprobación.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal, en el chat de la sesión |
| **Date** | 2026-12-26 |
| **Plan commit at approval** | `6ead984` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
