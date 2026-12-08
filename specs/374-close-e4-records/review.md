# Review record: 374-close-e4-records

## Round 1 – 2026-12-08 – `852bf61`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | docs/structure.md:164 | II | The list of the managed `fastapi` files names `tests/serve_probe.py` but not the new managed helper `tests/databases.py`. | fixed in `2a60425` |
| R1-2 | P3 | standards | stacks/fastapi/managed/api/tests/test_system_packages.py:121 | – | The test name `test_install_runs_apt_get_once_for_every_listed_name` reads as one `apt-get` run per package; it asserts one update and one install of all the names. | fixed in `2a60425` |
| R1-3 | P3 | standards | stacks/fastapi/managed/api/scripts/system_packages.py:122 | – | No test covers how `main` hands the validated non-empty list to `install`. | fixed in `2a60425` |
| R1-4 | P3 | standards | stacks/fastapi/managed/api/scripts/image_smoke.py:42 | – | The module imports `http_probe` twice in two styles. | fixed in `2a60425` |

Verdict: pass with remarks

## Round 2 – 2026-12-08 – `2a60425`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
