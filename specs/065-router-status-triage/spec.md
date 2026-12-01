# Feature Specification: Router `af-factory`, `factory status` and bug triage

**Feature Branch**: `feat/65-router-status-triage`

**Created**: 2026-12-01

**Status**: Draft

**Input**: Issue #65, roadmap F1.4 PR 4: the router skill `af-factory` (FR-04)
with the deterministic command `factory status --json`, and the bug path (skill
`af-triage`, a short defect spec on the full path). Cites FR-04, FR-05, FR-14,
FR-19, NFR-06, NFR-08; ADR-0006, ADR-0019, ADR-0021, ADR-0025, ADR-0026,
ADR-0029, ADR-0030. Adds FR-21, FR-22, ADR-0033 and ADR-0034 (proposed).

## Clarifications

### Session 2026-11-30 (maintainer, scenario review before the feature)

- Q: What is the router? → A: A thin dispatcher with gates: it recognises the
  state of the repository and the kind of work, names the path and the next step,
  and refuses a step whose gate is closed, saying why. Specialised skills do the
  work. One skill that ran every step would load thousands of lines into every
  session and could not be evaluated.
- Q: Where does the state come from? → A: A deterministic command,
  `factory status --json`, not the language model; the same output feeds the
  dashboard (F2.4).
- Q: Core or products? → A: One router for both; the differences come from the
  profile (core has no product stages and no source materials).
- Q: How are bugs handled? → A: Triage first: is a requirement violated? If not,
  the bug is a missing or changed requirement and takes the change request path;
  if yes, it is a defect and takes the full path with a short defect spec whose
  regression test is written first and fails before the fix. NFR-08 does not
  change. A new ADR replaces ADR-0006's sentence that `fix/` takes the lean path.

### Session 2026-12-01 (maintainer, feature grilling before specify)

- Q: Where does `factory status` live? → A: In `scripts/factory_status.py`,
  standard library only, copied into products as a managed file like the CI
  checks, and run as `python3 scripts/factory_status.py --json`. It reuses the
  roadmap parser of `check_roadmap.py`. A command in `generator/` was rejected:
  products do not contain the generator.
- Q: Does the script or the skill decide the next step? → A: The script reports
  facts and computes the current feature's step, the next command and the gate
  flags deterministically; the skill classifies the request (feature, bug, change
  request, spike, …) and judges gates that need judgement. The dashboard gets the
  same result.
- Q: Does the command query GitHub? → A: Optionally. With `gh` available and
  authenticated it reports the current branch's pull request, its checks and the
  open pull requests; otherwise it reports GitHub as unavailable with a reason.
  `--offline` skips the network. A missing `gh` is not an error.
- Q: Where does bug triage live? → A: In a separate skill `af-triage` (every
  repository, own evals). It reproduces the bug, decides between a defect and a
  missing requirement, and hands over a grounded input to `/speckit-specify`.
  A reference inside the router was rejected: the router would start doing work.
- Q: What form does the short defect spec take? → A: The standard spec template
  (Spec Kit 1.4.5 resolves one `spec-template`, so a per-type variant would need
  a new command). `af-triage` maps the reproduction onto a user scenario, the
  violated FR onto a requirement and the regression test onto a success
  criterion; the first task is the failing regression test. No preset change.
- Q: How are the requirements recorded? → A: FR-04 is unchanged; new rows FR-21
  (bug triage and the defect path) and FR-22 (`factory status --json`), both
  `proposed`.
- Q: How many ADRs? → A: Two, both `proposed`: ADR-0033 (router as a thin
  dispatcher with state from `factory status`) and ADR-0034 (bug triage and the
  defect path; replaces ADR-0006's sentence that `fix/` is lean, the rest of
  ADR-0006 stands).
- Q: Does core's `AGENTS.md` also start sessions with the router? → A: Yes, like
  the product template: every session starts with `af-factory`.

### Session 2026-12-01 (maintainer, after review round 1)

- Q: Who holds the gate "no pull request without a review covering HEAD" when the
  developer asks for a pull request directly (finding R1-2)? → A: Either the
  router (it refuses and names `af-code-review`) or `af-pr`, whose own review gate
  (FR-19) runs `af-code-review` first and stops on blocking findings. One request
  from the developer is enough; acceptance scenario 3 of User Story 1 says so.
- Q: What decides the lean path (finding R1-1)? → A: The changed paths, as in CI
  `Spec artefacts` (ADR-0019): lean when every path the branch changes is under
  `docs/`; a `docs/` branch without changes yet is lean. The branch type never
  selects the path.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask "what next" and get the stage and the next step (Priority: P1)

