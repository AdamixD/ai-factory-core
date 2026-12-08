---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0016, ADR-0038
---
# ADR-0039 Data model changes at any stage – announced changes, the logical model as the source of truth and expand/contract after production

## Context and Problem Statement
A column's type may change at any point in a product's life: in the prototype,
after the data model is derived, during the backend, and after the first
production release. The change comes either from an upstream system (a source
field changes its type) or from our side (a precision, a length, an enumeration,
`text` becoming `enum`). The maintainer set two assumptions on 2026-12-02:

- the team always learns about such a change in advance (a new version of a
  source, a request from the product owner or a data architecture team), so
  nothing has to detect it dynamically or periodically;
- the change must be possible at every stage, including after the first
  production release.

Core today has a path only for the first derivation:

- `af-derive-model` stops unless the stage is P3
  (`skills/af-derive-model/SKILL.md`, step 1), so after P3 no skill owns a change
  of `docs/data-model.md`, although the skill owns its format (ADR-0022);
- the router has no kind of work for a model change: "derivation" is P3 only
  (`skills/af-factory/references/paths.md`), and `af-triage` has two classes
  (ADR-0034);
- the contract has a version rule only for `0.x`
  (`skills/af-derive-model/references/contract-rules.md`, row Version), nothing
  for a breaking change after the backend is accepted;
- ADR-0016 says the source of truth "switches after P3" to `openapi.yaml` and
  migrations, while ADR-0038 keeps the Markdown models as the source of truth and
  generates `docs/generated/schema.sql` from them; nothing checks that
  migrations and `schema.sql` agree;
- review axis `data` point 5 asks for "a migration and a note in the plan"
  (`skills/af-code-review/references/axis-data.md`) without a pattern for data
  already in production.

How does a product change a type at any stage, and what replaces dynamic
detection?

## Decision Drivers
- One source of truth for the logical model at every stage (ADR-0038).
- Each format has one owner (ADR-0022); paths that skills and checks read stay
  stable.
- No change to production data without a reversible plan and a check that the
  data fits.
- Nothing that runs on a schedule or needs credentials to upstream systems.
- A wrong type at the boundary fails loudly; it never corrupts data silently.

## Considered Options
1. Announced changes on one path at every stage: the logical model stays the
   source of truth, `af-derive-model` gains a change mode, fail-fast validation
   at the source boundary, expand/contract after production
2. Migrations become the source of truth after P4 (ADR-0016 read literally);
   `docs/data-model.md` is frozen after P3
3. Periodic schema-drift monitoring of the sources (a scheduled job that compares
   upstream schemas with the adapters)
4. Option 1 without boundary validation: trust the announcement completely

## Decision Outcome
Chosen option: "1", because it keeps one owner and one source of truth for the
model at every stage, relies on the announced change as the maintainer set, and
still fails loudly when an announcement is late or incomplete.

- **Announced changes, no detection.** A type change enters the process as a new
  source version (`af-intake`, ADR-0023), a change request (ADR-0028) or a task
  from the product owner or a data architecture team. Core adds no scheduled or
  periodic job that polls or compares upstream schemas.
- **Fail-fast at the boundary.** Every source adapter validates incoming data
  against the types it declares and rejects a payload that does not match: it
  logs the rejection by the logging policy and never coerces the value silently.
  This is a rule of the backend stack's standard, not a monitor.
- **Three kinds of type change**, named in grilling before any file changes:

  | Kind | Example | What changes |
  |---|---|---|
  | upstream representation | a supplier sends a decimal as a string | new `SRC-NN@vN`, the adapter and its tests; `docs/data-model.md` only in Origin, unless the meaning changes |
  | our model | `decimal(5,2)` → `decimal(7,3)`, `text` → `enum(...)` | `docs/data-model.md`, the generated `schema.sql`, the contract, a migration from P4 |
  | API representation | a field's type in `contracts/openapi.yaml` | the contract and its version (below) |

  A change request is needed only when an FR or NFR changes its wording (for
  example an FR that states a precision); otherwise the change is a task.
- **Source of truth.** `docs/data-model.md` stays the logical model at every
  stage, `docs/generated/schema.sql` is generated from it (ADR-0038), and
  `contracts/openapi.yaml` stays the API canon (ADR-0024). From P4, migrations
  apply the model to databases; they are not a second definition: the schema
  the migrations produce must equal `schema.sql`. This refines ADR-0016's
  sentence "the source of truth switches after P3"; ADR-0016 stands otherwise.
