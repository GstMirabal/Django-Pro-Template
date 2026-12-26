# Agent Assignment — Sprint 002 (Backend / Core)

Source: `docs/sprints/002-backend-core/IMPLEMENTATION_PLAN.md` (`## Work`). Phase 4.1, written on 2026-12-26 after the plan was approved and before U1; the plan declares that order.

Mode: **claude-code**, `delegation_mode: native`. The main session writes every unit under the named ruleset.

## Staffing

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U1 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U2 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U3 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U4 | `CHANGELOG.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |

The gates run as dispatched subagents: `qa_agent`, then `tester_agent`.

## Candidates

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| None | none | none | `python3 .agents/scripts/capability_usage.py` → no agent invocations recorded | reuse | Existing profiles cover the four units |

## Disagreements with the plan

The plan proposed `devops_agent` for U1. That profile has no `Write` or `Edit` tool, so the main session writes the file under its ruleset. U2 to U4 are one-line edits and are not dispatched.
