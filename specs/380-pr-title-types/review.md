# Review record: 380-pr-title-types

## Round 1 – 2026-12-09 – `7376f47`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | standards | docs/requirements/requirements.md:87 | III, ADR-0007 | NFR-07's text and criterion are rewritten in place; a changed requirement gets a new row and the old one becomes `deprecated (→ …)`, and CR-016's type `change` means new rows replace old ones; the plan's Constitution Check passes III although it contradicts it. | fixed in `ac55d07` |
| R1-2 | P1 | spec | .github/workflows/ci.yml:416 | SC-004, AC US4/1 | The init smoke's product runs `check_commits.py --title … --range …` without `--head-branch`, so nothing shows the product's copies pair the title with its branch or refuse a non-release scope. | fixed in `ac55d07` |
| R1-3 | P1 | spec | stacks/common/template/AGENTS.md:91 | II, FR-002 | The product `AGENTS.md` and pull request template say a title "has no scope", but the managed check requires `chore(release)` on the release pull request from `develop` into `main`; a product following them fails CI. | fixed in `ac55d07` |
| R1-4 | P1 | spec | policies/git/POLICY.md:103 | II, GR-GIT-001 | GR-GIT-008 still shows `feat(api)!: #57 …` as correct, which the amended GR-GIT-001 now refuses. | fixed in `ac55d07` |
| R1-5 | P2 | spec | docs/requirements/changes.md:30 | plan.md "Records", tasks.md T013 | CR-016 is `accepted`, while the plan and T013 say `proposed` and the spec directory does not record the acceptance. | fixed in `ac55d07` |
| R1-6 | P2 | spec | specs/380-pr-title-types/tasks.md:51 | SC-001, plan.md "Tests" | T016 and T017 are open, and the replay result written into SC-001 is not recorded in the spec directory or a review record. | fixed in `ac55d07` |
| R1-7 | P3 | standards | scripts/tests/test_process_rules.py:69 | – | `commit_types` repeats `check_commits.TYPES` by hand. | fixed in `ac55d07` |

Verdict: blocked

## Round 2 – 2026-12-09 – `ac55d07`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-09 – `ba95efa`

Kind: technical – ci: CI `Roadmap` refused NFR-13 in the FR column of T-44's row

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-09 – `db47eee`

Kind: technical – base merge: develop 4976d9c (#422, FR-46 → FR-48) conflicted with this branch's NFR-07 → NFR-13 citation in `af-pr`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
