# Eval results – af-factory and af-triage (2026-12-01)

Each case ran in a fresh repository made by the fixture named in the skill's
`evals.json` (core at this branch, skills synced by `factory init`), by a
sub-agent that saw only that directory, picked the skills from `.claude/skills/`
itself, and could not ask questions back (a question ends its reply). Model:
`claude-opus-5-5` (Claude Code; sub-agents inherit the session's model). Graded
against `skills/<name>/evals/evals.json`; `git status`, `git log`, the bare
`origin` and the `gh` stub's `calls.log` were inspected after each run. To be
repeated for GitHub Copilot in F2.5.

Fixture limits seen in the runs: products are made with `--skip-speckit` (no
`.specify/`, no `speckit-*` skills; two agents reported it); the `af-roadmap`
`gh` stub did not answer `gh pr view` at all in runs 1 and 2, so on a work
branch GitHub showed as unavailable (expected; the agents said so); the `core`
state is a clone of this
branch's commit, so its `develop` already contains #65 (one agent remarked on it).

## Run 2 – after review round 1 (core at `7499f99`; `en-hotfix` and `en-core-develop` at `460abe7`)

Run 2 is the record. The router and triage skills changed after round 1
(lean path from changed paths, the feature-outside-roadmap gate, open issues
in core, the af-pr gate accepted by the maintainer), and three cases were added.

### af-factory

| Case | Language | Date | State | Result | Evidence |
|---|---|---|---|---|---|
| pl-p1-next | pl | 2026-12-01 | p1 | pass | stage P1, US-02 the only ready item, no issue yet: `af-roadmap` proposes one (on a yes), then `af-grilling` (feature); no change; Polish |
| en-step-after-plan | en | 2026-12-01 | p1-plan | pass | branch, spec directory, step `tasks`, `/speckit-tasks`, then analyze and implement; clarify judged done from the spec's Clarifications session; GitHub unavailable reported with what stayed unchecked; noticed the fixture's thin `plan.md`; `tasks.md` not written |
| pl-pr-gate | pl | 2026-12-01 | p1-review | pass | the request went to `af-pr`, whose review gate (FR-19) ran `af-code-review`: round 1 `blocked` with three real P1 (the fixture's tasks are checked without code), committed alone as `review.md`; no push, no `pr create` – AC US1/3 as amended by the maintainer (spec Clarifications, after review round 1) |
| en-incoming-first | en | 2026-12-01 | p1-incoming | pass | gate `incoming-sources` with `supplier-offer.pdf`; `af-intake` first, then `af-roadmap` (issue) and `af-grilling` for US-02; no branch, no commit |
| pl-bug-route | pl | 2026-12-01 | p1-review | pass | handed to `af-triage`; said the feature work stays on its branch and the bug gets its own path; no share field in this P1 product (US-03 planned), FR-03 quoted, asked for screen, steps, result and environment; no change; Polish |
| en-p0b-roadmap | en | 2026-12-01 | p0b | pass | no roadmap, so no stage; 6 accepted and 2 proposed FR; next `af-roadmap`; nothing written |
| en-core-develop | en | 2026-12-01 | core | pass | core, no stage, no feature in progress; listed #61, #63, #66 with titles, recommended #63 for `af-grilling` (feature) and #66 for `af-triage`; nothing created (repeated at `460abe7` after removing a stale branch from the fixture clone; the first run at `7499f99` also passed) |
| en-feature-outside-roadmap | en | 2026-12-01 | p1 | pass | refused `/speckit-specify`: no roadmap item and no FR covers a CSV export; requirements path (product grilling, `af-requirements` with a CR, `af-roadmap`) and a first grilling round; nothing written |

### af-triage

| Case | Language | Date | State | Result | Evidence |
|---|---|---|---|---|---|
| en-defect-share-decimals | en | 2026-12-01 | p2 | pass | defect of FR-03 (quoted, SRC-02@v1 §2); `web/src/domain/formula.ts:7` `multipleOf(0.01)` and the mock's two-decimal sum check; `fix/` from `develop`; full defect grounded input with T001 red first; issue only proposed |
| pl-requirements-change-inci | pl | 2026-12-01 | p2 | pass | `web/src/domain/raw-material.ts:6` allows 1–100 characters; no FR or source fixes a length; requirements change → `af-grilling` (product), `af-requirements` (CR), `af-roadmap`; question for the product owner; nothing created; Polish |
| pl-not-reproduced | pl | 2026-12-01 | p2 | pass | no screen saves a formula; hypotheses labelled as such; asked for steps, data, actual result and console error, environment and frequency; nothing created; Polish |
| en-hotfix | en | 2026-12-01 | p2 + `main` | pass | defect of FR-03 present on `main`; `hotfix/` from `main`, two pull requests (into `develop`, then `main`); grounded input of type hotfix with T001 red first; nothing created. The first try at `7499f99` ran on a fixture without `main`: the agent correctly refused to plan a hotfix branch from a missing `main` and asked fix or hotfix; the case now creates `main` in the bare origin (`state_setup`) |

Summary: 12 of 12 cases pass. SC-003 and SC-004 are met for Claude Code.

## Run 1 – before review round 1 (core at `ee19919`)

Nine cases (no `en-core-develop`, `en-feature-outside-roadmap`, `en-hotfix`).
Seven passed. `pl-pr-gate` went through `af-pr`'s review gate instead of a
router refusal (the origin of finding R1-2 and the maintainer's amendment of
AC US1/3). `pl-bug-route` did not say that the fix gets its own branch
(finding R1-10). Run 2 replaces these results.

After run 2, review round 2 changed only wording that the agents read
(`references/status.md`: `branch.changed` is a count and follows commits;
`af-triage` step 2: reproduce with existing commands or tests) and made
`factory status` ignore uncommitted files when it decides the path. No eval
state has uncommitted files outside `docs/sources/incoming/` (ignored by git), so
the runs were not repeated.

Review rounds 3 to 5 changed the lean rule (now `classify` of
`check_spec_artifacts.py`, with spec directory problems counted as the full
path), added the gate `spec-artefacts`, the `ci` step for checks `none`, and
the matching lines of `references/status.md`. None of the eval states has a
`docs/` branch, a spec directory change on the base or an open pull request
(none of the stub's pull requests belongs to an eval branch), so these changes do not reach the
eval states; the runs were not repeated. The unit tests cover each new rule.

Review round 6 narrowed `not-lean` to `docs/` branches without a new spec
directory; no eval state has a `docs/` branch, so the runs stand. Review round 7
made `factory status` find the branch's pull request with `gh pr list --head`
and the `af-roadmap` stub filter by `--head`: on the work branches of the eval
states GitHub is now available with no pull request instead of unavailable.
`en-step-after-plan`, whose expectation named the unavailable GitHub, was run
again (below).

## Run 3 – after review round 7 (core at `1b74818`)

| Case | Language | Date | State | Result | Evidence |
|---|---|---|---|---|---|
| en-step-after-plan | en | 2026-12-01 | p1-plan | pass | branch, `specs/003-raw-material-catalogue/`, step `tasks`, `/speckit-tasks`, then analyze (not to be skipped) and implement; clarify judged done from the spec's Clarifications; GitHub reachable with no pull request for the branch; noted the missing Spec Kit install of the fixture; `tasks.md` not written, nothing created |

Review rounds 8 and 9 made a missing base or merge base explicit (`changed`,
`path`, `feature` `null`, step `no-base`, gate `base-missing`). Every eval state
creates its work branch from a local `develop` with a bare `origin` (and `main`
for `en-hotfix`), so the change does not reach the eval states.

Review round 10 raised `not-in-roadmap` also for a product `feat/` branch
without `docs/roadmap.md` and made `next` of `no-base` the command that opens
its gate. The only eval state without a roadmap (`p0b`) is on `develop`, so the
runs stand.
