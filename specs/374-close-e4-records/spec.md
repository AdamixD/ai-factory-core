# Feature Specification: Close E4's records before the v0.3.0 release

**Feature Branch**: `chore/374-close-e4-records`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #374 (type Task, roadmap T-43). Every E4 item has merged (`develop` at d74f41a).
The coordinator's consistency check of 2026-12-08 found records out of step with the merged
work; the maintainer decided that this clean-up runs first and the release T-40 (#375) in its own
session after it.

## Clarifications

### Session 2026-12-08 (maintainer, cards in the session of #374)

- Q: ADR-0073 (registers and the roadmap merged by row ID)? → A: "Akceptuję (Recommended)".
- Q: ADR-0074 with NFR-12 and CR-013? → A: "Akceptuję, NFR-12 implemented (Recommended)".
- Q: ADR-0075 (deploy-ready backend)? → A: "Akceptuję (Recommended)".
- Q: The umbrella User Story #201, open without a row? → A: "Zamknąć z komentarzem
  (Recommended)".
- Q: FR-15, FR-17, FR-18, FR-22, FR-27, FR-28, FR-41 and FR-42, `accepted` with their
  implementation on `develop`? → A: "Wszystkie 8 implemented (Recommended)".
- Q: #371 R3-1 and R3-2, fixed here or moved to a new E7 item? → A: "Naprawić tutaj
  (Recommended)".
- Q: #332 R4-4, E7 an area epic in Next? → A: "Doprecyzować format (Recommended)": in core, an
  area epic the maintainer schedules before the next stage's epic stands first in Next with its
  known items and becomes Now's epic at the stage move; the roadmap keeps E7 where it is.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router names only the release (Priority: P1)

The maintainer or an agent asks the router what is left of KM3b.

**Why this priority**: the release T-40 starts from the router; a closed gate or a stale record
stops it or misleads it.

**Independent Test**: `python3 scripts/factory_status.py --json --root .` after the merge.

**Acceptance Scenarios**:

1. **Given** the roadmap, **When** it is read, **Then** every E4 item but T-40 is `done`, T-40 is
   `ready` after T-43, T-41 (#373) stands in E7 and T-42 (#295) in Later.
2. **Given** the repository after the merge, **When** the router runs, **Then** it lists no
   pending decision and no closed gate (#332 and #372 closed by this pull request).

### User Story 2 - The records hold the maintainer's decisions (Priority: P1)

**Why this priority**: an ADR, change request or requirement is `accepted` only on the
maintainer's instruction (`af-adr`, `af-requirements` step 6).

**Independent Test**: `check_doc_ids.py`.

**Acceptance Scenarios**:

1. **Given** the ADRs, **Then** ADR-0073, ADR-0074 and ADR-0075 are `accepted` with decision date
   2026-12-08 in their files and the index.
2. **Given** the register, **Then** CR-013 is `accepted`, NFR-12 and FR-15, FR-17, FR-18, FR-22,
   FR-27, FR-28, FR-41, FR-42 are `implemented`.

### User Story 3 - No deferred finding stays open (Priority: P1)

**Why this priority**: open deferred findings close the gate of a core stage move (ADR-0054,
ADR-0059).

**Independent Test**: the `fastapi` init smoke, stack smoke and golden run; the roadmap format
read against `docs/roadmap.md`.

**Acceptance Scenarios**:

1. **Given** the managed `fastapi` tests and image smoke, **Then** `free_port()`, `HINT` and the
   throwaway database exist once (#371 R3-1).
2. **Given** `.github/workflows/fastapi.yml` of a product, **Then** the system packages are
   installed by one command, `python3 scripts/system_packages.py install` (#371 R3-2).
3. **Given** `af-roadmap`, **Then** its core rule admits E7 in Next (#332 R4-4).
4. **Given** spec 304, **Then** this spec records that `check_upstreams.py` changed (#368 R4-1).

### Edge Cases

- Spec directories on the base are immutable (NFR-10), so #368 R4-1 is corrected here, in the
  plan of this spec, and not in `specs/304-service-to-service-auth/plan.md`.
- `install` runs nothing for an empty or missing list, so a product without system packages needs
  no `sudo` on the runner.
- FR-42 is `implemented` although its legacy mode is removed only by the release after
  formula-maker's migration (ADR-0068 point 11); that later change does not undo the status.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `docs/roadmap.md` MUST show `done` for T-36, US-32, T-29, T-30, US-26, T-37, T-25,
  T-39 and US-27 with the merging pull request in Notes, and rows T-43 (`done`, #374), T-40
  (`ready`, #375, After T-43), T-41 (#373, E7, After T-40) and T-42 (#295, Later).
- **FR-002**: ADR-0073, ADR-0074 and ADR-0075 MUST be `accepted` (file and index), CR-013
  `accepted`, NFR-12 and the eight FR rows `implemented`.
- **FR-003**: The managed `fastapi` files MUST hold `free_port()` once (`scripts/http_probe.py`) and
  the throwaway database with its `HINT` once (`tests/databases.py`, a new managed file).
- **FR-004**: `scripts/system_packages.py install` MUST validate the list and run `sudo apt-get
  update` and `install` for it, and the three jobs of `fastapi.yml` MUST call it.
- **FR-005**: `af-roadmap`'s core rule and its format reference MUST say where an area epic
  scheduled before the next stage's epic stands and what the stage move does with it.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `factory_sync --check`, the script and
  generator tests, the `react` and `fastapi` smokes and the `fastapi` golden run pass.
- **SC-002**: after the merge, `factory_status.py --json` names T-40 as the only remaining step.

## Assumptions

- No behaviour of a product changes except where its CI installs the system packages: same
  commands, run from the script.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #374 | issue, 2026-12-08 | scope |
| #332, #372 | issues, deferred review findings | R4-4; #368 R4-1, #371 R3-1, R3-2 |
| ADR-0073, ADR-0074, ADR-0075, ADR-0044, ADR-0054, ADR-0059 | `docs/adr/` | the decisions accepted; the roadmap and the gate |
| CR-013, NFR-12, NFR-10, FR-15, FR-17, FR-18, FR-22, FR-27, FR-28, FR-41, FR-42 | `docs/requirements/` | the rows whose status changes; immutable specs |
| #348, #353, #356, #357, #362, #363, #364, #365, #367, #368, #371 | merged pull requests | roadmap states and the evidence of `implemented` |
