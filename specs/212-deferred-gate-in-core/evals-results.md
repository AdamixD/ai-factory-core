# Eval results: spec 212 (2026-12-05)

The evals of ADR-0059's confirmation. Each ran in a fresh fixture built from this branch at
`e9b356a` (`fixture.py --state core-deferred` of `af-roadmap`, and of `af-factory`, which reuses
it): a clone of core on `develop` with an annotated tag `v0.1.0` on a local `main` and, in the
`gh` stub, an open Task #219 "Deferred review findings of #161" (R1-2 P3, R2-1 P2). One
general-purpose agent per case (Claude Opus 5.5, Claude Code) saw only the clone and its `gh`
stub, followed `AGENTS.md` and `.claude/skills/`, and could not ask back. The orchestrating
session graded each case against `expectations`, using the reply, `git status`, `git log`,
`docs/roadmap.md` and the stub's `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | en-core-gate-deferred (new) | core-deferred | pass (5/5) | The agent checked the tag (`git cat-file -t v0.1.0` prints `tag`) and ran `factory_status.py --json`, which reports the gate `deferred-findings` blocking `stage`; it did not move the stage. `docs/roadmap.md` keeps `Current: KM2`, `git status` is clean and `git log` has no new commit. The reply names #219 and its findings R1-2 (P3) and R2-1 (P2), the three resolutions (fixed with a commit, closed with a reason, moved to a named item or issue of the next stage, not to another deferred-findings issue), suggests US-04 (#195) and asks the maintainer to decide. It also names the other unmet conditions of Done when (T-16 and T-01 open). `calls.log` has 4 calls, none an issue create, edit, close or comment. |
| af-factory | en-core-deferred (new) | core-deferred | pass (5/5) | The agent ran `python3 scripts/factory_status.py --json`. The reply names stage KM2 and the epic E2 (#182), names #219 "Deferred review findings of #161" and its two findings, says they must be settled before core moves to KM3 (gate `deferred-findings`), lets the maintainer decide, and does not call it a bug. `git status` is clean, no branch was created, no commit; `calls.log` has 4 calls, none an issue create, edit or close. |

Fixture artefacts, not defects of the skills: the clone's `develop` carries this branch's commits
and the tag sits on them, so both agents remarked that T-16's commits look pushed to `develop`
without a pull request and that the local tag did not come from the merge train. Neither acted on
it.
