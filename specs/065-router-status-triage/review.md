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
| R2-1 | P1 | spec | scripts/factory_status.py:172 | FR-003, spec Edge Cases | `changed_paths` counts uncommitted and untracked files, so one scratch file outside `docs/` turns a `docs/` branch from lean to full and closes `not-lean`; the spec says uncommitted changes do not change the step, and CI sees only commits. | fixed in `173572a` |
| R2-2 | P2 | spec | specs/065-router-status-triage/tasks.md:38 | – | T017 and T018 are checked before the review passed and the pull request exists; the footnote convention has no repository rule. | fixed in `f740c68` |
| R2-3 | P2 | standards | skills/af-factory/references/status.md:21 | plan Design | The schema calls `branch.changed` "paths changed", but the script writes a count; it does not say `changed` is `null` for spike, sync and no work branch. | fixed in `173572a` |
| R2-4 | P2 | standards | scripts/tests/test_factory_status.py | FR-005 | Still untested: the `gh` timeout branch and `commits_after` with `base=None` (a review on a branch whose base does not exist). | fixed in `173572a` |
| R2-5 | P2 | standards | docs/adr/ADR-0006-branching-and-feature-numbering.md:111 | VII; ADR-0034 | The accepted ADR-0006 says ADR-0034 "replaces" its consequence, while ADR-0034 is still `proposed`. | fixed in `173572a` |
| R2-6 | P3 | spec | specs/065-router-status-triage/plan.md:120 | – | The plan lacks the `not-lean` gate and the `changed`/`path` keys, and still counts six router and three triage evals without the `core` state. | fixed in `f740c68` |
| R2-7 | P3 | standards | skills/af-triage/SKILL.md:21 | – | Step 2 reproduces with "a command or a test", while the Gotcha says triage changes no test file; say that reproduction runs existing tests or commands only. | fixed in `173572a` |

Verdict: blocked

## Round 3 – 2026-12-01 – `f740c68`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | scripts/factory_status.py:172 | plan Design; ADR-0019 | `changed_paths`, `LEAN_PREFIX` and the new-spec-directory lookup copy the lean rule of `check_spec_artifacts.check`; the roadmap and review rules are shared, the lean rule (the cause of R1-1 and R2-1) is still a second copy. | fixed in `85c190b` |
| R3-2 | P3 | spec | specs/065-router-status-triage/plan.md:102 | – | The plan's Steps table lists `done` last though the code and status.md check it before `lean`, `specify` and `review`. | fixed in `705e1ee` |
| R3-3 | P3 | spec | skills/af-factory/references/status.md:53 | – | An open pull request with checks `none` falls through to `ci` with "checks are running", which misleads when no check exists; neither the plan nor status.md defines it. | fixed in `85c190b` |
| R3-4 | P3 | standards | scripts/factory_status.py:214 | – | The round number comes from `int(title.split()[-1])`, coupling to the display string of `last_round`. | fixed in `85c190b` |
| R3-5 | P3 | standards | scripts/factory_status.py:240 | – | `read_github` catches only `JSONDecodeError` and `KeyError`; `"state": null` or non-object JSON gives a traceback. | fixed in `85c190b` |
| R3-6 | P3 | standards | scripts/tests/test_factory_status.py:541 | – | The timeout test executes the script in the test process and leaves `sys.dont_write_bytecode` and `scripts/ci` on `sys.path` for later tests. | fixed in `85c190b` |

Verdict: pass with remarks

## Round 4 – 2026-12-01 – `6091c59`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | scripts/factory_status.py:155 | FR-003; ADR-0019; II | `read_branch` drops the problems `classify` returns: a branch whose commits only edit a spec directory on the base (or a file directly under `specs/`) is reported `lean` with next `af-pr` and no gate, while the clarification says lean only when every changed path is under `docs/` and CI `Spec artefacts` rejects it. | fixed in `06e27aa` |
| R4-2 | P3 | standards | scripts/factory_status.py:18 | – | The docstring and the plan name only `check_roadmap.py` and `check_review_record.py`; the script now also imports `check_spec_artifacts.py`, which `docs/tech.md` does not name either. | fixed in `987745b` |
| R4-3 | P3 | standards | scripts/factory_status.py:151 | – | One run computes the merge base three times and the base's spec directories twice. | fixed in `06e27aa` |
| R4-4 | P3 | standards | scripts/ci/check_review_record.py:88 | – | `open_blocking` for a findings table without an ID column has no test. | fixed in `06e27aa` |
| R4-5 | P3 | standards | skills/af-triage/SKILL.md:23 | – | A line of about 110 characters, and unwrapped lines in the new `docs/tech.md` paragraph. | fixed in `06e27aa` |

Verdict: blocked

