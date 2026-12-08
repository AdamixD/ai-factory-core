# Contract: the placement file `docs/data-model-layout.json`

The placement file (option `--layout`). Optional, hand-written, product-owned (never written by sync, class `data`). Read with the
standard library `json` module.

```json
{
  "format": 1,
  "tables": {
    "app_user": [0, 1],
    "service_order": [3, 2]
  },
  "logical": {},
  "physical": {
    "app_user": [0, 4]
  }
}
```

| Key | Required | Value |
|---|---|---|
| `format` | yes | `1` |
| `tables` | no | table physical name → `[column, row]`, both non-negative integers; holds for both diagrams |
| `logical` | no | the same shape; overrides `tables` in the logical diagram |
| `physical` | no | the same shape; overrides `tables` in the physical diagram |

Errors (exit 1, `ERROR GR-DATA-019 docs/data-model-layout.json: <key>: <reason>`): not JSON or not
an object; an unknown top-level key; `format` missing or not `1`; a map that is not an object; a
table the model does not have; a table not in that diagram (a technical table in `logical`, or in
`tables` when the logical diagram would place it – technical tables belong in `physical`); a cell
that is not two non-negative integers; two tables in one cell of one diagram.

Semantics: a placed table keeps its cell; an unplaced table gets its automatic cell, or the next
free column to the right in the same row when that cell is taken. Columns and rows without a table
take no space.

`--write-layout` writes the effective placement of every table: a table with the same cell in both
diagrams goes to `tables`, otherwise to `logical` and `physical`; keys sorted; `json.dumps(indent=2)`
with cells on one line; LF; final newline. Regenerating from the written file gives identical
diagrams.
