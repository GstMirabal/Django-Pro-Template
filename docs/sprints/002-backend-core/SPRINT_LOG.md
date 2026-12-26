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

## Open items

| Item | Detail |
| :--- | :--- |
| Dependency advisories | Django, certifi and sqlparse have open Dependabot alerts. Closing them requires Django 6.0.11, certifi 2026.10.18 and sqlparse 0.6.1 or later. |
| `graphify` MCP server | It does not start: the `mcp` package is absent from `requirements-core.txt`. |
| `current_sprint.slug` in the anchor | It still names Sprint 001. `session_state.py open-sprint` does not write that key. |
| Tests inside the sandbox | A plain `pytest` fails because the sandbox denies reading `.env`. The agent runs the suite on a `git archive` export of the tracked files, with `config.toml.example` copied to `config.toml` and the dummy variables of `django-ci.yml`. A terminal outside the sandbox runs `pytest` unchanged. |
