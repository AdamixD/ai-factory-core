# Implementation Plan: The round kind, scope, escalation and commit on the execution card

**Branch**: `feat/565-round-kind-on-execution-card` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/565-round-kind-on-execution-card/spec.md`

## Summary

The dashboard contract's `review_rounds` (`scripts/factory_dashboard.py`) adds five fields to each
round – `review`, `kind`, `reason`, `scope`, `escalated` – read from the review record check's own
`Round` (its `lines`, `technical`, `counts()` and `KIND`), so the card, the gate and Delivery's
`last.round` (#564) count alike. The schema stays 2 (additive, required and nullable fields of the
closed `round` object). The execution card's Review table (`ExecutionPage.tsx`) gains the columns
Kind (with a technical round's reason), Scope, Escalation and Commit and a summary line "N review
rounds, M technical rounds"; texts in `lib/text/{en,pl}.ts`; `githubUrl` learns `commit`. CR-026 is
recorded as proposed (FR-37 unchanged); `docs/tech.md` describes the fields and the columns. New
visual baselines for the execution card only, taken from CI.

## Technical Context

**Language/Version**: Python 3.12 standard library (contract script); TypeScript 5 with React 19 (dashboard, Node 26)

**Primary Dependencies**: `scripts/ci/check_review_record.py` (imported as `review_rules`); the UI catalogue's `DataTable`, `StatusBadge`, `textColumn`; `ExternalLink` (`lib/view`)

**Storage**: files – `specs/<dir>/review.md` in, `dashboard.json` (schema 2) out

**Testing**: `unittest` (`scripts/tests/test_factory_dashboard.py`: contract, schema, fixture drift); Vitest + Testing Library (`dashboard/src/app/Delivery.test.tsx`); Playwright e2e with axe and visual baselines (`dashboard/e2e/delivery.spec.ts`)

**Target Platform**: the static dashboard (core build, product Pages) and the local mode

**Project Type**: CLI contract script + single-page web application

**Performance Goals**: no measurable change – one more pass over the same parsed rounds

**Constraints**: no second review-record parser; schema stays 2; shared files (`dashboard.schema.json`, `domain/dashboard.ts`, the fixture, `lib/text/*`) get additive, local edits only (parallel dashboard tracks); escalation words verbatim (ADR-0037); WCAG 2.1 AA (axe in e2e)

**Scale/Scope**: a record has 1–7 rounds; one table per pull request on the card

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven, built with itself | specify → clarify → plan → tasks → analyze → implement, each invoked as its skill; branch `feat/565-…` from develop | pass |
| II. Specs are history, `docs/` is the living state | `docs/tech.md` updated in the same pull request; CR-026 in `docs/requirements/changes.md` | pass |
| III. Stable identifiers | CR-026 allocated by the coordinator; FR-37 keeps its ID and text | pass |
| IV. No fork of Spec Kit | no file under `.specify/` edited (only the ignored `feature.json` pointer) | pass |
| V. One source, two agents | no skill, policy or agent source changes | pass |
| VI. Guardrails are checks | the review gate's parser is reused, not copied; tests pin agreement | pass |
| VII. Decisions are recorded | the grilling's answers are the spec's Clarifications; no ADR needed (feature-scoped; schema change additive, ADR-0097 unchanged) | pass |
| VIII. English, attributed, reviewable | artefacts in English; escalation words stay in their language as data; `Co-Authored-By` | pass |

Post-design re-check: pass (no new dependency, no new parser, no new schema version).

## Project Structure

### Documentation (this feature)

```text
specs/565-round-kind-on-execution-card/
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1: the round object
├── quickstart.md        # Phase 1: how to see and check it
├── contracts/
│   └── review-round.md  # Phase 1: the round object of dashboard.json, schema 2
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py             # review_rounds: + review, kind, reason, scope, escalated
└── tests/test_factory_dashboard.py  # contract tests for the fields; fixture regenerated
dashboard/
├── dashboard.schema.json            # round object: five required, nullable properties
├── src/domain/dashboard.ts          # ReviewRound fields (optional), githubUrl "commit"
├── src/features/delivery/ExecutionPage.tsx   # Review table columns, summary line
├── src/lib/text/{en,pl}.ts          # column titles, kind labels, scope, summary
├── src/test/dashboard.fixture.json  # regenerated (new null fields, one technical round)
├── src/app/Delivery.test.tsx        # card unit tests
└── e2e/delivery.spec.ts (+ __screenshots__)  # a card state with #553's shape; new baselines from CI
docs/
├── tech.md                          # contract round fields, execution card columns
└── requirements/changes.md          # CR-026 (proposed)
```

**Structure Decision**: the existing contract script and dashboard application; no new module.

## Design

1. **Contract** (`review_rounds`): iterate `zip(review_rules.rounds(text), dates, review_rules.counts(found))`.
   For a round `r` with count `(review, _)`:
   - `review`: `None if r.technical else review`;
   - `kind`: `None` for a review round; `KIND.match(r.lines["Kind"]).group(1)` (`"ci"` or `"base merge"`); `"technical"` when the line does not match;
   - `reason`: the text after `Kind: technical – <kind>:`, stripped, only when `KIND` matched, else `None`;
   - `scope`, `escalated`: the text after `Scope:` / `Escalated:`, stripped, `None` when absent or empty.
   `review_of_fact` (#564) is unchanged.
2. **Schema**: `round.required` and `round.properties` gain the five keys (`review`: integer ≥ 1 or null;
   `kind`: enum `ci`, `base merge`, `technical` or null; `reason`, `scope`, `escalated`: string or null).
   `schema` stays `2`.
3. **Domain**: `ReviewRound` gets the five fields as optional (`?:`) so a document written before them still
   type-checks at the edges; readers treat `undefined` as `null`. `githubUrl` gains `"commit"` (`<base>/commit/<sha>`).
4. **Card**: columns Round (heading), Kind (label, reason beneath in muted text, wraps; the reason's words are the
   record's, and its Markdown code spans are shown as code through `Inline`, as the card shows every text from the
   repository), Date, Verdict, Scope,
   Escalation (verbatim, wraps), Commit (7 characters, monospace, `ExternalLink` to the commit or plain),
   P0–P3. Kind label: `kind == null` → "Review round {review ?? number}"; `ci` → "Technical – CI"; `base merge` →
   "Technical – base merge"; `technical` → "Technical". Summary above the table on the record path:
   review rounds = rounds without a kind, technical = the rest.
5. **Texts**: `execution.roundColumns` gains `kind`, `scope`, `escalation`, `commit`; `execution.roundKind`
   (`review(n)`, `ci`, `baseMerge`, `technical`), `execution.scopeNarrow`, `execution.roundSummary(review, technical)`
   with plural forms (en, pl).
6. **Fixture and e2e**: the synthetic repository's record for `004-edit-formulas` stays as it is (two review
   rounds), so Delivery's numbers and baselines do not move; the regenerated fixture gains the five fields
   (null). A new e2e state "execution card with a technical and an escalated round" serves #553's shape through
   `openDashboard`'s document change, from one helper shared with the unit tests (`src/test/rounds.ts`), with a
   reason and an escalation long enough to wrap; the existing execution card baselines change because of the new
   columns. The baselines are rendered in the pinned container for the review (`e2e:update`, allowed by
   `docs/runbooks/visual-baselines.md`) and confirmed by the branch's first CI run, whose images are taken with
   `e2e:accept` when they differ.
7. **Docs and register**: `docs/tech.md` (contract paragraph: each round's fields; execution card sentence:
   the columns and the summary); CR-026 through `af-requirements`.

## Complexity Tracking

No constitution violation.
