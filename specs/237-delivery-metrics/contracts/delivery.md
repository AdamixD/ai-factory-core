# Contract: `dashboard.json` schema 2 (spec 237)

Schema 2 is schema 1 with one more required top-level key, `delivery`, described in
[../data-model.md](../data-model.md) and by `dashboard/dashboard.schema.json` (`$defs`: `delivery-source`,
`fact`, `fact-review`, `usage`, `usage-tool`, `usage-step`, `window`, `median`). Nothing of schema 1 changes.

- Writer: `python3 scripts/factory_dashboard.py` (`--json`, `--output`, the local mode).
- Reader: the dashboard application, which refuses any `schema` other than 2.
- Check: `node dashboard/scripts/check-contract.mjs <file>` in CI (`Dashboard snapshot`); the Python tests
  validate every document they build against the same schema.

Inputs the writer parses (formats owned elsewhere):

| Input | Owner | Parsed with |
|---|---|---|
| `specs/<dir>/usage.json` | spec 238 `data-model.md` | `execution_record.problems()`; any problem → `usage.source: null` |
| `Usage:` line in a squash body or description | spec 238 `contracts/usage-line.md` | its regex; segments split on `; ` |
| `Review: round <n> at <sha>, verdict <v>` | ADR-0041, `check_review_record.LEAN_REVIEW` | that regex; the last match |
| `specs/<dir>/review.md` | ADR-0030, ADR-0041 | `check_review_record.rounds`, `findings_table`, `columns`, `CARRIED` |
