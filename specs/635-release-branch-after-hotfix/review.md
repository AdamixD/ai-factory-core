# Review record: 635-release-branch-after-hotfix

## Round 1 – 2026-12-11 – `7a4a3621`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/merge-pr.sh:296 | tasks.md T011 | New behaviour without a test: for a release branch the train records `checked_develop` and starts a new round when `develop` moved while it waited for the head's checks (log "…, develop or head moved while waiting"); `test_merge_pr_release.sh` covers only a `develop` that moved before the check, so deleting the `now_develop` comparison fails no test. | fixed in `2ce829c3` |
| R1-2 | P2 | standards | scripts/ci/check_base_is_current.py:108 | – | `provenance()` copies the hotfix-and-twin search of `release.py released_fixes()` (the `candidates` list, the `taken` set, the commit-time rule) and `release.py` keeps its own `HOTFIX_SUBJECT` although it now imports the check; the twin rules already differ on purpose (`fix!:`), so one shared twin finder and one `HOTFIX_SUBJECT` would stop further drift. | fixed in `2ce829c3` |
| R1-3 | P2 | spec | specs/635-release-branch-after-hotfix/tasks.md:69 | II | T015 (done), the plan's Files table and its Constitution Check II promise FR-32's text and Source in `docs/requirements/requirements.md`; the diff rightly leaves FR-32 to CR-028's acceptance (amended in place, as CR-025 and CR-026), so tasks.md and plan.md claim work that did not happen. | fixed in `2ce829c3` |
| R1-4 | P3 | standards | scripts/ci/check_base_is_current.py:42 | – | The release branch pattern lives in `process_rules.py RELEASE_BRANCH`, `check_base_is_current.py` and a Bash regex in `merge-pr.sh`, linked only by comments; no test asserts that the Python copies agree. | carried: R2-1 |
| R1-5 | P3 | standards | scripts/tests/test_check_base_is_current.py:93 | – | The new test classes (also `scripts/tests/test_release.py:1128`) are preceded by three blank lines instead of two (PEP 8 E303). | carried: R2-2 |
| R1-6 | P3 | spec | scripts/ci/check_base_is_current.py:143 | – | The refusal of `develop → main` with the proof also names the product path (`git merge -s ours …`), which ADR-0111 records but plan.md's Contracts table does not. | carried: R2-3 |
| R1-7 | P3 | spec | .github/workflows/ci.yml:165 | – | T013 asks to update the `Base is current` step's comment if it names the release exception; it still names only ADR-0066 (here and in `stacks/common/managed/ci.yml`), not false but not updated. | carried: R2-4 |
| R1-8 | P3 | spec | scripts/tests/test_release.py:1228 | – | T010 claims `publish` is tested on a release branch merge with the train's and GitHub's subjects; only GitHub's default subject has a new test (the train's subject is head-independent and covered by existing tests). | carried: R2-5 |
| R1-9 | P3 | spec | scripts/tests/test_merge_pr_release.sh:137 | – | T012 names a title of another issue or version; only another issue (`#9`) is tested. | carried: R2-6 |
| R1-10 | P3 | spec | specs/635-release-branch-after-hotfix/tasks.md:72 | II | T020 (every check of `AGENTS.md`) and T021 (commit) are unchecked although the range holds the commits; the record does not show the checks ran. | carried: R2-7 |

Verdict: blocked

## Round 2 – 2026-12-11 – `2ce829c3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/ci/check_base_is_current.py:42 | – | The release branch pattern lives in `process_rules.py RELEASE_BRANCH`, `check_base_is_current.py` and a Bash regex in `merge-pr.sh`, linked only by comments; no test asserts that the Python copies agree. | deferred: #645 |
| R2-2 | P3 | standards | scripts/tests/test_check_base_is_current.py:93 | – | The new test classes (also `scripts/tests/test_release.py:1128`) are preceded by three blank lines instead of two (PEP 8 E303). | deferred: #645 |
| R2-3 | P3 | spec | scripts/ci/check_base_is_current.py:143 | – | The refusal of `develop → main` with the proof also names the product path (`git merge -s ours …`), which ADR-0111 records but plan.md's Contracts table does not. | deferred: #645 |
| R2-4 | P3 | spec | .github/workflows/ci.yml:165 | – | T013 asks to update the `Base is current` step's comment if it names the release exception; it still names only ADR-0066 (here and in `stacks/common/managed/ci.yml`), not false but not updated. | deferred: #645 |
| R2-5 | P3 | spec | scripts/tests/test_release.py:1228 | – | T010 claims `publish` is tested on a release branch merge with the train's and GitHub's subjects; only GitHub's default subject has a new test (the train's subject is head-independent and covered by existing tests). | deferred: #645 |
| R2-6 | P3 | spec | scripts/tests/test_merge_pr_release.sh:137 | – | T012 names a title of another issue or version; only another issue (`#9`) is tested. | deferred: #645 |
| R2-7 | P3 | spec | specs/635-release-branch-after-hotfix/tasks.md:72 | II | T020 (every check of `AGENTS.md`) and T021 (commit) are unchecked although the range holds the commits; the record does not show the checks ran. | deferred: #645 |
| R2-8 | P3 | spec | scripts/ci/check_base_is_current.py:102 | – | The shared `find_twin()`, now used by `release.py released_fixes()`, and `release.py` reusing `base_check.HOTFIX_SUBJECT` are not named in plan.md's Contracts (only `provenance()`) or Files row, nor in T003 or T010. | deferred: #645 |
| R2-9 | P3 | standards | scripts/tests/test_merge_pr_release.sh:103 | – | The inner default in `"${MOVE_DEVELOP:+$(sha "${MOVE_DEVELOP:-develop}")}"` never applies (the `:+` branch runs only when `MOVE_DEVELOP` is set); `$(sha "$MOVE_DEVELOP")` says the same. | deferred: #645 |

Verdict: pass with remarks
