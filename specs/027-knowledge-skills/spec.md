# Feature Specification: Core knowledge skills

**Feature Branch**: `feat/27-knowledge-skills`

**Created**: 2026-11-29

**Status**: Implemented

**Input**: Issue #27, roadmap F1.4 (pull request 2 of 4). Four tool-neutral skills
that turn the decisions of a conversation into durable knowledge: `af-grilling`
(FR-05, ADR-0012), `af-requirements` and `af-adr` (FR-06, ADR-0007) and
`af-handoff` (FR-10). Written once in `skills/` (ADR-0008, prefix `af-` ADR-0013),
validated with `skills-ref`, copied to `.claude/skills/af-*`.

## Clarifications

### Session 2026-11-29 (maintainer, feature grilling)

- Q: Where does a session handoff live – is it archived in the repository? → A: No.
  A handoff is transient state; durable decisions already have homes (ADR,
  requirements register, spec Clarifications, `tasks.md`, pull request
  description). `af-handoff` first checks that every decision of the session
  reached its home, then writes a short handoff outside the repository (the OS
  temporary directory) that only points to artefacts.
- Q: Is domain modelling (glossary, domain model) its own skill? → A: No, it is
  part of `af-grilling`, as a reference file loaded only for product- or
  epic-level grilling (ADR-0012). Revisit if the pilot shows terminology work
  outside grilling.
- Q: How does `af-requirements` change an existing requirement? → A: A change of
  meaning deprecates the old row (`deprecated (→ FR-NN)`) and appends a new one;
  only the status and wording fixes that keep the meaning are edited in place
  (ADR-0007). Adding or changing a requirement requires grilling first (ADR-0019).
- Q: Where is the MIT licence of skills adapted from mattpocock/skills kept? → A:
  In the `license` field and a `LICENSE.txt` with the notice in each adapted skill
  directory, so the notice travels with every copy.
- Q: How is a spec kept grounded in the register, the ADRs and `docs/`? → A: Three
  layers. This feature: feature-level grilling reads the relevant rows, ADRs and
  `docs/` and hands specify a grounded input. A later pull request: a CI check
  that cited IDs exist and are not deprecated (FR-06). F1.6: a "Sources" section
  in the spec template (preset). Hooks are not used for this.

### Session 2026-11-29 (clarify)

- Q: Who may change a requirement's status? → A: The agent sets
  `accepted → implemented` in the pull request that implements the requirement
  (its spec cites the ID). `proposed → accepted`, `verified` and `deprecated`
  change only on the maintainer's explicit instruction.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Feature grilling produces a grounded input for specify (Priority: P1)

A developer starts a feature for an issue. Before `/speckit-specify`, the agent
loads `af-grilling`, reads the register rows, ADRs and `docs/` that the issue
touches, and asks each open decision as its own question with a recommended
answer first. The result is an input for specify: the cited IDs, the decisions as
question/answer pairs ready for the spec's Clarifications, and what is out of
scope.

**Why this priority**: FR-05 and the grounding layer of specify; every later
step builds on this input.

**Independent Test**: Load the skill on an issue with two open decisions; the
agent cites existing IDs only, asks two separate questions with recommendations,
and does not write the spec before all are answered.

**Acceptance Scenarios**:

1. **Given** an issue with open decisions, **When** the agent runs feature-level
   grilling, **Then** each decision is asked separately with the recommended
   option first, and facts the agent can look up are not asked.
2. **Given** all decisions are answered, **When** grilling ends, **Then** the
   agent presents the grounded input (cited FR/NFR/ADR IDs, Q/A pairs, out of
   scope) and specify records the Q/A pairs under Clarifications.
3. **Given** a decision that is architecturally significant, **When** it is
   settled, **Then** the agent proposes an ADR through `af-adr`.

---

### User Story 2 - Requirements change without losing history (Priority: P1)

After a product or epic grilling, a maintainer asks the agent to record new
requirements, change one and withdraw another. The agent loads
`af-requirements`.

**Why this priority**: FR-06; the register is the source specs cite.

**Independent Test**: Ask for one new, one changed and one withdrawn requirement
on a copy of the register; the result passes `scripts/ci/check_doc_ids.py`, and
the changed requirement keeps its old row as `deprecated (→ new ID)`.

