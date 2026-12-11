# Feature Specification: Copilot's model ids priced in the agent cost (#590)

**Feature Branch**: `feat/590-copilot-model-prices`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #590, roadmap item T-92 of epic E6 (#459). The agent cost (FR-37, CR-025, ADR-0106, spec 524)
prices each model of an execution record by its exact id in the managed price table. The verified Copilot
session record (T-73, spec 495 research R10) names its models with dots (`claude-opus-5.5`, `gpt-6-luna`), while
the table holds Anthropic's ids (`claude-opus-5-5`) and no GPT model. So every Copilot cost is unknown on the
execution card and on Delivery. Found by T-73's review round 1 (R1-1); T-73 grilling Q7 named this follow-up.

## Clarifications

### Session 2026-12-11 (feature grilling; the coordinator as the maintainer's proxy for E6)

- Q: An alias list per entry or separate entries for the dotted ids? → A: separate entries. Each dotted id is
  an entry of its own with the same rates, `as_of` and `source` as its dashed twin. ADR-0106's rule "a model
  matches only by its exact id" holds word for word: no new ADR, no change to the table's schema and none to the
  code that reads it. A test guards against drift: each dotted Claude entry equals its dashed twin.
- Q: Which dotted ids? → A: a dotted twin for every Claude base entry whose id has a minor version
  (`claude-fable-5.2`, `claude-fable-5.1`, `claude-opus-5.5`, `claude-opus-4.8`, `claude-opus-4.7`,
  `claude-opus-4.6`, `claude-opus-4.5`, `claude-sonnet-5.5`, `claude-sonnet-4.6`, `claude-sonnet-4.5`,
  `claude-haiku-5.5` with its long-prompt tier, `claude-haiku-4.5`); none for a `:fast` entry, since the Copilot
  record has no fast marker; an id without a minor version (`claude-opus-5`) is the same in both spellings.
