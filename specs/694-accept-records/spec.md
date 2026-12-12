# Feature Specification: One command records the maintainer's acceptance of ADRs, CRs and FR changes (#694)

**Feature Branch**: `feat/694-accept-records`

**Created**: 2026-12-12

**Status**: Draft

**Input**: T-109 (#694, epic E9 #534): on 2026-12-12 the coordinator wrote the lean status pull requests
#678, #682 and #684 by hand (issues #677, #681, #683). Each time it took the same steps: a Task "Record the
acceptance of …" under the epic, a comment with the maintainer's quoted words under the item's issue, a
branch `docs/<n>-accept-…`, the ADR's `status` and `decision-date` with its index row, the CR row `accepted`,
every FR the CR names amended in place by the CR's quoted text with its Source extended, the checks, and the
lean description. Done when one script does it from the IDs and the maintainer's quoted words, ready for the
merge train, with its checks run.

## Clarifications

### Session 2026-12-12

No human answered in this session (a side session of the coordinator). The answers below are the
coordinator's decisions as product-owner proxy (its message of 2026-12-12, "1–5 yes"), given on this
session's recommendations.

- Q: How far does the command go? → A: Like `scripts/withdraw.py`. Without `--yes` it is a preview that
  changes nothing. `--words "<the maintainer's quoted words>"` is required, and the command refuses without
  them. `--yes` runs every step up to the open lean pull request: the Task, the comment, the branch in its own
  worktree, the edits, the checks, the commit, the push and the pull request. The merge stays with `af-merge`.
- Q: Who reviews a status pull request? → A: The command's mechanical check is its review. Every FR edit must
  be exactly the change request's quoted text, every index row must match its ADR's frontmatter, the diff must
  hold only the expected files, and the checks must pass. The command writes
  `Review: round 1 at <sha>, verdict pass` and names itself in `Reviewers:`. A new ADR records this (ADR-0121,
  allocated by the coordinator; `proposed`).
- Q: Does the consistency check count the Task as drift? → A: No. An open Task titled
  "Record the acceptance of …" is exempt from `no-row`, as "Record the withdrawal of …" already is.
- Q: Rejection, and change requests that replace a row? → A: `--reject` records a rejection: the ADRs and CRs
  become `rejected`, and no FR text changes. Accepting a CR that replaces FR-06 by FR-09 marks FR-06
  `deprecated (→ FR-09)`. FR-09 becomes `accepted` (or `implemented` with `--evidence #<pr>`) only when FR-09
  is among the IDs given. Otherwise it stays `proposed`, and the preview says so. A formula-maker case must fit
  one command: CR-009 deprecates FR-38, and FR-40 is already implemented by #114
  (`accept_records.py CR-009 FR-40 --evidence #114 --words "…"`).
- Q: Products? → A: Products get the command as a managed copy (`stacks/common/stack.yaml`), and `af-adr` and
  `af-requirements` point to it in their status-change steps.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record an acceptance in one command (Priority: P1)

The maintainer tells the lead "Akceptuję oba" to the question of whether ADR-0118 and CR-032 are accepted.
The lead runs the command with the two IDs and those words. The preview shows what it will do:
- the Task and its parent;
- the comment under the item's issue;
- the branch;
- each edit: the ADR's status and decision date, its index row, the CR's status, FR-65's criterion before
  and after, and the line added to FR-65's Source;
- the pull request's title and description.

With `--yes` it does all of it and prints the pull request's URL and head SHA, ready for `af-merge`.

**Why this priority**: this is the item. Four status pull requests by hand on one day cost an hour each and
risked a wrong word in an FR.

**Independent Test**: run against a fixture repository with a proposed ADR, a proposed CR that amends an FR,
and a fake `gh`. The preview changes no file and makes no `gh` write. `--yes` produces the same file diff as
#678 and a description with every section of the lean template.

**Acceptance Scenarios**:

1. **Given** ADR-0118 `proposed` and CR-032 `proposed`, whose text says `"WHILE the Environment variable
   `JIRA_PEOPLE` maps" becomes "WHILE the Environment secret `JIRA_PEOPLE` maps"` for FR-65, **When** the lead
   runs the command with both IDs and `--words "Akceptuję oba"`, **Then** the preview names:
   - ADR-0118 `accepted` with today's decision date and its index row;
   - CR-032 `accepted`;
   - FR-65's two replacements;
   - FR-65's Source gaining `CR-032 (Bug #673; ADR-0118), accepted <date>, implemented by #674`;
   - FR-65 keeping `implemented`.
2. **Given** the same IDs, **When** the lead adds `--yes`, **Then** the command:
   - opens the Task "Record the acceptance of ADR-0118 and CR-032" (type Task, parent E9);
   - comments the words under #673;
   - commits the edits on `docs/<task>-accept-adr-0118-cr-032`;
   - runs the checks;
   - pushes the branch and opens the pull request `docs: #<task> accept ADR-0118 and CR-032, amend FR-65`.
3. **Given** an ADR-only acceptance (ADR-0116), **When** the command runs, **Then** it changes only the ADR
   and its index row, and the description says "No FR changes."

---

### User Story 2 - Refuse what the maintainer did not say (Priority: P1)

Statuses come only from the maintainer. The command refuses, before any write, when:
- the words are missing or empty;
- an ID does not exist or is not `proposed`;
- the item cannot be determined;
- an FR amendment cannot be applied word for word.

**Why this priority**: a wrong status is worse than none. The register is cited by every spec.

**Independent Test**: each refusal case against the fixture: exit 1, a message naming what to fix, no file or
`gh` write.

**Acceptance Scenarios**:

1. **Given** no `--words`, **When** the command runs, **Then** it refuses and says that statuses come only from
   the maintainer's own quoted words.
2. **Given** an ADR already `accepted`, **When** the command names it, **Then** it refuses and names the
   status.
3. **Given** a CR whose quoted old text occurs zero or two times in the FR's criterion, **When** the command
   runs, **Then** it refuses and names the FR, the text and the count. `--edit FR-NN OLD NEW` settles it.
4. **Given** a CR that names an FR for which its text has no quoted operation, and no `--edit` or `--no-amend`
   for that FR, **When** the command runs, **Then** it refuses.

---

### User Story 3 - Rejection and replacement (Priority: P2)

The maintainer rejects an ADR or a CR, or accepts a CR that replaces rows.

**Why this priority**: less frequent than acceptance, but the same gated statuses.

**Independent Test**: fixture runs for `--reject` and for a `change` CR `FR-06 → FR-09` with and without FR-09
among the IDs.

**Acceptance Scenarios**:

1. **Given** `--reject ADR-0115 --words "…"`, **When** the command runs, **Then** ADR-0115 becomes `rejected`
   with its decision date and index row, the Task is "Record the rejection of ADR-0115", and no FR changes.
2. **Given** `--reject CR-NNN` whose request added FR-77 (`proposed`), **When** it runs, **Then** CR-NNN becomes
   `rejected`, FR-77 becomes `deprecated` with `; withdrawn: rejected <date> (CR-NNN)` in its Source, and no
   other row changes.
3. **Given** CR-009 `FR-38 → FR-40` and `CR-009 FR-40 --evidence #114`, **When** it runs, **Then** CR-009
   becomes `accepted`, FR-38 `deprecated (→ FR-40)`, and FR-40 `implemented`, with its Source citing #114.
4. **Given** CR-009 alone, **When** the preview runs, **Then** it says that FR-40 stays `proposed` until its
   wording is accepted, and how to accept it in the same command.
5. **Given** an accepted ADR that `supersedes: ADR-0021`, **When** it is accepted, **Then** ADR-0021 becomes
   `superseded`, `superseded-by` names the new ADR, and both index rows follow.

---

### User Story 4 - The Task never shows as drift; skills point to the command (Priority: P3)

The consistency check stops reporting `no-row #<task>` for a Task titled "Record the acceptance of …" or
"Record the rejection of …". `af-adr` and `af-requirements` name the command in their status-change steps,
and products receive it with the next product sync.

**Why this priority**: the drift blocked `release.py prepare` while a status pull request was open.

**Independent Test**: a `check_consistency.py` test with such an open Task; the managed-copy entry checked by
the generator's tests; the skill lines checked by the citation tests.

**Acceptance Scenarios**:

1. **Given** an open Task "Record the acceptance of ADR-0118", **When** the consistency check runs, **Then** no
   `no-row` drift names it.

### Edge Cases

- **The `gh` user has no write access to the repository**: refused before any write, as in `withdraw.py`.
- **`--yes` fails half-way** (the comment failed after the Task was opened, or a check failed):
  - the command stops and names what was done and what is left;
  - a second run reuses the open Task with the same title;
  - it reuses the branch and worktree it finds for that Task, rather than creating a second one;
  - it never comments twice: the comment carries a marker.
- **A check fails after the edits**: the review verdict is `blocked`, and the command stops before the push.
  It names the worktree, so the lead can look.
- **The item has no roadmap row (a Bug)**: the item is `Bug #<n>`, and the Task's parent is the current epic.
- **An ADR that no roadmap row cites and no CR in the same call names**: refused unless `--item` names the
  item.
- **A CR whose Issue column names several issues**: the last one is the item, as in CR-006 (#218, #223), unless
  `--item` says otherwise.
- **The item's pull request is not merged yet**: the FR Source says `accepted <date>` without
  `implemented by`.
- **A product**: the same files and paths (`docs/adr/`, `docs/requirements/`, `docs/roadmap.md`); without
  `docs/roadmap.md` (before P0b) the Task has no parent and no roadmap check runs.
- **The pull request title exceeds 70 characters** (many IDs): the title keeps the first IDs and ends with
  "and N more"; the description lists them all.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: THE command SHALL take one or more IDs (`ADR-NNNN`, `CR-NNN`, `FR-NN`, `NFR-NN`) and the
  maintainer's quoted words, and SHALL refuse without non-empty words.
- **FR-002**: WITHOUT `--yes` THE command SHALL change no file and make no `gh` write, and SHALL print:
  - every edit (old and new text of each FR change);
  - the Task, its parent, the comment, the branch, the pull request title and the description;
  - every FR that stays `proposed`, with the way to accept it.
- **FR-003**: THE command SHALL refuse, before any write:
  - an unknown ID;
  - an ID whose status is not `proposed`, except an FR whose text the CR amends in place;
  - missing words;
  - an item it cannot determine;
  - an FR amendment that does not apply exactly once;
  - a `gh` user without write access.
- **FR-004**: ON acceptance THE command SHALL:
  - set each ADR's `status: accepted` and `decision-date`, and its index row;
  - mark the ADRs it supersedes `superseded` with `superseded-by`, and their rows;
  - set each CR `accepted`;
  - deprecate the rows a `change` CR replaces with `deprecated (→ FR-NN)`, and the rows a `withdraw` CR
    withdraws;
  - set each FR named `accepted`, or `implemented` with `--evidence`.
- **FR-005**: ON acceptance of a CR that amends an FR in place THE command SHALL:
  - apply the CR's quoted operations to the FR's criterion: `"A" becomes "B"`, `"A" gains "X"` (`…` in A
    matches the shortest text), and `gains: "X"` (appended after `; `);
  - apply an `--edit FR-NN OLD NEW` the same way;
  - append `; CR-NNN (<item>, #<issue>; ADR-NNNN), accepted <date>, implemented by #<pr>` to the FR's Source;
  - keep the FR's status.
- **FR-006**: ON `--reject` THE command SHALL set each ADR and CR `rejected`, with the ADR's decision date and
  index row. It SHALL deprecate the `proposed` rows a rejected CR added, with `; withdrawn: rejected <date>
  (CR-NNN)`, and change no other FR.
- **FR-007**: WITH `--yes` THE command SHALL, in this order:
  1. open (or reuse) the Task "Record the acceptance of <IDs>" or "Record the rejection of <IDs>": type Task,
     parent = the epic of the item's roadmap row, or else the current epic;
  2. comment the words under the item's issue, with a marker, once;
  3. create `docs/<task>-<accept|reject>-<ids>` from `origin/develop` in its own worktree;
  4. write and commit the edits, with the `Co-Authored-By` trailer when an agent runs it;
  5. run the checks;
  6. push, and open the lean pull request.

  It SHALL never merge.
- **FR-008**: THE command SHALL review the change mechanically, and the verdict SHALL be `pass` only when all of
  these hold:
  - every amended criterion holds the new text and none of the replaced text;
  - every index row equals its frontmatter;
  - the diff holds only paths under `docs/adr/` and `docs/requirements/`;
  - `check_doc_ids.py`, `check_roadmap.py` (with the branch and the description) and the citation tests pass.

  On `blocked` it SHALL stop before the push.
- **FR-009**: THE pull request description SHALL have:
  - `Closes #<task>` and `Spec: lean path`;
  - "What and why", "IDs", and "Decisions" (the question and the maintainer's words verbatim);
  - "How it was checked", with each check and its result;
  - `Review summary:`, and `Reviewers:` naming the command;
  - the line `Review: round 1 at <sha>, verdict pass`;
  - the agent's attribution line when an agent runs it.
- **FR-010**: THE consistency check SHALL exempt an open Task whose title starts with "Record the acceptance
  of" or "Record the rejection of" from `no-row`.
- **FR-011**: THE command SHALL reach products as a managed copy. `af-adr` and `af-requirements` SHALL name it
  as the way to record a status change, and `docs/tech.md` SHALL describe it.
- **FR-012**: THE exit codes SHALL be:
  - 0: the preview has something to do, or `--yes` did it;
  - 1: refused;
  - 2: cannot read (`gh`, git);
  - 3: a step of `--yes` failed or the review is blocked. The output names what was done.

### Key Entities

- **Record request**: the IDs, the words, the optional question, the mode (accept or reject), the item, the
  evidence, the explicit edits and the date.
- **Item**: the roadmap row (`US-55, #622`) or the Bug (`Bug #673`) whose work brought the ADR or CR. It
  comes from the CR's Issue column, the ADR's own spec directory or roadmap mention, the one roadmap row
  that cites the ADR, or `--item`.
- **Edit**: one change to one file (a frontmatter line, an index row's status, a register row's cell), with
  its old and new text.
- **Plan**: the edits, the Task, the comment, the branch, the title and the description that the preview prints
  and `--yes` executes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Replaying #678, #682 and #684 through the command on their base commits gives the same edits to
  `docs/adr/` and `docs/requirements/`, byte for byte, apart from the date.
- **SC-002**: Recording an acceptance takes one command and one confirmation, instead of the eight manual
  steps.
- **SC-003**: 0 status changes are written without the maintainer's words: every refusal case of User Story 2
  exits 1 with no file and no `gh` write.
- **SC-004**: A status pull request opened by the command passes CI `Spec artefacts`, `Review record`,
  `Document IDs`, `Roadmap` and `Commit messages` without a manual edit.

## Assumptions

- The maintainer's words are given in the lead's session. A worker never runs `--yes` on a relayed approval
  (core ADR-0100, "Approval and workers"), and the skills say so. The command cannot detect a worker; the
  required words and the preview are its guard.
- The date is today in the local time zone, unless `--date` names another one, for an acceptance given on an
  earlier day.
- "Implemented by #<pr>" is the merged pull request into `develop` that closes the item's issue (GitHub's
  closing references). When there is none, the Source carries no `implemented by`.
- The command uses the standard library and `gh`, as `withdraw.py` does, and reuses the rules of
  `check_doc_ids.py`, `check_roadmap.py` and `check_consistency.py` rather than parsing the registers again.
- A CR whose text has no quoted operation for an FR it names (older CRs such as CR-025) needs `--edit` or
  `--no-amend FR-NN`. The command never guesses an amendment.
- The worktree is created in the system's temporary directory and is removed once the pull request is open.
  It stays in place after a failure, and the output names it.
- The command does not run `check_consistency.py`, which reads all of GitHub and reports drift unrelated to
  the change. It runs the checks that CI runs on the pull request. `--json` prints the plan and the results
  for an agent.
- The text the command writes names "the maintainer" and never a pronoun. The words stay in the maintainer's
  language, verbatim (constitution VIII).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #694 | 2026-12-12 | the item and its done-when |
| T-109 | `docs/roadmap.md`, Now (E9), #695 | the row |
| #677, #678; #681, #682; #683, #684 | 2026-12-12 | the manual steps, edits and descriptions this command reproduces |
| ADR-0019 | accepted | the lean path of a docs-only pull request |
| ADR-0041, ADR-0056 | accepted | the review line of the lean path that CI `Review record` reads |
| ADR-0076 | accepted | the consistency check and its `no-row` drift; requirement statuses follow their items |
| ADR-0082 | accepted | `scripts/withdraw.py`, the model of preview and `--yes` and of the exempt Task |
| ADR-0100 | accepted | gated steps run in the lead's session on the human's own words |
| ADR-0043, ADR-0109 | accepted | typed issues with a parent; the claim |
| ADR-0098, ADR-0064 | accepted | managed copies reach products with product sync |
| `skills/af-adr/SKILL.md`, `skills/af-requirements/SKILL.md` | 57d248ad | the status-change rules the command implements |
| coordinator (PO proxy) | message of 2026-12-12, "1–5 yes" | the clarifications above |
