# Implementation Plan: Sprint 002 — Dependencias con avisos de seguridad

**Canonical path**: `docs/sprints/002-backend-core/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/002` · **Base**: `ai-sprint/002` at `deefcde`
**Status**: `APPROVED`

---

## Context

El 2026-12-26 los pins de `requirements.txt` están afectados por **26 avisos de seguridad**, 2 de ellos críticos. El sprint termina cuando `main` contiene versiones con 0 avisos y GitHub marca las alertas como `fixed`.

| Paquete | Pin actual | Avisos | Más grave | Pin propuesto | Avisos con el pin propuesto |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Django | `6.0.7` | 18 | crítico: `GHSA-c7wh-8726-4mmj`, inyección SQL en `range` e `in`, corregido en `6.0.11` | `6.0.11` | 0 |
| sqlparse | `0.5.5` | 7 | alto: cuatro avisos; el último se corrige en `0.6.1` | `0.6.1` | 0 |
| certifi | `2026.7.22` | 1 | crítico: `GHSA-6q48-6c7w-9gw2`, CA raíz emSign, corregido en `2026.10.18` | `2026.10.19` | 0 |

Los demás pins de `requirements.txt` y `requirements-dev.txt` tienen 0 avisos. Los tres pins afectados viven solo en `requirements.txt` (líneas 5, 8 y 25). `Dockerfile` y los workflows instalan desde ese fichero.

**Origen de las cifras.** Comando `C1`, contra la base pública de avisos de GitHub:

```bash
for p in Django@6.0.7 sqlparse@0.5.5 certifi@2026.7.22; do echo "$p"; curl -sS "https://api.github.com/advisories?ecosystem=pip&per_page=100&affects=$p" | grep -c '"ghsa_id"'; done
```

Las cifras se obtuvieron con un script que hace esas mismas consultas para todos los pins. La forma `curl` anterior no se ejecutó con éxito: la API pública agotó su cuota de peticiones.

**Corrección posterior a la aprobación (2026-12-26).** `C1` no sirve como puerta: con la cuota agotada imprime `0`, igual que cuando no hay avisos. La sustituye `C2`, que consulta OSV y termina con error si la petición falla. Resultado: 0 avisos en las tres versiones propuestas; con los pins actuales devuelve 21, 11 y 2 identificadores (OSV incluye alias `PYSEC`).

```bash
for p in django:6.0.11 sqlparse:0.6.1 certifi:2026.10.19; do echo "$p"; curl -fsS https://api.osv.dev/v1/query -d "{\"version\":\"${p#*:}\",\"package\":{\"name\":\"${p%:*}\",\"ecosystem\":\"PyPI\"}}" || exit 1; done
```

Sin avisos, cada consulta devuelve `{}`.

**Límite de esta medición.** Las alertas de Dependabot del repositorio no se pudieron leer: `gh` no tiene credenciales en el sandbox, el servidor MCP `github` no conecta, y `mcp__agents-broker` responde por otro repositorio (`Token-Optimized-Agent-Pipeline`). El total público, 26 con 2 críticos, coincide con el recuento de alertas que registró la sesión anterior. El cierre se confirma en la pestaña de Dependabot tras el merge (fila V8).

### Cambios de comportamiento revisados

Fuentes: notas de versión de Django 6.0.8, 6.0.9, 6.0.10 y 6.0.11, y el changelog de sqlparse 0.6.0 y 0.6.1.

| Cambio | ¿Afecta a `backend/`? |
| :--- | :--- |
| Consultas espaciales, `RasterField`, `SpatialReference` (6.0.8 a 6.0.11, incompatibles) | No: el proyecto no usa `django.contrib.gis` |
| `range` exige exactamente dos valores (6.0.11) | No: no hay consultas `__range` |
| Claves de caché y `build_absolute_uri()` (6.0.10, 6.0.11): conviene vaciar cachés | No: no hay middleware de caché ni `cache_page`. Un proyecto derivado que los use debe vaciar su caché |
| `parse_header_parameters()` usa `email.message` (6.0.9) | No: `backend/` no la llama |
| Enlaces de `URLField`, filtros y hashes en el admin (6.0.8, 6.0.10, 6.0.11) | Beneficia al admin instalado; no hay modelos propios |
| sqlparse 0.6.0 exige Python 3.10 o posterior | No: CI usa 3.13 |
| **sqlparse 0.6.1 es la última versión: el proyecto termina su mantenimiento, sin más correcciones de seguridad** | Riesgo futuro: Django 6.0 y 6.1 dependen de sqlparse. Ver D4 |

