# Review record: 065-router-status-triage

## Round 1 – 2026-12-01 – `95bfabd`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/factory_status.py:323 | ADR-0019 | The step is `lean` because of the branch type (`docs`); ADR-0019 decides the path by changed paths. A `docs/` branch that changes `scripts/` is reported lean, a `chore/` branch that changes only `docs/` is sent to `speckit-specify`. Repeated in references/status.md and the spec's edge case. | fixed in `aab470c` |
| R1-2 | P1 | spec | skills/af-factory/evals/evals.json:43 | AC US1/3 | The `pl-pr-gate` expectation was widened after the run (af-pr may run the review and commit a round); the spec still says the router refuses, so AC US1/3 as written has no passing eval while SC-003 is reported met. | fixed in `7499f99` |
| R1-3 | P1 | spec | skills/af-triage/evals/evals.json | AC US3/4 | The hotfix scenario (defect on `main`, fixed in production, `hotfix/` from `main`, two pull requests) has no eval case and no recorded check. | fixed in `460abe7` |
| R1-4 | P1 | spec | skills/af-factory/SKILL.md:36 | AC US1/5 | In core on `develop` the router must name the open issues; the state carries only a count and neither SKILL.md nor status.md says to list them; no router eval covers core. | fixed in `aab470c` |
| R1-5 | P1 | spec | skills/af-factory/SKILL.md:27 | FR-009 | The router cannot refuse `/speckit-specify` for a product feature outside the roadmap: `not-in-roadmap` appears only once a `feat/` branch exists, which the specify hook creates; no judgement gate in step 3, the feature row of paths.md does not send unplanned work to `af-roadmap`; no eval. | fixed in `aab470c` |
| R1-6 | P1 | spec | skills/af-triage/SKILL.md:53 | I | "A defect in a feature still on its branch is fixed on that branch" is in no spec, plan or ADR and pulls against af-factory step 2. | fixed in `aab470c` |
| R1-7 | P2 | standards | scripts/factory_status.py:190 | plan Design | `read_review` and `blocking_findings` copy the covering rule and the findings parsing of `check_review_record.py` instead of calling them; the router and CI can drift apart. | fixed in `aab470c` |
| R1-8 | P2 | standards | scripts/factory_status.py:114 | plan Design | `read_roadmap` walks the horizon tables itself, duplicating `check_roadmap.parse_items` because `Item` lacks `horizon` and `issue`. | fixed in `aab470c` |
| R1-9 | P2 | standards | scripts/tests/test_factory_status.py | FR-005 | Untested GitHub branches: `pr view` failing with another error, timeout, invalid JSON, a closed pull request, status contexts with `state` instead of `conclusion`. | fixed in `aab470c` |
| R1-10 | P2 | spec | specs/065-router-status-triage/evals-results.md:25 | SC-003 | `pl-bug-route` is graded "pass with a remark" though expectation 2 (the fix gets its own branch) was not met. | fixed in `db61989` |
| R1-11 | P2 | spec | .github/workflows/ci.yml:168 | SC-005 | The Init smoke step does not assert the reported stage (`current: null`, reason `no docs/roadmap.md`). | fixed in `aab470c` |
| R1-12 | P3 | standards | scripts/factory_status.py:150 | – | `read_branch` runs `rev-parse --abbrev-ref HEAD` with `check=True`; an unborn HEAD gives a traceback instead of exit 0 or 2. | fixed in `aab470c` |
| R1-13 | P3 | standards | scripts/factory_status.py:404 | – | `collect` deletes `roadmap["items"]` after `compute_gates` reads it: a hidden ordering dependency. | fixed in `aab470c` |
| R1-14 | P3 | standards | scripts/factory_status.py:430 | – | `main` maps every `FileNotFoundError` to exit 2 ("not a repository with a profile"), hiding the real cause (for example `git` missing). | fixed in `aab470c` |

Verdict: blocked

## Round 2 – 2026-12-01 – `db61989`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/factory_status.py:172 | FR-003, spec Edge Cases | `changed_paths` counts uncommitted and untracked files, so one scratch file outside `docs/` turns a `docs/` branch from lean to full and closes `not-lean`; the spec says uncommitted changes do not change the step, and CI sees only commits. | open |
| R2-2 | P2 | spec | specs/065-router-status-triage/tasks.md:38 | – | T017 and T018 are checked before the review passed and the pull request exists; the footnote convention has no repository rule. | open |
| R2-3 | P2 | standards | skills/af-factory/references/status.md:21 | plan Design | The schema calls `branch.changed` "paths changed", but the script writes a count; it does not say `changed` is `null` for spike, sync and no work branch. | open |
| R2-4 | P2 | standards | scripts/tests/test_factory_status.py | FR-005 | Still untested: the `gh` timeout branch and `commits_after` with `base=None` (a review on a branch whose base does not exist). | open |
| R2-5 | P2 | standards | docs/adr/ADR-0006-branching-and-feature-numbering.md:111 | VII; ADR-0034 | The accepted ADR-0006 says ADR-0034 "replaces" its consequence, while ADR-0034 is still `proposed`. | open |
| R2-6 | P3 | spec | specs/065-router-status-triage/plan.md:120 | – | The plan lacks the `not-lean` gate and the `changed`/`path` keys, and still counts six router and three triage evals without the `core` state. | open |
| R2-7 | P3 | standards | skills/af-triage/SKILL.md:21 | – | Step 2 reproduces with "a command or a test", while the Gotcha says triage changes no test file; say that reproduction runs existing tests or commands only. | open |

Verdict: blocked
