# Review record: 198-release-versioning

## Round 1 – 2026-12-06 – `c4faf5e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/release.py:420 | FR-32, ADR-0060, AC US2/6, AC US2/8 | Two failure paths after the draft Release exists leave it behind: a failing `gh api …/assets` raises an uncaught `CalledProcessError` (traceback), and a failing `git tag -a` exits 1 ("refused, nothing created") through `git()`; neither deletes the draft, and no test covers them. | fixed in 051e86c |
| R1-2 | P1 | standards | scripts/tests/test_release.py:4 | SC-001, SC-003, AC US1/1 | The git-cliff cases claim "CI `Scripts` has uv", but the tests run in job `Sources`, which has no `setup-uv` and a shallow checkout without tags: the `Prepare` cases skip silently where the runner has no uv and `ChangelogOfTheFirstRelease` (SC-003) always skips in CI. | fixed in 051e86c |
| R1-3 | P1 | standards | docs/requirements/requirements.md:51 | III, FR-32 | The acceptance text of the accepted FR-32 is rewritten in place ("leave no new tag and no Release" → "create no tag and no Release") instead of a new row; the new wording also contradicts the design, which creates a draft and deletes it on a digest mismatch. | fixed in 051e86c |
| R1-4 | P1 | spec | skills/af-pr/SKILL.md:18 | II, NFR-10, ADR-0060 | The runbook sends the release-prep pull request through `af-code-review` and `af-pr`, but both still call a range lean only when it changes only `docs/` (`af-pr` step 2, `af-code-review` step 2, `references/axis-spec.md` check 7), and `af-pr` starts the description with `Closes #<issue>` where the release needs `Refs #<issue>`. | fixed in 920f9da |
| R1-5 | P1 | spec | docs/tech.md:610 | II, NFR-10 | The `factory_status.py` paragraph says the path is lean "when only `docs/` changes"; `classify` now also treats the root `CHANGELOG.md` as lean. | fixed in 920f9da |
| R1-6 | P2 | spec | .github/pull_request_template.md:8 | NFR-10 | The lean-path comment still reads "Lean path (docs/ only, ADR-0019)", while the release-prep pull request (root `CHANGELOG.md`) also uses this template. | fixed in 920f9da |
| R1-7 | P3 | spec | specs/198-release-versioning/plan.md:53 | – | Plan decision 2 gives `pr-body --version X.Y.Z [--ref …]` with `{version}`, `{previous}`, `{notes}`; the script also requires `--issue` and fills `{{…}}` placeholders including `{{issue}}`. | fixed in 920f9da |
| R1-8 | P3 | spec | docs/tech.md:470 | – | "\"Release versioning\" below" points at a section that comes before "Commit messages". | fixed in 920f9da |
| R1-9 | P3 | spec | skills/af-merge/SKILL.md:36 | – | "exit 1 or 2 left nothing behind", while an exit 2 can leave a draft whose deletion failed (the script and the runbook say to delete it by hand). | fixed in 920f9da |

Verdict: blocked

## Round 2 – 2026-12-06 – `920f9da`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/release.py:431 | – | The clean-up ignores the result of `git tag -d` and always says "no tag left"; if the local tag cannot be deleted the message is wrong and a rerun refuses with "tag already exists". | fixed in 30cfc57 |
| R2-2 | P2 | spec | .github/workflows/ci.yml:205 | I | Job `Sources` gets `fetch-depth: 0` and `setup-uv`, which the plan mentions but no task covers, and the spec's Assumption still says `.github/workflows/` changes only in the two NFR-08 citations. | fixed in 30cfc57 |
| R2-3 | P3 | spec | skills/af-pr/SKILL.md:24 | – | The release prep is called "a release pull request", the term the spec and FR-32 use for the `develop → main` pull request. | fixed in 30cfc57 |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `30cfc57`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | scripts/release.py:434 | – | The branch where the clean-up cannot delete the local tag (the message names the tag to delete by hand) has no test; the push-failure test covers only a successful deletion. | deferred: #229 |

Verdict: pass with remarks