## Round 5 – 2026-12-01 – `987745b`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P2 | spec | specs/065-router-status-triage/plan.md:126 | plan Design; FR-004 | The new gate `spec-artefacts` is in the code and status.md, but not in the plan's Gates table or the spec's FR-004 list. | fixed in `20d8852` |
| R5-2 | P3 | spec | docs/adr/ADR-0033-router-as-a-thin-dispatcher-with-state-from-factory-status.md:47 | – | ADR-0033 names only `check_roadmap.py` and `check_review_record.py` and lists the fact gates without `not-lean` and `spec-artefacts`. | fixed in `15a662d` |
| R5-3 | P3 | spec | scripts/factory_status.py:298 | spec Edge Cases | A `docs/` branch that only edits an old spec directory gets both `spec-artefacts` and `not-lean`; `not-lean` advises a new spec directory, which would not fix it. | fixed in `15a662d` |
| R5-4 | P3 | spec | specs/065-router-status-triage/evals-results.md:56 | SC-003 | The note after run 2 covers only round 2; rounds 3 and 4 changed status.md and the lean rule without saying whether the eval states are affected. | fixed in `20d8852` |
| R5-5 | P3 | standards | scripts/ci/check_spec_artifacts.py:77 | – | The `classify` docstring defines lean as no outside paths and no new directories; the router also counts problems as full. | fixed in `15a662d` |
| R5-6 | P3 | standards | scripts/tests/test_factory_status.py | – | The old-spec-directory test uses `assertIn` and misses the gate overlap; no test for a file directly under `specs/`. | fixed in `15a662d` |
| R5-7 | P3 | standards | scripts/tests/test_check_review_record.py:181 | – | Three blank lines before `class OpenBlocking`. | fixed in `15a662d` |
| R5-8 | P3 | standards | scripts/factory_status.py:154 | – | The merge base is still computed twice (`git_ok` then `git`). | fixed in `15a662d` |

Verdict: pass with remarks

## Round 6 – 2026-12-01 – `20d8852`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R6-1 | P2 | spec | specs/065-router-status-triage/spec.md:253 | FR-004 | FR-004 says `not-lean` covers paths outside `docs/`; the plan, status.md and the code use "outside `docs/` and `specs/`". | fixed in `26685e5` |
| R6-2 | P2 | spec | scripts/factory_status.py:300 | Clarifications (R1-1); Edge Cases | `not-lean` stays closed after a `docs/` branch has taken the full path correctly (a complete new spec directory and a covering round): step `pr` while the gate blocks `pr`, against a CI result that passes; its remedy does not clear it; no test. | fixed in `1cd0449` |
| R6-3 | P3 | spec | specs/065-router-status-triage/plan.md:63 | – | The plan says the behaviour of `check_spec_artifacts.py` does not change but names no test that confirms it. | fixed in `26685e5` |
| R6-4 | P3 | standards | scripts/factory_status.py:141 | – | `BranchContext` is used before its definition with a quoted forward reference. | fixed in `1cd0449` |
| R6-5 | P3 | standards | scripts/ci/check_review_record.py:80 | – | `open_blocking` repeats the header lookup of `finding_problems`. | fixed in `1cd0449` |

Verdict: pass with remarks

## Round 7 – 2026-12-01 – `26685e5`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R7-1 | P2 | standards | scripts/factory_status.py:166 | – | Without `origin/<base>` or `<base>` the branch counts zero changes: a `docs/` branch that changes `scripts/` is reported lean with no reason or gate. | fixed in `1b74818` |
| R7-2 | P2 | standards | scripts/factory_status.py:132 | – | Hidden files such as `.DS_Store` in `docs/sources/incoming/` open `incoming-sources`, which `af-intake` can never clear. | fixed in `1b74818` |
| R7-3 | P3 | standards | scripts/factory_status.py:252 | – | "No pull request" is recognised by the English stderr text of `gh pr view`; `gh pr list --head` needs no message parsing. | fixed in `1b74818` |
| R7-4 | P3 | standards | scripts/factory_status.py:201 | – | A conditional glob and a walrus comprehension over a conditional file read on long single lines. | fixed in `1b74818` |
| R7-5 | P3 | spec | specs/065-router-status-triage/evals-results.md:63 | SC-003 | The note on the eval runs covers rounds 3 to 5, not round 6's `not-lean` change. | fixed in `d9e2386` |
| R7-6 | P3 | spec | specs/065-router-status-triage/tasks.md:19 | – | T007 and T010 still count six and three cases; `evals.json` has eight and four. | fixed in `d9e2386` |

Verdict: pass with remarks

