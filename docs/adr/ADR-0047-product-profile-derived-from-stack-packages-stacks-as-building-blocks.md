---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes: ADR-0011
superseded-by:
---
# ADR-0047 Product profile derived from stack packages – stacks as building blocks

## Context and Problem Statement
ADR-0011 (2026-11-28) gave the product profile the fields `stack`, `ui: none|full`
and `api: none|provider|consumer`: `ui: none` skips the UI prototype and UI skills and
adds a Contract stage. ADR-0024 (2026-11-30) replaced the single `stack` with a list
of stack packages, `stacks:`. Core at `f6dcdb5` now has two `ui` fields:
- `ui: none|web` in `.factory/factory.yaml` with the flag `factory init --ui`;
- `ui: true` in `stacks/<name>/stack.yaml`.

`generator/factory/init.py` (lines 141–145) only checks that the two agree, so the
product field repeats what `stacks:` already says. `api:` never reached the code.

Products are meant to combine stacks freely: `[fastapi]`, `[react, fastapi]`,
`[node, react]` later, `[react]` in a prototype. No rule says how stacks meet without
naming each other, what happens with two backends, or what every backend must prove.

How is the product profile defined, and how do stack packages compose?

## Decision Drivers
- One source of truth for the shape of a product.
- A stack is added or swapped without changes to other packages or to the process.
- ADR-0011's goal stays: fewer skills and gates for services, a Contract stage with a
  mock for consumers.
- CI cost: the template smoke matrix covers only combinations products use.

## Considered Options
1. Profile derived from `stacks:`, capabilities `provides:` in `stack.yaml`, composition
   rules and a backend stack contract
2. Keep `ui:` in the profile and add only composition rules
3. Combination presets (`fastapi-react`, `node-react`) as separate packages

## Decision Outcome
Chosen option: "1", because it removes the duplicated field and defines what a
building block is, without which every new stack needs changes in the others.

1. **No `ui` in the product profile and no `factory init --ui`.** The shape of a product
   follows from `stacks:`. Existing profiles lose the field at their next sync or
   profile migration.
2. **Capabilities.** `stack.yaml` declares `provides:` (`[ui]` for `react`, `[api]`
   for `fastapi` and `node`), replacing `ui: true`; file class `ui` (ADR-0037) needs
   `provides: [ui]`. The process picks stages by capability:
   - `ui` gives the UI prototype and UI skills;
   - `api` without `ui` gives the Contract stage with a mock for consumers (ADR-0011's
     goal kept).

   A package never names another package.
3. **Packages meet only at shared canons:**
   - `contracts/openapi.yaml` (ADR-0024);
   - `docs/data-model.md` and the generated `schema.sql` (ADR-0038);
   - invariant vectors `tests/vectors/*.json` (ADR-0016);
   - `policies/` with `applies-to` by file class.
4. **Glue lives in the common layer.** The dev proxy, `compose` and the shared CI job
   switch on when a product has both `ui` and `api`. A backend declares, for example,
   its dev port; the frontend reads the API address from an environment variable.
5. **One backend per product.** Packages providing `api` use `directory: api`; a path
   collision is already an error (ADR-0024 "No overrides"), and init names the cause
   ("two packages provide `api`"). A second backend is a separate product.
6. **Backend stack contract.** Every package providing `api` proves in its `smoke`:
   - checks citing the ID of every `MUST` rule for its file classes (ADR-0016);
   - the contract gates (ADR-0050);
   - a runner for the invariant vectors;
   - the schema comparison after migrations (ADR-0039);
   - the log format of `policies/logging/log-entry.schema.json`;
   - the upstream client factory (ADR-0049);
   - an authentication extension point (ADR-0045).

   The implementing feature chooses where the contract lives in core.
7. **`[react]` without a backend is a prototype configuration (up to P3).** ADR-0045
   requires a session backend for every product with a UI. Adding a package to an
   existing product (init or `factory sync`) is a precondition of this model.
8. **Template smoke matrix in core:** only combinations products use: `[react]`,
   `[fastapi]` and `[react, fastapi]`; `[node, react]` only with a `node` package
   (ADR-0048).
9. **`api: provider | consumer` goes:**
   - provider means a package provides `api`;
   - consumer means the product's list of upstreams (ADR-0049).

### Consequences
- Good: one source of truth, so a contradictory profile cannot be declared.
- Good: a new package joins by meeting the contract, without changes to `react`, the
  process or the stage skills.
- Good: ADR-0011's purpose (a process that fits the product) stays, derived from data.
- Bad: changes in the generator (`init.py`, `profile.py`, the `factory.yaml` schema,
  tests, `Init smoke`) and a migration of existing profiles.
- Bad: the backend contract is one more document and set of checks; interchangeability
  is proven only with a second backend.
- Bad: two backends in one repository are ruled out, on purpose.

### Confirmation
- `factory init --stacks fastapi`, `--stacks react` and `--stacks react,fastapi` run
  without `--ui` and their CI passes.
- A package with file class `ui` and without `provides: [ui]` is refused.
- `[fastapi, node]` is refused with the two-`api` message.
- A CI check finds no other stack's name in any file under `stacks/<name>/`.
- A `[fastapi]` product gets the Contract stage and no UI skills in context (ADR-0011's
  confirmation, with report-service in the pilot).

## Pros and Cons of the Options

### 1. Profile from `stacks:`, `provides:`, composition rules
- Good: one source of truth; packages interchangeable by definition.
- Bad: generator change and profile migration.

### 2. Keep `ui:` in the profile
- Good: no generator change.
- Bad: two sources of truth; composition rules needed anyway; `api:` stays dead.

### 3. Combination presets
- Good: each combination tested as a whole.
- Bad: packages multiply with combinations; contradicts ADR-0024; a backend change
  touches several presets.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Migrated from vault:ADR-0026 (accepted by the maintainer 2026-12-04). Evidence: design
  vault review "Standard FastAPI i jego zapewnienie – strategia wdrożenia w core
  2026-12-03", sections U1 and U2.
- Amends ADR-0024: its stack package contract loses the `ui` key and init's `--ui web` /
  `--ui none` refusals; `provides:` replaces them (ADR-0024 is not rewritten).
- Related: ADR-0011 (superseded), ADR-0016, ADR-0024, ADR-0037, ADR-0038, ADR-0039,
  ADR-0045, ADR-0048, ADR-0049, ADR-0050. FR-11 and FR-13 are replaced by FR-29 and FR-30
  (issue #138); the implementing feature lists every consumer of the old `ui` field.
