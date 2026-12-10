# Data model: agent cost (spec 524)

Three shapes change, all additively: the usage block of the session sources (spec 468), the price table
(new), and the `delivery` part of `dashboard.json` schema 2 (spec 237). The execution record (spec 238)
keeps version 1 and gains the new usage fields only through its `tools`, which are the summary's tool
objects unchanged (ADR-0096).

## Usage block (spec 468 `<Usage>`, summary version 1)

| Field | Type | Rule |
|---|---|---|
| `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `requests` | int \| null | unchanged |
| `cache_write_5m_tokens` | int \| null | **new**: tokens written to the 5-minute cache; null when any counted call lacks the split |
| `cache_write_1h_tokens` | int \| null | **new**: tokens written to the 1-hour cache; same rule |

- Claude Code: from `usage.cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`; a call
  with `cache_creation_input_tokens` 0 has 0/0; a call with writes and no split has null/null.
- Copilot: null/null.
- Where tokens are unknown (`unknown["tokens"]`), the split is null too.
- A Claude Code call whose `usage.speed` is `fast` is counted under the model `<id>:fast`.
- A record written before this change has no split fields; a reader treats them as null.

## Price table `scripts/model_prices.json`

```json
{
  "schema": "af-model-prices",
  "version": 1,
  "currency": "USD",
  "unit": "per million tokens",
  "models": {
    "claude-opus-5-5": {"input": 4, "output": 20, "cache_read": 0.2, "cache_write_5m": 5, "cache_write_1h": 8,
                        "as_of": "2026-12-10", "source": "https://platform.claude.com/docs/en/about-claude/pricing"},
    "claude-haiku-5-5": {"input": 0.1, "output": 0.5, "cache_read": 0.01, "cache_write_5m": 0.125, "cache_write_1h": 0.2,
                         "as_of": "2026-12-10", "source": "…",
                         "long_context": {"above_prompt_tokens": 100000, "input": 0.5, "output": 2.5, "cache_read": 0.05,
                                          "cache_write_5m": 0.625, "cache_write_1h": 1}}
  }
}
```

| Rule | |
|---|---|
| Model key | the exact id an adapter records (`claude-opus-5-5`, `claude-opus-5-5:fast`); no prefix match, no alias inference |
| Rates | non-negative numbers, USD per million tokens |
| `as_of` | `YYYY-MM-DD`, the date the rate was read from `source` |
| `source` | an `https://` URL |
| `long_context` | optional; `above_prompt_tokens` a positive integer and the five rates |
| Problems | `schema` other than `af-model-prices`, `version` other than 1, `currency` other than `USD`, an entry without a rate, `as_of` or `source`, a negative rate, an unknown key → the table is invalid |

## `dashboard.json` schema 2 additions

### `cost` (new `$defs/cost`)

| Field | Type | Rule |
|---|---|---|
| `low`, `high` | number \| null | USD, rounded to 6 decimals; both null exactly when `reason` is set; `low ≤ high` |
| `as_of` | string \| null | the earliest `as_of` among the price entries used; null when unknown |
| `reason` | string \| null | why the cost is unknown, else null |

### `delivery.prices` (new, required)

| Field | Type | Rule |
|---|---|---|
| `available` | bool | the table exists and has no problem |
| `reason` | string \| null | `no price table`, or `the price table is invalid: <first problem>` |
| `as_of` | string \| null | the earliest `as_of` of the whole table (the Delivery label) |

### `usage.tools[]` (`$defs/usageTool`), new required fields

| Field | Rule |
|---|---|
| `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens` | the attributed `totals.all` counts (record); null for a `Usage:` line |
| `cost` | record and status `measured`: the computed cost or unknown with a reason; status `none`/`unavailable`: unknown, `not measured`; a line: unknown, `the Usage: line has no per-model tokens` |

`tokens` (the sum) stays.

### `usage.cost` (new, required): the pull request's total

| Case | Value |
|---|---|
| `source` null | unknown, the usage's own `reason` |
| no tool with status `measured` | unknown, `no measured tool` |
| a measured tool's cost unknown | unknown, `<tool>: <its reason>` (the first such tool) |
| otherwise | the sums of the measured tools' `low` and `high`; `as_of` the earliest of theirs |

### Tool cost computation

For each model `m` of the tool's attributed `models` (`{main, subagent}` usage blocks):

1. Usage `u` = `main` + `subagent`, or `main` alone when every field of `subagent` is null (the tool does not
   tell subagents apart – the rule of `totals.all`); a null field in either side makes the sum null.
2. Unknown, `no price for model <m>`, when the table has no entry `m`; unknown, `tokens unknown for <m>`,
   when any of the four token counts of `u` is null.
3. Write cost: exact `5m × r5 + 1h × r1` when both split fields are known and sum to `cache_write_tokens`;
   otherwise low `cache_write × min(r5, r1)`, high `cache_write × max(r5, r1)`.
4. `low` = `input × r_in + output × r_out + cache_read × r_read + write_low`; `high` the same with
   `write_high`; with a `long_context` tier, `high` uses the tier's rates (and `low` the lower of the two
   tiers per term).
5. The tool's cost is the sum over its models; unknown when the table is unavailable (its reason), when
   `models` is not an object (`no per-model usage`), or when any model's cost is unknown (that reason).

Amounts are summed in integer micro-dollars (`round(tokens × rate)` per term, rates per million tokens) and
written as USD with 6 decimals.

### `window.cost` (`$defs/window`, new required field)

| Field | Type | Rule |
|---|---|---|
| `total` | `{low, high}` \| null | the sums over the window's merged pull requests with a known `usage.cost`; null when n is 0 or the window has no start |
| `median` | `{low, high}` \| null | ADR-0097's median of the lows and of the highs (integer micro-dollars) |
| `n` | int \| null | merged pull requests of the window with a known cost; null without a start |
| `without` | int \| null | merged pull requests of the window without a cost; null without a start |
| `reason` | string \| null | `no release tag` without a start, else null |
