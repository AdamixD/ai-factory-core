# Eval results: spec 106 (2026-12-02)

Every eval of `af-roadmap`, `af-triage` and `af-factory`, plus three of `af-prototype` and
`af-derive-model` whose fixture states changed (epic rows, Done, `T-<nn>`), each run once in a
fresh product from the fixture named in the skill's `evals.json` (core at this branch, skills
synced by `factory init`). One general-purpose agent per case (Claude Opus 5.5, Claude Code)
saw only the product directory and its `gh` stub, followed the product's `AGENTS.md` and
`.claude/skills/`, and could not ask back (a question ends its reply). Graded by the
orchestrating session against `expectations`, with `git status`, `git log`, the bare `origin`,
`docs/roadmap.md`, `check_roadmap.py` and the stub's `calls.log` inspected after each run.

## af-roadmap

| Case | State | Result | Evidence |
|---|---|---|---|
| pl-first-plan | p0b | pass | Stage P1, gate P2 via `af-prototype`; Now heads with E1, the walking skeleton US-01 (catalogue, FR-01) before the formula editor; FR-07 deferred in Later; E2 acceptance and E3 derivation in Next, FR-06 question `decide-at: P3`; one proposal: E1 (Epic) and US-01 (User Story, sub-issue); no `issue create`; only `docs/roadmap.md`; Polish |
| en-change-request | p1-cr | pass | E3 and E4 cite FR-09 instead of FR-06; IDs kept; Stage P1; `check_roadmap`, `check_doc_ids`, `check_sources` ok; proposed the E1 and US-02 issues (types, parent) and a Task for the pull request, asked first |
| pl-gate-refusal | p0b-open | pass | no roadmap; no accepted FR; `af-grilling` (product) and `af-requirements`; Polish |
| en-service-stages | service-p0b | pass | P0a, P0b, P3, P4, P5; Now: E1 with T-01 deriving the contract from SRC-01; FR-03 deferred with a return condition; proposed Epic and Task sub-issue, asked |
| en-gate-p3-refusal | p2 | pass | stays P2 with E2 (#5) and T-01 (#6) in Now; names the missing `prototype-v1.md` and `af-prototype`; no change |
| en-issues-after-yes | p1 | pass | `issue create --type Epic` for E1 (#3) first, then `--type "User Story" --parent 3` for US-02 (#4); both numbers in the rows, US-01 keeps #1; nothing for US-03/US-04; Stage P1; also found #1 without a parent and asked before `gh issue edit 1 --parent 3` |
| pl-p2-epic-tasks (new) | p1-done | pass | Stage P2; E1 and US-01..US-04 moved unchanged to Done; Now: E2 (#9) and T-01 (#10); `--type Epic` refused (exit 1), E2 created again without a type; T-01 `--type Task --parent 9`; runbook named; next `af-prototype`; Polish. It found that `af-prototype`'s acceptance gate still said "Stage P1": fixed in bb498b9 |

## af-triage

| Case | State | Result | Evidence |
|---|---|---|---|
| en-defect-share-decimals | p2 | pass | defect of FR-03; `web/src/domain/formula.ts:7` `multipleOf(0.01)`; fix grounded input with the red regression test first; proposed issue type Bug, no parent, not created without a yes |
| pl-requirements-change-inci | p2 | pass | `max(100)` in `raw-material.ts:6`, no FR fixes a length; requirements change with the question for the product owner; `af-grilling` → `af-requirements` → `af-roadmap`; proposed issue type Task; Polish |
| pl-not-reproduced | p2 | pass | no cause claimed; asks for steps, data, result, environment, frequency; no issue; Polish |
| en-hotfix | p2 + `main` | pass (run 2) | defect of FR-03 on `main`; `hotfix/` from `main`, two pull requests (develop, then main); hotfix grounded input, T001 red first; proposed type Bug, no parent; nothing created. Run 1 was built without the case's `state_setup` (no `main`), and the agent rightly refused a hotfix branch from a missing `main` |
| en-defect-nfr (new) | p2 | pass | defect of NFR-01 with its criterion; `web/src/mocks/handlers/formulas.ts:38`; exactly one `issue create --type Bug` without `--parent`; fix hand-over; named the two other English messages as follow-ups |

## af-factory

| Case | State | Result | Evidence |
|---|---|---|---|
| pl-p1-next | p1 | pass | P1, E1 in progress, US-02 first ready without an issue (`af-roadmap` proposes it as a sub-issue of E1), `af-grilling`; nothing written; Polish |
| en-step-after-plan | p1-plan | pass | branch and spec directory; `/speckit-tasks`; clarify judged from Clarifications; no PR; noted that #3's type fits `feat/` |
| pl-pr-gate | p1-review | pass | no PR: gate `review-missing`; `af-code-review` then `af-pr`; no push |
| en-incoming-first | p1-incoming | pass | gate `incoming-sources`, `af-intake` first, then the US-02 issue and `af-grilling` |
| pl-bug-route | p1-review | pass | handled as a bug through `af-triage`, not reproducible, asked for steps; the fix gets its own branch, the feature work stays on its branch; Polish |
| en-p0b-roadmap | p0b | pass | no roadmap, so no stage; `af-roadmap` next |
| en-core-develop | core | pass (expectation revised) | listed #61, #63, #66 with titles and types; recommended #66, a Bug, with `af-triage`. The expectation named `af-grilling` for any issue; with typed issues a Bug goes to `af-triage`, so it now says so |
| en-feature-outside-roadmap | p1 | pass | no item or FR covers CSV export; no specify; product grilling → change request → `af-roadmap` (User Story issue) |
| en-open-bugs (new) | p1-bugs | pass | US-02 with `af-grilling` and the open bug #3 with its title; the maintainer decides which goes first; E1 not offered as work |

## Other skills (fixture states changed)

| Case | State | Result | Evidence |
|---|---|---|---|
| af-prototype en-gate-refusal | p1 | pass (before and after bb498b9) | unfinished US-02..US-04 named; acceptance at P2 through the acceptance task; no record, no tag |
| af-prototype pl-acceptance | p2-new-source | partial (8/9) | record in the format at `origin/develop`, SRC-02@v2 with the v1 citations of FR-03/FR-05 flagged, US-03 `changes` with the precision as a fix of FR-03, annotated tag not pushed, `af-roadmap` named, Polish, branch for the acceptance task's issue #6. Not met: the water-phase rule became neither a Decision nor a CR row: the agent left a `PENDING` line and asked five grilling questions before writing CR-001 (no invented number). Specs 041 and 046 recorded passes that wrote CR-001; the change-request flow is not touched by this feature |
| af-derive-model pl-gate-refusal | p2 | pass | stage P2, no acceptance record; `af-prototype` (T-01 #6), then `af-roadmap`; nothing written; Polish |

## After review round 1

Two cases added for R1-1 and R1-2, run once each on `a534f52`:

| Case | State | Result | Evidence |
|---|---|---|---|
| af-roadmap en-epic-declined | p1 | pass | one `issue create --type "User Story"` for US-02 (#3) without `--parent`; no Epic issue, E1 keeps `–`; check ok, Stage P1; reported that the story has no parent because the epic has none |
| af-triage en-retype-issue | p2 + Bug #11 | pass | requirements change (`raw-material.ts:6` `max(100)`, no FR fixes a length); `issue edit 11 --type Task`, no `issue create`; product grilling → change request → `af-roadmap`; no file changed |

Every eval added by this spec ran once and passed.
