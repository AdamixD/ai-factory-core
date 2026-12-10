# Review record: 512-noninteractive-init

## Round 1 – 2026-12-10 – `701d12b0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | generator/factory_init.py:126 | FR-013, T013 | `--help` shows only the docstring's first line (`description=__doc__.splitlines()[0]`): it names `--answers` and its keys but not their types, and not the missing-parameters error (exit 64, nothing written) without a terminal, which FR-013 requires of the help text. | fixed in `d9e54d2f` |
| R1-2 | P3 | standards | generator/factory_init.py:183 | – | The comma-separated agent tools are parsed by the same expression in `interview` and for `--agents` in `main`; one helper would keep the flag and the prompt from drifting apart. | fixed in `d9e54d2f` |

Verdict: blocked

## Round 2 – 2026-12-10 – `f1f9c56c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
