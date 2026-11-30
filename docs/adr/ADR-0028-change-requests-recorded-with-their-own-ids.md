---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0028 Change requests recorded in the repository with their own IDs

## Context and Problem Statement
After product grilling (stage P0b, ADR-0025) the requirements are the baseline the
roadmap, the prototype and the derived contract rest on. The product owner then
changes them: at the prototype walkthrough, through a new source version
(ADR-0023), or directly. `af-roadmap` (`dropped` items) and `af-prototype`
(acceptance records) already cite such **change requests**, but nothing defined
what one is, where it is recorded or how it is numbered; in the evals of spec 041
agents asked where `CR-NNN` comes from. Nobody was told to update the domain model
after one either.

A change request is an addition, change or withdrawal of FR or NFR rows after the
baseline. It is not a pull request type: it travels in a `docs` pull request
(lean path, ADR-0019) and later gives rise to `feat` work; a prototype that misses
an existing requirement is a fix. A product may see thousands of them over its
life.

Where are change requests recorded, and what identifies them?

## Decision Drivers
- Product knowledge (FR, NFR, ADR, SRC) has its own IDs in the repository,
  independent of the work tracker; it is readable offline and survives a move
  away from GitHub.
- The register that every spec reads stays the current state, small enough to
  read by ID ranges, however much history accumulates.
- References are checked by CI, as for sources (`Sources`) and IDs
  (`Document IDs`, NFR-02).
- Parallel pull requests append without manual merges (NFR-05).

## Considered Options
1. Own IDs `CR-NNN` in a separate register `docs/requirements/changes.md`
2. A third table in `docs/requirements/requirements.md`
3. One file per change request (`docs/changes/CR-NNN-<slug>.md`) with an index,
   like ADRs
4. The GitHub issue number as the ID (`CR-057` = issue #57 with a label)
5. No ID: the trace lives in the FR rows (`replaces FR-06`) only

## Decision Outcome
Chosen option: "1", because it keeps change requests at the level of the
knowledge they change, with the same ID and merge rules as requirements, while
keeping history out of the register of the current state.

- **File**: `docs/requirements/changes.md` in every product (common template) and
  in core; `merge=union` in `.gitattributes`.
- **Format**: `| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |`;
  Type `add`, `change` or `withdraw`; Requirements such as `FR-06 → FR-09`;
  Impact names the documents the change touches or makes stale (roadmap items,
  glossary, domain model, data model, contract); Issue is a cross-level reference
  `#N` or `–`; Status `proposed → accepted | rejected`, changed only on the
  maintainer's explicit instruction. Accepting a change request and deprecating
  the rows it replaces or withdraws are one decision: either instruction sets
  both; rows it adds are accepted separately (their wording). Implementation
  progress stays in the FR statuses and the roadmap.
- **IDs**: `CR-NNN`, the next free one on `develop`, never reused; a collision with
  a parallel pull request is renumbered, as for requirements (NFR-05).
- **Writer**: `af-requirements`. A change request is product-level grilling
  (`af-grilling`); in the same pull request `af-requirements` writes the new rows
  (Source starting with the CR), the row in `changes.md`, and the glossary and
  domain model when the change alters a term, a relationship or a lifecycle.
  `af-prototype` cites the CR in the record's "Changes requested"; `af-roadmap`
  cites it in a `dropped` item.
- **CI `Document IDs`** (`scripts/ci/check_doc_ids.py`, managed): CR IDs unique;
  every `CR-NNN` cited in the register, `docs/roadmap.md` and
  `docs/ux/acceptance/*.md` has a row; every FR or NFR a change request names is
  in the register. Other files (ADRs, specs, skills) may use CR IDs as examples.

### Consequences
- Good: one identity per change at the knowledge level; the trace from a dropped
  roadmap item or an acceptance record to the requirement rows is checked.
- Good: the domain model has a named writer after a change.
- Good: the register specs read does not grow with history.
- Bad: one more file and one more ID series; a parallel collision means
  renumbering every citation (CI names them).
- Bad: the discussion behind a change stays in the issue and the pull request; the
  repository keeps its outcome.

### Confirmation
- `scripts/tests/test_check_doc_ids.py`; CI `Document IDs` in core and products.
- Evals of `af-requirements` (`skills/af-requirements/evals/evals.json`) and the
  re-run stage-skill evals, results in `specs/046-stage-eval-follow-ups/`.

## Pros and Cons of the Options

### 1. Own IDs in `changes.md`
- Good: same level and rules as FR and ADR; history apart from the current state;
  greppable prefix.
- Bad: a second ID series next to the issue of the recording pull request.

### 2. Table in the register
- Good: one file to read and check.
- Bad: every spec that reads the register pays for the whole history.

### 3. File per change request
- Good: room for a long rationale.
- Bad: thousands of small files duplicating the FR rows; still its own numbering.

### 4. Issue number as the ID
- Good: atomic numbering, no collisions; discussion and state built in.
- Bad: product knowledge becomes derived from the work tracker; issue numbers
  are shared with every issue and pull request; unreadable offline and lost on a
  tracker migration.

### 5. No ID
- Good: nothing new.
- Bad: one change that touches several rows, roadmap items and the domain model
  has no common handle; the formats that already cite CRs lose their target.

## More Information
- Related: FR-06, FR-14, FR-15, FR-18, NFR-02, NFR-05; ADR-0003, ADR-0007,
  ADR-0019, ADR-0023, ADR-0025.
- Issue #46; spec `specs/046-stage-eval-follow-ups/`.