**Acceptance Scenarios**:

1. **Given** a new requirement, **When** it is recorded, **Then** it gets the next
   free ID on the current `develop`, is appended at the end of its table, has an
   EARS acceptance criterion, a source and status `proposed`.
2. **Given** a change of meaning, **When** it is recorded, **Then** the old row
   becomes `deprecated (→ FR-NN)` and a new row is appended; IDs are never reused.
3. **Given** no grilling has happened for an added or changed requirement,
   **When** the agent is asked to record it, **Then** it runs grilling first.
4. **Given** a change only to `docs/`, **When** the pull request is prepared,
   **Then** the agent names the lean path (ADR-0019).
5. **Given** a pull request that implements FR-NN, **When** it is prepared,
   **Then** the agent sets FR-NN to `implemented`; **Given** no explicit
   instruction, **Then** it never sets `accepted`, `verified` or `deprecated`.

---

### User Story 3 - Decisions become ADRs in the control-plane format (Priority: P1)

A decision is reached in a conversation. The agent loads `af-adr` and writes a
MADR 4.0 record with status `proposed`, the next free number and a new index row.

**Why this priority**: FR-06; ADRs are the durable form of decisions.

**Independent Test**: Ask for a new ADR and for one that supersedes an existing
ADR; both pass `scripts/ci/check_doc_ids.py`, and no status was changed by the
agent.

**Acceptance Scenarios**:

1. **Given** a decision, **When** the ADR is written, **Then** the file is
   `docs/adr/ADR-NNNN-<kebab-title>.md` with the frontmatter `status: proposed`,
   `date`, `decision-date` (empty), `deciders`, `supersedes`, `superseded-by`, and
   the index row is appended.
2. **Given** a new decision replaces an old one, **When** it is written, **Then**
   it names the old ADR in `supersedes`, and the old ADR's status and
   `superseded-by` change only after the maintainer accepts the new one.
3. **Given** the maintainer explicitly accepts or rejects an ADR, **When** the
   agent records it, **Then** it changes the status and `decision-date` and the
   index row; without such an instruction it never changes a status.
4. **Given** the maintainer hesitates between options, **When** the ADR is
   requested, **Then** the agent grills first.

---

### User Story 4 - A session ends without losing decisions (Priority: P2)

At the end of a long session, the developer asks for a handoff. The agent loads
`af-handoff`, lists every decision of the session with where it is recorded, records
the missing ones (through `af-adr`, `af-requirements`, the spec's Clarifications or
`tasks.md`), and writes a short handoff to the OS temporary directory.

**Why this priority**: FR-10; matters only once the other skills exist.

**Independent Test**: In a session with one unrecorded decision, ask for a
handoff; the decision is recorded first, and the handoff file is outside the
repository and points to artefacts instead of repeating them.

**Acceptance Scenarios**:

1. **Given** an unrecorded decision, **When** the handoff is requested, **Then**
   the agent records it, or asks the maintainer where it belongs, before writing
   the handoff.
2. **Given** all decisions are recorded, **When** the handoff is written, **Then**
   it is outside the working tree, names the next step, open questions and the
   artefacts by path or URL, redacts secrets, and lists the skills the next
   session should load.

---

### User Story 5 - Product- or epic-level grilling maintains the glossary (Priority: P3)

During a product or epic grilling, the agent challenges vague or conflicting
terms against `docs/GLOSSARY.md` and updates the glossary and
`docs/domain-model.md` as terms are resolved.

**Why this priority**: ADR-0012 product level; less frequent than feature work.

**Independent Test**: Grill a product idea that uses a term defined differently
in the glossary; the agent points out the conflict and updates the glossary
after the answer.

**Acceptance Scenarios**:

1. **Given** a term that conflicts with the glossary, **When** it is used, **Then**
   the agent names the conflict and asks which meaning is meant.
2. **Given** a resolved term, **When** it is settled, **Then** the glossary row is
   written right away, without implementation details.

### Edge Cases

