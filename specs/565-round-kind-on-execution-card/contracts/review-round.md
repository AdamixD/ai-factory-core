# Contract: the round object of `dashboard.json` (schema 2, additive)

JSON Schema 2020-12 fragment for `$defs.round` in `dashboard/dashboard.schema.json` after this feature
(closed object; the five new keys are required and nullable):

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["axes", "date", "escalated", "findings", "kind", "number", "reason", "review", "scope", "sha", "verdict"],
  "properties": {
    "review": { "type": ["integer", "null"], "minimum": 1 },
    "kind": { "enum": ["ci", "base merge", "technical", null] },
    "reason": { "type": ["string", "null"] },
    "scope": { "type": ["string", "null"] },
    "escalated": { "type": ["string", "null"] }
  }
}
```

(The existing properties `axes`, `date`, `findings`, `number`, `sha`, `verdict` keep their definitions.)

## Example: PR #553's record (headings 1–5)

```json
[
  {"number": 1, "review": 1, "kind": null, "reason": null, "scope": null, "escalated": null, "verdict": "blocked"},
  {"number": 2, "review": 2, "kind": null, "reason": null, "scope": null, "escalated": null, "verdict": "blocked"},
  {"number": 3, "review": 3, "kind": null, "reason": null, "scope": null, "escalated": null, "verdict": "pass"},
  {"number": 4, "review": null, "kind": "ci", "reason": "CI `Roadmap` fails on FR-34", "scope": "narrow", "escalated": null, "verdict": "blocked"},
  {"number": 5, "review": 4, "kind": null, "reason": null, "scope": "narrow", "escalated": "1. Zgoda", "verdict": "pass"}
]
```

(`axes`, `date`, `findings` and `sha` omitted for brevity.)

## Readers

- The execution card (`ExecutionPage.tsx`): every field; a missing new field reads as null.
- Delivery (`review.last.round`, #564) does not read these fields; it keeps using `counts()` directly.
