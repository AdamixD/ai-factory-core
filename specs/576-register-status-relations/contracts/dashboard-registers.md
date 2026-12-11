# Contract: the register fields of `dashboard.json` (schema 2, additive)

Described by `dashboard/dashboard.schema.json`; every object stays closed.

```json
"$defs": {
  "relation": {
    "type": "object", "additionalProperties": false, "required": ["kind", "target"],
    "properties": {
      "kind": {"enum": ["replaced-by", "replaces", "change", "adr", "requirement", "item", "issue", "withdrawn",
                         "supersedes", "superseded-by", "refines", "refined-by"]},
      "target": {"type": ["string", "null"]}
    }
  }
}
```

- `requirement` gains `replaced_by` (`{"type": ["string", "null"], "pattern": "^N?FR-\\d{2,}$"}`)
  and `relations` (array of `relation`), both required.
- `adr` and `changeRequest` gain `relations` (array of `relation`), required.
- `requirement.status` is the status word (`deprecated`, not `deprecated (→ FR-46)`) unless the cell
  is no allowed form (then the raw cell).

Example (develop's FR-48 and FR-46):

```json
{"id": "FR-46", "status": "deprecated", "replaced_by": "FR-48",
 "relations": [{"kind": "replaced-by", "target": "FR-48"}, {"kind": "replaces", "target": "FR-43"},
               {"kind": "change", "target": "CR-012"}, {"kind": "adr", "target": "ADR-0041"}, …,
               {"kind": "issue", "target": "#355"}]}
{"id": "FR-48", "status": "implemented", "replaced_by": null,
 "relations": [{"kind": "replaces", "target": "FR-46"}, {"kind": "change", "target": "CR-014"}, …]}
```

Readers: the dashboard application (register pages, graph) and `dashboard/scripts/check-contract.mjs`
(CI snapshot). No other reader exists; the app and the script ship together.
