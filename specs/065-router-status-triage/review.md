# Review record: 065-router-status-triage

## Round 1 – 2026-12-01 – `95bfabd`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/factory_status.py:323 | ADR-0019 | The step is `lean` because of the branch type (`docs`); ADR-0019 decides the path by changed paths. A `docs/` branch that changes `scripts/` is reported lean, a `chore/` branch that changes only `docs/` is sent to `speckit-specify`. Repeated in references/status.md and the spec's edge case. | open |
| R1-2 | P1 | spec | skills/af-factory/evals/evals.json:43 | AC US1/3 | The `pl-pr-gate` expectation was widened after the run (af-pr may run the review and commit a round); the spec still says the router refuses, so AC US1/3 as written has no passing eval while SC-003 is reported met. | open |
| R1-3 | P1 | spec | skills/af-triage/evals/evals.json | AC US3/4 | The hotfix scenario (defect on `main`, fixed in production, `hotfix/` from `main`, two pull requests) has no eval case and no recorded check. | open |
| R1-4 | P1 | spec | skills/af-factory/SKILL.md:36 | AC US1/5 | In core on `develop` the router must name the open issues; the state carries only a count and neither SKILL.md nor status.md says to list them; no router eval covers core. | open |
| R1-5 | P1 | spec | skills/af-factory/SKILL.md:27 | FR-009 | The router cannot refuse `/speckit-specify` for a product feature outside the roadmap: `not-in-roadmap` appears only once a `feat/` branch exists, which the specify hook creates; no judgement gate in step 3, the feature row of paths.md does not send unplanned work to `af-roadmap`; no eval. | open |
| R1-6 | P1 | spec | skills/af-triage/SKILL.md:53 | I | "A defect in a feature still on its branch is fixed on that branch" is in no spec, plan or ADR and pulls against af-factory step 2. | open |
| R1-7 | P2 | standards | scripts/factory_status.py:190 | plan Design | `read_review` and `blocking_findings` copy the covering rule and the findings parsing of `check_review_record.py` instead of calling them; the router and CI can drift apart. | open |
| R1-8 | P2 | standards | scripts/factory_status.py:114 | plan Design | `read_roadmap` walks the horizon tables itself, duplicating `check_roadmap.parse_items` because `Item` lacks `horizon` and `issue`. | open |
| R1-9 | P2 | standards | scripts/tests/test_factory_status.py | FR-005 | Untested GitHub branches: `pr view` failing with another error, timeout, invalid JSON, a closed pull request, status contexts with `state` instead of `conclusion`. | open |
| R1-10 | P2 | spec | specs/065-router-status-triage/evals-results.md:25 | SC-003 | `pl-bug-route` is graded "pass with a remark" though expectation 2 (the fix gets its own branch) was not met. | open |
| R1-11 | P2 | spec | .github/workflows/ci.yml:168 | SC-005 | The Init smoke step does not assert the reported stage (`current: null`, reason `no docs/roadmap.md`). | open |
| R1-12 | P3 | standards | scripts/factory_status.py:150 | – | `read_branch` runs `rev-parse --abbrev-ref HEAD` with `check=True`; an unborn HEAD gives a traceback instead of exit 0 or 2. | open |
| R1-13 | P3 | standards | scripts/factory_status.py:404 | – | `collect` deletes `roadmap["items"]` after `compute_gates` reads it: a hidden ordering dependency. | open |
| R1-14 | P3 | standards | scripts/factory_status.py:430 | – | `main` maps every `FileNotFoundError` to exit 2 ("not a repository with a profile"), hiding the real cause (for example `git` missing). | open |

Verdict: blocked
