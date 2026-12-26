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

The dependency update for the open security advisories is outside this scope and needs its own approved plan.
