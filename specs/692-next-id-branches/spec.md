# Feature Specification: next_id.py also reserves the IDs taken on branches and worktrees (#692)

**Feature Branch**: `feat/692-next-id-branches`

**Created**: 2026-12-12

**Status**: Draft

**Input**: Task T-107 #692 (E9): `scripts/next_id.py` gives the next free ADR, FR, NFR, CR, E, US and T number from
`origin/develop`, the working tree and the heads of open pull requests (ADR-0069). On 2026-12-12 parallel sessions
in sibling worktrees of one clone took the same numbers twice: US-55 (#622) committed ADR-0117 and CR-031 on its
branch at 08:13 and opened its pull request at 09:40; Bug #673 took the same numbers at 08:33, and one branch had to
renumber before merging (ADR-0115 was also taken twice, by T-100 and the Bug). Done when the script also counts
the IDs added on branches without a pull request and in other worktrees, names where each taken ID lives, and the
docs and skills that allocate IDs say so.

## Clarifications

### Session 2026-12-12 (af-grilling; the coordinator session answered as PO proxy, "yes" to all)

- Q: Which places does the script read besides `origin/develop`, this working tree and open pull requests? → A:
  every local branch of the clone; every other worktree of the clone, with its uncommitted files; the remote's
  branches – the live list from GitHub when it can be read, else the fetched remote branches. The script stays
  usable offline.
- Q: Which places are skipped? → A: `develop` and `main` themselves, branches merged into the base, local branches
  whose upstream is gone (their pull request ended), and detached worktrees other than the current one. Otherwise
  stale and abandoned branches would reserve numbers for ever.
- Q: What does it print? → A: per kind, as today, the next ID and where the highest lives; below it every ID above
  the base's highest with the places that hold it (the branch, its pull request, the working tree). One ID held by
  separate work is a warning on stderr: all but one of them renumber before merging. The exit code stays 0.
- Note (coordinator, 2026-12-12, with the answers): another worktree is read only by its register paths (ADR file
  names, the three registers), never locked or changed, and one that cannot be read is skipped with a warning; the
  clash warning also opens the normal output, so that an agent reading only the result sees it.
- Note (review round 1): the skips of develop, main and merged branches are about branches' commits. A worktree
  counts with its files whatever its branch: a session's fresh worktree sits on a branch at the `develop` tip (merged
  by definition), and the main checkout on `develop`; only a detached worktree and one of a branch whose upstream is
  gone are skipped. Two places on one commit are one piece of work only when that commit holds the ID.
- Q: Where is the decision recorded? → A: a new ADR-0119 (`proposed`; the number allocated by the coordinator)
  that refines ADR-0069, whose text says a branch not pushed yet is invisible. The coordinator still allocates
  numbers for sessions it starts at the same moment: the window between running the script and writing the row.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A sibling session's unpublished numbers are taken (Priority: P1)

A session in one worktree runs the script while a sibling session in another worktree of the same clone has
written or committed ADR-0117 and CR-031 but opened no pull request. The script offers ADR-0118 and CR-032 and
names the sibling's branch as the place of the taken numbers.

**Why this priority**: This is the clash of 2026-12-12.

**Independent Test**: In a temporary repository, commit an ADR and a CR row on a second local branch, or write
them uncommitted in a second worktree; run the script offline from the first worktree.

**Acceptance Scenarios**:

1. **Given** a local branch without a pull request that adds ADR-0069 and CR-010, **When** the script runs,
   **Then** it offers ADR-0070 and CR-011 and lists ADR-0069 and CR-010 as taken on that branch.
2. **Given** another worktree with an uncommitted ADR-0071 file, **When** the script runs, **Then** it offers
   ADR-0072 and names that worktree's branch.
3. **Given** a remote branch that no local branch tracks, listed live on GitHub, **When** the script runs online,
   **Then** its numbers count; read in the clone when its head is fetched, through GitHub otherwise.
4. **Given** no GitHub (`--offline`, `gh` missing or failing), **When** the script runs, **Then** the fetched
   remote branches count instead of the live list, and it says what it could not read.

---

### User Story 2 - A clash is named before the pull request (Priority: P1)

A session runs the script on a branch that already took a number which separate work also took. The script lists
the number with both places and warns that all but one renumber before merging.

**Why this priority**: Even with the new sources, two sessions can take a number in the same minute; the clash is
cheapest to fix before a pull request and CI `Document IDs` (ADR-0003, NFR-05).

**Independent Test**: The same CR row on the working tree and on a second branch made separately from `develop`.

**Acceptance Scenarios**:

1. **Given** CR-010 in the working tree and on a separate branch, **When** the script runs, **Then** CR-010 is
   listed with both places, and the output opens with, and stderr says, "CR-010 is taken by separate work on …".
3. **Given** two worktrees on the same `develop` tip that each wrote CR-010 without committing it, **When** the
   script runs, **Then** CR-010 is a clash.
