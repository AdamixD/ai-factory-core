# Contract: `release` of `dashboard.json` (schema 2, additive)

The JSON Schema change in `dashboard/dashboard.schema.json`:

```json
"release": {
  "type": "object",
  "additionalProperties": false,
  "required": ["latest", "since", "since_total"],
  "properties": {
    "latest": { "...": "unchanged" },
    "since": { "type": "array", "items": { "$ref": "#/$defs/change" } },
    "since_total": { "type": "integer", "minimum": 0 }
  }
}
```

Examples:

```json
{ "latest": { "tag": "v0.3.5", "date": "…", "sha": "…" }, "since": ["… 59 changes …"], "since_total": 59 }
{ "latest": { "tag": "v0.3.5", "date": "…", "sha": "…" }, "since": ["… 1,000 changes …"], "since_total": 1234 }
{ "latest": null, "since": ["… 100 changes …"], "since_total": 140 }
```

Readers: the dashboard application (Overview). `schema` stays 2: the field is new and the application
and the script ship together (the dashboard bundle, US-17).

## Overview URL state (`/`)

`q` (search over the subject), `page` (from 1), `size` (10, 25, 50, 100; default 25), `sort`
(`date`, `-date`, `subject`, `-subject`, `type`, `-type`; default none = the document's order) and
`type` (a list of type values; `-` is "No type"). Invalid values fall back as in every data table
(`tableSearch`).
