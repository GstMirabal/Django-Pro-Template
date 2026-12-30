# Task Scope: Sprint #004 — Backend / Core

**Provenance**: scoped by the main session on 2026-12-30 from `IMPLEMENTATION_PLAN.md`, approved by the human the same day at `afbfafa`. No `rule_validator` subagent audited this scope.

## Work

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U0 | `docs/active_state.json` | modify: record the v0.3.0 close and open Sprint 004 with `session_state.py open-sprint` | low | main session | pending |
| U1 | `Dockerfile` | modify: install only from `requirements.txt` (D1) | low | main session | pending |
| U2 | `requirements.txt` | modify: ten minor updates and the typing_extensions pin | low | main session | pending |
| U3 | `requirements.txt` | modify: Django 6.1.4 | medium | main session | pending |
| U4 | `requirements.txt` | modify: django-axes 9.1.1 | high | main session | pending |
| U5 | `requirements.txt` | modify: gunicorn 27.0.1 | medium | main session | pending |
| U6 | `requirements.txt` | modify: argon2-cffi-bindings 26.2.0 | medium | main session | pending |
| U7 | `requirements.txt` | modify: redis 8.2.1; paired test in `backend/apps/core/tests.py` | low | main session | pending |
| U8 | `requirements-dev.txt` | modify: pytest 9.2.0 | low | main session | pending |
| U9 | `Dockerfile` | modify: Python 3.14 and version-independent pip removal paths (D4) | medium | main session | pending |
| U10 | `.python-version` | modify: 3.14 | low | main session | pending |
| U11 | `.github/workflows/ci.yml` | modify: `sprint-id` 4, Python 3.14, `image` job (D6) | medium | main session | pending |
| U12 | `docker-compose.yml` | modify: guide path in a comment | low | main session | pending |
| U13 | `docker-entrypoint.sh` | modify: guide path in a comment | low | main session | pending |
| U14 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: `redis` is included; PostgreSQL 15 minimum | low | main session | pending |
| U15 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Django 6.1.4 and 30 tests | low | main session | pending |
| U16 | `docs/0_SYSTEM_OVERVIEW.md` | modify: Django 6.1, 30 tests and the `image` job | low | main session | pending |
| U17 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: close `R-006`, `R-007`; update `R-004`; add `R-008` to `R-010` | low | main session | pending |
| U18 | `CHANGELOG.md` | modify: entries under `[Unreleased]` | low | main session | pending |

**Human decision**: 2026-12-30; approval
