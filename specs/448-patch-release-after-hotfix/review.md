# Review record: 448-patch-release-after-hotfix

## Round 1 – 2026-12-10 – `670b53c5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | scripts/release.py:311 | FR-56, ADR-0085 | `released_fixes` takes every `fix:` commit of `develop..<last tag>`; `develop` never gets `main`'s hotfix squashes, so a later `fix: #N` for the issue of any past hotfix is left out of every future release, wider than ADR-0085 and the runbook say. | fixed in `28215592` |
| R1-2 | P2 | spec | scripts/release.py:79 | FR-56, ADR-0060 | `FIX_SUBJECT` also matches `fix!:`; a breaking `fix!: #N` on `develop` sharing a released hotfix's issue is skipped, dropping its **Breaking:** entry and its weight in `--bumped-version`. | fixed in `28215592` |
| R1-3 | P2 | spec | docs/runbooks/release.md:3 | II | The patch clause before the colon makes the usual flow (release pull request `develop → main`) read as the patch path's too. | fixed in `28215592` |
| R1-4 | P2 | standards | scripts/release.py:675 | – | `close_issues` gets a ref (`origin/develop`) on the hotfix path but prints `target[:7]` ("on origin/") in its warning; the `target = records` alias renames the parameter back. | fixed in `28215592` |
| R1-5 | P3 | spec | docs/tech.md:716 | II | The intro of "Release versioning" still says a release takes two pull requests, and cites neither FR-56 nor ADR-0085. | fixed in `28215592` |
| R1-6 | P3 | spec | docs/runbooks/release.md:129 | II | "The exit codes are those below", but Exit 1 lists only the usual refusals, not the hotfix ones. | fixed in `28215592` |
| R1-7 | P3 | spec | scripts/release.py:425 | AC US3/1 | The left-out log names the issue but not the hotfix commit or the tag that released it. | fixed in `28215592` |
| R1-8 | P3 | standards | scripts/release.py:256 | – | `repo_of` repeats the URL parsing of `remote_repo`, and `hotfix_commits` repeats the "merged at this commit" test of `is_release_merge`. | fixed in `28215592` |

Verdict: pass with remarks

## Round 2 – 2026-12-10 – `28215592`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/tests/test_release.py:958 | – | `test_nothing_is_left_out_after_a_usual_release` makes the regression fix after the hotfix in time, so the time rule alone keeps it; no test pins the stop at the last release merge. | fixed in `abbfc187` |
| R2-2 | P3 | standards | scripts/release.py:354 | – | `released_fixes` searches `develop` twice for the twin's subject, rebuilds the left-out SHA set per candidate, and names the parsed log `develop` and the header fields `head`. | fixed in `abbfc187` |
| R2-3 | P3 | standards | docs/requirements/requirements.md:80 | ADR-0007 | The FR-56 acceptance criterion ends with provenance ("refined in the review of #448 …"), which belongs in the Source column. | fixed in `abbfc187` |
| R2-4 | P3 | standards | docs/runbooks/release.md:8 | – | The rewrapped intro leaves one line at 144 characters. | fixed in `abbfc187` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `abbfc187`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
