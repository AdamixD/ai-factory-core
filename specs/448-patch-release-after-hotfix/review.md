# Review record: 448-patch-release-after-hotfix

## Round 1 – 2026-12-10 – `670b53c5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | scripts/release.py:311 | FR-56, ADR-0085 | `released_fixes` takes every `fix:` commit of `develop..<last tag>`; `develop` never gets `main`'s hotfix squashes, so a later `fix: #N` for the issue of any past hotfix is left out of every future release, wider than ADR-0085 and the runbook say. | open |
| R1-2 | P2 | spec | scripts/release.py:79 | FR-56, ADR-0060 | `FIX_SUBJECT` also matches `fix!:`; a breaking `fix!: #N` on `develop` sharing a released hotfix's issue is skipped, dropping its **Breaking:** entry and its weight in `--bumped-version`. | open |
| R1-3 | P2 | spec | docs/runbooks/release.md:3 | II | The patch clause before the colon makes the usual flow (release pull request `develop → main`) read as the patch path's too. | open |
| R1-4 | P2 | standards | scripts/release.py:675 | – | `close_issues` gets a ref (`origin/develop`) on the hotfix path but prints `target[:7]` ("on origin/") in its warning; the `target = records` alias renames the parameter back. | open |
| R1-5 | P3 | spec | docs/tech.md:716 | II | The intro of "Release versioning" still says a release takes two pull requests, and cites neither FR-56 nor ADR-0085. | open |
| R1-6 | P3 | spec | docs/runbooks/release.md:129 | II | "The exit codes are those below", but Exit 1 lists only the usual refusals, not the hotfix ones. | open |
| R1-7 | P3 | spec | scripts/release.py:425 | AC US3/1 | The left-out log names the issue but not the hotfix commit or the tag that released it. | open |
| R1-8 | P3 | standards | scripts/release.py:256 | – | `repo_of` repeats the URL parsing of `remote_repo`, and `hotfix_commits` repeats the "merged at this commit" test of `is_release_merge`. | open |

Verdict: pass with remarks
