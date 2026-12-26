# Sprint Log: #003 — Backend / Core
**Sprint ID**: 003
**Branch**: `ai-sprint/003`
**Opened in the anchor**: 2026-12-26
**Status**: `OPEN`

---

`IMPLEMENTATION_PLAN.md` holds the decisions and `task_scope.md` the unit status.

## Phase order

Phases 4.1 to 4.3 were written after the approval and before U1. The approved plan declares that order.

## Checks

Each dependency commit was exported with `git archive` and installed in its own virtual environment.

| Check | `59a83c6` (U2) | `cded477` (U3) | `70bd4b8` (U4) |
| :--- | :--- | :--- | :--- |
| V1 `ruff check .` | exit 0 | exit 0 | exit 0 |
| V2 `pytest -q` | exit 0, 21 passed | exit 0, 21 passed | exit 0, 21 passed |
| V3 `manage.py check --fail-level WARNING` | exit 0 | exit 0 | exit 0 |
| V4 `manage.py check --deploy --fail-level WARNING` | exit 0 | exit 0 | exit 0 |
| V5 `makemigrations --check --dry-run` | exit 0 | exit 0 | exit 0 |

| Check | Result on 2026-12-26 |
| :--- | :--- |
| Test of U1 without the package | exit 1, `['apps.core'] != []` |
| `check_fix_reproduces.py --range 8c138c5..HEAD` | exit 0, 1 fix commit, 0 violations |
| `check_remediation_chain.py --range 8c138c5..HEAD` | exit 0, 0 chains |
| V6 `docs_freshness_check.py . 3` | exit 0 |
| V7 and V8 | not measured: they need the pull request and the merge |

## Gate findings

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA | 1 | REJECTED | charter | S1 | Q1 (S1): the U1 test accepted a `migrations/` directory without `__init__.py`. Q2 (S2): a guide check could not return `200` as written. Q3 (S2): guide and contract disagreed on the probe type. Q4 (S3): two audit stamps still name Sprint 002, to update at closeout. |
| QA | 2 | RECORD | testifying | S2 | Q1 to Q3 resolved. R2-1 (S2): two docstrings still said liveness, fixed in `634d191` and `cd993a7`. R2-2 (S3): changelog SHA, fixed in `bba145f`. |
| Tester | 1 | APPROVED | none | none | At `ee18dab`: 21 passed, against 20 at base; the guard fails in the three missing-package cases; `makemigrations --check` with a new model exits 1, against 0 at base; `config.toml.example` loads identically with envtoml 0.4.0 and 0.5.0. |

## Remediation notes

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA | 1 | `pytest -q` at `6ddc743` | 0 |
| QA | 1 | `pytest -q` with `migrations/` but no `__init__.py` | 1 |
| QA | 1 | `pytest -q` with no `migrations/` directory | 1 |
| QA | 1 | `ruff check .` | 0 |
| QA | 1 | `manage.py check --fail-level WARNING` | 0 |
| QA | 1 | `manage.py check --deploy --fail-level WARNING` | 0 |
| QA | 1 | `manage.py makemigrations --check --dry-run` | 0 |

Both exits of `1` are the expected result: the guard fires. For Q2, `/admin/login/` with both headers and `TRUST_PROXY_SSL_HEADER=true` returned `200` with the Django test client.

## Open items

| Item | Detail |
| :--- | :--- |
| U6, `sprint-id` in `ci.yml` | Resolved in `be634b0` and `8b89f8d`. The secret scan had rejected the file because of a literal test key; the integration job now generates the key at run time, as the human decided. Committed after the QA and Tester rounds. The job's own `run` steps, executed locally against `Django-Users-App` `a37cd5d` with the new pins, exit 0 with 80 passed. GitHub has not run them. |
| `name` in `config.toml.example`, line 13 | It reads `"{$PROJECT_NAME}"`, so it loads with literal braces when the variable is set and as an empty table when it is not. It predates this sprint and the Tester found no reader in `backend/`. |
| Subagents dispatched | 3: QA twice and Tester once. The plan estimated 2. |
