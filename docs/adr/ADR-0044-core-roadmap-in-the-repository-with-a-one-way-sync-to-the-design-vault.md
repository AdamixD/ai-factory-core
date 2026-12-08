---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0025
---
# ADR-0044 Core roadmap in the repository, synced one way to the design vault, implemented after the pilot passes P2

## Context and Problem Statement
A product plans its work in `docs/roadmap.md` in the format of `af-roadmap`:
a stage with its gate, epics `E<n>`, user stories `US-<nn>` and tasks `T-<nn>`,
typed issues created just in time, the current epic as the parent of its items'
issues (ADR-0025, ADR-0040, ADR-0043, FR-26). Core does not:

- core's `docs/roadmap.md` is a summary of phases and milestones; the detailed
  task list lives in the maintainer's design vault, outside the repository;
- ADR-0040 decided "Core keeps no roadmap file: its issues get the same types,
  and an epic is optional"; `scripts/ci/check_roadmap.py` passes for
  `kind: core`, and the router has no roadmap gate in core
  (`skills/af-factory/references/paths.md`);
- core is meant to be built by the same process as the products, and it will be
  developed and maintained by other people, who work in the repository and do
  not see the vault;
- the roadmap format has not yet been used on a real product: the formula-maker
  pilot writes it first at P0b and refreshes it at the P1 → P2 and P2 → P3 gates,
  and first uses of a mechanism have so far each needed fixes.

Where does core's plan live, how does the design vault stay current without
others syncing it, and when is it worth implementing?

## Decision Drivers
- One source of truth for core's plan that every contributor and agent can
  read in the repository (ADR-0008, ADR-0025).
- Core follows the same process as the products, so the products' mechanisms
  are exercised on core too.
- The maintainer's design vault stays current, but nobody except its owner has
  to maintain it.
- One migration, onto a format already exercised on a product.

## Considered Options
1. Core roadmap in the repository in the `af-roadmap` format, the repository as
   the source of truth, a one-way sync to the vault; decided now, implemented
   after the pilot passes P2
2. Option 1 implemented before the pilot
3. The plan stays in the design vault; core has typed issues only (ADR-0040)
4. Issues and a GitHub Project as core's plan, no roadmap file
5. Repository and vault both authoritative, kept in step by hand

## Decision Outcome
Chosen option: "1", because it gives core one plan in the repository on the same
process as the products, keeps the vault current without asking others to touch
it, and migrates once, onto a format the pilot has tested.

- **Target.** Core keeps `docs/roadmap.md` in the format of `af-roadmap`, with
  epics, user stories and tasks and typed issues with sub-issues, as products
  do. Its Stage section lists core's own stages, taken from its phases and
  milestones, instead of the product stages P0a–P5; each stage has a gate and a
  "Done when". `af-roadmap`, `scripts/ci/check_roadmap.py` and
  `scripts/factory_status.py` support `kind: core`, and the router's roadmap
  gate applies to core's `feat/` branches as to a product's.
- **Source of truth.** The repository holds core's plan and its state: the
  roadmap, the issues, and `python3 scripts/factory_status.py --json`. Nothing in
  core reads or depends on the design vault, and core's documents never cite a
  vault task as the current state.
- **The vault.** The maintainer's design vault keeps the reasoning: research,
  reviews, decisions before they become an ADR, the pilot's log. It receives the
  plan's state one way, from the repository (its own planning skill reads the
  roadmap, the issues and the status), and never writes core's plan back.
- **This replaces** the ADR-0040 sentence "Core keeps no roadmap file: its
  issues get the same types, and an epic is optional for work that spans several
  pull requests" once implemented; ADR-0040 stands otherwise. It extends the
  roadmap of ADR-0025 to core with core's stages.
- **Until then.** New core work is opened directly as a typed issue (ADR-0040,
  ADR-0043); the vault links the issue instead of holding the work alone.
- **When.** The implementing feature starts after the formula-maker pilot passes
  P2 (the roadmap written, refreshed at two gates, an epic with sub-issues
  used), in parallel with the pilot's P3. It decides the exact list of core
  stages, migrates the open core items of the vault into the roadmap in English
  with a trace to their vault IDs in Notes, changes core's `docs/roadmap.md`, and
  amends FR-26 through `af-requirements`.

### Consequences
- Good: every contributor sees core's plan, its order and its state in the
  repository; agents and the router read it as they do in a product.
- Good: the products' roadmap mechanisms are exercised on core continuously, not
  only in pilots.
- Good: the vault stays current for its owner without anyone else maintaining
  it.
- Bad: until the implementation, core's detailed plan still lives in the vault,
  with typed issues as the bridge.
- Bad: one more profile in `af-roadmap`, `check_roadmap.py`,
  `factory_status.py` and their evals; core's stages need their own design.
- Bad: migrating the open vault items costs a feature and a translation into
  English.

### Confirmation
- At implementation: CI `Roadmap` checks core's `docs/roadmap.md`; the router
  reports `not-in-roadmap` for a core `feat/` branch whose issue is in no item;
  the evals of `af-roadmap` and `af-factory` cover `kind: core`.
- Until then: a review finds no core work item that exists only in the vault
  without an issue.

## Pros and Cons of the Options

### 1. Repository roadmap, one-way sync, implemented after P2 of the pilot
- Good: one plan in the repository; one migration onto a tested format.
- Bad: the vault remains the detailed plan for a few more weeks.

### 2. Implemented before the pilot
- Good: core's plan moves to the repository at once.
- Bad: the pilot waits for one more feature; the format is likely to change
  after its first real use, so core migrates twice.

### 3. Plan stays in the vault
- Good: nothing to build.
- Bad: other contributors cannot see the plan; core is not built by the
  products' process; the vault becomes a bottleneck.

### 4. Issues and a GitHub Project as the plan
- Good: familiar boards; no file format.
- Bad: rejected for products in ADR-0025 (network and permissions to read the
  plan, no order or gate in the repository); core would diverge from the
  products.

### 5. Both authoritative, synced by hand
- Good: works while one maintainer does everything.
- Bad: drifts as soon as others work in the repository; nobody else can update
  the vault.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #119 (issue #118); acceptance recorded in issue #120.
- Decision of the maintainer on 2026-12-02 (option 1, one-way sync from the
  repository to the vault, decision now and implementation after P2 of the
  pilot); issue #118.
- Related: FR-22, FR-26, ADR-0008, ADR-0025, ADR-0033, ADR-0040, ADR-0043.
- Changes one sentence of ADR-0040 (Scope) on implementation; refines ADR-0025;
  supersedes neither.
