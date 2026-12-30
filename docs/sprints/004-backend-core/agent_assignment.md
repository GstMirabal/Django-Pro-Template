# Agent Assignment — Sprint 004 (Backend / Core)

Source: `docs/sprints/004-backend-core/IMPLEMENTATION_PLAN.md` (`## Work`). Phase 4.1, written on 2026-12-30 after the plan was approved and before U1; the plan declares that order.

Mode: **claude-code**, `delegation_mode: native`. The main session writes every unit under the named ruleset.

## Staffing

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U1 | `Dockerfile` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U2 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U3 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U4 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U5 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U6 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U7 | `requirements.txt` | modify | ruleset | main session | N/A | `agents/implementer_agent.md` |
| U8 | `requirements-dev.txt` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U9 | `Dockerfile` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U10 | `.python-version` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U11 | `.github/workflows/ci.yml` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U12 | `docker-compose.yml` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U13 | `docker-entrypoint.sh` | modify | ruleset | main session | N/A | `agents/devops_agent.md` |
| U14 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U15 | `docs/walkthroughs/CORE_WALKTHROUGH.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U16 | `docs/0_SYSTEM_OVERVIEW.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U17 | `docs/roadmaps/GLOBAL_ROADMAP.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |
| U18 | `CHANGELOG.md` | modify | ruleset | main session | N/A | `agents/doc_orchestrator.md` |

The gates run as dispatched subagents: `qa_agent`, then `tester_agent`.

## Candidates

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| None | none | none | `python3 .agents/scripts/capability_usage.py` run on 2026-12-30 | reuse | Existing profiles cover the eighteen units |

## Disagreements with the plan

`devops_agent` has no `Write` or `Edit` tool, so the main session writes its units under its ruleset. The other units are short edits and are not dispatched.