La ausencia de esas API en `backend/` se midió con `git grep -nwE` sobre los nombres citados: exit `1`, sin resultados. El mismo comando con `health_check` sí devuelve resultados.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Subir los tres pins a mano en un solo commit de `requirements.txt` | Fusionar los PR 27, 28 y 29: dejarían 17 avisos abiertos (15 de Django 6.0.8 y 2 de sqlparse 0.6.0) | `git diff --stat deefcde -- requirements.txt` → exit 0 |
| D2 | Django `6.0.11`, la última versión de la rama 6.0 | Django `6.1.4`: cambia de rama y no hace falta para cerrar los avisos | `grep -x "Django==6.0.11" requirements.txt` → exit 0 |
| D3 | certifi `2026.10.19`, la versión que ya propone el PR 29 | `2026.11.20`: más reciente, pero no cierra ningún aviso adicional; Dependabot la propondrá | `grep -x "certifi==2026.10.19" requirements.txt` → exit 0 |
| D4 | sqlparse `0.6.1`, y registrar el fin de su mantenimiento como `R-004` en `GLOBAL_ROADMAP.md` | Sustituir sqlparse: es dependencia obligatoria de Django; la solución depende de Django | `grep -x "sqlparse==0.6.1" requirements.txt` → exit 0 |
| D5 | Aplazar los PR 21, 23, 24, 25 y 26 | Incluirlos: no cierran ningún aviso, y un fallo no se podría atribuir a una actualización concreta | `git diff --stat deefcde -- requirements-dev.txt` → exit 0 |

### Pull requests de Dependabot

| PR | Cambio | Decisión |
| :--- | :--- | :--- |
| 27 | sqlparse a 0.6.0 | No fusionar. Queda superado por `0.6.1` |
| 28 | Django a 6.0.8 | No fusionar. Queda superado por `6.0.11` |
| 29 | certifi a 2026.10.19 | No fusionar. Este sprint aplica la misma versión |
| 21 | ruff 0.15.8 a 0.16.1 (desarrollo) | Aplazar: una versión menor de ruff puede cambiar reglas |
| 23, 25 | packaging a 26.3, cffi a 2.1.1 | Aplazar: riesgo bajo; candidatos al siguiente lote |
| 24 | envtoml 0.4.0 a 0.5.0 | Aplazar: lee `config.toml` en el arranque; merece revisión propia |
| 26 | pytest-django 4.10.0 a 4.13.0 (desarrollo) | Aplazar: riesgo bajo; candidato al siguiente lote |

Dependabot suele cerrar solo los PR superados cuando `main` ya contiene la versión. Si 27, 28 o 29 siguen abiertos después del merge, se pide permiso para cerrarlos. La CI de 21, 23, 24, 25 y 26 está en verde sobre su propia base; la de 27, 28 y 29 no se consultó.

---

## Work

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| U1 | `requirements.txt` | modify: los tres pins (`chore(deps)`) | medium | `devops_agent` |
| U2 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Django `6.0.11` y 20 pruebas; hoy dice `6.0.7` y 19 | low | `doc_orchestrator` |
| U3 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: añadir `R-004` (D4) y `R-005` (control de migraciones, ver Out of scope) | low | `doc_orchestrator` |
| U4 | `CHANGELOG.md` | modify: entrada bajo `[Unreleased]` con el SHA de U1 | low | `doc_orchestrator` |

**Orden**: asignaciones y `task_scope.md` (fases 4.1 a 4.3) → U1 → V1 a V6 → U2 → U3 → U4 → QA y Tester → push y PR → V7 → OK humano → merge → V8.

**Corrección (2026-12-26)**: el protocolo de despliegue exige cerrar y sellar el sprint antes del merge. El orden final es V7 → cierre → sello → push → merge → V8.

Las fases 4.1 a 4.3 no se han ejecutado: `agent_assignment.md` y `skill_assignment.md` no existen, y `task_scope.md` no incluye estas unidades. Se escriben tras la aprobación y antes de U1. La norma las sitúa antes de la fase 5; aprobar este plan acepta ese cambio de orden.

**Impacto en el grafo**: `graph_query.py impact requirements.txt` y `dependents requirements.txt` devuelven exit `2` (no hay grafo construido). Los consumidores se localizaron con `git grep`: `Dockerfile`, `ci.yml` y `django-ci.yml`.

**Ruta de push y PR**: no se usa `mcp__agents-broker`, porque apunta a otro repositorio. Si el sandbox impide el push, se prepara el comando para que lo ejecute el humano. Push, PR y merge piden autorización por separado.

---

## Dependencies

None. El sprint no añade paquetes; cambia la versión de tres existentes.

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| None | n/a: el sprint no añade mecanismos recurrentes | n/a |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 4 | Filas de la tabla Work |
| Subagents dispatched | 0 hasta ahora; 2 previstos (QA y Tester) | Recuento al cierre |
| Prior session ratio | 1.8 (sesión actual, durante la planificación) | `python3 .agents/scripts/session_cost.py --from-anchor --json` |

---

## Tests