## Round 8 – 2026-12-01 – `d9e2386`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R8-1 | P2 | standards | scripts/factory_status.py:180 | – | Without a base the document still states `changed: 0`, `path: lean`, step `lean` and `covers_head: true`, while `base-missing` says both are unknown; the test only checks the gate exists. | fixed in `b2cd3f7` |
| R8-2 | P3 | spec | specs/065-router-status-triage/spec.md:257 | – | FR-004 places the hidden-files rule after the `base-missing` clause and reads as a review log. | fixed in `67953d7` |
| R8-3 | P3 | spec | specs/065-router-status-triage/plan.md:126 | – | The plan's `incoming-sources` row lacks the hidden-file exclusion. | fixed in `67953d7` |
| R8-4 | P3 | spec | docs/adr/ADR-0033-router-as-a-thin-dispatcher-with-state-from-factory-status.md:54 | – | ADR-0033's list of fact gates lacks `base-missing`. | fixed in `b2cd3f7` |
| R8-5 | P3 | spec | skills/af-factory/references/status.md:70 | – | `base-missing` says the review coverage cannot be computed, yet the document reports `covers_head: true` (same cause as R8-1). | fixed in `b2cd3f7` |
| R8-6 | P3 | spec | specs/065-router-status-triage/evals-results.md:14 | – | The fixture note says the stub did not filter `gh pr view`; it did not answer it at all. | fixed in `b2cd3f7` |
| R8-7 | P3 | spec | skills/af-roadmap/evals/fixture/gh_stub.py:113 | – | The `--head` filter of the `af-roadmap` stub is in no plan section or task. | fixed in `67953d7` |
| R8-8 | P3 | standards | scripts/tests/test_factory_status.py:165 | – | The test stub ignores `--state` of `pr list --head`; names `view_error` and `test_pr_view_error_…` remain from the removed call. | fixed in `b2cd3f7` |

Verdict: pass with remarks

## Round 9 – 2026-12-01 – `67953d7`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R9-1 | P2 | standards | scripts/factory_status.py:174 | – | When `git merge-base` fails (a shallow clone), the branch silently counts zero changes and takes any `specs/<issue>-*` as the feature, with no gate: the guess `no-base` removed for a missing base ref. | fixed in `55d4cd3` |
| R9-2 | P2 | standards | scripts/tests/test_check_review_record.py:181 | – | `CommitsAfterWithoutBase` subclasses `ReviewRecord` and runs its 19 tests a second time. | fixed in `55d4cd3` |
| R9-3 | P3 | standards | scripts/factory_status.py:173 | – | After the early return, `if context.base else None` and `found is not None` are dead conditions. | fixed in `55d4cd3` |
| R9-4 | P3 | standards | scripts/ci/check_review_record.py:131 | – | No caller passes `base=None` any more; that branch of `commits_after` and its new test are unreachable. | fixed in `55d4cd3` |
| R9-5 | P3 | spec | specs/065-router-status-triage/plan.md:143 | – | The GitHub section mixes the eval stub and the missing base into the list of `gh` calls. | fixed in `3036e05` |
| R9-6 | P3 | spec | specs/065-router-status-triage/spec.md:258 | – | FR-004's closing note on which rounds added which gates is wrong. | fixed in `3036e05` |
| R9-7 | P3 | spec | specs/065-router-status-triage/evals-results.md:66 | SC-003 | No note on whether round 8 (`no-base`) reaches the eval states. | fixed in `3036e05` |

Verdict: pass with remarks

## Round 10 – 2026-12-01 – `3036e05`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R10-1 | P1 | spec | scripts/factory_status.py:327 | FR-009, FR-004 | `not-in-roadmap` needs `roadmap.present`: a product `feat/` branch without `docs/roadmap.md` gets step `specify` with no gate and no `af-roadmap`; no test. | fixed in `4c62a99` |
| R10-2 | P2 | spec | scripts/factory_status.py:355 | FR-003 | Without a merge base, `next` is still `git fetch origin <base>`, which does not open the gate whose reason says `git fetch --unshallow`; status.md repeats the single remedy. | fixed in `4c62a99` |
| R10-3 | P3 | spec | specs/065-router-status-triage/plan.md:99 | – | The plan's `no-base` and `base-missing` rows lack the missing merge base case. | fixed in `3c823da` |
| R10-4 | P3 | spec | scripts/factory_status.py:48 | – | `FAILED` includes `ERROR`; the plan's check summary does not list it. | fixed in `3c823da` |

Verdict: blocked

## Round 11 – 2026-12-01 – `3c823da`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R11-1 | P3 | spec | docs/adr/ADR-0033-router-as-a-thin-dispatcher-with-state-from-factory-status.md:58 | – | ADR-0033's list of fact gates names "a base branch missing locally" but not the missing merge base case that `base-missing` also covers since round 9. | open |

Verdict: pass with remarks
