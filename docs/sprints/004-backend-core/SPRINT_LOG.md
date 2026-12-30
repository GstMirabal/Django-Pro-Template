# Sprint Log: #004 — Backend / Core
**Sprint ID**: 004
**Branch**: `ai-sprint/004`
**Opened in the anchor**: 2026-12-30
**Status**: `CLOSED`

---

`IMPLEMENTATION_PLAN.md` holds the decisions and `task_scope.md` the unit status.

## Phase order

Phases 4.1 to 4.3 were written after the approval and before U1. The approved plan declares that order.

Amendment 1 of the plan and the remediation rows of `task_scope.md` were committed after the changes they describe. The human had decided on Python 3.13 before those changes.

## Checks

Each dependency commit was exported with `git archive` and installed in its own virtual environment. Python 3.13 unless stated.

| Commit | V1 `ruff check .` | V2 `pytest -q` | V3 `check` | V4 `check --deploy` | V5 `makemigrations --check` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `c4b7f00` (U2) | exit 0 | exit 0, 29 passed | exit 0 | exit 0 | exit 0 |
| `3106a2b` (U3) | exit 0 | exit 0, 29 passed | exit 0 | exit 0 | exit 0 |
| `4a484fc` (U4) | exit 0 | exit 0, 29 passed | exit 0 | exit 0 | exit 0 |
| `64a6201` (U5) | exit 0 | exit 0, 29 passed | exit 0 | exit 0 | exit 0 |
| `54546da` (U6) | exit 0 | exit 0, 29 passed | exit 0 | exit 0 | exit 0 |
| `353395d` (U7) | exit 0 | exit 0, 30 passed | exit 0 | exit 0 | exit 0 |
| `ad2c822` (U8) | exit 0 | exit 0, 30 passed | exit 0 | exit 0 | exit 0 |
| `ad2c822` (U8), Python 3.14 | exit 0 | exit 0, 30 passed | exit 0 | exit 0 | exit 0 |
| `9334a29` (after the return to 3.13) | exit 0 | exit 0, 30 passed | exit 0 | exit 0 | exit 0 |

| Check | Result on 2026-12-30 |
| :--- | :--- |
| Test of U7 at `54546da`, with that commit's dependencies | exit 1, `ModuleNotFoundError: No module named 'redis'` |
| Test of U7 at `353395d`, with that commit's dependencies | exit 0, 1 passed |
| `check_fix_reproduces.py --range 55a4277..HEAD` | exit 0, but it judged 0 commits: it does not count a `.txt` file as source, so it skips `353395d`. The two rows above replace it |
| `check_remediation_chain.py --range 55a4277..HEAD` | exit 0, 0 chains |
| V6 `git grep -n "docs/DEPLOYMENT.md" -- docker-compose.yml docker-entrypoint.sh` | exit 1, no output |
| V7 `docs_freshness_check.py . 4` | exit 0 |
| V8 CI of pull request 40 at `df79c96` | `success` in every job, including `Production image builds` and the `Django-Users-App` integration; `Lint and tests (app)` is `skipped` |
| V9, run by the human in an isolated Compose project | HTTP 200, `{"database": "OK", "cache": "OK", "system": "HEALTHY"}`; the cache is `RedisCache` and a set/get round trip returned `ok`. Python 3.13.18, Django 6.1.4, gunicorn 27.0.1, PostgreSQL 15.10 |
| OSV query for the 32 pins of both requirements files, repeated at close | 0 advisories |

V9 took two attempts. In the first one another program held port 6379, and the backend container could not resolve the host name `db`, so it restarted in a loop. Port 8000 answered 200, but that answer came from another project on the same machine. The second attempt used its own container names, network and volume, published no port and sent the request from inside the backend container. V9 expected the word `UP`; the endpoint reports `OK`.

## Gate findings

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA | 1 | RECORD | testifying | S2 | At `5ce22c0`. Q1 (S2): the changelog and `R-009`, `R-010` said that two deprecations print a warning, but Python hides it by default; fixed in `5cc2bdb` and `09640ef`. Q2 (S3): the pip check of the `image` job passed when an interpreter could not run; fixed in `b278379`. Q3 (S3): Sprint 004 missing from the overview history; fixed in `44a2ca0`. |
| Tester | 1 | REJECTED | charter | S1 | At `2172585`. T1 (S1): on Python 3.14 the error responses that gunicorn writes itself end their headers with `\r\n\n`, because `textwrap.dedent` changed; gunicorn 26 and 27 do the same, and 3.13 is correct. The human chose to return to Python 3.13 on 2026-12-30; fixed in `6d5e81f`, `c70b24d` and `bb8b842`. T2 (S3): the changelog did not mention the stricter request parsing of gunicorn 27; fixed in `f91cdcc`. Suite: 30 passed on 3.13 and 3.14. No regression in lockout, password hashes, sessions, migrations, headers or `/health/`. |
| QA | 2 | RECORD | testifying | S3 | Range `5ce22c0..e628cdd`. Q1 to Q3 and T2 resolved; image, CI and `.python-version` agree on 3.13. R2-1 (S3): this log did not state that the amendment was committed after the changes; added to Phase order. |
| Tester | 2 | APPROVED | none | none | Range `2172585..019da4b`. T1 and T2 resolved: on 3.13 the three gunicorn error paths end their headers with `\r\n\r\n`, and the probe still detects the defect on 3.14. 30 passed; no code or pin changed in the range. The image build and the CI jobs were not checked. |