2. **Given** a branch made from another branch after it took CR-010, or two branch names on the same commit,
   **When** the script runs, **Then** CR-010 is listed with every place and no warning is given: it is one piece
   of work.

---

### User Story 3 - Ended and stale work does not hold numbers (Priority: P2)

The many local branches of finished pull requests and review worktrees on detached commits hold no numbers.

**Why this priority**: Core's clone holds dozens of such branches; without the skip rule their numbers would be
reserved for ever.

**Independent Test**: A local branch whose upstream is gone and a detached worktree, each with an ADR above the
base: the next ADR does not move.

**Acceptance Scenarios**:

1. **Given** a local branch whose upstream branch was deleted, **When** the script runs, **Then** its numbers do
   not count.
2. **Given** a detached worktree other than the current one, **When** the script runs, **Then** its files do not
   count.

### Edge Cases

- A pull request whose head is in the clone is read there, without GitHub's contents API.
- A remote head that is neither in the clone nor readable on GitHub is named in a warning and skipped.
- A worktree whose directory is missing (prunable) is skipped.
- The live branch list cannot be read while open pull requests can: the fetched remote branches are read, with a
  warning.
- No base branch: branches and worktrees are read whole; the script says the base is missing.
- An ADR file name that git quotes fails closed with exit 2, as today (#203 E-3).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The script MUST count, besides `origin/develop`, the working tree and open pull request heads, the
  IDs on every local branch, in every other worktree of the clone (its files, committed or not) and on every remote
  branch.
- **FR-002**: The script MUST read the remote's branches from GitHub's live list when GitHub can be read, and from
  the fetched remote branches otherwise.
- **FR-003**: The script MUST skip `develop`, `main`, branches merged into the base, local branches whose upstream
  is gone and their worktrees, and detached worktrees other than the current one; any other worktree counts with its
  files, on whatever branch.
- **FR-004**: For a branch the script MUST count the ADR files and register rows it changes against the base, read
  in the clone when its head is there and through GitHub otherwise.
- **FR-005**: The script MUST list, per kind, every ID above the base's highest with the places that hold it: the
  branch name, with its open pull request's number when it has one, or "working tree" for the current one.
- **FR-006**: The script MUST warn, on stderr and at the top of its text output, when one ID is held by separate
  work, and MUST NOT warn when the
  places share the commit that holds it (the same head, or a common ancestor that has it).
- **FR-007**: The script MUST stay read-only, exit 0 on a read state and keep `--offline`, `--kind`, `--json` and
  `--root`; the JSON adds the taken IDs with their places and a clash flag, and how remote branches were read.
- **FR-008**: The docs and skills that allocate IDs (AGENTS.md, `af-adr`, `af-requirements`, `af-roadmap`,
  `af-orchestrate`, `docs/tech.md`, `docs/structure.md` and the products' template docs) MUST describe the new
  sources and the clash warning, and keep the coordinator's allocation only for sessions started at the same
  moment.
- **FR-009**: ADR-0119 (`proposed`) MUST record the decision as a refinement of ADR-0069.

### Key Entities

- **Place**: where a taken ID lives – a branch (with its pull request), the working tree, another worktree's
  branch; it has the commits it was read at.
- **Taken ID**: an ID above the base's highest with its places and whether they are separate work (a clash).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Replaying 2026-12-12 – a sibling branch without a pull request holding ADR-0117 and CR-031 – the
  script offers ADR-0118 and CR-032 on its first run.
- **SC-002**: Every taken ID above the base is printed with at least one place; a clash names every place.
- **SC-003**: On core's clone (about 60 local branches, 8 worktrees) a run takes under 5 seconds online.
- **SC-004**: Offline, the script still prints a result and says that open pull requests and live remote branches
  were not read.

## Assumptions

- Parallel sessions run in worktrees of one clone; a clone on another machine is visible only once it pushes.
- `git fetch --prune` keeps the fetched remote branches current; the skills ask for it before taking a number.
- The window between running the script and writing the row stays; the coordinator allocates for sessions it
  starts at the same moment.
- `next_id.py` stays a managed file (standard library and `gh`), so products get the change with their next sync.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #692 | issue body, 2026-12-12 | the task and its "done when" |
| T-107 | `docs/roadmap.md` (Now, E9) at `57d248ad` | the roadmap item and the 2026-12-12 clash |
| ADR-0069 | accepted 2026-12-08 | today's sources of `next_id.py` and the coordinator's allocation, refined here |
| ADR-0003 | accepted | union merge of the registers and CI `Document IDs` as the last line |
| #622, #673, #685 | 2026-12-12 commits `13b938c4`, `fdad837e`, `ceaaa1a5` | the root cause: numbers committed on branches without a pull request |
| specs/335-router-across-sessions | spec FR-006, FR-007 | the script's first version and its tests |
