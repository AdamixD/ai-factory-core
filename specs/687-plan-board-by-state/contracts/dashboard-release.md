# Contract: the release list and each merge's first release (`dashboard.json`, schema 2)

Additive fields of ADR-0062's contract; a document of an older collector lacks them, and the app reads that as "no
release data" (the Done period offers 7 and 30 days only, default 30).

```json
{
  "release": {
    "latest": { "date": "2026-12-11T19:08:34+01:00", "sha": "a39f125", "tag": "v0.4.1" },
    "since": [],
    "since_total": 0,
    "tags": [
      { "tag": "v0.4.0", "date": "2026-12-11T10:12:00Z" },
      { "tag": "v0.4.1", "date": "2026-12-11T18:08:34Z" }
    ]
  },
  "merged": [
    { "date": "…", "files": [], "issue": 622, "pull_request": 680, "sha": "28672ac", "subject": "…", "type": "feat",
      "released_in": null },
    { "date": "…", "files": [], "issue": 637, "pull_request": 639, "sha": "…", "subject": "…", "type": "fix",
      "released_in": "v0.4.1" }
  ]
}
```

Rules:
- `release.tags`: every `v*` tag, oldest first by the date of the commit it names (UTC, `Z`); `[]` without tags.
- `released_in`: the oldest tag whose history contains the entry's commit; `null` when none does. Computed by
  containment, never by date.
- `dashboard.schema.json` requires both fields (the collector and the schema ship together); the app treats a
  missing field as absent.
