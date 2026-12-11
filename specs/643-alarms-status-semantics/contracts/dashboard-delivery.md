# Contract: the additions to `dashboard.json` (schema 2)

Additive to `dashboard/dashboard.schema.json`; the application reads a missing field as `null`.

## `$defs/window` gains `previous` (required)

```json
"previous": { "anyOf": [ { "$ref": "#/$defs/previousWindow" }, { "type": "null" } ] }
```

`$defs/previousWindow`: an object, `additionalProperties: false`, required `start`, `end`, `seconds`, `merges`,
`releases`, `lead_time`, `restore`, `change_failure`, `review`, each with the same schema as the window's field of
that name (`start` and `end` non-null strings, `seconds` a non-negative integer).

Example (the 30-day window):

```json
"previous": {
  "start": "2026-10-12T12:00:00Z", "end": "2026-11-11T12:00:00Z", "seconds": 2592000,
  "merges": 41, "releases": 2,
  "lead_time": {"median": 7200, "n": 39, "reason": null},
  "restore": {"median": null, "n": 0, "reason": null},
  "change_failure": {"bugs": 1, "features": 12, "reason": null},
  "review": {"first_pass": {"passed": 20, "n": 30}, "rounds": {"total": 52, "n": 30},
             "findings": {"P0": 0, "P1": 3, "n": 30}}
}
```

## `$defs/issueRef` gains `findings` (optional)

```json
"findings": { "anyOf": [
  { "type": "object", "additionalProperties": false, "required": ["P0", "P1", "P2", "P3"],
    "properties": { "P0": {"type": "integer", "minimum": 0}, "P1": {"type": "integer", "minimum": 0},
                    "P2": {"type": "integer", "minimum": 0}, "P3": {"type": "integer", "minimum": 0} } },
  { "type": "null" } ] }
```

Written on every `github.deferred` entry (counts or `null`), never on `github.bugs` entries.