A developer or product owner opens a session in a product or in core and asks
what to do next. The router reads the repository state from `factory status`,
names the stage (product) or the work in progress (core), the current feature's
step and the next command or skill, and explains closed gates.

**Why this priority**: FR-04 is the reason for the feature; F1.11 runs a
multi-session product proof of concept led by the router.

**Independent Test**: In fixture products at stages P0b and P1 and in core on a
feature branch, ask "what next" and compare the named stage, step and next
command with the evidence in the repository.

**Acceptance Scenarios**:

1. **Given** a product whose `docs/roadmap.md` says `Current: P1` with a `ready`
   item, **When** the developer on `develop` asks what is next, **Then** the router
   names stage P1, the first `ready` item and `af-grilling` (feature level) for it.
2. **Given** a feature branch whose spec directory has `spec.md` and `plan.md` but
   no `tasks.md`, **When** the developer asks, **Then** the router names the step
   `tasks` and the next command `/speckit-tasks`.
3. **Given** every task in `tasks.md` is checked and `review.md` has no round for
   HEAD, **When** the developer asks to open a pull request, **Then** no pull
   request is opened before a review round covers HEAD: the router refuses with
   the reason and names `af-code-review`, or `af-pr` runs `af-code-review` first as
   its own gate and stops on open P0 or P1 findings.
4. **Given** files in `docs/sources/incoming/`, **When** the developer asks to
   start new work, **Then** the router names `af-intake` first.
5. **Given** core on `develop` with no feature branch, **When** the maintainer
   asks what is next, **Then** the router says there is no feature in progress and
   names the open issues (when GitHub is available) and `af-grilling` for the
   chosen one.

---

### User Story 2 - Read the repository state as data (Priority: P1)

The router, the dashboard (F2.4) and a person in a terminal run one command that
prints the repository state as JSON: profile, product stage, branch, issue,
feature directory and its artefacts, the step and the next command, review state,
gate flags and, when available, GitHub data.

**Why this priority**: The router's answers are only as reliable as this state;
a deterministic command makes them testable and shared with the dashboard.

**Independent Test**: Run the command with `--offline` on temporary repositories
in known states and compare the JSON with the expected values; run it twice and
compare the outputs.

**Acceptance Scenarios**:

1. **Given** the same repository state, **When** the command runs twice offline,
   **Then** both outputs are identical.
2. **Given** a repository without `gh` or with `--offline`, **When** the command
   runs, **Then** it succeeds and reports GitHub as unavailable with a reason.
3. **Given** a product without `docs/roadmap.md`, **When** the command runs,
   **Then** the stage is reported as unknown with the reason, and the next step
   follows from the evidence (no registered source → `af-intake`; no accepted FR →
   `af-grilling` at product level; otherwise `af-roadmap`).
4. **Given** an invalid roadmap, **When** the command runs, **Then** it still
   succeeds and reports the roadmap errors as a gate.
5. **Given** a product made by `factory init`, **When** the developer runs the
   command, **Then** it is present as a managed file and works with the standard
   library only.

---

### User Story 3 - Triage a bug report (Priority: P2)

A developer reports that something does not work. `af-triage` reproduces the
behaviour, finds the requirement it should satisfy and decides: a violated FR is
a defect (full path, branch `fix/` or `hotfix/` for a defect on `main`, a short
defect spec, the regression test first); no FR covering the behaviour means a
missing or changed requirement (change request path); a report that cannot be
reproduced goes back for information.

**Why this priority**: Without a bug path, a one-line fix either bypasses the
process or carries a ceremonial spec; F1.11 will hit bugs.

**Independent Test**: In a fixture product, report a bug that violates an FR, a
bug that no FR covers and a report that cannot be reproduced; check the
classification and the hand-over.

**Acceptance Scenarios**:

1. **Given** behaviour that contradicts an accepted FR, **When** the developer
   reports it, **Then** `af-triage` names the FR, records the reproduction, and
   hands over a grounded input for `/speckit-specify` with type `fix` whose
   success criterion is a regression test that fails before the fix.
2. **Given** behaviour that no FR covers, **When** the developer reports it,
   **Then** `af-triage` names it a requirements change and routes it to
   `af-grilling` (product level) and `af-requirements`, without a `fix/` branch.
3. **Given** a report that cannot be reproduced, **When** triage runs, **Then** it
   stops and asks for the missing information without creating a branch.
4. **Given** a defect present on `main`, **When** the maintainer says it must be
   fixed in production, **Then** the hand-over names a `hotfix/` branch from `main`
   and the two pull requests of ADR-0006.

---

### User Story 4 - Record the decisions and start sessions with the router (Priority: P3)

