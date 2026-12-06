# Review record: 187-policies-index

## Round 1 – 2026-12-06 – `bb86de5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/187-policies-index/spec.md:59 | – | Acceptance scenario US2/1 (the standards axis reads `.factory/policies.md` in a product without generated rules) has no test and no recorded check. | open |
| R1-2 | P2 | standards | generator/factory/index.py:41 | GR-ERR-001 | `layer_checks` discards unreadable-workflow and unparsable-test errors, so a broken managed workflow or template test shows as "Checks: none – review only." in a product with no warning; CI `MUST coverage` runs only in core. | open |
| R1-3 | P2 | standards | generator/factory/evidence.py:46 | – | `files_under` lists untracked files of the core checkout, so the product index depends on the work-tree state, not only on core and the profile as index.py:10 says. | open |
| R1-4 | P2 | standards | generator/factory/evidence.py:147 | – | `test_file_checks` reads the file outside the `try`, so a non-UTF-8 template test aborts a product's `factory sync` instead of being reported as an error. | open |
| R1-5 | P3 | spec | skills/af-code-review/references/axis-standards.md:13 | – | For a product the step still says to match each policy's file classes against `.factory/file-classes.json`, although the index holds only the rules that apply. | open |
| R1-6 | P3 | standards | generator/tests/test_index.py:130 | – | `test_output_is_deterministic` renders twice on an unchanged tree in one process, so it cannot catch order that depends on the file system. | open |

Verdict: blocked
