# Research: Agent cost in USD (spec 524)

## R1 – The list prices and their shape

- **Decision**: rates per million tokens from the Claude API pricing page as read on 2026-12-10
  (https://platform.claude.com/docs/en/about-claude/pricing): base input, 5-minute cache write, 1-hour cache
  write, cache hit (read), output. Model ids from the models overview (the pricing page names models, not ids).
  Entries: `claude-fable-5-2`, `claude-fable-5-1`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`,
  `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6`, `claude-opus-4-5`, `claude-sonnet-5-5`,
  `claude-sonnet-5`, `claude-sonnet-4-6`, `claude-sonnet-4-5`, `claude-haiku-5-5` (with its long-prompt tier),
  `claude-haiku-4-5`, and the fast-mode entries `claude-opus-5-5:fast`, `claude-opus-5:fast`,
  `claude-fable-5-2:fast`.
- **Fast mode**: input and output from the "Fast mode pricing" section; "prompt caching multipliers apply on
  top": cache writes 1.25× and 2× the fast input, cache reads at the model's own read multiplier of the fast
  input (Opus 5.5 0.05×, Fable 5.2 0.025×, Opus 5 0.1×).
- **Long-prompt tier**: only Claude Haiku 5.5: above 100,000 prompt tokens (input, cache reads and cache writes
  together, per request) all five rates are 5×. Other current models bill the full context at one rate.
- **Not applied**: batch (50 %), data residency (1.1×), Priority Tier – agent tools do not use them.
- **Check**: US-19's record – 92.3M cache reads × $0.20 + the rest at Opus 5.5 rates ≈ $30, as the issue says.
- **Alternatives**: fetching prices at build time (rejected: network, no history, the dashboard must work
  offline – FR-33); a hard-coded table in the script (rejected: a price change would be a code change, and
  the issue asks for a versioned table with its date and source).

## R2 – Where the cache-write split comes from

- **Decision**: Claude Code writes every API message's `usage.cache_creation` with
  `ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens` next to `cache_creation_input_tokens` (checked in
  this repository's session files of 2026-12-10). The adapter reads both into `cache_write_5m_tokens` and
  `cache_write_1h_tokens`; a call whose cache write is 0 has the split 0/0; a call with writes but no
  `cache_creation` object has the split unknown (null), which makes every sum that includes it null.
- **Copilot**: its records give one `cacheWriteTokens`; the split is null.
- **Alternatives**: a per-model share of 5 m / 1 h (rejected: per-call sums are exact and cheap).

## R3 – Fast mode

- **Decision**: Claude Code records `usage.speed` (`standard` or `fast`). The adapter counts a `fast` call's
  usage under the model `<id>:fast`, so the per-model usage of the summary prices it exactly with its own
  entry. The model list of the card and of the `Usage:` line shows `<id>:fast`; the line's `models` field is
  `\S+` separated by commas, so `:` fits its contract unchanged.
- **Alternatives**: a `fast_requests` counter (rejected: cannot price tokens); the speed as a range
  (rejected: fast mode is 2× – a range would hide it).

## R4 – The cost as a range

- **Decision**: a cost is `{low, high}` in USD, computed per model in integer micro-dollars and written rounded
  to 6 decimals. Cache writes with a consistent split (5 m + 1 h = cache write) are exact; otherwise low prices
  them all at the 5-minute rate and high all at the 1-hour rate. A model with a long-prompt tier: low at the
  base tier, high at the long tier (the adapter keeps no per-call prompt size). A tool's cost is the sum over its
  models of the attributed usage (`main` plus `subagent`, or `main` alone when the tool does not tell
  subagents apart – the rule of the summary's `totals.all`).
- **Medians**: ADR-0097's rule on integer micro-dollars (the floor of the mean of the two middle values), for
  the low and the high ends separately.
- **Alternatives**: one midpoint value (rejected: hides the uncertainty); a cost only when exact (rejected:
  every record written before this change would be unknown).

## R5 – The contract stays schema 2

- **Decision**: additive required fields in `dashboard/dashboard.schema.json`: per usage tool
  `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `cost`; per usage `cost`; per
  window `cost`; in `delivery` the part `prices`. The application checks only `schema: 2`; the writer
  (`scripts/factory_dashboard.py`) and the reader (the bundle, US-17) reach a product in one sync, and core
  builds both in one run (ADR-0074: not breaking).
- **Alternatives**: schema 3 (rejected by the grilling: churn without a consumer to protect).

## R6 – Where the price table lives and who reads it

- **Decision**: `scripts/model_prices.json`, read by `scripts/factory_dashboard.py` from its own directory
  (`HERE`), so core and products resolve it the same way. Managed in the common layer
  (`stacks/common/stack.yaml`), so init and sync install it. A missing or invalid table gives
  `delivery.prices.available: false` with the reason, and every cost unknown with that reason; the build does
  not fail.
- **Validation**: `factory_dashboard.price_problems()` (schema, version, currency, every entry's five rates as
  non-negative numbers, `as_of` as a date, `source` as an https URL, a long-prompt tier complete). A unit test
  runs it on the committed table (FR-003).
- **Alternatives**: a YAML file (rejected: the script is standard library only); a module of its own
  (rejected: one reader, a few functions).

## R7 – Display

- **Decision**: the card's usage table replaces the single Tokens column with Input, Cache read, Cache write
  and Output, adds Cost, and a line under the table gives the total and the label with the note. Delivery
  gets a section "Agent cost" with two tiles (total, median per pull request, each with n and the number
  without a cost) and a Cost column in the merged table. Money is formatted with `Intl.NumberFormat` in USD for
  the chosen locale; a positive amount below one cent reads "< $0.01"; a range reads "<low>–<high>".
- **Durations**: `t.duration` returns "< 1 min" when days, hours and minutes are all 0. The commits source
  reads "commits (end of step, approximate)".
- **Visual baselines**: the card and Delivery screenshots change; new baselines come from the pinned
  container (`npm --prefix dashboard run e2e:update`, docs/runbooks/visual-baselines.md – owned by T-83, not
  edited here).

## R8 – Records

- **Decision**: ADR-0106 (proposed) with `af-adr`; CR-025 (proposed) with `af-requirements`, amending FR-37
  and FR-38 as the CR describes (their status unchanged). `docs/tech.md` (dashboard, execution record,
  session sources), `docs/structure.md` (the new managed file) and the roadmap row US-51 change in the same
  pull request. The line contract of spec 238 is not changed (R3).
