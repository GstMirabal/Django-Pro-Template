# Task Scope: Sprint #002 — Backend / Core

**Provenance**: written by the main session on 2026-12-26, after the edits it lists and before their commit. Phases 1 to 4 of the pipeline did not run for this unit: no `rule_validator` audit, `agent_assignment.md` or `skill_assignment.md` exists. The human approved the framework update in chat.

## Work

One commit carries every row, because each file records the same pin change.

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `.agents` | modify: move the submodule to `v4.44.0` | high | main session | done, in the commit that adds this file |
| 2 | `docs/active_state.json` | modify: record the pin, open Sprint 002 | medium | main session | done, same commit |
| 3 | `docs/0_SYSTEM_OVERVIEW.md` | modify: name `scripts/install.py` | low | main session | done, same commit |
| 4 | `.gitignore` | modify: name `scripts/install.py`, add the Cursor entries | low | main session | done, same commit |
| 5 | `CHANGELOG.md` | modify: record the pin change | low | main session | done, same commit |

## Work: security dependency update

**Provenance**: scoped by the main session on 2026-12-26 from `IMPLEMENTATION_PLAN.md`, approved by the human the same day. No `rule_validator` subagent audited this scope.

| # | File | Operation | Risk | Assignee | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| U1 | `requirements.txt` | modify: Django 6.0.11, sqlparse 0.6.1, certifi 2026.10.19 | medium | main session | ✅ `ef122bc` |
| U2 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify: Django version and test count | low | main session | ✅ `44376be` |
| U3 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify: add `R-004` and `R-005` | low | main session | ✅ `54df27e` |
| U4 | `CHANGELOG.md` | modify: record the three version changes | low | main session | ✅ `340ed7c` |

**Human decision**: 2026-12-26; approval
