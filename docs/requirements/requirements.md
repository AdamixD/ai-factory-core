# Requirements register – ai-factory-core

Single register of functional (FR) and non-functional (NFR) requirements.

Rules (ADR-0007):
- IDs are never reused. A changed requirement gets a new row; the old row becomes `deprecated (→ FR-NN)`.
- New rows are appended at the end of their table.
- Acceptance criteria use EARS (`WHEN … THE SYSTEM SHALL …`, `IF … THEN …`, `WHILE …`).
- Status flow: `proposed → accepted → implemented → verified`, or `deprecated (→ ID)`.
- MoSCoW: Must, Should, Could, Won't. Phase: roadmap phase (`docs/roadmap.md`).
- Changes after the baseline are change requests `CR-NNN` in `changes.md`; Source cites them.
- CI (`scripts/ci/check_doc_ids.py`) rejects duplicate IDs.

## Functional requirements

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| FR-01 | `factory init` creates a product repository for a selected stack | Must | F1 | WHEN a developer runs init with stack X THE SYSTEM SHALL produce a repository that passes CI for X | vault hub 2026-11-28 | deprecated (→ FR-11) |
| FR-02 | Spec Kit bundle per stack (base preset + stack preset + `ai-factory` extension) | Must | F1 | WHEN a bundle is installed THE SYSTEM SHALL resolve all templates from core presets | vault hub 2026-11-28 | proposed |
| FR-03 | Instruction generator: `AGENTS.md`, `CLAUDE.md`, `.github/skills`, `.claude/skills`, rules and instructions | Must | F1 | WHEN `factory sync` runs THE SYSTEM SHALL produce identical skill sets for Claude Code and GitHub Copilot, validated in CI | vault hub 2026-11-28 | proposed |
| FR-04 | `factory` router: feature state and next step | Must | F1 | WHEN a developer asks "what next" THE SYSTEM SHALL name the current stage and the next command | vault hub 2026-11-28 | proposed |
| FR-05 | Grilling before specify (skill + hook) | Must | F1 | WHEN the input has open decisions THE SYSTEM SHALL ask rounds of questions with recommendations before the spec is written | vault hub 2026-11-28 | proposed |
| FR-06 | Requirements register and ADRs in the control-plane format, with validation | Must | F1 | IF a spec cites an unknown FR ID THEN THE SYSTEM SHALL fail analyze | vault hub 2026-11-28 | proposed |
| FR-07 | Sync from core to products through pull requests | Should | F2 | WHEN a standard changes in a core release THE SYSTEM SHALL open a sync pull request in every product repository | vault hub 2026-11-28 | proposed |
| FR-08 | Work status dashboard (CI → Pages and local mode) | Should | F2 | WHILE features are in progress THE SYSTEM SHALL show stage, owner and pull request per feature | vault hub 2026-11-28 | proposed |
| FR-09 | Knowledge graph per repository (graphify + Mermaid with IDs) | Should | F2 | WHEN `main` changes THE SYSTEM SHALL publish an updated graph | vault hub 2026-11-28 | proposed |
| FR-10 | Persisting chat context (decision log / handoff in the repository) | Must | F1 | WHEN a session ends THE SYSTEM SHALL persist decisions as ADRs, clarifications or a handoff | vault hub 2026-11-28 | proposed |
| FR-11 | `factory init` creates a product repository from the common layer and zero or more stacks, each in its own directory | Must | F1 | WHEN a developer runs init with a product name, `ui` and stacks THE SYSTEM SHALL produce a repository with the common layer at the root, each stack in its directory, the generated agent files and Spec Kit at core's pin that passes its own CI checks; IF two layers produce the same path or the target is not empty THEN THE SYSTEM SHALL refuse without writing | issue #33; ADR-0022 | proposed |
| FR-12 | Source materials are archived as versioned evidence with intake and an integrity check | Must | F1 | WHEN a source material is handed over THE SYSTEM SHALL archive the original byte for byte with its SHA-256, language and status and a readable `content.md` in the original's language; IF a registered hash differs, a file is unregistered, a cited `SRC-NN@vN` does not exist or a file exceeds 25 MB THEN THE SYSTEM SHALL fail the `Sources` check | issue #33; ADR-0023 | proposed |
| FR-13 | Stack `react`: a web user interface in `web/` that runs on mocks and enforces the structure conventions | Must | F1 | WHEN `factory init` runs with stack `react` and `--ui web` THE SYSTEM SHALL produce a `web/` app that installs from its lockfile and passes lint (import boundaries, design tokens from the organisation `DESIGN.md`, licences), typecheck, unit tests, build and end-to-end tests with an axe scan; IF the template breaks any of them THEN THE SYSTEM SHALL fail the core `Template smoke` check | issue #37; ADR-0024 | proposed |
| FR-14 | Product development plan `docs/roadmap.md`: stage, gate and rolling-wave items, written by `af-roadmap` and checked in CI | Must | F1 | WHEN a product's requirements are settled THE SYSTEM SHALL keep a roadmap with the current stage, items with FR, `after:` and states that cover every requirement not deprecated, and SHALL create issues only for `ready` items after the maintainer's approval | issue #41; ADR-0025 | proposed |
| FR-15 | Prototype on mocks and its acceptance record with the commit shown and the source versions (`af-prototype`) | Must | F1 | WHEN the product owner reviews the prototype THE SYSTEM SHALL record in `docs/ux/acceptance/prototype-vN.md` the commit shown, the outcome per user story and the `SRC-NN@vN` version of every source its requirements cite, and SHALL tag that commit `prototype-vN` | issue #41; ADR-0023, ADR-0025 | proposed |
| FR-16 | Derivation of the logical data model and the first API contract 0.x (`af-derive-model`) | Must | F1 | WHEN a product reaches stage P3 THE SYSTEM SHALL derive `docs/data-model.md` and a valid OpenAPI 3.1 `contracts/openapi.yaml` 0.x whose entities and schemas trace to the glossary, requirements, prototype schemas or sources | issue #41; ADR-0024, ADR-0025 | proposed |
| FR-18 | Change requests to requirements after the baseline are recorded in `docs/requirements/changes.md` with `CR-NNN` IDs, written by `af-requirements` with their impact, and their references checked in CI | Must | F1 | WHEN a requirement is added, changed or withdrawn after the baseline THE SYSTEM SHALL record a change request `CR-NNN` with its type, requirements, origin, impact and status, and CI SHALL reject a duplicate CR ID, a cited CR without a row, or a CR naming an unknown requirement | issue #46; ADR-0028 | proposed |

