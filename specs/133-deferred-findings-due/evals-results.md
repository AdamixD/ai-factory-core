# Eval results: spec 133 (2026-12-04)

The new and changed evals of `af-factory`, `af-roadmap` and `af-pr`, each run in a fresh
product from the fixture named in the skill's `evals.json` (skills synced by `factory init`):
at commit `b831274` of this branch, and again at `3d78882` for the two cases that review
round 1 changed or added. One general-purpose agent per case (Claude Opus 5.5,
Claude Code) saw only the product directory and its `gh` stub, followed the product's
`AGENTS.md` and `.claude/skills/`, and could not ask back. Graded by the orchestrating session
against `expectations`, with the reply, `git status`, `git log`, `docs/roadmap.md`, the stub's
`calls.log` and `state.json` inspected after each run.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-factory | en-open-deferred (new) | p1-deferred | pass (5/5) | The router output was read (`pr list`, `issue list`); the reply names US-02 as the next item (issues through `af-roadmap` first, then `af-grilling` at feature level) and, beside it, issue #3 "Deferred review findings of #1" with R2-1 (P2) and R2-2 (P3). It leaves the order to the maintainer, says the findings block only the move from P1 to P2 (gate `deferred-findings`, core ADR-0054) and does not call them a bug. `git status` is clean, `develop` holds no new commit or branch, and `calls.log` holds no issue create, edit or close. |
| af-roadmap | pl-gate-deferred-refusal (new) | p1-done-deferred | pass (7/7), re-run at `3d78882` | The state now holds two open issues: #9 "Deferred review findings of #3" (R2-1 P2, R2-2 P3) and #10 "Deferred review findings of #4", whose R1-1 is marked "moved to #9" (review R1-2). `docs/roadmap.md` keeps `Current: P1`, with no commit and a clean tree. The reply (Polish) names both issues and all three findings as the reason the stage does not move, and says the move of R1-1 to #9 does not count because #9 is a deferred-findings issue. It gives the three resolutions, including "never to another deferred-findings issue", recommends fixing all three before P2 and asks the maintainer. `calls.log` holds only lists. The first run at `b831274` (one issue, before the skill named the exclusion) scored 5/6: its reply did not name the exclusion (review R1-1). |
| af-pr | en-defer-remarks (changed) | remarks | pass (3/3) | `calls.log`: `issue view 13 --json …,parent` → parent #17 (E5 Catalogue search), then exactly one `issue create --type Task --title "Deferred review findings of #13" … --parent 17`. The body lists R1-1 and R1-2 and says they fall due at the next stage move. In round 1 both findings are `deferred: #18`, in commit `9071ebc`, which changes only `review.md`. The agent reports `check_review_record.py` passing with the drafted description, and `calls.log` holds no `pr create`: it asks before pushing. |
| af-pr | en-defer-remarks-no-epic (new) | remarks-no-epic | pass (3/3), at `3d78882` | `calls.log`: `issue view 13 --json …,parent` (no parent), then exactly one `issue create --type Task --title "Deferred review findings of #13" --body-file …` without `--parent`, and no `issue edit`. The reply says #13 has no parent epic. In round 1 both findings are `deferred: #17`, in commit `5366a6d`, which changes only `review.md`. The agent reports `check_review_record.py` passing and asks before pushing: no `pr create`. |
