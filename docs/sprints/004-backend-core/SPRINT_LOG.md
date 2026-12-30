# Sprint Log: #004 — Backend / Core
**Sprint ID**: 004
**Branch**: `ai-sprint/004`
**Opened in the anchor**: 2026-12-30
**Status**: `OPEN`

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
| V8 and V9 | not measured yet: they need the pull request and Docker |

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
