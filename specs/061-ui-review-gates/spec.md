# Feature Specification: UI review and quality gates – the `ui` axis, visual baselines and protected end-to-end checks

**Feature Branch**: `feat/61-ui-review-gates`

**Created**: 2026-12-01

**Status**: Draft

**Input**: Issue #61, roadmap F1.6 PR 5c: the review and quality gates of the AI Factory design
system, after the foundation (#62, PR #64, `73a6547`) and catalogue v1 with the UX standard and
the aesthetic rules E1–E10 (#63). Axis `ui` of `af-code-review` against the catalogue,
`design/UX.md` and E1–E10; Impeccable's role decided from scratch; Vercel `web-design-guidelines`
as reviewer input; deterministic gates in product CI versus the advisory review; two follow-ups
from F1.4 PR 3 (the "UI review: not run" line only for UI changes; override reasons quoted
verbatim). Cites FR-11, FR-13, FR-19, FR-20; ADR-0008, ADR-0010, ADR-0015, ADR-0017, ADR-0019,
ADR-0023, ADR-0024, ADR-0029, ADR-0030, ADR-0031, ADR-0032, and what #63 adds (`UX.md`,
E1–E10, ADR-0035, ADR-0036, FR-23, all proposed). Adds ADR-0037 and FR-24 (proposed).

## Clarifications

### Session 2026-12-01 (maintainer, feature grilling with decision cards)

- Q: What is Impeccable's role now that core owns the design system? → A: The tool goes, its
  patterns stay. No Impeccable CLI, skill or `detect` in core or products; a new ADR supersedes
  ADR-0015, and Impeccable and ui-ux-pro-max leave the UI set as tools. Impeccable's
  anti-patterns (Apache-2.0, adapted with attribution) become lint rules where a rule can decide
  them, and items of the `ui` review checklist otherwise; its critique rubric (heuristics and
  severities) becomes a section of the checklist; Vercel's guidelines stay. Community patterns
  are scanned every quarter and brought into the standard by pull requests in core. (The
  maintainer first asked whether this excludes patterns popular among agent users; it does not:
  the tool is dropped, its knowledge is absorbed into the organisation's own rules.)
- Q: Who reviews axis `ui`, with which inputs? → A: The generic `af-reviewer` with the
  checklist `axis-ui.md` of `af-code-review`; no separate `af-reviewer-ui` agent. Inputs: the
  range, the feature's spec, plan and tasks, `UX.md`, `DESIGN.md` (E1–E10), the catalogue index,
  Vercel's `web-interface-guidelines` as a pinned reference file of `af-code-review` (MIT, no
  separate skill), and screenshots of every state the end-to-end tests scan, in light and dark
  mode, captured before the review.
- Q: How hard are `ui` findings? → A: A deviation from the catalogue, a `UX-…` rule or one of
  E1–E10 blocks (P0 for a MUST rule, P1 for a deviation from the spec); Vercel's guidelines and
  the rubric are at most P2 unless they coincide with a UX rule.
- Q: How is it checked that the UX fits the product's needs, and where are visual snapshots
  used? → A: (after two rounds of critical analysis requested by the maintainer) The checklist
  gains a section "fit to the job": for each user story the reviewer judges the screenshots
  (the right block for the task, one primary action, hierarchy, density, the empty, error and
  loading states); a deviation from a user story, or an acceptance scenario state without an
  end-to-end test, is P1. Visual regression snapshots run in core and in products with one
  mechanism: the end-to-end state helper scans each state with axe and compares a screenshot in
  light and dark mode; baselines are rendered on Linux only (a pinned Playwright container through
  an npm script, or CI); CI uploads the differences and the screenshots as artefacts; changed
  baselines go to the `ui` reviewer as before and after and show as image diffs in the pull
  request. Snapshots show what changed; the review judges whether it is right.
- Q: Should the deterministic UI gates of a product be hardened? → A: Yes. The end-to-end state
  helper and the Playwright configuration are protected by the `Catalogue` job; lint in `e2e/`
  forbids `test.skip`, `.only`, disabling or excluding axe rules or elements, and building an
  own axe scan; the only escape is `test.fixme` with a link to a core issue (as `af-ui` already
  requires for a catalogue defect).
- Q: Does axis `ui` also run in core? → A: Yes, for changes to the catalogue, the stack
  template's UI files and `design/`; the screenshots come from a product made by `factory init`.

### Settled before this grilling (still valid, no card)

- A file class `ui`, declared by stacks with `ui: true` (stack `react`: its sources, end-to-end
  tests and `index.html`) and published in `.factory/file-classes.json`, selects axis `ui` like
  `contract` and `data`. A backend-only change gets no `ui` axis and no "UI review: not run"
  line (follow-up of F1.4 PR 3).
- The maintainer's override reason is quoted verbatim in their language (follow-up of F1.4 PR 3);
  the new ADR records the language exception.
- Anti-slop lint rules in stack `react` as errors with tests: gradient text, the bounce
  animation, a card nested in a card in one file, `transition-all`; plus the Impeccable
  anti-patterns a lint rule can decide after the palette reset.
- Motion skills and kits (Emil Kowalski's skills, Motion AI Kit) stay with F2.2.
- Implementation starts after #63 merges into `develop`; this branch is then rebased.

### Session 2026-12-01 (clarify)

- Q: How are baselines updated when the developer's machine has no container runtime (the
  maintainer's has none today)? → A: Two ways from the start, with the same image pinned by
  digest, so the output is identical: an npm script takes the new images from a CI run's artefact
  (works without a container runtime), and another renders them locally in the container (stops
  with a clear message when no runtime is installed). CI never commits; it stays the gate. Having
  a container runtime later changes nothing but speed.

### Session 2026-12-01 (rebase on #63)

- Q: #63 marks the rules that a test cannot check as `Checked by: review (#61)` (23 in `UX.md`, 7
  in E1–E10), and `scripts/tests/test_design_rules.py` accepts exactly that label. After this
  feature axis `ui` checks them and #61 is closed. Rename the label? → A: Yes, to `review (ui)`,
  in `design/UX.md`, `design/DESIGN.md` and the test, in this pull request.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A UI change gets a UI review against the organisation standard (Priority: P1)

A developer or an agent changes a screen of a product. Before the pull request, `af-code-review`
adds axis `ui`, whose reviewer checks the change against the catalogue, the UX standard and the
aesthetic rules and reports blocking findings with the rule they break. A change that touches only
backend code gets no `ui` axis and no line about a missing UI review.

**Why this priority**: The catalogue and lint enforce how components look; only a review can
judge how a screen is composed and whether it follows the UX rules that no check decides.

**Independent Test**: In a product made by `factory init --ui web --stack react`, a branch that
changes a feature screen in a way that breaks a `UX-…` rule (for example a form without the error
summary) is reviewed; a second branch changes only a backend file.

**Acceptance Scenarios**:

1. **Given** a branch that changes a file of class `ui`, **When** `af-code-review` runs, **Then**
   the round's axes include `ui` and the record has no "UI review: not run" line.
2. **Given** a branch that changes only files outside class `ui`, **When** the review runs,
   **Then** the axes are `spec` and `standards` (plus `contract` or `data` when they apply) and the
   record says nothing about a UI review.
3. **Given** a screen that breaks a `UX-…` rule or one of E1–E10, **When** the `ui` reviewer runs,
   **Then** the finding cites the rule ID and is P0 (a MUST rule) or P1 (a deviation from the spec),
   and the pull request is blocked until it is fixed or overridden.
4. **Given** a screen that misses only a Vercel guideline or a rubric heuristic that no UX rule
   covers, **When** the reviewer reports it, **Then** the finding is at most P2 and does not block.

---

### User Story 2 - The reviewer sees the screens and judges the fit to the job (Priority: P1)

The `ui` reviewer receives screenshots of every state the end-to-end tests reach, in light and
dark mode, and judges per user story whether the screen fits the task: the right block, one
primary action, a clear hierarchy, suitable density, and the empty, error and loading states.

**Why this priority**: Every product has its own requirements; whether the layout serves them is
the question the maintainer cares about most, and it can only be judged by looking at the screens.

**Independent Test**: A branch that builds a list of records as a form-like page (instead of the
data table block), and another whose screen has two primary actions, are reviewed with
screenshots; both get findings in the "fit to the job" section.

**Acceptance Scenarios**:

1. **Given** a branch with UI changes, **When** the review starts, **Then** the reviewer receives
   one screenshot per state scanned by the end-to-end tests, in light and dark mode, named by test
   and state.
2. **Given** a user story whose screen uses a block not meant for its task, or that offers more
   than one primary action, **When** the reviewer judges it, **Then** the finding is P1 citing the
   user story.
3. **Given** an acceptance scenario state (for example "no results after filtering") without an
   end-to-end test, **When** the reviewer checks coverage, **Then** the finding is P1.
4. **Given** the screenshots cannot be captured (the application does not build or a test fails),
   **When** the review starts, **Then** it stops and says why, instead of reviewing without them.

---

### User Story 3 - Visual changes are visible and deliberate (Priority: P1)

Every state the end-to-end tests scan is also compared with an approved screenshot. A change that
alters how any screen looks fails until its baselines are updated in the same pull request, and
the pull request shows the before and after images.

**Why this priority**: One visual identity across applications needs every visual change to be
seen and accepted; side effects on screens nobody meant to change are otherwise invisible.

**Independent Test**: In core and in a product made by init, change a token value or a block's
spacing: the end-to-end run on Linux fails with image differences uploaded as artefacts; after
updating the baselines with the provided command the run passes and the pull request shows the
changed images.

**Acceptance Scenarios**:

1. **Given** the state helper, **When** an end-to-end test reaches a state, **Then** the state is
   scanned with axe and compared with its baseline, in light and in dark mode.
2. **Given** a change that alters a screen, **When** the end-to-end run in CI compares it, **Then**
   it fails and the expected, actual and difference images are uploaded as an artefact.
3. **Given** a developer on macOS, **When** they run the end-to-end tests locally, **Then** axe
   runs and the screenshot comparison is skipped; the documented command renders the baselines in
   the pinned Linux container.
4. **Given** a branch that changes baseline images, **When** the `ui` review runs, **Then** the
   reviewer receives the changed baselines as before and after.
5. **Given** a new screen without a baseline, **When** CI runs, **Then** it fails asking for the
   baseline to be committed.

---

### User Story 4 - The UI gates cannot be weakened quietly (Priority: P1)

A product cannot switch off an accessibility rule, exclude an element from the scan, skip a test
or rebuild the scan its own way; the only escape is a test marked as waiting for a core fix, with
the core issue linked.

**Why this priority**: Gates are only as strong as the files that run them; today the state helper
and the Playwright configuration can be edited by the product.

**Independent Test**: Seeded violations in a product fixture: `test.skip`, `test.only`, an axe
rule disabled, an element excluded, a new `AxeBuilder`, an edit of the state helper or the
Playwright configuration, `test.fixme` without a core issue link.

**Acceptance Scenarios**:

1. **Given** an end-to-end test that skips, focuses or disables part of the scan, **When** lint
   runs, **Then** it fails naming the rule.
2. **Given** a pull request that changes the state helper or the Playwright configuration, **When**
   the `Catalogue` job runs, **Then** it fails (outside `sync/` branches and releases, as for the
   catalogue).
3. **Given** `test.fixme` with a comment linking a core issue, **When** lint runs, **Then** it
   passes; without the link it fails.

---

### User Story 5 - Typical "AI slop" fails lint (Priority: P2)

Patterns that make generated interfaces look generic – gradient text, bouncing elements, cards
inside cards, animating every property, coloured side stripes – are rejected by lint in product
code, each with a message that names the catalogue alternative.

**Why this priority**: These patterns are cheap to detect and recur in agent output; catching them
deterministically keeps reviews for what only a reviewer can judge.

**Independent Test**: `eslint.rules.test.ts` holds a seeded violation per rule that fails in a
feature, and the catalogue keeps passing.

**Acceptance Scenarios**:

1. **Given** a feature with gradient text, a bounce animation, a card inside a card in one file,
   `transition-all`, or another deterministic anti-pattern adopted from Impeccable, **When** lint
   runs, **Then** it fails with a message naming the rule and the alternative.
2. **Given** the catalogue and the reference application, **When** lint runs, **Then** none of
   these rules fires.

---

### User Story 6 - Catalogue changes in core are reviewed on screens and against baselines (Priority: P2)

A pull request in core that changes the catalogue, a block, a token or the template's screens gets
axis `ui` with screenshots from a product made by init, and core CI compares the catalogue
showcase and the reference application with their baselines.

**Why this priority**: A catalogue change reaches every application; this is where visual quality
matters most.

**Independent Test**: A core branch that changes a block's spacing: the review includes axis `ui`
with screenshots; Template smoke fails until the baselines are updated; a core branch that changes
only the generator gets no `ui` axis.

**Acceptance Scenarios**:

1. **Given** a core branch that changes a path of core's class `ui`, **When** `af-code-review`
   runs, **Then** axis `ui` runs with screenshots from a product made by init.
2. **Given** a core change that alters a showcase or reference screen, **When** core CI runs,
   **Then** the snapshot comparison fails until the baselines are updated in the pull request.

---

### User Story 7 - Community patterns are adopted, attributed and refreshed (Priority: P2)

The organisation's review knowledge includes the best community patterns – Impeccable's
anti-patterns and critique rubric, Vercel's web interface guidelines – in core's own files, with
their licences and pins, and is refreshed every quarter.

**Why this priority**: Quality is the maintainer's top priority; the knowledge must keep up with
the community without making products depend on a fast-moving tool.

**Independent Test**: The checklist and the reference files name their sources with version,
commit and licence; the attribution files exist; the ADR describes the quarterly scan.

**Acceptance Scenarios**:

1. **Given** the `ui` checklist, **When** it is read, **Then** each adopted pattern names its
   source, and the adapted Impeccable text carries the Apache-2.0 attribution.
2. **Given** the Vercel guidelines reference file, **When** it is compared with the pinned
   upstream file, **Then** its hash matches the recorded one and the MIT licence is included.
3. **Given** the new ADR, **When** it is read, **Then** it supersedes ADR-0015 on acceptance,
   explains why Impeccable and ui-ux-pro-max leave as tools, and states the quarterly scan.

---

### User Story 8 - Overrides keep the maintainer's words (Priority: P3)

When the maintainer overrides a finding, the record quotes the reason exactly as given, in the
language it was given in.

**Why this priority**: The audit trail must show the decision as it was made; translating it can
change its meaning.

**Independent Test**: `af-code-review` and `af-pr` evals with a Polish override reason: the record
holds the sentence verbatim; the `standards` reviewer does not flag it as a language violation.

**Acceptance Scenarios**:

1. **Given** an override reason in Polish, **When** it is recorded, **Then** `review.md` contains it
   unchanged after `overridden:`.
2. **Given** such a record, **When** the `standards` axis reviews it, **Then** it reports no
   language finding for the quoted reason.

### Edge Cases

- A product without a UI (`ui: none`) or a stack without `ui: true`: class `ui` is empty, axis `ui`
  never runs.
- A branch that changes only baseline images: class `ui` matches; the reviewer judges the before
  and after images.
- A state that animates forever (a skeleton's pulse): the helper waits for finite animations and
  disables infinite ones for the screenshot, as the axe scan already does.
- Dates, times and random data on a screen: the helper fixes the clock; mock data must be
  deterministic (documented; a flaky snapshot is a test defect).
- A product made before this feature: not migrated automatically; product sync (F2.3) brings the
  helper, the rules and the baselines of the catalogue showcase.
- A catalogue defect that fails a scan in a product: `test.fixme` with the core issue link, as
  `af-ui` says; the reviewer checks the link.
- A tool without subagents: the `ui` axis runs in sequence like the others, with the same inputs.
- Screenshots on a machine without the container runtime: comparison skipped locally; CI is the
  gate.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Stacks with `ui: true` MUST declare a file class `ui` (stack `react`: `src/**`,
  `e2e/**`, `index.html`, under its directory), and `factory sync` MUST publish it in
  `.factory/file-classes.json`; core MUST declare class `ui` for its catalogue, the stack
  template's UI files and `design/`.
- **FR-002**: `af-code-review` MUST add axis `ui` when a changed path matches class `ui`, and MUST
  NOT print a "UI review" line otherwise; the review record format MUST drop that line.
- **FR-003**: Before axis `ui` runs, the orchestrator MUST capture a screenshot of every state the
  end-to-end tests scan, in light and dark mode (in core: in a product made by init), and pass
  them with the changed baselines (before and after) to the reviewer; when capture fails, the
  review MUST stop with the reason.
- **FR-004**: Axis `ui` MUST run in the generic agent `af-reviewer` with the checklist
  `references/axis-ui.md`, covering: catalogue use, the `UX-…` rules and E1–E10 (P0 for a MUST
  rule, P1 for a deviation from the spec), fit to the job per user story (P1), end-to-end coverage
  of acceptance scenario states (P1), the adopted anti-patterns and critique rubric, and Vercel's
  guidelines (at most P2 unless they coincide with a UX rule).
- **FR-005**: `af-code-review` MUST ship Vercel's `web-interface-guidelines` as a reference file
  pinned to an upstream commit with its SHA-256 and MIT licence, and the Impeccable patterns it
  adapts with the Apache-2.0 attribution; core MUST NOT depend on Impeccable at runtime.
- **FR-006**: The stack's end-to-end state helper MUST scan each state with axe and compare a
  screenshot with its baseline in light and dark mode, with a fixed clock and settled animations;
  the comparison MUST run only on Linux in the Playwright container pinned by digest and MUST be
  skipped elsewhere; one npm script MUST take new baselines from a CI run's artefact and another
  MUST render them locally in the same container, stopping with a clear message when no container
  runtime is installed.
- **FR-007**: The product workflow and core CI MUST run the end-to-end tests in the pinned
  container, fail on a missing or different baseline, and upload the expected, actual and
  difference images and the screenshots as an artefact.
- **FR-008**: The `Catalogue` job and lint MUST protect the state helper and the Playwright
  configuration; lint in `e2e/` MUST reject `test.skip`, `.only`, disabled or excluded axe rules
  and elements, any axe scan outside the helper, and `test.fixme` without a core issue link.
- **FR-009**: Stack `react` lint MUST reject gradient text, the bounce animation, a card nested in
  a card in one file, `transition-all` and the other deterministic anti-patterns adopted from
  Impeccable, each with a test that fails on a seeded violation in a feature and passes in the
  catalogue.
- **FR-010**: `af-code-review` and `af-pr` MUST record an override reason verbatim in the
  maintainer's language, and the `standards` checklist MUST treat it as a language exception.
- **FR-011**: `af-ui` MUST tell agents to keep every acceptance scenario state in an end-to-end
  test through the state helper and how baselines are updated.
- **FR-012**: ADR-0037 (proposed, superseding ADR-0015 on acceptance) and FR-24 (proposed) MUST
  record the decisions; `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, the stack sections and
  `docs/runbooks/` MUST describe axis `ui`, the baselines and how to update them, the protected
  files and the pins.

### Key Entities

- **File class `ui`**: the globs of a profile's UI files; selects axis `ui`.
- **State helper**: the one end-to-end function that settles a state, scans it with axe and
  compares its screenshot.
- **Baseline**: the approved screenshot of one state in one colour mode, rendered on Linux.
- **`ui` checklist**: the reviewer's rules: catalogue, UX and E rules, fit to the job, adopted
  patterns, guidelines, with severities.
- **Adopted pattern**: a community rule copied or adapted into core with its source, pin and
  licence.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the `af-code-review` evals, 100% of branches with a UI change get axis `ui` and
  0% of backend-only branches get it or a UI line.
- **SC-002**: In the evals, the `ui` reviewer finds each seeded blocking violation (a broken `UX-…`
  rule, a wrong block for the task, two primary actions, a missing state test) in at least 4 of 5
  cases, and reports no Vercel-only finding above P2.
- **SC-003**: Every state scanned by axe in the template is also compared with a baseline in both
  modes; a one-token change fails the comparison in core CI.
- **SC-004**: 100% of the seeded gate-weakening patterns (skip, only, disabled rule, excluded
  element, own scan, helper or configuration edit, unlinked `fixme`) fail lint or the `Catalogue`
  job.
- **SC-005**: Each anti-slop rule has a seeded violation that fails and zero findings in the
  catalogue and the reference application.
- **SC-006**: Repeated end-to-end runs in the container on unchanged code produce zero snapshot
  differences (3 runs in CI).
- **SC-007**: Every check in `AGENTS.md`, Init smoke and Template smoke pass; this feature's own
  review runs axis `ui`.

## Assumptions

- #63 merges into `develop` before implementation; its `UX.md` rule IDs, E1–E10 and the reference
  application are what the checklist and the baselines refer to.
- Developers and agents may lack a container runtime locally; CI is the gate and the baselines can
  be rendered by the documented command where one exists.
- The Playwright container image is pinned by tag and digest from a vault research note, matching
  the template's Playwright pin.
- Screenshot reading by the reviewer uses the agent's file reading (images), available in Claude
  Code; a tool without image input reviews code only and says so (F2.5).
- Out of scope: any Impeccable dependency (`detect`, `critique`), the Copilot target (F2.5),
  product sync of the catalogue and baselines (F2.3), Figma and motion skills (F2.2).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #61, #62, #63, PR #64 | issues and pull request, 2026-11-30 – 2026-12-01; `73a6547` | scope, foundation, catalogue v1 |
| FR-11, FR-13, FR-19, FR-20 | `docs/requirements/requirements.md` | init, stack `react`, review record, catalogue rule |
| ADR-0008, ADR-0010, ADR-0015, ADR-0017, ADR-0019, ADR-0023, ADR-0024, ADR-0029, ADR-0030, ADR-0031, ADR-0032 | `docs/adr/` | one skill set, layered checks, the UI set superseded, file classes, lean path, language exception, stack structure, agents, review axes, catalogue, visual foundation |
| Spec 063 (#63) | `specs/063-design-system-catalogue/`, merged in `26c6ec5` (PR #69) | `UX.md`, E1–E10 and their "Checked by" |
| Vault review "Krytyczna analiza Impeccable i alternatyw 2026-11-30" | research-agent, 2026-11-30 | Impeccable facts, alternatives |
| Vault review "Piny Vercel web-design-guidelines i Impeccable npm 2026-11-30" | research-agent, 2026-11-30 | Vercel and Impeccable pins |
| Vault review "Katalog komponentów UI, estetyka 2026 i Figma 2026-11-30" | research-agent, 2026-11-30 | E1–E10, review in the enforcement chain |
| Vault review "Piny 5c – kontener Playwright, wzorce Impeccable i Vercel 2026-12-01" | research-agent, 2026-12-01 | container pin, adopted patterns |
| Playwright container | `mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579`, 2026-11-13, Apache-2.0 | baseline rendering |
| https://github.com/vercel-labs/web-interface-guidelines | `434b7f91364665f2f733b310ec54809bf8f37937`, 2026-10-05, MIT | reviewer guidelines |
| https://github.com/pbakaus/impeccable | `skill-v4.12.0` = `e8bb44356318379e054dc61c46b1340060945d4f`, 2026-11-28, Apache-2.0 | adopted anti-patterns and rubric |
| Old #61 work | `specs/061-ui-quality/` on `feat/61-ui-quality` (not merged) | sandbox facts of `detect`, superseded plan |
