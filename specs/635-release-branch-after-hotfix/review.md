# Review record: 635-release-branch-after-hotfix

## Round 1 – 2026-12-11 – `7a4a3621`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/merge-pr.sh:296 | tasks.md T011 | New behaviour without a test: for a release branch the train records `checked_develop` and starts a new round when `develop` moved while it waited for the head's checks (log "…, develop or head moved while waiting"); `test_merge_pr_release.sh` covers only a `develop` that moved before the check, so deleting the `now_develop` comparison fails no test. | open |
| R1-2 | P2 | standards | scripts/ci/check_base_is_current.py:108 | – | `provenance()` copies the hotfix-and-twin search of `release.py released_fixes()` (the `candidates` list, the `taken` set, the commit-time rule) and `release.py` keeps its own `HOTFIX_SUBJECT` although it now imports the check; the twin rules already differ on purpose (`fix!:`), so one shared twin finder and one `HOTFIX_SUBJECT` would stop further drift. | open |
| R1-3 | P2 | spec | specs/635-release-branch-after-hotfix/tasks.md:69 | II | T015 (done), the plan's Files table and its Constitution Check II promise FR-32's text and Source in `docs/requirements/requirements.md`; the diff rightly leaves FR-32 to CR-028's acceptance (amended in place, as CR-025 and CR-026), so tasks.md and plan.md claim work that did not happen. | open |
| R1-4 | P3 | standards | scripts/ci/check_base_is_current.py:42 | – | The release branch pattern lives in `process_rules.py RELEASE_BRANCH`, `check_base_is_current.py` and a Bash regex in `merge-pr.sh`, linked only by comments; no test asserts that the Python copies agree. | open |
| R1-5 | P3 | standards | scripts/tests/test_check_base_is_current.py:93 | – | The new test classes (also `scripts/tests/test_release.py:1128`) are preceded by three blank lines instead of two (PEP 8 E303). | open |
| R1-6 | P3 | spec | scripts/ci/check_base_is_current.py:143 | – | The refusal of `develop → main` with the proof also names the product path (`git merge -s ours …`), which ADR-0111 records but plan.md's Contracts table does not. | open |
| R1-7 | P3 | spec | .github/workflows/ci.yml:165 | – | T013 asks to update the `Base is current` step's comment if it names the release exception; it still names only ADR-0066 (here and in `stacks/common/managed/ci.yml`), not false but not updated. | open |
| R1-8 | P3 | spec | scripts/tests/test_release.py:1228 | – | T010 claims `publish` is tested on a release branch merge with the train's and GitHub's subjects; only GitHub's default subject has a new test (the train's subject is head-independent and covered by existing tests). | open |
| R1-9 | P3 | spec | scripts/tests/test_merge_pr_release.sh:137 | – | T012 names a title of another issue or version; only another issue (`#9`) is tested. | open |
| R1-10 | P3 | spec | specs/635-release-branch-after-hotfix/tasks.md:72 | II | T020 (every check of `AGENTS.md`) and T021 (commit) are unchecked although the range holds the commits; the record does not show the checks ran. | open |

Verdict: blocked