The maintainer finds the router and the bug path in the requirements register,
the ADRs and core's `AGENTS.md`, and products made by `factory init` receive the
status command.

**Why this priority**: The process is documented and distributed, but the
behaviour of stories 1–3 does not depend on it.

**Independent Test**: Read the register, the ADR index and `AGENTS.md`; run
`factory init` and find the command in the product.

**Acceptance Scenarios**:

1. **Given** the merged change, **When** the maintainer reads the register,
   **Then** FR-21 and FR-22 exist as `proposed`, and ADR-0033 and ADR-0034 exist
   as `proposed` in the index; ADR-0034 states which sentence of ADR-0006 it
   replaces.
2. **Given** core's `AGENTS.md`, **When** a session starts, **Then** it tells the
   agent to start with `af-factory`.

### Edge Cases

- Detached HEAD or a branch outside `<type>/<issue>-<slug>`: no feature; the step
  says so and the next step is to create a work branch.
- A feature branch whose spec directory is missing: the step is `specify`.
- A spec directory that exists on the base (an old feature) and a branch that
  adds none: the new directory is the one the branch adds, never an old one.
- A branch that changes only `docs/` (lean path, whatever its type): no spec
  directory is expected; the next step is `af-pr`. A `docs/` branch that changes
  other paths takes the full path, and a gate says so before the pull request.
- A `spike/` branch: never merged; the next step records the outcome with
  `af-adr` or `af-requirements`.
- `tasks.md` with no checked task: the next commands are `/speckit-analyze`, then
  `/speckit-implement`; with some checked: `/speckit-implement` and the progress.
- Clarify and analyze leave no file: the command names them as the expected next
  command after `spec.md` and before implementation; it cannot prove they ran.
- `gh` installed but not authenticated, or the network fails: GitHub is reported
  unavailable with the reason; the rest of the state is unchanged.
- Uncommitted changes: reported as a count; they never change the path (lean or
  full), which follows the branch's commits as CI does. Spec artefacts and task
  checkboxes are read from the working tree, so the step follows files just written.
- Core (`kind: core`): no stage, no source materials, no roadmap gate.
- A bug report that is really a feature request: triage routes it to the change
  request path.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The repository MUST provide one command that prints its state as a
  JSON document with a schema version, using only the language's standard
  library, in core and in products (FR-22).
- **FR-002**: The state MUST include the profile (kind, user interface, stacks),
  the product stage from `docs/roadmap.md` (or unknown with a reason), the
  current branch, its type and issue, the feature directory the branch adds and
  which of `spec.md`, `plan.md`, `tasks.md` and `review.md` exist, the task
  progress, whether a review round covers HEAD and whether it has open P0 or P1
  findings, and the number of uncommitted changes.
- **FR-003**: The state MUST include the current step and the next command or
  skill, computed by fixed rules from the facts in FR-002, for the full path,
  the lean path (decided by the changed paths, ADR-0019), spikes and work without
  a branch.
- **FR-004**: The state MUST include gate flags with a reason each:
  unprocessed files in `docs/sources/incoming/` (hidden files such as
  `.DS_Store` do not count); roadmap errors; roadmap items needing clarification
  whose decision stage has been reached; a feature branch whose issue is not in
  the roadmap, or a feature branch in a product without a roadmap (products); a `docs/` branch whose commits change paths outside
  `docs/` and `specs/` without a new spec directory; commits that change a spec
  directory on the base or a file directly under `specs/` (both fail CI `Spec
  artefacts`); a base branch, or a merge base with it, that is not available
  locally (then the path, the feature and its review are reported as unknown);
  a pull request without a review round covering HEAD or with open P0 or P1
  findings; and failing checks of the open pull request.
- **FR-005**: With GitHub available, the state MUST include the current branch's
  pull request (number, state, check summary) and the number of open pull
  requests; without it, or with `--offline`, it MUST report GitHub as
  unavailable with a reason and still succeed.
- **FR-006**: The command MUST be deterministic: the same repository state and
  the same GitHub answers give byte-identical output.
- **FR-007**: `factory init` MUST copy the command into products as a managed
  file.
- **FR-008**: The skill `af-factory` MUST run the command, classify the request
  (new material, product idea, requirements change, feature, bug, hotfix, spike,
  chore or refactor, documentation, acceptance or derivation, release) and name
  the path, the current stage or step and the next command or skill (FR-04).
- **FR-009**: The router MUST refuse a step whose gate is closed and say why:
  `/speckit-specify` while grilling decisions are open or roadmap items due for
  clarification block the item; a pull request before a review round covers
  HEAD; a product feature outside the roadmap (first `af-roadmap`); new work
  while `docs/sources/incoming/` holds files.
