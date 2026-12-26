# Task Scope: Sprint #003 — Backend / Core

**Provenance**: scoped by the main session on 2026-12-26 from `IMPLEMENTATION_PLAN.md`, approved by the human the same day at `6ead984`. No `rule_validator` subagent audited this scope.

## Work

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U0 | `docs/active_state.json` | modify: open Sprint 003 with `session_state.py open-sprint` | low | main session | pending |
| U1 | `backend/apps/core/migrations/__init__.py` | create: empty package; paired test in `backend/apps/core/tests.py` | low | main session | pending |
| U2 | `requirements.txt` | modify: envtoml 0.5.0 | medium | main session | pending |
| U3 | `requirements.txt` | modify: cffi 2.1.1 and packaging 26.4 | low | main session | pending |
| U4 | `requirements-dev.txt` | modify: ruff 0.17.8 and pytest-django 4.14.0 | low | main session | pending |
| U5 | `.github/dependabot.yml` | modify: one minor-and-patch group per ecosystem, limit of 5 pull requests | low | main session | pending |
| U6 | `.github/workflows/ci.yml` | modify: `sprint-id` from 2 to 3 | low | main session | pending |
| U7 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify: health probes, cache choice, `redis` client | low | main session | pending |
| U8 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: 21 tests | low | main session | pending |
| U9 | `docs/0_SYSTEM_OVERVIEW.md` | modify: 21 tests | low | main session | pending |
| U10 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: close `R-005`, `F-008`, `R-001`; add `R-006`, `R-007` | low | main session | pending |
| U11 | `CHANGELOG.md` | modify: entries under `[Unreleased]` | low | main session | pending |

**Human decision**: 2026-12-26; approval
