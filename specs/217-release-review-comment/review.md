# Review record: 217-release-review-comment

## Round 1 – 2026-12-06 – `311ff33`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | docs/adr/ADR-0041-review-rounds-on-the-delta-with-a-stop-rule-a-strict-gate-and-a-review-comment.md:144 | ADR-0041 | ADR-0041 ("Review comment") says every comment carries the result of `Review record` ("gate passed" or "gate failed"), with no exception for pull requests into `main`; the new comment leaves the gate line out, as the maintainer decided, but only `docs/tech.md` and the script record the exception. | carried: R2-1 |
| R1-2 | P2 | standards | scripts/ci/review_summary.py:162 | FR-001 | The branch of `render_unreviewed` for a target other than `develop` and `main` has no test, and CI never reaches it (`review.yml` runs only for `develop` and `main`). | fixed in ae27af7 |
| R1-3 | P3 | spec | scripts/tests/test_review_summary.py:175 | AC US1/2 | With `--target-branch develop` the test checks only "gate passed", not that the sections per spec directory are still rendered. | fixed in ae27af7 |
| R1-4 | P3 | spec | scripts/ci/review_summary.py:162 | – | The edge case of another target is untested and `docs/tech.md` names only `main`. | fixed in ae27af7 |
| R1-5 | P3 | standards | scripts/tests/test_review_summary.py:174 | – | `assertNotIn("gate passed", text)` adds nothing after the `assertEqual` of the full text. | fixed in ae27af7 |

Verdict: pass with remarks

## Round 2 – 2026-12-06 – `ae27af7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | docs/adr/ADR-0041-review-rounds-on-the-delta-with-a-stop-rule-a-strict-gate-and-a-review-comment.md:144 | ADR-0041 | ADR-0041 says every comment carries the result of `Review record`, with no exception for pull requests into `main`; the exception the maintainer decided is recorded only in `docs/tech.md` and the script. | deferred: #231 |
| R2-2 | P3 | spec | scripts/ci/review_summary.py:14 | ADR-0006 | A hotfix's second pull request into `main` also gets "Release pull request into main: …", which calls it a release. | deferred: #231 |

Verdict: pass with remarks
