# Review record: 187-policies-index

## Round 1 – 2026-12-06 – `bb86de5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/187-policies-index/spec.md:59 | – | Acceptance scenario US2/1 (the standards axis reads `.factory/policies.md` in a product without generated rules) has no test and no recorded check. | fixed in 2c9cf33 |
| R1-2 | P2 | standards | generator/factory/index.py:41 | GR-ERR-001 | `layer_checks` discards unreadable-workflow and unparsable-test errors, so a broken managed workflow or template test shows as "Checks: none – review only." in a product with no warning; CI `MUST coverage` runs only in core. | fixed in 8bf8de4 |
| R1-3 | P2 | standards | generator/factory/evidence.py:46 | – | `files_under` lists untracked files of the core checkout, so the product index depends on the work-tree state, not only on core and the profile as index.py:10 says. | fixed in 8bf8de4 |
| R1-4 | P2 | standards | generator/factory/evidence.py:147 | – | `test_file_checks` reads the file outside the `try`, so a non-UTF-8 template test aborts a product's `factory sync` instead of being reported as an error. | fixed in 8bf8de4 |
| R1-5 | P3 | spec | skills/af-code-review/references/axis-standards.md:13 | – | For a product the step still says to match each policy's file classes against `.factory/file-classes.json`, although the index holds only the rules that apply. | fixed in 01aca73 |
| R1-6 | P3 | standards | generator/tests/test_index.py:130 | – | `test_output_is_deterministic` renders twice on an unchanged tree in one process, so it cannot catch order that depends on the file system. | fixed in 9cbe277 |

Verdict: blocked

## Round 2 – 2026-12-06 – `2c9cf33`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | generator/factory/index.py:64 | – | The index lists template tests as init copies them while CI `MUST coverage` lists git-tracked files, so the two may find different checks; spec FR-002 ("one shared implementation") and plan decision 2 do not record the difference. | fixed in 7fbbad4 |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `7fbbad4`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