## Remediation notes

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| Tester | 1 | `gunicorn.util.write_error` over a `socketpair`, Python 3.13.13, gunicorn 26.0.0 | 0 |
| Tester | 1 | The same, Python 3.13.13, gunicorn 27.0.1 | 0 |
| Tester | 1 | The same, Python 3.14.5, gunicorn 27.0.1 | 1 |

## Abort criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `pytest -q` | 0 | Not triggered: V1 to V5 gave the expected results after each unit from U2 to U8 |
| 2 | `pytest -q` | 0 | Not triggered: `AxesLockoutTest` passed after U4, and the CI test job is `success` |
| 3 | `docker exec -i s004_backend python -` | 0 | Not triggered: neither the `image` job nor V9 ran on Python 3.14. Finding T1 had already reverted U9, U10 and the 3.14 part of U11 |
| 4 | `curl -fsS https://api.osv.dev/v1/query` | 0 | Not triggered: no advisory on any pinned version, repeated at close |

## Plan results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | Redis client test | Fixed: exit 1 at `54546da`, exit 0 at `353395d` |
| Tests | 2 | Image installation with gunicorn 27.0.1 | Fixed: the image builds in CI and on the human's machine |
| Tests | 3 | `pytest -q`, including `AxesLockoutTest` | exit 0, 30 passed |
| Verification | 1 | V1 `ruff check .` | exit 0 |
| Verification | 2 | V2 `pytest -q` | exit 0, 30 passed |
| Verification | 3 | V3 `manage.py check` | exit 0 |
| Verification | 4 | V4 `manage.py check --deploy` | exit 0 |
| Verification | 5 | V5 `makemigrations --check` | exit 0 |
| Verification | 6 | V6 `git grep` for the old guide path | exit 1, no output |
| Verification | 7 | V7 `docs_freshness_check.py . 4` | exit 0 |
| Verification | 8 | V8 pull request CI | `success` at `df79c96` |
| Verification | 9 | V9 image with PostgreSQL and Redis | HTTP 200, database and cache `OK` |

## 🏁 Sprint Progression

- [x] **Phases 1 to 7**: see `PHASE_REGISTER.md`.
- [x] **Phase 8 (Sprint Closeout)**
    - `[x]` `host_term_scan`: exit 0, `ok`.
    - `[x]` `check_readme_counts.py`, `submodule_purity.py`, `submodule_purity.py --ignored`, `branch_sovereignty.py audit`, `upstream_outbox.py aged` and `session_probe.py --force-platform`: exit 0. `aged` lists `H-GRAPH-1` and `H-GRAPH-2`.
    - `[x]` `unit_cost.py`: exit 0; 508453 fresh tokens.
    - `[x]` `NOTICE.md`: not applicable. The sprint did not invalidate `CONTRIBUTING.md`, `SECURITY.md` or `CODE_OF_CONDUCT.md`.
    - `[x]` `check_graph_usage.py --current-sprint`: **exit 2**, `guard: registered`, which stops the close. Line: `6ee061d8-efd7-488f-83e3-3452b0d735d5.jsonl Bash 2026-12-30T07:37:15.010Z`. The graph-first hook blocked that search, so it never ran: the tool result is the hook error. This is the known defect `H-GRAPH-3`. The human accepted an exception on 2026-12-30.
    - `[x]` `model_ledger_regen`: not run; its target writes inside the submodule.
    - `[x]` `rules_optimization`: not run; no governance rule changed.
    - `[x]` `noise_purge`: `backend/templates/` and `backend/mediafiles/` are empty, untracked and named by the settings; kept.
    - `[x]` Knowledge routing, confirmed by the human on 2026-12-30: the Python 3.14 and isolated Docker lessons are `host`, indexed in `memory_index.json`; `H-MCP-1`, `H-REPRO-1` and `H-GHMCP-1` are `nucleus`, drafted in `docs/audits/UPSTREAM_OUTBOX.json`; the 13 `raw_errors.json` entries are `discard`. The human signed `H-MCP-1` as genericized; the other two are not signed.
    - `[x]` `memory_wipe`: `memory/telemetry/raw_errors.json` deleted after that confirmation.
    - `[x]` Version: not sealed in the changelog at close; the human chooses it at deployment.
