# Data model: Copilot's model ids priced in the agent cost (#590)

The shape of the price table is unchanged (spec 524 `data-model.md`, "Price table"; ADR-0106): schema
`af-model-prices`, version 1, USD per million tokens, one entry per exact model id with `input`, `output`,
`cache_read`, `cache_write_5m`, `cache_write_1h`, `as_of`, `source` and an optional `long_context` tier. This
feature adds entries only.

## Dotted twin

| Rule | |
|---|---|
| Which ids | a Claude base id `claude-<family>-<major>-<minor>` (no `:fast` suffix) has the twin `claude-<family>-<major>.<minor>` |
| Content | equal to its dashed entry: the five rates, `long_context` (when present), `as_of`, `source` |
| Match | exact id, as for every entry (ADR-0106); no lookup by spelling |
| Guard | `scripts/tests/test_model_prices.py`: every twin exists and equals its dashed entry |

The 12 twins: `claude-fable-5.2`, `claude-fable-5.1`, `claude-opus-5.5`, `claude-opus-4.8`, `claude-opus-4.7`,
`claude-opus-4.6`, `claude-opus-4.5`, `claude-sonnet-5.5`, `claude-sonnet-4.6`, `claude-sonnet-4.5`,
`claude-haiku-5.5` (with its long-prompt tier), `claude-haiku-4.5`. (`claude-fable-5`, `claude-opus-5`,
`claude-sonnet-5` have no minor version; `:fast` entries have no twin.)

The twin set is exactly the set of Claude base ids with a minor version; the test derives it from the table.

## GPT-6 Luna

| Key | Value | OpenAI's column (Standard) |
|---|---|---|
| `input` | 0.10 | Input |
| `cache_read` | 0.01 | Cached input |
| `output` | 0.50 | Output |
| `cache_write_5m` | 0.125 | Short context 30m write |
| `cache_write_1h` | 0.25 | Short context 12h write |
| `long_context.above_prompt_tokens` | 272000 | "Long context: >272K input tokens" |
| `long_context` rates | 0.20 / 0.75 / 0.02 / 0.25 / 0.50 | the long-context columns, same order as above (input, output, cache read, 30m, 12h) |
| `as_of` | 2026-12-11 | the read date (the page carries no date) |
| `source` | https://developers.openai.com/api/docs/pricing | |

## Effect on the cost

No rule of "Tool cost computation" changes. A Copilot tool whose models are all in the table now has a known
cost; a model in neither spelling keeps the reason `no price for model <id>`. The table's `as_of` (the oldest
entry's) stays 2026-12-10.
