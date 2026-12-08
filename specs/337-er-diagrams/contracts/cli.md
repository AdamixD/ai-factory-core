# Contract: command, messages, CI and sync

## Command (standard library only, managed: copied to products by init and sync)

```text
python3 scripts/data_model_diagram.py [--model-json docs/generated/data-model/model.json]
                                      [--layout docs/data-model-layout.json]
                                      [--out-dir <directory of --model-json>]
                                      [--check | --write-layout]
```

| Case | Default | `--check` | `--write-layout` |
|---|---|---|---|
| no `model.json`, no diagram in `--out-dir` | exit 0, nothing written | exit 0 | exit 2: nothing to place |
| no `model.json`, a diagram exists | exit 1: the diagram has no model | exit 1, names it | exit 2 |
| `model.json` with `format` ≠ 1 or invalid | exit 1 naming the field | exit 1 | exit 1 |
| placement file invalid | exit 1 naming the file and entry | exit 1 | exit 1 |
| geometry errors | both SVGs written for inspection, exit 1 | exit 1, nothing written | exit 1, nothing written |
| ok | writes both SVGs (only when the bytes change), exit 0 | exit 1 if a diagram is missing or differs, else 0 | writes the placement file, exit 0 |

Exit codes: 0 ok, 1 findings or outdated files, 2 usage. Warnings never change the exit code.

## Messages

Prefix `Data model diagrams:`; `ok` and `wrote` lines on stdout, findings on stderr.

```text
Data model diagrams: wrote <dir> (<Model>_logical.svg, <Model>_physical.svg)
Data model diagrams: ok (2 diagrams current)
Data model diagrams: ERROR GR-DATA-019 <diagram>: boxes <a> and <b> overlap
Data model diagrams: ERROR GR-DATA-019 <diagram>: line R/<id> (<parent> -> <child>) passes through <box>
Data model diagrams: ERROR GR-DATA-019 <diagram>: line R/<id> (<parent> -> <child>) passes through the name of <box>
Data model diagrams: ERROR GR-DATA-019 <diagram>: lines R/<a> and R/<b> share a segment at x=<x> | y=<y>
Data model diagrams: ERROR GR-DATA-019 <diagram>: line R/<id> (<parent> -> <child>) does not end on the border of <box>
Data model diagrams: ERROR GR-DATA-019 <diagram>: lines R/<a> and R/<b> end at one point (<x>, <y>)
Data model diagrams: ERROR GR-DATA-019 <diagram>: no route for R/<id> (<parent> -> <child>) at the largest gap (200 px); move tables apart in the placement file
Data model diagrams: ERROR GR-DATA-019 <path> is missing | is outdated: run python3 scripts/data_model_diagram.py
Data model diagrams: ERROR GR-DATA-019 <path> is not a diagram of the current model: remove it
Data model diagrams: ERROR GR-DATA-019 <path> has no <model.json>; remove it
Data model diagrams: ERROR GR-DATA-019 <model.json>: format must be 1; regenerate it with scripts/data_model_package.py
Data model diagrams: ERROR GR-DATA-019 <placement file>: <key>: <reason>
Data model diagrams: WARN GR-DATA-019 <diagram>: <n> line crossings for <t> tables
Data model diagrams: WARN GR-DATA-019 <diagram>: line R/<id> (<parent> -> <child>) is <l> px long, more than half the perimeter <p> px
```

A subtype symbol is named `the subtype symbol of <supertype>`. In default mode a left-over
`*_logical.svg` / `*_physical.svg` of another model name is removed; `--check` reports it.

## CI and sync (after US-29 PR 1 is on `develop`)

- `stacks/common/managed/ci.yml`, job `data-model`, after the package step:
  `- name: GR-DATA-019 the ER diagrams in docs/generated/data-model/ are the model's and pass the geometry lint (ai-factory-core FR-42, ADR-0068)`
  `run: python3 scripts/data_model_diagram.py --check`.
- Core `.github/workflows/ci.yml`, job `data-model`: after the example's package, generate its
  diagrams and run `--check` on them; `--check` on the fixture's expected package (step names cite
  GR-DATA-019). The unit tests run in the existing tests job.
- `stacks/common/stack.yaml`: `managed:` + `{from: scripts/data_model_diagram.py, to: scripts/data_model_diagram.py}`;
  file class `data` + `docs/data-model-layout.json`.
- `generator/factory/data_model.py`: after the package script succeeds, run
  `scripts/data_model_diagram.py` the same way; a failure is a sync conflict naming its findings.
