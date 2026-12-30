# Task Scope: Sprint #004 — Backend / Core

**Provenance**: scoped by the main session on 2026-12-30 from `IMPLEMENTATION_PLAN.md`, approved by the human the same day at `afbfafa`. No `rule_validator` subagent audited this scope.

## Work

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U0 | `docs/active_state.json` | modify: record the v0.3.0 close and open Sprint 004 with `session_state.py open-sprint` | low | main session | ✅ `20c68a5` |
| U1 | `Dockerfile` | modify: install only from `requirements.txt` (D1) | low | main session | ✅ `30b7cdd` |
| U2 | `requirements.txt` | modify: ten minor updates and the typing_extensions pin | low | main session | ✅ `c4b7f00` |
| U3 | `requirements.txt` | modify: Django 6.1.4 | medium | main session | ✅ `3106a2b` |
| U4 | `requirements.txt` | modify: django-axes 9.1.1 | high | main session | ✅ `4a484fc` |
| U5 | `requirements.txt` | modify: gunicorn 27.0.1 | medium | main session | ✅ `64a6201` |
| U6 | `requirements.txt` | modify: argon2-cffi-bindings 26.2.0 | medium | main session | ✅ `54546da` |
| U7 | `requirements.txt` | modify: redis 8.2.1; paired test in `backend/apps/core/tests.py` | low | main session | ✅ `353395d` |
| U8 | `requirements-dev.txt` | modify: pytest 9.2.0 | low | main session | ✅ `ad2c822` |
| U9 | `Dockerfile` | modify: Python 3.14 and version-independent pip removal paths (D4) | medium | main session | ✅ `fdaa2f2` |
| U10 | `.python-version` | modify: 3.14 | low | main session | ✅ `f27fd71` |
| U11 | `.github/workflows/ci.yml` | modify: `sprint-id` 4, Python 3.14, `image` job (D6) | medium | main session | ✅ `e221fec` |
| U12 | `docker-compose.yml` | modify: guide path in a comment | low | main session | ✅ `2bc0dc2` |
| U13 | `docker-entrypoint.sh` | modify: guide path in a comment | low | main session | ✅ `091f42b` |
| U14 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: `redis` is included; PostgreSQL 15 minimum | low | main session | ✅ `ef897c9` |
| U15 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Django 6.1.4 and 30 tests | low | main session | ✅ `f9c7f5b` |
| U16 | `docs/0_SYSTEM_OVERVIEW.md` | modify: Django 6.1, 30 tests and the `image` job | low | main session | ✅ `c3233eb` |
| U17 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: close `R-006`, `R-007`; update `R-004`; add `R-008` to `R-010` | low | main session | ✅ `dec18b7` |
| U18 | `CHANGELOG.md` | modify: entries under `[Unreleased]` | low | main session | ✅ `cd150eb` |

## Work: remediation of QA findings

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | `.github/workflows/ci.yml` | modify: fail when an interpreter cannot run (Q2) | low | main session | ✅ `b278379` |
| R2 | `CHANGELOG.md` | modify: the warnings are hidden by default (Q1) | low | main session | ✅ `5cc2bdb` |
| R3 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: the warnings are hidden by default (Q1) | low | main session | ✅ `09640ef` |
| R4 | `docs/0_SYSTEM_OVERVIEW.md` | modify: Sprint 004 in the history (Q3) | low | main session | ✅ `44a2ca0` |

## Work: remediation of Tester findings

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R5 | `CHANGELOG.md` | modify: gunicorn 27 refuses requests that 26 accepted (T2) | low | main session | ✅ `f91cdcc` |
| R6 | `Dockerfile` | modify: Python 3.13 (T1) | low | main session | ✅ `6d5e81f` |
| R7 | `.python-version` | modify: 3.13 (T1) | low | main session | ✅ `c70b24d` |
| R8 | `.github/workflows/ci.yml` | modify: Python 3.13 (T1) | low | main session | ✅ `bb8b842` |
| R9 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Python 3.13 (T1) | low | main session | ✅ `cce50f6` |
| R10 | `docs/0_SYSTEM_OVERVIEW.md` | modify: remove the Python 3.14 upgrade (T1) | low | main session | ✅ `c89fa43` |
| R11 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: `R-008` records T1 | low | main session | ✅ `ae21f70` |
| R12 | `CHANGELOG.md` | modify: remove the Python 3.14 entry (T1) | low | main session | ✅ `9334a29` |

## Work: finding for the framework

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| N1 | `docs/audits/UPSTREAM_OUTBOX.json` | modify: draft `H-MCP-1`, requested by the human on 2026-12-30 | low | main session | ✅ `2552271` |

**Human decision**: 2026-12-30; approval
