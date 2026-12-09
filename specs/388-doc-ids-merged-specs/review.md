# Review record: 388-doc-ids-merged-specs

## Round 1 – 2026-12-09 – `d75eecb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_check_doc_ids.py:369 | AC US1/2 | `test_untracked_and_uncommitted_specs_are_judged` does not test the uncommitted case: after the commit, `specs/388-new/spec.md` is new against the merge base anyway, so an implementation that diffs only `<merge base> HEAD` plus untracked files passes too. Test an uncommitted edit of a merged spec and a staged new spec. | fixed in `cbfc078` |
| R1-2 | P2 | standards | scripts/tests/test_check_doc_ids.py:403 | FR-005 | `test_merge_ref_of_a_pull_request` cannot fail: the spec the base adds after the fork point cites a known ID, so an implementation that judged it would still pass. Make it cite an unknown ID. | fixed in `cbfc078` |
| R1-3 | P2 | standards | scripts/tests/test_check_doc_ids.py:357 | FR-005 | No test pins `--base HEAD`, which CI passes for the release pull request, pushes and dispatches: a clean head whose merged spec cites an unknown ID must pass. | fixed in `cbfc078` |
| R1-4 | P3 | spec | scripts/tests/test_check_doc_ids.py:386 | spec Edge Cases | No test renames a merged spec directory, which the spec says is judged at its new path. | fixed in `cbfc078` |

Verdict: blocked

## Round 2 – 2026-12-09 – `cbfc078`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
