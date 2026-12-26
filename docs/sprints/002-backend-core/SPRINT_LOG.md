# Sprint Log: #002 — Backend / Core
**Sprint ID**: 002
**Branch**: `ai-sprint/002`
**Opened in the anchor**: 2026-12-26
**Status**: `OPEN`

---

## Prior work

Commits tagged `#002` reached `main` on 2026-08-01 and 2026-08-02 without a sprint folder. This log starts on 2026-12-26 and does not reconstruct them; `git log --grep='#002'` lists them.

## Framework update: `.agents` to `v4.44.0`

| Item | Before | After |
| :--- | :--- | :--- |
| Submodule commit | `763fe54` (`v4.3.0` plus five commits) | `a3afca1` (`v4.44.0`) |
| Bridge installer | `scripts/install_claude.sh` | `scripts/install.py` |
| MCP servers | `git-sync-agent`, `graphify` | `github`, `graphify` |

**Reason**: the framework repository rewrote its published history. The previous pin was no longer an ancestor of its `main` and stayed reachable only through four Dependabot branches.

**Human decision (2026-12-26)**: the update was approved together with the Claude Code permission changes, the mandatory Bash sandbox and the automatic tag updates that `sync_agents_pin.py` performs at session start.

## Security dependency update

`IMPLEMENTATION_PLAN.md` holds the decisions and `task_scope.md` the unit status.

| Check | Result on 2026-12-26, tree of `ef122bc` with the new pins installed |
| :--- | :--- |
| V1 `ruff check .` | exit 0 |
| V2 `pytest -q` | exit 0, 20 passed |
| V3 `manage.py check` | exit 0 |
| V4 `manage.py check --deploy` | exit 0 |
| V5 `makemigrations --check` | exit 0; does not cover `apps.core` (`R-005`) |
| V6 `docs_freshness_check.py . 2` | exit 0 |
| C2, OSV query | no advisories on the three new versions |
| V7, V8 | pending: they need the pull request and the merge |

## Gate findings

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA | 1 | REJECTED | charter | S2 | No defect in the diff. F1 (S2): `graph_battery.py` exits 2. F2 (S3): `fe6d52d` stages four sprint records in one commit. |
| Tester | 1 | APPROVED | none | none | 20 passed; four manage.py and lint checks exit 0; a deliberate break in `views.py` made the suite exit 1. Ran before F1 was resolved. |
| QA | 2 | RECORD | testifying | S3 | F1 resolved. F2 stays as a note: `5ca73a4` also stages two sprint records. |

**F1, resolved**: `graph_battery.py` validates the graph of the framework's own code, `.agents/graphify-out/graph.json`, which did not exist. The sandbox denies the agent writes under `.agents`, so the human ran `graph_update.py --force` there on 2026-12-26. The battery then exited 0: 14 cases, 0 inverted edges. `requirements.txt` has no node in the graph; `git grep` lists its consumers.

## Open items

| Item | Detail |
| :--- | :--- |
| Dependency advisories | Fixed on this branch in `ef122bc`. The repository alerts close only after the merge into `main`; the pull request CI has not run. |
| Framework graph after a pin change | QA needs `.agents/graphify-out/graph.json`, and session start reported the graph as current while that file was missing. Drafted as `H-GRAPH-1` and `H-GRAPH-2` in `docs/audits/UPSTREAM_OUTBOX.json`; the human signed both as genericized on 2026-12-26. |
| `graphify` MCP server | It does not start: the `mcp` package is absent from `requirements-core.txt`. |
| `current_sprint.slug` in the anchor | It still names Sprint 001. `session_state.py open-sprint` does not write that key. |
| Tests inside the sandbox | A plain `pytest` fails because the sandbox denies reading `.env`. The agent runs the suite on a `git archive` export of the tracked files, with `config.toml.example` copied to `config.toml` and the dummy variables of `django-ci.yml`. A terminal outside the sandbox runs `pytest` unchanged. |
