# Sprint Log: #002 — Backend / Core
**Sprint ID**: 002
**Branch**: `ai-sprint/002`
**Opened in the anchor**: 2026-12-26
**Status**: `CLOSED`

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
| V7, pull request 30 CI | every job `success`; `Lint and tests (app)` skipped as expected |
| V8 | not measured: it needs the merge into `main` |

## Gate findings

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA | 1 | REJECTED | charter | S2 | No defect in the diff. F1 (S2): `graph_battery.py` exits 2. F2 (S3): `fe6d52d` stages four sprint records in one commit. |
| Tester | 1 | APPROVED | none | none | 20 passed; four manage.py and lint checks exit 0; a deliberate break in `views.py` made the suite exit 1. Ran before F1 was resolved. |
| QA | 2 | RECORD | testifying | S3 | F1 resolved. F2 stays as a note: `5ca73a4` also stages two sprint records. |

**F1, resolved**: `graph_battery.py` validates the graph of the framework's own code, `.agents/graphify-out/graph.json`, which did not exist. The sandbox denies the agent writes under `.agents`, so the human ran `graph_update.py --force` there on 2026-12-26. The battery then exited 0: 14 cases, 0 inverted edges. `requirements.txt` has no node in the graph; `git grep` lists its consumers.

## Abort criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `python -m pytest -q` | 0 | Not triggered: V1 to V6 gave the expected results with no change in `backend/` |
| 2 | `curl -fsS https://api.github.com/repos/GstMirabal/Django-Pro-Template/commits/93cd006/check-runs` | 0 | Not triggered: the `Django-Users-App` integration job is `success` |
| 3 | `curl -fsS https://api.osv.dev/v1/query` | 0 | Not triggered: no advisory on the three versions, repeated at close |

## Plan results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | Advisories on the three pins | Fixed: 0 advisories with C2 |
| Tests | 2 | `pytest -q` | exit 0, 20 passed |
| Tests | 3 | `manage.py check --deploy` | exit 0 |
| Verification | 1 | V1 `ruff check .` | exit 0 |
| Verification | 2 | V2 `pytest -q` | exit 0, 20 passed |
| Verification | 3 | V3 `manage.py check` | exit 0 |
| Verification | 4 | V4 `manage.py check --deploy` | exit 0 |
| Verification | 5 | V5 `makemigrations --check` | exit 0; does not cover `apps.core` (`R-005`) |
| Verification | 6 | V6 `docs_freshness_check.py . 2` | exit 0 |
| Verification | 7 | C1 | Replaced by C2: 0 advisories on the three versions |
| Verification | 8 | V7 pull request CI | `success` at `93cd006` |
| Verification | 9 | V8 Dependabot alerts | Not measured at close: it needs the merge |

## 🏁 Sprint Progression

- [x] **Phases 1 to 7**: see `PHASE_REGISTER.md`.
- [x] **Phase 8 (Sprint Closeout)**
    - `[x]` `host_term_scan`: exit 0, `ok`.
    - `[x]` `check_task_scope.py`, `check_gate_log.py`, `check_readme_counts.py`, `check_graph_usage.py`, `submodule_purity.py` and `branch_sovereignty.py audit`: exit 0.
    - `[x]` `unit_cost.py`: exit 0; U1 used 5521 fresh tokens, U2 to U4 were not attributed.
    - `[x]` `CONTRIBUTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md` exist and stay valid. `NOTICE.md`: not applicable, no vendored third-party content.
    - `[x]` `model_ledger_regen`: not run; its target writes inside the submodule.
    - `[x]` `rules_optimization`: not run; no governance rule changed.
    - `[x]` `noise_purge`: `backend/templates/` and `backend/mediafiles/` are empty, untracked and named by the settings; kept.
    - `[x]` Knowledge routing, confirmed by the human on 2026-12-26: `F-20261226-GH01` and `F-20261226-AD01` are `host`; the graph findings are `nucleus` (`H-GRAPH-1`, `H-GRAPH-2`); the two `raw_errors.json` entries are `discard`.
    - `[x]` `memory_wipe`: `memory/telemetry/raw_errors.json` deleted after that confirmation.
    - `[x]` Seal: version `0.2.0`, chosen by the human; the seal is the last commit of this branch.

## Open items

| Item | Detail |
| :--- | :--- |
| Dependency advisories | Fixed on this branch in `ef122bc`. The repository alerts close only after the merge into `main`. |
| Framework graph after a pin change | QA needs `.agents/graphify-out/graph.json`, and session start reported the graph as current while that file was missing. Drafted as `H-GRAPH-1` and `H-GRAPH-2` in `docs/audits/UPSTREAM_OUTBOX.json`; the human signed both as genericized on 2026-12-26. |
| `graphify` MCP server | It does not start: the `mcp` package is absent from `requirements-core.txt`. |
| `current_sprint.slug` in the anchor | It still names Sprint 001. `session_state.py open-sprint` does not write that key. |
| Tests inside the sandbox | A plain `pytest` fails because the sandbox denies reading `.env`. The agent runs the suite on a `git archive` export of the tracked files, with `config.toml.example` copied to `config.toml` and the dummy variables of `django-ci.yml`. A terminal outside the sandbox runs `pytest` unchanged. |