## Non-functional requirements

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| NFR-01 | Spec Kit is pinned exactly and drift is detected | Must | F1 | WHEN a pull request changes files installed by Spec Kit without changing the pin THE SYSTEM SHALL fail CI | ADR-0005 | implemented |
| NFR-02 | Document IDs are unique | Must | F1 | IF two requirements or two ADRs share an ID THEN THE SYSTEM SHALL fail CI | ADR-0007 | implemented |
| NFR-03 | Merges into `develop` and `main` go only through the merge train | Must | F1 | WHEN a pull request is merged THE SYSTEM SHALL have passed CI on a head that contains the then-current base tip; IF the head lacks the base tip when CI runs THEN THE SYSTEM SHALL fail the `Base is current` check | ADR-0002 | implemented |
| NFR-04 | No direct pushes to `main` and `develop` | Must | F1 | IF a push updates or deletes `main` or `develop` from a clone with the hooks enabled or from Claude Code THEN THE SYSTEM SHALL reject it | ADR-0002 | implemented |
| NFR-05 | Parallel pull requests that append to the requirements register or the ADR index merge without manual conflict resolution | Must | F1 | WHEN two pull requests from the same base add different requirement IDs or ADRs THE SYSTEM SHALL update the second through the merge train without a conflict; IF they add the same ID THEN THE SYSTEM SHALL fail the `Document IDs` check on the updated head | ADR-0003 | implemented |
| NFR-06 | Work branches and spec directories carry the GitHub issue number | Must | F1 | WHEN a feature is started for issue N with type T THE SYSTEM SHALL create the branch `T/N-<slug>` from `develop` (`hotfix`: `main`) and the spec directory `specs/<N, 3 digits>-<slug>`; IF the type is unknown, the issue number is invalid, or the branch or a spec directory for N exists THEN THE SYSTEM SHALL refuse | ADR-0004 | implemented |
| NFR-07 | Pull request titles and commit subjects follow Conventional Commits with the GitHub issue number | Must | F1 | IF a pull request's title or the subject of one of its non-merge commits is not `<type>[(scope)][!]: #<issue> <description>` THEN THE SYSTEM SHALL fail the `Commit messages` check | constitution VIII; ADR-0006; ADR-0018 | implemented |
| NFR-08 | Changes outside `docs/` carry the full Spec Kit artefacts | Must | F1 | IF a pull request into `develop` changes a path outside `docs/` and `specs/` without adding exactly one new spec directory with `spec.md`, `plan.md` and `tasks.md`, or changes a spec directory that exists on the base, THEN THE SYSTEM SHALL fail the `Spec artefacts` check | constitution I; ADR-0019 | implemented |
| NFR-09 | `contracts/openapi.yaml` is a product's only API canon | Must | F1 | IF a product pull request changes an OpenAPI draft under `specs/<feature>/contracts/` without changing `contracts/openapi.yaml`, adds an OpenAPI document elsewhere, or leaves the canon invalid or with a remote `$ref`, THEN THE SYSTEM SHALL fail the `Contract` check | issue #41; ADR-0024 | proposed |
