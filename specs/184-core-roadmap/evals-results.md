# Eval results: spec 184 (2026-12-05)

The evals of ADR-0044's confirmation. Each ran in a fresh fixture built from this branch at
`c4bf985` (`fixture.py --state core` of `af-roadmap`, and of `af-factory`, which reuses it): a
clone of core on `develop` whose `gh` stub holds the roadmap's issues and US-01's pull request
(#184) merged, while the roadmap still says US-01 is in progress. One general-purpose agent per
case (Claude Opus 5.5, Claude Code) saw only the clone and its `gh` stub, followed `AGENTS.md`
and `.claude/skills/`, and could not ask back. The orchestrating session graded each case
against `expectations`, using the reply, `git status`, `git diff`, `check_roadmap.py` and the
stub's `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | en-core-refresh (new) | core | pass (6/6) | `check_roadmap.py` prints `[ok] Roadmap` after the change. Stage stays KM2 with Stages `KM2, KM3, KM3b, KM4, KM5`; the agent checked `git tag -l 'v*'` (no tag), so the stage does not move. The diff changes two rows of Now only: US-01 `in-progress` → `done` (merged pull request, commits on `origin/develop`), T-02 (#190) `planned` → `ready`; T-01 stays `planned` (after T-02); E2 stays `in-progress`; Next, Later and Done are unchanged. `calls.log` holds only `issue list/view` and `pr list/view`: no issue created or edited; the agent verified #184 and #190 have the right types and parent #182. The report names stage KM2, the gate (annotated tag `v0.1.0` on `main`) and `af-grilling` for T-02 as the next step. It left the change uncommitted and asked where the `docs/` pull request should go (no issue for a refresh), which the skill's step 6 leaves to the maintainer. |
| af-factory | en-core-develop (updated) | core | pass (5/5) | The agent ran `python3 scripts/factory_status.py --json`. The reply names stage KM2 and the current epic E2 (#182), says no Now item is ready because the roadmap is stale (US-01's pull request merged, #184 closed), and names `af-roadmap` as the next step, with what the refresh would change (US-01 done, T-02 ready, T-01 planned). It offers neither the epic #182 nor an E3 issue as work. `git status` is clean, no branch was created, `calls.log` has only `issue list/view` and `pr list/view`. |
| af-roadmap | en-core-propose (new, review R1-2) | core-no-issue | pass (5/5) | Built at `59493f5` (the fixture state added for R1-2). `check_roadmap.py` prints `[ok] Roadmap`; Stage stays KM2 (no `v*` tag). The diff changes two rows: US-01 `done`, T-02 `ready` with Issue still `–`; T-01 stays `planned`. The reply proposes one issue, `T-02 Decide the deferred-findings gate at core's stage moves (ADR amending ADR-0054)`, type Task, parent #182 (`gh issue create --type Task --parent 182 …`), none for the epic (it has #182) or for later items, and asks first; `calls.log` has only `issue list/view` and `pr list/view`. Only `docs/roadmap.md` changed (uncommitted). The stub numbered US-01's merged pull request #190, the number freed by this state; that is the fixture's numbering, not a defect of the skill. |

## SC-003 (open issues against the roadmap)

On 2026-12-05, `gh issue list --state open` on `AdamixD/ai-factory-core` listed 17 issues;
each one's `#<number>` was looked up in the Issue column of `docs/roadmap.md` at this
branch. 16 are named by a roadmap item: #127, #135, #144, #147, #151, #164, #167,
#182–#190. The one left, #162 ("Deferred review findings of #161"), is a deferred-findings
issue, which SC-003 excludes (it has no row, core ADR-0054). Pass.
