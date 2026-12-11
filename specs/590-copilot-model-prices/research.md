# Research: Copilot's model ids priced in the agent cost (#590)

## R1. Aliases or separate entries
- **Decision**: separate entries (grilling Q1). Each dotted Claude id is an entry of its own, a copy of its
  dashed twin (rates, `long_context`, `as_of`, `source`).
- **Rationale**: ADR-0106 point 2 ("a model matches only by its exact id") and spec 524 data-model ("no prefix
  match, no alias inference") hold word for word; the table's schema and its reader (`read_prices`,
  `price_problems`, `model_cost` in `scripts/factory_dashboard.py`) stay as they are, so a product on an older
  reader accepts the new table too; no new ADR. Parallel work (T-99, T-95) owns `scripts/factory_dashboard.py`.
- **Alternatives**: an `aliases` list per entry: cleaner data, but a new key that today's `price_problems`
  rejects (`unknown key aliases`), a lookup change in the reader and a proposed ADR refining ADR-0106; rejected.
  A mapping in the Copilot adapter: rejected by T-73 grilling Q7 (the record stays measured, not interpreted).
- **Cost of the decision**: a rate update edits two entries. A test (R4) fails when the twins differ.

## R2. Which dotted ids
- **Decision**: a dotted twin for every Claude base entry whose id ends in a major and a minor version
  (`claude-<family>-<major>-<minor>`): 12 entries (grilling Q2; the grilling message said 13, a miscount of the same list). None for `:fast` entries; none for ids with only a
  major version (`claude-opus-5`, `claude-sonnet-5`, `claude-fable-5`), whose spelling is the same.
- **Rationale**: the real record (spec 495 research R10) spells Claude Opus 5.5 `claude-opus-5.5`; Copilot's
  model picker offers the other Claude models in the same spelling, and any of them would otherwise be unknown.
  The Copilot record has no fast-mode marker, so a dotted fast id never occurs.
- **Alternatives**: only `claude-opus-5.5`: leaves every other Claude model of Copilot unknown; rejected.

## R3. GPT-6 Luna
- **Decision**: entry `gpt-6-luna` from OpenAI's pricing page
  (https://developers.openai.com/api/docs/pricing, Standard tier, read 2026-12-11; the page carries no date):
  `input` 0.10, `cache_read` 0.01 (cached input), `output` 0.50, `cache_write_5m` 0.125 ("Short context 30m
  write"), `cache_write_1h` 0.25 ("Short context 12h write"); `long_context` with `above_prompt_tokens` 272000
  (the page: "Long context: >272K input tokens") and 0.20 / 0.75 / 0.02 / 0.25 / 0.50; `as_of` 2026-12-11.
- **Rationale**: the table's two write keys stand for the short and the long cache write; OpenAI's 30-minute and
  12-hour writes are its short and long writes. Copilot's records hold no cache-write split (spec 495 R9), so the
  cost ranges from all writes at the short rate to all at the long rate either way; the long-prompt tier widens
  the range to the long rates, as Claude Haiku 5.5's tier does (spec 524 data-model, "Tool cost computation").
- **Alternatives**: new keys `cache_write_30m` / `cache_write_12h`: a schema change for no gain in precision;
  rejected. No long-prompt tier: the range would miss the upper end of a long prompt; rejected (grilling Q3).
  The Batch, Flex and Fast rows: Copilot calls are interactive at the Standard rate; not used.

## R4. Tests
- **Decision**: a new module `scripts/tests/test_model_prices.py` (grilling Q4):
  1. each dotted Claude entry has its dashed twin and equals it; each Claude base entry with a minor version has
     its dotted twin;
  2. the Copilot fixture of spec 495 (`claude-opus-5.5` main, `gpt-6-luna` subagent), measured by the Copilot
     adapter, gets a known cost from the committed table, and the `claude-opus-5.5` part equals the same usage
     priced as `claude-opus-5-5`;
  3. a measured tool with `gpt-6-sol` stays unknown with the reason `no price for model gpt-6-sol`;
  4. the committed table has no problem (`price_problems`) and holds `gpt-6-luna`.
- **Rationale**: the dashboard's test module (`scripts/tests/test_factory_dashboard.py`) is edited by parallel
  work; a module of its own avoids conflicts. Exact amounts stay in the dashboard's tests on the fixture table
  (a rate update changes no test); these tests read the committed table only for presence, equality of twins
  and "known".
- **Alternatives**: the tests in `test_factory_dashboard.py`: rejected for the conflicts above.

## R5. Documentation
- **Decision**: `docs/tech.md`, the "Agent cost" paragraph: the dotted twins and the twin rule for rate
  updates, GPT-6 Luna's source with its read date and the column mapping; the sentence "a Copilot cost is unknown
  until T-92" goes; the update procedure names OpenAI's page and the new test module. `docs/GLOSSARY.md` ("price
  table": "per exact model id") and `docs/structure.md` stay true. `docs/roadmap.md`: T-92 `done`.
- **Rationale**: constitution II; nothing else describes the table's entries.
