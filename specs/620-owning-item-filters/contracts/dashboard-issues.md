# Contract: `issues` in `dashboard.json` and the owner filters in the URL (#620)

## `dashboard.schema.json` (schema 2, additive)

`issues` is required at the top level; every object is closed (`additionalProperties: false`).

```json
"issues": {
  "description": "Every issue the snapshot knows, with the item and the epic that own it (spec 620).",
  "type": "array",
  "items": { "$ref": "#/$defs/issue" }
}
"issue": {
  "type": "object", "additionalProperties": false,
  "required": ["epic", "item", "number", "parent", "title", "type"],
  "properties": {
    "number": { "type": "integer", "minimum": 1 },
    "title": { "type": "string" },
    "type": { "type": ["string", "null"] },
    "parent": { "type": ["integer", "null"], "minimum": 1 },
    "item": { "$ref": "#/$defs/ownerRef" },
    "epic": { "oneOf": [{ "$ref": "#/$defs/ownerRef" }, { "type": "null" }] }
  }
}
"ownerRef": {
  "type": "object", "additionalProperties": false, "required": ["id", "issue"],
  "properties": { "id": { "type": ["string", "null"] }, "issue": { "type": "integer", "minimum": 1 } }
}
```

Example (core, 2026-12-11):

```json
{"epic": {"id": "E8", "issue": 414}, "item": {"id": null, "issue": 619}, "number": 619, "parent": 414,
 "title": "tracker-sync push runs cancel the merge train's checks", "type": "Bug"}
```

## URL state

| Page | Parameter | Value | Default |
|---|---|---|---|
| `/work` | `item`, `epic` | an array of labels (`["US-18"]`), or one label (`US-18`) | `[]` |
| `/delivery` | `item`, `epic` | the same, beside `window`, `q`, `page`, `size`, `sort` | `[]` |

A label is a roadmap ID (`US-18`, `T-95`, `E8`) or `#N`. A label the dashboard does not know is dropped; a known
label with no row keeps the choice and shows the table's empty state.

## Plan's link

`/work?item=["<ID>"]` from an item card whose item owns at least one open pull request.