- **FR-010**: The router MUST NOT do the work of the skills it names; it reads
  state and hands over.
- **FR-011**: The skill `af-triage` MUST reproduce a reported bug (or stop and
  ask for information when it cannot) and classify it as a defect (an FR is
  violated) or a requirements change (no FR covers the behaviour, or the FR
  itself is wrong) (FR-21).
- **FR-012**: For a defect, `af-triage` MUST hand over a grounded input for
  `/speckit-specify` with type `fix` (or `hotfix` for a defect fixed on `main`)
  that maps the reproduction onto a user scenario, the violated FR onto a
  requirement and a regression test onto a success criterion, and states that
  the first task writes the regression test and sees it fail.
- **FR-013**: For a requirements change, `af-triage` MUST route to `af-grilling`
  at product level and `af-requirements` (and `af-roadmap` in a product) without
  creating a `fix/` branch.
- **FR-014**: Both skills MUST be selected for every repository and pass the
  Agent Skills validation; each MUST have evals in Polish and English.
- **FR-015**: The requirements register MUST gain FR-21 and FR-22, the ADR index
  ADR-0033 and ADR-0034, all `proposed`; ADR-0034 MUST name the sentence of
  ADR-0006 it replaces.
- **FR-016**: Core's `AGENTS.md` MUST tell agents to start every session with
  `af-factory`; `docs/` MUST describe the command, its schema and the skills.

### Key Entities

- **Repository state**: the JSON document of one run: schema version, profile,
  stage, branch, feature, step, next, gates, GitHub, uncommitted changes.
- **Feature**: the work of one branch `<type>/<issue>-<slug>`: its issue, its
  spec directory and the artefacts present.
- **Step**: the position of a feature on its path (`specify`, `clarify-plan`,
  `tasks`, `analyze-implement`, `implement`, `review`, `pr`, `ci`, `merge`, `done`,
  plus `lean`, `spike`, `sync`, `no-base` and `no-feature`).
- **Gate**: a named condition that blocks a step, with its reason.
- **Defect**: a bug that violates an FR: reproduction, expected behaviour (the
  FR), cause, regression test.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For every fixture state in the tests (at least ten: product
  without roadmap, P0b, P1, feature steps from specify to merge, lean, spike,
  core), the command reports the expected step and next command.
- **SC-002**: Two runs on the same state give identical output in every test.
- **SC-003**: The router evals (Polish and English) name the expected stage,
  step and next skill in every case and refuse every closed gate in the evals.
- **SC-004**: The triage evals classify a violated FR as a defect, an uncovered
  behaviour as a requirements change and an unreproducible report as needing
  information, each in every run recorded.
- **SC-005**: A product made by `factory init` runs the command with only the
  standard library and reports its stage (Init smoke).
- **SC-006**: Every check in `AGENTS.md`, Init smoke and Template smoke pass.

## Assumptions

- The command is invoked from the repository root (or given the root as an
  argument) with `git` available; it never writes files.
- Spec Kit's clarify and analyze leave no file, so the command names them as the
  next expected command but cannot prove they ran (ADR-0019 leaves that to
  review).
- Command names are given tool-neutrally (skill names such as `speckit-plan`);
  the skill shows them as the agent's invocation. Copilot names come with F2.5.
- Flagging open hotfixes and the dashboard itself are out of scope (F2.4).
- The defect path uses the existing spec template; no preset changes.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #65 | issue body, 2026-12-01 | scope and decisions |
| FR-04 | `docs/requirements/requirements.md` | router behaviour |
| FR-14 | register; `skills/af-roadmap/references/roadmap-format.md` | stage and items read from the roadmap |
| FR-19 | register; ADR-0030 | review record and gate |
| NFR-08 | register; ADR-0019 | full and lean path, unchanged |
| ADR-0006 | `docs/adr/ADR-0006-branching-and-feature-numbering.md` | branch types; sentence replaced by ADR-0034 |
| ADR-0021 | `docs/adr/ADR-0021-core-to-product-sync-pushed-from-core-tags.md` | one distribution channel; managed files |
| ADR-0025 | `docs/adr/ADR-0025-product-stages-roadmap-prototype-acceptance-and-derivation.md` | product stages P0a–P5 |
| ADR-0026 | `docs/adr/ADR-0026-skills-selected-per-repository-profile.md` | skill selection per profile |
| design vault review "Scenariusz od pomysłu do prototypu i modelu danych 2026-11-30" | 2026-11-30, section "Router `af-factory` – zakres (wersja 3)" | router scope, state, paths, gates, bug gap |
