# Task Scope: Sprint #003 — Backend / Core

**Provenance**: scoped by the main session on 2026-12-26 from `IMPLEMENTATION_PLAN.md`, approved by the human the same day at `6ead984`. No `rule_validator` subagent audited this scope.

## Work

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U0 | `docs/active_state.json` | modify: open Sprint 003 with `session_state.py open-sprint` | low | main session | ✅ `9ccffe0` |
| U1 | `backend/apps/core/migrations/__init__.py` | create: empty package; paired test in `backend/apps/core/tests.py` | low | main session | ✅ `17d6ac4` |
| U2 | `requirements.txt` | modify: envtoml 0.5.0 | medium | main session | ✅ `59a83c6` |
| U3 | `requirements.txt` | modify: cffi 2.1.1 and packaging 26.4 | low | main session | ✅ `cded477` |
| U4 | `requirements-dev.txt` | modify: ruff 0.17.8 and pytest-django 4.14.0 | low | main session | ✅ `70bd4b8` |
| U5 | `.github/dependabot.yml` | modify: one minor-and-patch group per ecosystem, limit of 5 pull requests | low | main session | ✅ `d87b7ff` |
| U6 | `.github/workflows/ci.yml` | modify: `sprint-id` from 2 to 3 | low | main session | ✅ `8b89f8d` |
| U7 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: health probes, cache choice, `redis` client | low | main session | ✅ `310c51a` |
| U8 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: 21 tests | low | main session | ✅ `8d67161` |
| U9 | `docs/0_SYSTEM_OVERVIEW.md` | modify: 21 tests | low | main session | ✅ `0a66d88` |
| U10 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: close `R-005`, `F-008`, `R-001`; add `R-006`, `R-007` | low | main session | ✅ `ad05f99` |
| U11 | `CHANGELOG.md` | modify: entries under `[Unreleased]` | low | main session | ✅ `09a139a` |

## Work: remediation of QA findings

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | `backend/apps/core/tests.py` | modify: require `migrations/__init__.py` (Q1) | low | main session | ✅ `6ddc743` |
| R2 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: headers in both `curl` checks (Q2) | low | main session | ✅ `0d8b427` |
| R3 | `docs/contracts/CORE_CONTRACT.md` | modify: `/health/` is a readiness probe (Q3) | low | main session | ✅ `c8f9a62` |
| R4 | `backend/apps/core/views.py` | modify: docstring term (R2-1) | low | main session | ✅ `634d191` |
| R5 | `backend/apps/core/tests.py` | modify: docstring term (R2-1) | low | main session | ✅ `cd993a7` |
| R6 | `CHANGELOG.md` | modify: cite `6ddc743` (R2-2) | low | main session | ✅ `bba145f` |

## Work: unblocking U6

The human chose the run-time key over a scan waiver on 2026-12-26.

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U6a | `.github/workflows/ci.yml` | modify: generate `DJANGO_SECRET_KEY` in the integration job | low | main session | ✅ `be634b0` |

**Human decision**: 2026-12-26; approval
