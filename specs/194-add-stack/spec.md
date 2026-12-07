# Feature Specification: Add a stack to an existing product

**Feature Branch**: `feat/194-add-stack`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #194 (type User Story, US-03 of core's roadmap, epic E3 #183). Add a stack
package to a product made by `factory init`: the stack in `stacks:`, the package's template
directory, its documentation sections, the `common` glue its capabilities newly enable, and
then the product sync of US-13 (#199) for the managed files, Spec Kit layers, generated files,
manifest and `.factory/factory.lock`. Implements the precondition of ADR-0047 rule 7 ("adding a
package to an existing product"), with ADR-0013, ADR-0021 and ADR-0022. New requirement FR-41
(the issue's FR-11 is deprecated → FR-35, which covers init only).

## Clarifications

### Session 2026-12-07 (maintainer, feature grilling of #194)

- Q: Part of product sync or its own command (the issue's open question)? → A: its own command,
  `uv run generator/factory_stack.py add <stack> --root <core> --product <dir>`;
  `generator/factory_sync.py` does not change. Reason (asked for a long-term view): product
  sync is idempotent, runs unattended (US-25 on every tag) and never writes a template, glue
  or sections file (spec 199 FR-001), which is what the ADR-0064 exemption rests on; adding a
  stack is a one-time, product-owned change like init. The command writes the one-time files
  and then runs product sync's guard and apply in-process, so ADR-0047 rule 7 ("init or
  `factory sync`") holds for the managed part. A later `remove` or `replace` gets a home
  without changing sync's contract.
- Q: Which core revision? → A: the core checkout must be at the release tag that the
  product's `.factory/factory.lock` names, with the Release guard of product sync (ADR-0060);
  a product synced to another tag, or never synced to a tag, is refused with "sync to vX.Y.Z
  first". The diff then holds only the new stack. `--unreleased` (fixtures, core CI) skips the
  guard and this comparison, as in product sync.
- Q: What does the command produce? → A: only the product's working tree on its current
  branch; no commit, branch, issue or pull request, and no `--pr`. The product's own feature
  (for formula-maker its P4 story) carries the spec, the review and the pull request: the
  change is product code (`api/**`), not a sync change exempt under ADR-0064.
- Q: `factory.lock`? → A: stays minimal (`{schema: 1, core: {repository, tag, commit}}`): after
  the add it names the core tag and SHA the files came from, written by product sync; no
  per-stack origin map.
- Q: Collisions? → A: refuse without writing anything when the stack is already in `stacks:`,
  would be a second package providing `api` (ADR-0047 rule 5), its directory exists in the
  product, or any file of a glue entry it newly enables exists (for `[ui, api]`: `compose.yaml`,
  `.env.example`, `docs/runbooks/local-development.md`). Product files are never overwritten
  (ADR-0013).
- Q: Documentation sections? → A: the stack's `sections/tech.md` and `sections/structure.md`
  are appended to the end of the product's `docs/tech.md` and `docs/structure.md` under
  `## Stack <name> (`<directory>/`)`, as init does (ADR-0024); a missing docs file is a
  refusal.
- Q: A product that differs from its lock? → A: refused: the command first runs the
  comparison of product sync's `--check` (without Spec Kit when `--skip-speckit`), and any
  difference or conflict stops it before anything is written.
- Q: Requirement? → A: new FR-41 (`proposed`), written in this branch; the issue's FR line is
  corrected to FR-41.
- Q: Proof that the product's CI passes? → A: an equivalence test: init `[react]` followed by
  add `fastapi` yields the same files as init `[react, fastapi]` (except the constitution's
  dates and the profile's `core-commit`), and product sync's `--check` passes on the result.
  Core CI's `Template smoke (fastapi)` already runs the stack smokes of `[react, fastapi]`, so
  the equivalence carries that proof to the grown product.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A prototype product grows a backend (Priority: P1)

A product created with `[react]` and synced to a core release reaches the stage where it needs
a backend. From a core checkout at that release, the developer runs one command; the product
then has `api/`, the root `compose.yaml` and `.env.example` of the `[ui, api]` glue, the
`fastapi` sections in its docs, `stacks: [react, fastapi]`, the `fastapi` managed files and
Spec Kit layer, regenerated agent files, and a manifest and lock naming that release.

**Why this priority**: ADR-0047 rule 7: `[react]` alone is a prototype configuration up to P3;
formula-maker needs `[react]` → `[react, fastapi]` at P4.

**Independent Test**: `generator/tests/test_add_stack.py` on fixture products made by init
`--skip-speckit` from a throwaway tagged core (the helpers of `test_product_sync.py`).

**Acceptance Scenarios**:

1. **Given** a product made by init with `[react]` and synced to `v0.2.0`, and a core checkout
   at `v0.2.0` with a published Release, **When** `factory_stack.py add fastapi` runs, **Then**
   it exits 0, prints the files it wrote, and `.factory/factory.lock` names the core
   repository, `v0.2.0` and its commit.
2. **Given** the product of scenario 1, **Then** its files equal those of a product made by
   init with `[react, fastapi]` from the same core, except the constitution's dates and the
   profile's `core-commit`, and product sync's `--check` passes on it.
3. **Given** the product of scenario 1, **Then** nothing was committed: the change is in the
   working tree of the branch the product was on.

---

### User Story 2 - Refusals leave the product untouched (Priority: P1)

Every condition that would make the result wrong is found before anything is written, and
the refusal names it.

**Why this priority**: ADR-0013 (product work is never overwritten) and the clean-diff decision.

**Independent Test**: `generator/tests/test_add_stack.py` (refusal cases), each asserting
that the product's files are byte-identical before and after.

**Acceptance Scenarios**:

1. **Given** a product with `[react]`, **When** add `react` runs, **Then** it is refused: the
   stack is already listed.
2. **Given** a product with `[fastapi]` and a second package in core that provides `api`,
   **When** add of that package runs, **Then** it is refused naming ADR-0047's one backend.
3. **Given** a product with `[react]` and a hand-made `compose.yaml` (or an `api/` directory),
   **When** add `fastapi` runs, **Then** it is refused naming the path.
4. **Given** a product with a locally edited managed file, **When** add runs, **Then** it is
   refused naming the difference, as `--check` would.
5. **Given** a product whose lock names `v0.1.0` (or no tag) and a core checkout at `v0.2.0`,
   **When** add runs, **Then** it is refused with "sync to v0.2.0 first" (or the tag the
   checkout has).
6. **Given** a core checkout that fails the Release guard (not an annotated release tag, a
   draft or missing Release), **When** add runs without `--unreleased`, **Then** it is refused
   as product sync refuses it.
7. **Given** an unknown stack name or a product without `docs/tech.md`, **Then** it is refused.

---

### User Story 3 - Core CI tries the command without a release (Priority: P2)

Core's tests and the maintainer's local trials run the command on a fixture product from an
unreleased core with `--unreleased`; the lock then records `tag: null`, as in product sync.

**Why this priority**: the command must be testable on `develop` before a release (ADR-0021).

**Independent Test**: `generator/tests/test_add_stack.py` (the equivalence test runs in this
mode).

**Acceptance Scenarios**:

1. **Given** a product made by init from an untagged core and `--unreleased`, **When** add
   runs, **Then** the guard and the tag comparison are skipped and the lock records the
   commit with `tag: null`.

### Edge Cases

- `add` with the common layer's name (`common`) is refused, as init refuses it.
- A stack whose glue needs are not yet complete (e.g. `[fastapi]` + nothing) writes no glue.
- Adding `react` to `[fastapi]` writes the UI catalogue and `.factory/ui.lock.json` through
  sync, and the `[ui, api]` glue with the API values of `fastapi` (`glue_values` in profile
  order: the existing package stays first).
- The profile's `stacks:` line is rewritten in place (comments and other keys kept); a profile
  whose `stacks:` is not a one-line flow list is refused.
- A failure after the first write (an I/O error, a failing Spec Kit install) reports which
  files were written and that the product's working tree must be restored with git; nothing
  is committed, so `git checkout -- . && git clean` restores it.
- Spec Kit: without `--skip-speckit` the reinstall of product sync adds the
  `ai-factory-<stack>` preset and bundle.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `uv run generator/factory_stack.py add <stack> --root <core> --product <dir>
  [--unreleased] [--skip-speckit]` MUST add one stack package to a product made by init;
  `generator/factory_sync.py` and product sync's contract (spec 199 FR-001) stay unchanged.
- **FR-002**: Before writing, the command MUST refuse (exit 2, nothing written) when: the
  product's profile is not `kind: product`; the stack is unknown, `common` or already in
  `stacks:`; the new list fails init's validation (second `api`, a directory clash, an
  unknown capability); the stack's directory or any file of a newly enabled glue entry exists
  in the product; `docs/tech.md` or `docs/structure.md` is missing; the core checkout fails
  the Release guard (unless `--unreleased`); the product's lock does not name the checkout's
  tag (unless `--unreleased`); or product sync's comparison of the product with its current
  stacks reports any difference.
- **FR-003**: The command MUST write the one-time files that init writes for this stack and
  that a product with the old stacks lacks: the stack's `template/` into its directory, its
  sections appended to `docs/tech.md` and `docs/structure.md` in init's format, and the files
  of each glue entry whose needs the new stacks meet and the old ones did not, filled from
  the providing packages as init fills them.
- **FR-004**: The command MUST append the stack to `stacks:` in `.factory/factory.yaml`,
  keeping the rest of the file, and then run product sync's apply from the same source, so
  that the managed files, the UI catalogue, the Spec Kit pin and layers, the generated files,
  the `AGENTS.md` block, `.factory/manifest.json` and `.factory/factory.lock` match a product
  with the new stacks; the lock names the core repository, tag (null with `--unreleased`) and
  commit.
- **FR-005**: The command MUST NOT commit, create branches, issues or pull requests; it
  prints the written and changed files and exits 0, or 1 when the sync step reports
  conflicts or invalid sources, 2 on a refusal, 64 on a usage error.
- **FR-006**: Equivalence: for the same core, init `[react]` then add `fastapi` MUST yield the
  files of init `[react, fastapi]` except the constitution's dates and the profile's
  `core-commit`; the test also covers `[fastapi]` + `react`.
- **FR-007**: `docs/tech.md` (generator commands and refusals), `stacks/README.md` ("Adding a
  package"), `docs/runbooks/product-sync.md` (adding a stack after a sync), `README.md` or
  `AGENTS.md` command lists where they list generator commands, and the roadmap row of US-03
  MUST describe the command; FR-41 is added to `docs/requirements/requirements.md`.

### Key Entities

- **One-time files of a stack**: template, sections and newly enabled glue; the product owns
  them after the add (ADR-0022), sync never touches them.
- **Synced files**: what product sync owns (spec 199 FR-001); the add only changes which
  stacks they are computed from.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `generator/tests/test_add_stack.py` passes: the acceptance of User Stories 1–3,
  every refusal of FR-002 with the product byte-identical afterwards, and the equivalence of
  FR-006 in both directions.
- **SC-002**: every check of `AGENTS.md` passes on the branch, including the generator tests
  and the init and template smokes.
- **SC-003**: formula-maker's move to `[react, fastapi]` at P4 needs one command and its own
  feature pull request (verified when that pilot step runs; not part of this branch).

## Assumptions

- The product was made by init after US-13 or has been synced once, so it has a manifest and
  a lock; a product without them is refused by the comparison step and must sync first.
- Template files of a stack are copied once (ADR-0022); later core changes to `template/` do
  not reach the product, so the lock needs no per-stack origin.
- Removing or replacing a stack is out of scope (a later item may add `remove` / `replace`).
- `glue_values` takes values from the first providing package in profile order; adding a
  package after the existing ones keeps the existing values.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #194, 2026-12-07 | every clarification |
| #194, #199, #268 | issues (US-03, US-13, its deferred findings) | scope; the sync this builds on |
| FR-35, FR-41 | `docs/requirements/requirements.md` | init's validation; the new requirement |
| ADR-0013, ADR-0021, ADR-0022, ADR-0024, ADR-0047, ADR-0060, ADR-0064 | `docs/adr/` | layers, source revision, file kinds, sections, building blocks (rules 4, 5, 7), Release guard, the sync exemption the add must not use |
| `specs/199-sync-pr/` | `develop` at 01c5f1f | product sync's design, guard, apply and check |
| `generator/factory/init.py`, `generator/factory/product.py`, `generator/factory_sync.py` | `develop` at 01c5f1f | the code this reuses |
| `.github/workflows/ci.yml` `Template smoke (fastapi)` | `develop` at 01c5f1f | the existing smoke of `[react, fastapi]` |