- Two pull requests add a requirement or ADR at the same time: both use the next
  free ID on their base; the merge train and `Document IDs` resolve or reject the
  collision (NFR-05). The skills say to re-check the next free ID on the current
  `develop`.
- A product repository without `docs/GLOSSARY.md` or `docs/domain-model.md`: the
  file is created when the first term is resolved.
- The OS temporary directory is unknown: the handoff falls back to `/tmp`
  (`%TEMP%` on Windows); never inside the repository.
- A requested change touches a closed spec directory (immutable, NFR-08): the
  decision goes to `docs/` (ADR, register), never into the old spec.
- The tool has no structured question interface: questions are asked as numbered
  text, one per decision, the recommendation first.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST provide the skills `af-grilling`, `af-requirements`,
  `af-adr` and `af-handoff` in `skills/<name>/SKILL.md`, each valid under
  `skills-ref` 0.1.1 with frontmatter limited to `name`, `description`,
  `license`, `compatibility`, `metadata`, `allowed-tools` (ADR-0008).
- **FR-002**: The skills MUST be tool-neutral: no tool-specific tool names, paths
  outside the repository's documented layout, or invocation syntax (ADR-0008).
- **FR-003**: Each description MUST say what the skill does and when to use it, so
  the agent can select it without a user command, and MUST stay within 300
  characters.
- **FR-004**: `af-grilling` MUST implement the two levels of ADR-0012: the feature
  level, which grounds the input in the register, ADRs and `docs/` and ends with
  the grounded input for specify; and the product or epic level, which also loads a
  reference file for the glossary and domain model.
- **FR-005**: `af-requirements` MUST implement add, change (deprecate and append)
  and status or wording edits as in ADR-0007, require grilling before adding or
  changing, and name the lean path when only `docs/` changes. It MUST set
  `implemented` only in the implementing pull request and `accepted`, `verified`
  or `deprecated` only on the maintainer's explicit instruction.
- **FR-006**: `af-adr` MUST write new ADRs as `proposed` with the next free
  number and an index row, handle supersession, and change a status only on the
  maintainer's explicit instruction (constitution, ADR-0007).
- **FR-007**: `af-handoff` MUST check that every decision of the session has a
  durable home before writing the handoff, and MUST write the handoff outside
  the repository.
- **FR-008**: Skills adapted from mattpocock/skills MUST carry `license` and a
  `LICENSE.txt` with the MIT notice, and record the upstream commit in `metadata`.
- **FR-009**: Each skill MUST have an identical copy in `.claude/skills/<name>/`
  (CI `Skill copies`); `docs/structure.md` and `docs/tech.md` MUST list the new
  skills, `docs/GLOSSARY.md` MUST define grounded input and handoff, and the
  process rule in `AGENTS.md` MUST start with feature grilling.

### Key Entities

- **Grounded input**: the output of feature-level grilling – cited IDs, decisions
  as question/answer pairs, scope boundaries.
- **Requirement row**, **ADR**, **handoff**: as defined in ADR-0007 and this spec.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All four skills pass `skills-ref` validation and the CI checks
  (`Skill copies`, `Document IDs`, `Spec artefacts`) on this pull request.
- **SC-002**: Each `SKILL.md` stays under 120 lines; details live in reference
  files loaded on demand.
- **SC-003**: A dry run of each user story's independent test on this repository
  gives the expected result (recorded in the pull request description).
- **SC-004**: No description or body names a tool-specific feature (checked by a
  search for tool names in review).

## Assumptions

- `AGENTS.md` stays hand-written until F2.3; this feature does not change its
  Checks section (shared with F1.5).
- Until the generator lands (F1.5), copies to `.claude/skills/` are made by hand;
  `.github/skills/` arrives with the generator.
- Requirement statuses (FR-05, FR-06, FR-10) are not changed here: they are
  still `proposed` (not accepted by the maintainer), FR-05 also needs the router
  (FR-04, pull request 4 of F1.4) and FR-06 the CI check of cited IDs.
- Adapted from mattpocock/skills at `bbadaa631c37af594e5a05c9cefacd9956136b18`
  (MIT): grilling, grill-with-docs, domain-modeling, handoff; `af-adr` adapts the
  test of when a decision deserves an ADR from domain-modeling.
