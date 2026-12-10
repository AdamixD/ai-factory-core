# Feature Specification: Agent cost in USD on the execution card and on Delivery (#524)

**Feature Branch**: `feat/524-agent-cost`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #524, roadmap item US-51 of epic E7 (#379). The execution card (FR-37, ADR-0097,
spec 237) shows an item's or a pull request's agent usage from its execution record (FR-38, ADR-0096) only
as one token count per tool; Delivery shows no usage at all. Since 2026-06-01 GitHub Copilot bills by AI
Credits (tokens at each model's published API rates), and Claude Code sessions have a list-price cost too:
US-19 (#237) cost an estimated $29–32 at Claude Opus 5.5 list prices, 92.3M of its 93.6M tokens being
cache reads. The maintainer wants the cost in USD, the tokens split by kind, and the "0 min" step durations
of the card fixed.

## Clarifications

### Session 2026-12-10 (feature grilling; the coordinator as the maintainer's proxy)

- Q: Is the price table a managed file in products or core-only? → A: managed: `scripts/model_prices.json`
  is a managed file of the common layer next to `scripts/factory_dashboard.py`, which is managed in every
  product since US-17 (#541); core-only would make every product show "unknown". New prices reach products
  with core releases.
- Q: What is the table's format? → A: one JSON document `{schema: "af-model-prices", version: 1, currency:
  "USD", unit: per million tokens, models: {<exact model id>: {input, output, cache_read, cache_write_5m,
  cache_write_1h, as_of, source, optional long_context {above_prompt_tokens, the same five rates}}}}`. A
  model matches only by its exact id (an alias is its own entry), never by prefix. A test checks that every
  entry is complete.
- Q: Does `dashboard.json` change its schema? → A: no: it stays schema 2 with additive fields; not breaking
  (ADR-0074), because the writer and the reader reach a product in one sync and the application checks only
  the schema number.
- Q: How is a price that cannot be known exactly shown? → A: a cost is a range `{low, high}` in USD (equal
  when exact) or unknown with a reason. A record without the 5 m / 1 h split of its cache writes prices them
  all at the 5-minute rate (low) and all at the 1-hour rate (high); a model with a long-prompt tier (Claude
  Haiku 5.5) prices all its calls at the base tier (low) and all at the long tier (high). Calls in fast mode
  are recorded by the Claude Code adapter under the model `<id>:fast`, which has its own price entry.
- Q: What does the cost cover? → A: the attributed usage of the branch (the `all` totals) only, like the
  tokens; unattributed work stays apart.
- Q: What if a measured tool's cost is unknown (Copilot without tokens, a model without a price)? → A: the
  pull request's total is unknown and names the tool and the reason; never a partial sum. A tool that was not
  measured (status `none` or `unavailable`) does not count.
- Q: What does Delivery show? → A: for the window, the total cost and the median cost per merged pull
  request, both over the window's merged pull requests with a known cost (the medians of the low and the high
  ends taken separately, by ADR-0097's median rule), with that sample size n and the number of merged pull
  requests without a cost.
- Q: Does the lean path's `Usage:` line get a cost? → A: no: the line has no per-model tokens; its cost is
  unknown with that reason, and the line's contract (spec 238) does not change.
- Q: Which records? → A: one ADR, ADR-0106 (proposed: the managed price table, the cost computed when the
  record is read, the ranges and the `:fast` key; refines ADR-0096 and ADR-0097), and one change request,
  CR-025 (proposed: FR-37 gains the cost in USD with its estimate label, FR-38 the 5 m / 1 h split as
  additive fields). No new FR; FR-37 stays `implemented`, FR-38 `accepted`.

### Session 2026-12-10 (clarify; the coordinator as the maintainer's proxy)

- Q: Which date goes into the label "estimate at list prices as of <date>" when the table's entries have
  different `as_of` dates? → A: on the card, the earliest `as_of` among the models priced for that pull
  request; on Delivery, the earliest `as_of` of the whole table.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The execution card shows what a pull request's agents cost (Priority: P1)

The maintainer opens the execution card of a pull request whose execution record was written by `af-pr`.
The agent usage part shows, per tool, the tokens split into input, cache read, cache write and output, and
the cost in USD; under the table the pull request's total cost, labelled "estimate at list prices as of
<date>" with a note that a subscription plan does not pay per token.

**Why this priority**: the cost of one pull request is the measure the maintainer asked for; Delivery's
aggregates are sums of it.

**Independent Test**: build the dashboard document from a repository with a synthetic execution record and
a price table, and render the card: the token split and the cost per tool and in total equal the values
computed by hand from the table's rates.

**Acceptance Scenarios**:

1. **Given** a record whose Claude Code tool used `claude-opus-5-5` with known input, output, cache-read and
   cache-write tokens and the 5 m / 1 h split, **When** the document is built with a price table that holds
   that model, **Then** the tool's cost is one value (low equals high), the sum of each token kind times its
   rate, and the card shows it in USD with the four token kinds.
2. **Given** the same record without the 5 m / 1 h split (written before this change), **When** the card is
   shown, **Then** the cost is a range: the cache writes priced at the 5-minute rate (low) and at the 1-hour
   rate (high).
3. **Given** a record with a model the price table does not hold, **When** the card is shown, **Then** that
   tool's cost and the pull request's total are "unknown" with the reason naming the model, never 0.
4. **Given** a record whose Copilot tool was measured but has unknown tokens, **When** the card is shown,
   **Then** Copilot's cost is unknown and the total is unknown naming Copilot; a Claude Code row beside it
   keeps its own cost.
5. **Given** the price table changes (a new rate or as-of date) and nothing else, **When** the document is
   built again, **Then** the cost follows the new table and no execution record changes.

---

### User Story 2 - Delivery shows the cost of a window (Priority: P2)

The maintainer opens Delivery and picks a window. A cost section shows the total agent cost of the window's
merged pull requests and the median cost per merged pull request, each with its sample size n and the
number of merged pull requests without a cost, and the same estimate label.

**Why this priority**: the window's cost shows the trend; it needs the per-pull-request cost first.

**Independent Test**: build the document from a repository with three merged pull requests in the window
(two with records priced exactly or as ranges, one without a record) and check the window's total, median
and counts.

**Acceptance Scenarios**:

1. **Given** a window with merged pull requests whose costs are $10, $20–$24 and unknown, **When** the
   document is built, **Then** the window's total is $30–$34, its median $15–$17 (the low and high medians),
   n is 2 and one pull request has no cost.
2. **Given** a window with no merged pull request with a known cost, **When** Delivery is shown, **Then** the
   cost tiles say "No sample" with n = 0 and the number without a cost, never $0.
3. **Given** the merged pull requests table of the window, **When** it is shown, **Then** each row has its
   cost beside its tokens ("unknown" or "no data" when there is none).

---

### User Story 3 - The session sources record the cache-write split and fast mode (Priority: P2)

When `af-pr` writes the execution record, the Claude Code adapter reads, for every API call, the tokens
written to the 5-minute and the 1-hour cache, and keeps calls made in fast mode apart under `<model>:fast`.
The record stays version 1; the summary stays version 1.

**Why this priority**: without the split every Claude Code cost is a range; the fields are additive and old
records stay valid.

**Independent Test**: run the measurement on synthetic Claude Code session files with and without the
split and with a fast-mode call: the summary's usage blocks carry the split (or null when a call lacks it)
and the fast call sits under `<model>:fast`.

**Acceptance Scenarios**:

1. **Given** session lines whose usage holds `cache_creation.ephemeral_5m_input_tokens` and
   `ephemeral_1h_input_tokens`, **When** the branch is measured, **Then** every usage block has
   `cache_write_5m_tokens` and `cache_write_1h_tokens` whose sum is `cache_write_tokens`.
2. **Given** one line without the split, **When** the branch is measured, **Then** the split of the blocks
   that include it is null, and the other token counts stay known.
3. **Given** a line with `speed: "fast"`, **When** the branch is measured, **Then** its usage is counted
   under the model `<id>:fast`.
4. **Given** a record written before this change, **When** `execution_record.py check` and the dashboard read
   it, **Then** it is valid and its cost is a range.

---

### User Story 4 - Durations on the card read sensibly (Priority: P3)

A Spec Kit step measured from commits that were made in the same minute shows "< 1 min", not "0 min"; a
step whose start comes from the commits says that this time is the end of the step, approximately.

**Why this priority**: a display fix the maintainer reported; it does not change any number.

**Independent Test**: render a card whose record has two steps one second apart from commits: the first
step's duration reads "< 1 min" and its source "commits (end of step, approximate)".

**Acceptance Scenarios**:

1. **Given** a duration below 60 seconds, **When** any delivery page shows it, **Then** it reads "< 1 min"
   (Polish "< 1 min").
2. **Given** a step whose `source` is `commits`, **When** the card shows it, **Then** its source reads
   "commits (end of step, approximate)" (Polish "commity (koniec kroku, w przybliżeniu)").

### Edge Cases

- No price table in the product (a product synced from a release before this change): every cost is unknown
  with the reason "no price table"; tokens and times are shown as before.
- An invalid price table (wrong schema or version, a missing or negative rate, a missing `as_of` or
  `source`): every cost is unknown with the table's first problem as the reason; the dashboard still builds.
- A model key `unknown` (calls without a model name) or `<id>:fast` without a price entry: unknown with the
  model named.
- A tool whose `models` is null although it was measured: unknown, "no per-model usage".
- A model with a long-prompt tier and a known 5 m / 1 h split: the range comes from the tier alone.
- The usage comes from a `Usage:` line: tokens per kind and cost are unknown ("the Usage: line has no
  per-model tokens"); the line's total tokens stay shown.
- An open pull request with a record: its card shows the cost; Delivery's windows count merged pull
  requests only.
- A cost below one cent: shown as "< $0.01"; zero tokens cost $0.00 (a measured zero is a value, not unknown).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The repository MUST hold a versioned price table, `scripts/model_prices.json`, with per model
  (by exact id) the input, output, cache-read, 5-minute cache-write and 1-hour cache-write rates in USD per
  million tokens, the date the rates were read (`as_of`) and their source URL, and optionally a long-prompt
  tier (the prompt size above which the tier applies and its five rates).
- **FR-002**: The price table MUST be a managed file of the common layer, so `factory init` and every product
  sync install it beside `scripts/factory_dashboard.py`.
- **FR-003**: A test MUST fail when an entry of the price table lacks a rate, `as_of` or `source`, has a
  negative rate, or when the document's schema or version is not the one the reader accepts.
- **FR-004**: The Claude Code adapter MUST record for each API call the tokens written to the 5-minute and the
  1-hour cache, as the additive usage fields `cache_write_5m_tokens` and `cache_write_1h_tokens`, null when
  the call does not give them; the branch summary and the execution record keep version 1.
- **FR-005**: The Claude Code adapter MUST count a call made in fast mode under the model `<id>:fast`.
- **FR-006**: When `scripts/factory_dashboard.py` reads an execution record, it MUST compute each measured
  tool's cost from the attributed usage per model and the price table, as a range `{low, high}` in USD; no
  cost is written to the execution record.
- **FR-007**: A missing 5 m / 1 h split MUST widen the cost to the range of all cache writes at the 5-minute
  rate (low) and at the 1-hour rate (high); a long-prompt tier MUST widen it to the range of all calls at the
  base tier (low) and at the long tier (high).
- **FR-008**: A tool's cost MUST be unknown, with a reason, when the price table is missing or invalid, a
  model has no price entry, the tool's per-model usage is missing, or any token count it needs is unknown;
  never 0.
- **FR-009**: The pull request's total cost MUST be the sum of its measured tools' costs, unknown with the
  tool and reason named when any measured tool's cost is unknown, and unknown when no tool was measured.
- **FR-010**: The usage of a pull request from a `Usage:` line MUST have no token split and an unknown cost
  ("the Usage: line has no per-model tokens").
- **FR-011**: The document MUST carry, per measured tool, the input, output, cache-read and cache-write tokens
  of the attributed totals, and the price table's availability and date, as additive fields of `dashboard.json`
  schema 2.
- **FR-012**: Each window of Delivery MUST carry the total cost and the median cost per merged pull request
  over the window's merged pull requests with a known cost (medians of the low and of the high ends, by
  ADR-0097's median rule), the sample size n and the number of merged pull requests without a cost.
- **FR-013**: The execution card MUST show per tool the four token kinds and the cost, and the pull request's
  total cost, with the label "estimate at list prices as of <date>" (the earliest `as_of` among the models
  priced for that pull request) and the note that a subscription plan does not pay per token; an unknown cost
  reads "unknown" with its reason.
- **FR-014**: Delivery MUST show the window's total cost and median cost per merged pull request, each with n
  and the number without a cost, with the same label (dated with the earliest `as_of` of the whole table),
  and the cost of each merged pull request in its table.
- **FR-015**: A duration below one minute MUST read "< 1 min" on the delivery pages, and a step start taken
  from commits MUST be labelled "end of step, approximate"; both in English and Polish.
- **FR-016**: The documents MUST record the change: ADR-0106 and CR-025 (both proposed), the dashboard and
  execution-record data models, `docs/tech.md` and `docs/structure.md`, and the roadmap row of US-51 set to
  `done` with #524.

### Key Entities

- **Price table**: the versioned rates per model id, with their date and source; read by the dashboard
  contract script; managed in products.
- **Cost**: a range `{low, high}` in USD with a reason when unknown; per tool, per pull request and per window
  (total and median, with n and the number without a cost).
- **Usage block** (spec 468): gains `cache_write_5m_tokens` and `cache_write_1h_tokens`; a fast-mode call is
  counted under `<model>:fast`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For every pull request with a valid execution record whose models all have a price, the card
  shows a cost in USD that equals the hand-computed value from the table's rates to the cent.
- **SC-002**: No cost anywhere on the dashboard reads $0 unless its tokens are measured as 0; every unknown
  cost says why.
- **SC-003**: Changing only the price table changes the costs the next dashboard build shows and changes no
  execution record.
- **SC-004**: Every median cost on Delivery shows its sample size and the number of merged pull requests
  without a cost.
- **SC-005**: No card shows "0 min"; every step timed from commits carries the approximate label.

## Assumptions

- The rates are the Claude API's first-party list prices of 2026-12-10
  (https://platform.claude.com/docs/en/about-claude/pricing); batch, data residency and Priority Tier
  multipliers are not applied (agent tools do not use them).
- GitHub Copilot's AI Credits bill each model at its published API rates without multipliers, so a Copilot
  call of a model uses the same entry; Copilot's tokens stay unknown until T-73 measures them.
- The table holds the Anthropic models agents use today; other models (Copilot's OpenAI or Google models)
  are added when their tokens are measured.
- The cost is shown in USD only; the dashboard's locale formats the number.
- T-82 (#525) changes how commit-measured step starts are found, and enforces Spec Kit steps; neither is part
  of this item.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #524 | issue body, 2026-12-10 | scope, decisions Q1–Q7 of the US-19 follow-ups, the open question |
| US-51 | `docs/roadmap.md`, E7 (#379) | roadmap item, its order after US-45 and before T-82 |
| FR-37 | `docs/requirements/requirements.md` (implemented) | the execution card and Delivery that show the cost |
| FR-38 | `docs/requirements/requirements.md` (accepted) | the execution record that gains the split |
| ADR-0096 | accepted | the record's envelope and version; `tools` are the summary's tool objects |
| ADR-0097 | accepted | the contract script computes delivery metrics; the median rule; missing values never 0 |
| ADR-0095 | accepted | the session sources and the branch summary (spec 468) |
| ADR-0062 | accepted | the `dashboard.json` contract and its schema field |
| ADR-0021, ADR-0022 | accepted | managed files reach products by sync and init |
| ADR-0074 | accepted | additive fields are not breaking |
| #541 (US-17) | merged 2026-12-10 | `scripts/factory_dashboard.py` is managed in products |
| https://platform.claude.com/docs/en/about-claude/pricing | read 2026-12-10 | the list prices, the Haiku 5.5 long-prompt tier, fast mode |
| https://github.blog/changelog/2026/04/27/github-copilot-is-moving-to-usage-based-billing/ | 2026-04-27 | Copilot bills tokens at the models' API rates |
| https://docs.github.com/en/copilot/concepts/billing/usage-based-billing-for-organizations-and-enterprises | read via #524 | AI Credits, no multipliers |
| Feature grilling | 2026-12-10, the coordinator as the maintainer's proxy | the nine decisions under Clarifications |
