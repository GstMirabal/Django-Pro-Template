# Agent Assignment — Sprint 003 (Backend / Core)

Source: `docs/sprints/003-backend-core/IMPLEMENTATION_PLAN.md` (`## Work`). Phase 4.1, written on 2026-12-26 after the plan was approved and before U1; the plan declares that order.

Mode: **claude-code**, `delegation_mode: native`. The main session writes every unit under the named ruleset.

## Staffing

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U1 | `backend/apps/core/migrations/__init__.py` | create | ruleset | main session | N/A | `agents/implementer_agent.md` |
| U2 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U3 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U4 | `requirements-dev.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U5 | `.github/dependabot.yml` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U6 | `.github/workflows/ci.yml` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U7 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U8 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U9 | `docs/0_SYSTEM_OVERVIEW.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U10 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U11 | `CHANGELOG.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |

The gates run as dispatched subagents: `qa_agent`, then `tester_agent`.

## Candidates

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| None | none | none | `python3 .agents/scripts/capability_usage.py` run on 2026-12-26: no candidate | reuse | Existing profiles cover the eleven units |

## Disagreements with the plan

`devops_agent` has no `Write` or `Edit` tool, so the main session writes U2 to U6 under its ruleset. The other units are short edits and are not dispatched.
