# Sprint Log: #003 — Backend / Core
**Sprint ID**: 003
**Branch**: `ai-sprint/003`
**Opened in the anchor**: 2026-12-26
**Status**: `CLOSED`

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
| V7, pull request 31 CI at `0c23caa` | every job `success`; `Lint and tests (app)` skipped as expected |
| V8 | not measured: it needs the merge into `main` |

## Gate findings

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA | 1 | REJECTED | charter | S1 | Q1 (S1): the U1 test accepted a `migrations/` directory without `__init__.py`. Q2 (S2): a guide check could not return `200` as written. Q3 (S2): guide and contract disagreed on the probe type. Q4 (S3): two audit stamps still name Sprint 002, to update at closeout. |
| QA | 2 | RECORD | testifying | S2 | Q1 to Q3 resolved. R2-1 (S2): two docstrings still said liveness, fixed in `634d191` and `cd993a7`. R2-2 (S3): changelog SHA, fixed in `bba145f`. |
| Tester | 1 | APPROVED | none | none | At `ee18dab`: 21 passed, against 20 at base; the guard fails in the three missing-package cases; `makemigrations --check` with a new model exits 1, against 0 at base; `config.toml.example` loads identically with envtoml 0.4.0 and 0.5.0. |
| QA | 3 | RECORD | testifying | S2 | Commits `ee18dab..0c23caa`: the `ci.yml` change is correct. R3-1 (S2): an edge case in how a configured value is loaded, older than this sprint, reproduced by the main session; the human sent it to hotfix `H-003` after the merge. R3-2 and R3-3 (S3): two stale lines of this log, corrected. |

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
| U6, `sprint-id` in `ci.yml` | Resolved in `be634b0` and `8b89f8d`. The secret scan had rejected the file because of a literal test key; the integration job now generates the key at run time, as the human decided. Committed after the QA and Tester rounds. The job's own `run` steps, executed locally against `Django-Users-App` `a37cd5d` with the new pins, exit 0 with 80 passed. The GitHub job is `success` at `0c23caa`. |
| `name` in `config.toml.example`, line 13 | It reads `"{$PROJECT_NAME}"`, so it loads with literal braces when the variable is set and as an empty table when it is not. It predates this sprint and the Tester found no reader in `backend/`. |
| Subagents dispatched | 4: QA three times and Tester once. The plan estimated 2. |
| `check_graph_usage.py` | Exit 2 with `guard: registered`. It counts a tree search at 08:14:44Z that the graph-first hook blocked, so the search never ran; the next call queried the graph. The protocol stops the close on this result; the human accepted an exception on 2026-12-26. Drafted as `H-GRAPH-3`. |

## Abort criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `pytest -q` | 0 | Not triggered: V1 to V5 gave the expected results after U2, U3 and U4 |
| 2 | `curl -sS https://api.github.com/repos/GstMirabal/Django-Pro-Template/commits/0c23caa/check-runs` | 0 | Not triggered: the `Django-Users-App` integration job is `success` |
| 3 | `curl -fsS https://api.osv.dev/v1/query` | 0 | Not triggered: no advisory on the five versions, repeated at close |

## Plan results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | Guard without the `migrations/` package | Fixed: exit 1 without the package, exit 0 with it |
| Tests | 2 | `pytest -q` | exit 0, 21 passed |
| Tests | 3 | `manage.py check --deploy --fail-level WARNING` | exit 0 |
| Verification | 1 | V1 `ruff check .` | exit 0 |
| Verification | 2 | V2 `pytest -q` | exit 0, 21 passed |
| Verification | 3 | V3 `manage.py check` | exit 0 |
| Verification | 4 | V4 `manage.py check --deploy` | exit 0 |
| Verification | 5 | V5 `makemigrations --check` | exit 0; it now covers `apps.core` |
| Verification | 6 | V6 `docs_freshness_check.py . 3` | exit 0 |
| Verification | 7 | V7 pull request CI | `success` at `0c23caa` |
| Verification | 8 | V8 Dependabot after the merge | Not measured at close: it needs the merge |

## 🏁 Sprint Progression

- [x] **Phases 1 to 7**: see `PHASE_REGISTER.md`.
- [x] **Phase 8 (Sprint Closeout)**
    - `[x]` `host_term_scan`: exit 0, `ok`.
    - `[x]` `check_readme_counts.py`, `submodule_purity.py`, `submodule_purity.py --ignored`, `branch_sovereignty.py audit`, `upstream_outbox.py aged` and `session_probe.py --force-platform`: exit 0.
    - `[x]` `unit_cost.py`: exit 0; 308230 fresh tokens attributed, U6 unattributed.
    - `[x]` `CONTRIBUTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md` exist and stay valid. `NOTICE.md`: not applicable, no vendored third-party content.
    - `[x]` `model_ledger_regen`: not run; its target writes inside the submodule.
    - `[x]` `rules_optimization`: not run; no governance rule changed.
    - `[x]` `noise_purge`: `backend/templates/` and `backend/mediafiles/` are empty, untracked and named by the settings; kept.
    - `[x]` Knowledge routing, confirmed by the human on 2026-12-26: `H-GRAPH-3` and `H-STATE-1` are `nucleus`, drafted in `docs/audits/UPSTREAM_OUTBOX.json` and not yet signed as genericized; the five `raw_errors.json` entries are `discard`.
    - `[x]` `memory_wipe`: `memory/telemetry/raw_errors.json` deleted after that confirmation.
    - `[x]` Seal: version `0.2.1`, chosen by the human.
