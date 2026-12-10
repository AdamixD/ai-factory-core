# Contract: the cost fields of `dashboard.json` schema 2 (spec 524)

Additive to spec 237's contract (`contracts/delivery.md`): `dashboard/dashboard.schema.json` gains
`$defs/cost` and the required fields `delivery.prices`, `usageTool.{input_tokens, output_tokens,
cache_read_tokens, cache_write_tokens, cost}`, `usage.cost` and `window.cost`, described in
[../data-model.md](../data-model.md). `schema` stays 2; nothing of schema 2 is removed or renamed.

- Writer: `python3 scripts/factory_dashboard.py`.
- Reader: the dashboard application (`dashboard/src/domain/dashboard.ts`).
- Check: `node dashboard/scripts/check-contract.mjs <file>` (CI `Dashboard snapshot`); the Python tests
  validate every document they build against the same schema.

Inputs the writer parses (formats owned elsewhere):

| Input | Owner | Parsed with |
|---|---|---|
| `scripts/model_prices.json` | spec 524 `contracts/model-prices.md` | `price_problems()`; any problem → `prices.available: false` |
| the usage blocks of `specs/<dir>/usage.json` | spec 468 `data-model.md`, spec 524 `data-model.md` | missing split fields read as null |

Not breaking (ADR-0074): a product's application and contract script come from the same core release.