La base se midió en una copia `git archive` de `deefcde` con los pins actuales. La propuesta se midió en otra copia con un entorno virtual temporal y los tres pins nuevos. El repositorio y su `venv` no cambiaron.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Avisos sobre los tres pins (`C1`) | **Yes** — es el defecto | `C1` → 18, 7 y 1 avisos |
| Suite `pytest -q` | **No** — regresión que proteger | `pytest -q` → exit 0, 20 passed |
| Arranque de producción | **No** — regresión que proteger | `manage.py check --deploy --fail-level WARNING` → exit 0 |

---

## Verification

V1 a V5 usan las variables de `.github/workflows/django-ci.yml` y `config.toml.example` copiado a `config.toml`. Dentro del sandbox se ejecutan sobre una copia `git archive`; `manage.py` se ejecuta desde `backend/`.

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| V1 `ruff check .` | exit 0 | Base: exit 0. Propuesta: exit 0 | Con un `import os` sin usar: exit 1 |
| V2 `pytest -q` | exit 0, 20 passed | Base: exit 0, 20 passed. Propuesta: exit 0, 20 passed | No se provocó un fallo en esta suite |
| V3 `python manage.py check --fail-level WARNING` | exit 0 | Base: exit 0. Propuesta: exit 0 | El de V4, que ejecuta el mismo cargador de configuración |
| V4 `python manage.py check --deploy --fail-level WARNING` | exit 0 | Base: exit 0. Propuesta: exit 0 | Con `TRUST_PROXY_SSL_HEADER=maybe`: exit 1 |
| V5 `python manage.py makemigrations --check --dry-run` | exit 0, `No changes detected` | Base: exit 0. Propuesta: exit 0 | Con un modelo nuevo y el paquete `migrations/`: exit 1. **Sin ese paquete, como hoy en `apps.core`: exit 0, no lo detecta** (`R-005`) |
| V6 `python3 .agents/scripts/docs_freshness_check.py . 2` | exit 0 | exit 0, con avisos por este plan y las dos asignaciones ausentes | No se provocó un fallo de esta puerta |
| `C1` con `Django@6.0.11`, `sqlparse@0.6.1` y `certifi@2026.10.19` | 0 avisos en los tres | 0, 0 y 0 | `C1` con los pins actuales: 18, 7 y 1 |
| V7 CI del PR hacia `main` | Todos los jobs en `success`; `Lint and tests (app)` en `skipped` | run at close: exige push y PR; `ci.yml` no se ejecuta al subir solo la rama | n/a |
| V8 Alertas de Dependabot tras el merge | 0 alertas abiertas | run at close: exige el merge en `main` y acceso autenticado del humano | Hoy: 26 abiertas según la sesión anterior |

El job de integración instala después los requisitos de `Django-Users-App`. Su rango `Django>=5.2.16,<7.0` admite `6.0.11`. Esa combinación no se probó localmente: la cubre V7.

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/walkthroughs/CORE_WALKTHROUGH.md` | Versión de Django y número de pruebas |
| `docs/roadmaps/GLOBAL_ROADMAP.md` | Entradas `R-004` y `R-005` |
| `CHANGELOG.md` | Entrada de las tres actualizaciones |
| `docs/sprints/002-backend-core/` | Asignaciones, `task_scope.md`, `SPRINT_LOG.md` con los veredictos y `PHASE_REGISTER.md` al cierre |

`CONFIG_BLUEPRINT.md` y `CORE_BLUEPRINT.md` no citan versiones de estos paquetes y no cambian.

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| PR 21, 23, 24, 25 y 26 | No cierran avisos. Siguen abiertos para un lote de mantenimiento posterior |
| Django 6.1 | Cambio de rama. Requiere su propio plan |
| Sustituto de sqlparse | Depende de Django. `R-004` en `GLOBAL_ROADMAP.md` |
| `makemigrations --check` no ve modelos en `apps.core`, que no tiene paquete `migrations/` | Hueco previo de CI. `R-005` en `GLOBAL_ROADMAP.md` |
| Agrupar los PR de Dependabot | Ya registrado como `F-008` |
| `mcp__agents-broker` apunta a otro repositorio | Configuración de la máquina. Lo decide el humano |

---

## Abort criterion

Se detiene el sprint y se revierte U1 si ocurre cualquiera de estos casos:

1. V1 a V6 dan un resultado distinto del esperado y corregirlo exige cambiar código en `backend/`.
2. La CI del PR falla por incompatibilidad entre `Django-Users-App` y Django `6.0.11`.
3. `C1` devuelve un aviso nuevo para un pin propuesto. En ese caso se revisa la versión y se vuelve a pedir aprobación.

Numerados el 2026-12-26 al cerrar, para `check_plan_closure.py`; el texto no cambia.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal, en el chat de la sesión |
| **Date** | 2026-12-26 |
| **Plan commit at approval** | `7a66bdd` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