- **Owner of a change.** `af-derive-model` gains a change mode, allowed from P3
  to P5: it writes the change to `docs/data-model.md`, regenerates `schema.sql`,
  updates the contract and its version, and names the migration and the data
  check the plan needs. Before P3 a type lives in the prototype's schemas and
  changes through `af-prototype`, as any prototype change.
- **Router.** A new kind of work "model change" (a change of a column, type,
  key or relationship after P3, or a new source version that changes a type):
  `af-grilling` (kind, compatibility, data in production) → `af-requirements`
  only when an FR or NFR changes → `af-derive-model` (change) → the full path on
  `feat/`, because the contract changes.
- **Contract versions.** Until the backend is accepted the existing `0.x` rule
  holds. From `1.0.0` a type change is additive when it can be (a new field next
  to the old one, the old one marked deprecated); a breaking change raises the
  major version. The backend stack decides how two majors are served.
- **After production: expand/contract.** A type change of data in production
  runs in steps, each reversible until the last: add the column of the new type,
  write both and backfill, switch reads, then drop the old column in a later
  release. A narrowing change (a shorter length, a lower precision, a smaller
  range, `text` to `enum`) starts with a one-off check that counts the rows that
  would not fit; the migration stops on a non-zero count unless the plan names
  the conversion for those rows. This is a check run once by the migration, not
  a periodic job.
- **When.** The change mode and the router kind are implemented with the data
  model standard of ADR-0038 (roadmap F1.17). Boundary validation,
  expand/contract, the narrowing check, the contract major rule and a CI check
  that applies the migrations to an empty PostgreSQL and compares the result
  with `schema.sql` come with the backend stack (roadmap F2.1). The formula-maker
  pilot ends at P3 and needs none of the latter.

### Consequences
- Good: a type change has one path and one owner at every stage; the logical
  model, the DDL view for data architects and the database do not drift apart.
- Good: no scheduled jobs and no credentials to upstream systems; a late or
  incomplete announcement fails at the boundary instead of corrupting data.
- Good: production changes are reversible step by step, and a narrowing change
  cannot lose data unnoticed.
- Bad: expand/contract takes at least two releases for one type change, and dual
  writes cost code for a while.
- Bad: `af-derive-model` grows a second mode; its gate and evals change.
- Bad: a CI check that runs PostgreSQL is heavier than the standard-library
  checks of core; it belongs to the backend stack's CI.
- Neutral: the requirement that replaces FR-16 in the ADR-0038 feature covers
  the change mode too.

### Confirmation
- Evals of `af-derive-model` (change mode at P4, refusal before P3) and of
  `af-factory` (the "model change" kind), F1.17.
- Review axis `data` point 5 names expand/contract and the narrowing check.
- The backend stack's CI compares the schema the migrations produce with
  `docs/generated/schema.sql`, and its template shows a validating adapter
  (F2.1).

## Pros and Cons of the Options

### 1. One path at every stage, logical model as the source of truth
- Good: one owner, one source of truth, reversible production changes.
- Good: matches the maintainer's assumption of announced changes.
- Bad: two releases per production type change; more work in the backend
  stack.

### 2. Migrations as the source of truth after P4
- Good: no generator and no comparison after P4; the usual ORM workflow.
- Bad: the logical model, its meanings and data classes go stale after the
  first backend change; data architects lose their reviewable view
  (ADR-0038).
- Bad: contradicts ADR-0038 for every product that reaches P4.

### 3. Periodic schema-drift monitoring
- Good: catches an unannounced upstream change before data arrives.
- Bad: contradicts the maintainer's assumption; needs schedules, upstream
  credentials and an owner for alerts; most upstreams publish no schema to
  compare.

### 4. No boundary validation
- Good: the least code.
- Bad: a late or incomplete announcement corrupts data silently; the failure
  shows up far from its cause.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #83 (issue #81); acceptance recorded in issue #85.
- Decision of the maintainer on 2026-12-02 (assumptions, option 1 with
  boundary validation, record now and implement in F1.17 and F2.1); issue #81.
- Related: FR-12, FR-16, ADR-0016, ADR-0022, ADR-0023, ADR-0024, ADR-0025,
  ADR-0028, ADR-0033, ADR-0034, ADR-0038; review axis `data`.
- Refines ADR-0016 (one sentence) and ADR-0038 (adds changes after P3); does not
  supersede either.
