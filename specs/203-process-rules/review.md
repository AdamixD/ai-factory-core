# Review record: 203-process-rules

## Round 1 – 2026-12-07 – `afeb4a0`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | scripts/factory_status.py:478 | AC US3, ADR-0062 | The router now returns `hotfix-develop` and `hotfix-main` for a reviewed `hotfix/<N>-<slug>` branch with no open pull request, but `specKitPosition` in dashboard/src/domain/dashboard.ts:211-225 maps neither step, so the "My branch" page drops the Spec Kit step list and says the branch is not on the full Spec Kit path (before, it reached `pr` and showed Merge). No dashboard test, fixture or e2e state covers it. | fixed in `a8ccf2d` |
| R1-2 | P2 | spec | scripts/factory_status.py:497 | FR-007 | `hotfix_step` suggests `git switch -c fix/<N>-<slug> && git merge origin/develop` whenever the develop pull request is not merged, including when `fix/<N>-<slug>` already exists with an open pull request into `develop`; the command then fails, and the step should point to that pull request. No test covers this state. | fixed in `a8ccf2d` |
| R1-3 | P2 | standards | scripts/ci/review_summary.py:174 | FR-002 | The hotfix line is chosen with `head_branch.startswith("hotfix/")`, a branch-type rule outside `process_rules.py`; use `process_rules.parse_branch` and compare its type. | fixed in `a8ccf2d` |
| R1-4 | P2 | standards | scripts/merge-pr.sh:205 | – | "A pull request of issue N was merged into develop" is implemented twice (inline `gh pr list --state merged --limit 200` here and `factory_status.py` `reached_develop`); the train and the router can drift. Share one helper. | fixed in `a8ccf2d` |
| R1-5 | P2 | ui | dashboard/src/test/dashboard.fixture.json:1172 | ADR-0062 | The fixture gains `branch.target` and the router gains `pull_request.base`, but the dashboard types and the "My branch" page show neither; show the target or state in the plan that the dashboard ignores it. | fixed in `a8ccf2d` |
| R1-6 | P3 | spec | specs/203-process-rules/plan.md:66 | – | Project Structure lists `test_create_feature_branch.sh` and `test_sync_exemption.py` as extended, but the range changes neither (the drift tests are in `test_process_rules.py`). | fixed in `a8ccf2d` |
| R1-7 | P3 | standards | scripts/ci/process_rules.py:32 | – | The docstring says "no side effects at import", but import sets `sys.dont_write_bytecode` and changes `sys.path`. | fixed in `a8ccf2d` |
| R1-8 | P3 | standards | scripts/factory_status.py:344 | – | `reached_develop` turns every `gh` failure into `False` silently, so on a GitHub failure the router recommends `hotfix-develop` with no reason in `github.reason`. | fixed in `a8ccf2d` |

Verdict: blocked

## Round 2 – 2026-12-07 – `a8ccf2d`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | scripts/ci/process_rules.py:110 | FR-001 | The delta adds `develop_pull_request`, a `develop-pr` command-line interface (exit codes 0/1/2) and a router branch (an open `develop` pull request of issue N makes `hotfix-develop` point to `af-merge`; a gh error goes into the `why`), but plan.md D1 (public names, "no side effects at import"), D4 and D5 step 4 still describe the old inline `gh pr list` calls, and neither tasks.md nor docs/tech.md mentions `develop-pr`. | carried: R3-1 |

Verdict: pass with remarks

## Round 3 – 2026-12-07 – `a513c38`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | spec | specs/203-process-rules/plan.md:80 | FR-001 | R2-1 is still partly open: plan.md D1 still says "no side effects at import" (the module sets `sys.dont_write_bytecode`, changes `sys.path` and imports `sync_exemption`); D4 does not describe the open `develop` pull request case (`hotfix-develop` pointing to `af-merge`) or the `gh` error in the step's `why`; docs/tech.md names `develop_pull_request` but not the `develop-pr` command. | deferred: #275 |
| R3-2 | P3 | spec | specs/203-process-rules/plan.md:118 | – | The plan gives `develop_pull_request(issue, state="merged")` and `develop-pr --issue <N> [--state merged or open]`, but the code also takes `repo` and `timeout` (`--repo OWNER/NAME`) with exit codes 0/1/2, and D5 step 4 leaves out the `--repo "$repo"` that `merge-pr.sh` passes. | deferred: #275 |

Verdict: pass with remarks
