---
status: accepted
date: 2026-12-10
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0096, ADR-0097
---
# ADR-0106 The agent cost is computed at read time from a managed price table, as a range at list prices

## Context and Problem Statement
The execution card of US-19 (#237, FR-37, ADR-0097) shows a pull request's agent usage from its execution
record (FR-38, ADR-0096) only as one token count per tool. Tokens of different kinds cost very different
amounts: US-19 used 93.6M tokens, 92.3M of them cache reads, and cost an estimated $29–32 at Claude Opus 5.5
list prices. Since 2026-06-01 GitHub Copilot bills by AI Credits – tokens at each model's published API rate,
without multipliers – and Claude Code sessions have a list-price cost too. US-51 (#524) shows the cost in USD
on the card and on Delivery.

Open were where the rates live and who maintains them, when the cost is computed (written into the record or
computed when it is read), what to do when a rate depends on something the record does not hold (the 5-minute
or 1-hour cache-write price, Claude Haiku 5.5's long-prompt tier, fast mode), and whether products get it –
`scripts/factory_dashboard.py` is managed in every product since US-17 (#541). How is the agent cost
computed, and from what?

## Decision Drivers
- A price change must not rewrite or invalidate records; the records stay measured, never self-reported (FR-38).
- A cost that cannot be known exactly is shown as what it is – a range or "unknown" – never 0 (ADR-0097).
- The dashboard works offline and as a CI snapshot (FR-33): no price fetch at build time.
- One definition of the cost, tested once, the same in core and every product.
- The rates carry their date and source, so a reader can tell how old an estimate is.

## Considered Options
1. A versioned price table `scripts/model_prices.json`, managed in products; the contract script computes the
   cost when it reads the record, per model, as a range; fast-mode calls recorded as their own model.
2. The cost written into the execution record by `execution_record.py` at `af-pr`.
3. Rates fetched from the providers' pages when the dashboard is built.
4. A table in core only; products show "unknown".

## Decision Outcome
Chosen option: "1", because it keeps the records free of prices, gives one tested definition everywhere and
shows the uncertainty instead of hiding it. Decided on 2026-12-10 in the feature grilling of #524 (US-51),
answered by the coordinating session as the maintainer's proxy; awaiting the maintainer's acceptance.

1. **Price table.** `scripts/model_prices.json` (spec 524 `data-model.md`, `contracts/model-prices.md`):
   `schema: "af-model-prices"`, `version: 1`, currency USD, rates per million tokens; per exact model id the
   input, output, cache-read, 5-minute and 1-hour cache-write rates, `as_of` and `source`, and optionally a
   long-prompt tier. A model matches only by its exact id. A managed file of the common layer (ADR-0021,
   ADR-0022): new rates reach products with core releases. A pull request that changes a rate updates `as_of`
   and `source`.
2. **Cost at read time** (refines ADR-0097). `scripts/factory_dashboard.py` prices each measured tool's
   attributed per-model usage when it reads the record and writes the cost into `dashboard.json` (schema 2,
   additive fields); nothing is written into the record. The pull request's total is the sum of its measured
   tools and is unknown, naming the tool, when any of them is. A window carries its total and the median per
   merged pull request (ADR-0097's median rule on the low and the high ends) with n and the number without a
   cost. A `Usage:` line has no per-model tokens and so no cost. A missing or invalid table makes every cost
   unknown with its reason.
3. **Ranges.** A cost is `{low, high}`. Cache writes without a consistent 5 m / 1 h split range from all at the
   5-minute rate to all at the 1-hour rate; a model with a long-prompt tier ranges from its base to its long
   tier (the record keeps no per-call prompt size).
4. **The record's additive fields** (refines ADR-0096). The usage blocks of the branch summary and so of the
   record gain `cache_write_5m_tokens` and `cache_write_1h_tokens` (null when a call does not give them); the
   Claude Code adapter counts a fast-mode call under the model `<id>:fast`, which has its own price entry. The
   summary and the record keep version 1; records written before stay valid and price as ranges.
5. **Label.** Every cost is "an estimate at list prices as of <date>" (the card: the earliest `as_of` of the
   rates used; Delivery: the earliest of the table), and the dashboard says that a subscription plan does not
   pay per token.

### Consequences
- Good: a new rate changes every card and window at the next build, and no record.
- Good: records written before this decision get a cost too, as a range.
- Good: products and core compute the same numbers from the same managed table.
- Bad: the table goes stale until someone updates it; the label's date is the only warning.
- Bad: a model the table does not name (Copilot's OpenAI or Google models today, a new Claude model) makes the
  pull request's total unknown until an entry is added.
- Bad: Claude Haiku 5.5's cost stays a range, up to five times wide, because the record does not keep prompt
  sizes per call.
- Neutral: batch, data-residency and Priority Tier multipliers are not modelled; agent tools do not use them.

### Confirmation
- `scripts/tests/test_factory_dashboard.py`: the committed table has no problem; exact costs, ranges, unknown
  costs and their reasons, the total and the windows; a price change leaves the record file unchanged; every
  built document validates against `dashboard/dashboard.schema.json`.
- `scripts/tests/test_session_sources.py` and `scripts/tests/test_execution_record.py`: the split, the `:fast`
  key, old and new records valid.
- `node dashboard/scripts/check-contract.mjs` in CI `Dashboard snapshot`; the end-to-end states of the card
  and Delivery with axe and visual baselines.
- The init smoke installs `scripts/model_prices.json` beside `scripts/factory_dashboard.py`.

## Pros and Cons of the Options

### 1. Managed table, cost at read time, ranges
- Good: records stay price-free; one tested definition; uncertainty visible; offline.
- Bad: a table to keep current by hand; ranges are wide where the record lacks detail.

### 2. Cost in the record
- Good: the card reads a number without a table.
- Bad: a price change or a corrected rate needs every record rewritten, which only `af-pr` on that branch can
  do; merged records would keep wrong costs forever.

### 3. Rates fetched at build time
- Good: always current.
- Bad: the dashboard needs the network and breaks offline (FR-33); pages have no stable machine-readable form;
  no history of the rates a number used.

### 4. Core-only table
- Good: one file fewer in products.
- Bad: every product's dashboard shows "unknown" although its script is managed (US-17).

## More Information
- Refines ADR-0096 (the record's usage blocks gain additive fields) and ADR-0097 (the contract computes the
  cost as one more delivery metric).
- Related: FR-37, FR-38, FR-33, CR-025, ADR-0021, ADR-0022, ADR-0062, ADR-0074, ADR-0095; roadmap US-51 (#524),
  US-19 (#237), US-20 (#238), US-17 (#541), T-73 (#495); spec 524.
- Sources: https://platform.claude.com/docs/en/about-claude/pricing (read 2026-12-10);
  https://github.blog/changelog/2026/04/27/github-copilot-is-moving-to-usage-based-billing/.