- Q: GPT-6 Luna's rates and how OpenAI's columns map onto the table's keys? → A: OpenAI's Standard list price
  (https://developers.openai.com/api/docs/pricing, read 2026-12-11; the page carries no date): input 0.10,
  cached input 0.01, output 0.50, "30m write" 0.125 as `cache_write_5m` and "12h write" 0.25 as
  `cache_write_1h` (the table's keys stand for the short and the long cache write); a long-prompt tier above
  272,000 prompt tokens at 0.20 / 0.02 / 0.75 / 0.25 / 0.50; `as_of` 2026-12-11. `docs/tech.md` records the
  column mapping and the source with its read date.
- Q: Where do the tests go? → A: a new test module of the price table, apart from the dashboard's test module
  (which parallel work edits): a Copilot record with dotted ids gets a known cost from the committed table; an
  unknown id (`gpt-6-sol`) stays unknown with the reason `no price for model gpt-6-sol`; each dotted twin equals
  its dashed entry.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A Copilot pull request shows its agent cost (Priority: P1)

A maintainer opens the execution card of a pull request worked on in the VS Code Copilot harness, or the
Delivery view of a window that holds such pull requests. Today the Copilot tool's cost and the pull request's
total read "unknown" because no Copilot model id is in the price table. After this change the card shows the
Copilot cost as a range in USD at list prices with its `as_of` date, like a Claude Code cost.

**Why this priority**: it is the whole purpose of the item; without it the cost metric (FR-37) is blind to one of
the two supported tools.

**Independent Test**: build the cost of a measured Copilot tool whose models are `claude-opus-5.5` and
`gpt-6-luna` from the committed price table; it has a low and a high in USD and no reason.

**Acceptance Scenarios**:

1. **Given** a measured Copilot record with usage of `claude-opus-5.5`, **When** the cost is computed, **Then**
   it equals the cost of the same usage under `claude-opus-5-5`.
2. **Given** a measured Copilot record with usage of `gpt-6-luna`, **When** the cost is computed, **Then** it is
   known, priced at OpenAI's list rates, and ranges between the short and the long cache-write rate when the
   record has no cache-write split.
3. **Given** a record with both models, **When** the pull request's total is computed, **Then** it is known and
   equals the sum of the two models' costs.

---

### User Story 2 - An unpriced model stays visibly unknown (Priority: P1)

A Copilot record names a model the table still does not hold (for example `gpt-6-sol`). The card shows the cost
as unknown with the reason naming that model, never 0 (ADR-0097, FR-37).

**Why this priority**: adding entries must not weaken the "unknown, never 0" promise.

**Independent Test**: compute the cost of a measured tool with `gpt-6-sol`; it is unknown with the reason
`no price for model gpt-6-sol`.

**Acceptance Scenarios**:

1. **Given** a measured tool with a model id absent from the table, **When** its cost is computed, **Then** low
   and high are null and the reason is `no price for model <id>`.

---

### User Story 3 - A rate update cannot split the twins (Priority: P2)

A maintainer updates the Claude rates after a price change. If they change `claude-opus-5-5` and forget
`claude-opus-5.5`, the price table's tests fail and name the pair.

**Why this priority**: the separate-entries decision trades one table edit for two; the test keeps that trade
safe.

**Independent Test**: on the committed table, every dotted Claude id has a dashed twin and the two entries are
equal; changing one rate of one side makes the test fail.

**Acceptance Scenarios**:

1. **Given** the committed table, **When** the tests run, **Then** every entry whose id is a dotted Claude id
   has the dashed twin and the same rates, long-prompt tier, `as_of` and `source`.
2. **Given** a Claude base entry with a minor version, **When** the tests run, **Then** its dotted twin exists.

### Edge Cases

- A `:fast` entry gets no dotted twin; a Copilot record carries no fast marker, so a dotted fast id never
  occurs.
- An id without a minor version (`claude-opus-5`, `claude-sonnet-5`, `claude-fable-5`) is the same in both
  spellings and gets no twin.
- A model of a record that the table holds in neither spelling stays unknown and names its id.
- GPT-6 Luna's prompt above 272,000 tokens: the long-prompt tier widens the range from the base rates to the
  long rates, as Claude Haiku 5.5's tier does (the record does not say a call's prompt size).
- The table stays valid for the existing check (`price_problems`): no new key, schema `af-model-prices`
  version 1.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The price table MUST hold an entry for each dotted Claude id listed in the clarifications, with
  rates, long-prompt tier, `as_of` and `source` equal to its dashed twin.
- **FR-002**: The price table MUST hold an entry `gpt-6-luna` at OpenAI's Standard list price with the
  long-prompt tier above 272,000 prompt tokens, `as_of` 2026-12-11 and the source
  `https://developers.openai.com/api/docs/pricing`.
- **FR-003**: The table MUST stay valid under the existing schema (version 1, no new key), and a model matches
  only by its exact id (ADR-0106).
- **FR-004**: A measured Copilot tool whose models are all in the table MUST get a known cost; a model absent
  from the table MUST keep the cost unknown with the reason `no price for model <id>`.
- **FR-005**: Tests MUST guard that each dotted Claude entry equals its dashed twin and that every Claude base
  entry with a minor version has its dotted twin.
- **FR-006**: `docs/tech.md` MUST describe the dotted entries, the twin rule for rate updates, the GPT-6 Luna
  column mapping (30-minute write as `cache_write_5m`, 12-hour write as `cache_write_1h`) and its source with the
  read date, and drop the sentence that a Copilot cost is unknown until T-92.
- **FR-007**: The roadmap row T-92 MUST be `done` with this pull request.

### Key Entities

- **Price table entry**: one exact model id with its five rates in USD per million tokens, optional long-prompt
  tier, `as_of` and `source` (spec 524 data-model.md "Price table").
- **Dotted twin**: the entry of a Claude id spelled with a dot in its version (`claude-opus-5.5`), equal to the
  entry of the dashed id (`claude-opus-5-5`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the verified Copilot record's models (`claude-opus-5.5`, `gpt-6-luna`) the cost on the
  execution card goes from unknown to a USD range in 100% of measured Copilot pull requests.
- **SC-002**: 0 dotted Claude entries differ from their dashed twins in the committed table, checked on every
  test run.
- **SC-003**: A model absent from the table is reported unknown with its id in 100% of cases; never 0.

## Assumptions

- Copilot bills each model at its API list price without multipliers, as `docs/tech.md` already states for the
  agent cost (list prices, an estimate).
- The dotted spelling seen on `claude-opus-5.5` is Copilot's spelling for every Claude model with a minor
  version.
- OpenAI's "30m write" and "12h write" columns are its short and long cache-write rates; Copilot's records have
  no cache-write split, so the cost ranges between them either way (spec 495 research R9).
- The dashboard and its views need no change: they show whatever cost the script computes.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #590 | issue body, 2026-12-11 | scope: aliases or entries, the GPT-6 Luna entry, the tests, `docs/tech.md` |
| T-92, E6 | `docs/roadmap.md` | the item and its row set to `done` |
| FR-37 | `docs/requirements/requirements.md` | the cost on the execution card and Delivery, unknown never 0 |
| CR-025 | `docs/requirements/changes.md`, accepted 2026-12-11 | the agent cost from a managed price table |
| ADR-0106 | decision point 2 | the table's schema and the exact-id match |
| ADR-0097 | decision | an unknown is never 0 |
| spec 524 | `data-model.md` "Price table", "Tool cost computation" | entry keys and the cost rules |
| spec 495 | `research.md` R9, R10; `review.md` R1-1 | the dotted ids, no cache-write split, the follow-up |
| https://developers.openai.com/api/docs/pricing | read 2026-12-11, Standard tier, `gpt-6-luna` row | GPT-6 Luna's rates and long-context threshold |
| https://platform.claude.com/docs/en/about-claude/pricing | as cited by the table, `as_of` 2026-12-10 | the Claude rates the twins copy |
