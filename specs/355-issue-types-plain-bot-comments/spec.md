# Feature Specification: Issue types instead of labels, and plain bot comments

**Feature Branch**: `chore/355-issue-types-plain-bot-comments`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #355 (type Task, roadmap T-38, epic E4 #277). The maintainer noticed on GitHub
that core's issues mix issue types with `bug` labels and commit-style title prefixes, and that
the AI review comment the CI bot posts reads like process jargon ("AI review (advisory)", "lean
path, ADR-0019", "(ADR-0010, ADR-0041)"). Both are cleaned up before v0.3.0.

## Clarifications

### Session 2026-12-08 (the maintainer's decisions, relayed by the coordinating session)

- Q: Which release and which repositories? → A: v0.3.0, the core repository only. Product
  repositories get the fixed skills and checks through sync; their own issues are cleaned when
  each product session resumes.
- Q: What happens to the labels that repeat the types? → A: `bug`, `documentation` and
  `enhancement` are removed from every issue; the other labels stay. Deleting the labels
  themselves is a repository setting: the maintainer does it once no issue uses them.
- Q: What does the AI review comment say? → A: short, without "advisory" and without ADR
  numbers: a heading such as "AI review: passed" or "AI review: blocked" and one line – round,
  SHA, verdict and where the record is (for example "Round 2 at `a7af2bb` · verdict pass ·
  record in the PR description (lean path)"). The other texts bots post in pull requests and
  issues (sync pull request body, deferred-findings issues, …) lose the same kind of noise:
  ADR and process IDs aimed at the process, not the reader.
- Q (Q1, after the finding that accepted ADR-0041 and FR-43 prescribe "AI review (advisory)"):
  a two-line comment, or the full content? → A: the full content stays. The maintainer
  (translated): "I don't want to lose the summary – on the contrary, I want detailed information
  on how the review went and what was or was not met. I mainly don't want the 'advisory' and the
  mentions of which ADR introduced the comment." So the per-axis table, the findings and their
  state, the earlier rounds and the gate result stay; only "advisory", every ADR/FR ID, the
  footer that justifies the comment and "lean path, ADR-0019"-style references go. The heading
  is "AI review" with the verdict. Recorded in ADR-0072 (refines ADR-0041's wording), CR-012 and
  FR-46 (replaces FR-43), all `proposed`.
- Q (Q2): how is an issue without a type named, and how do product sessions learn it? → A:
  option A – CI `Issue type` fails on an untyped issue when the repository offers issue types
  (the fix command in the message; the ADR-0043 fallback stays for owners without types), a
  SHOULD rule GR-GIT-007 (an issue's kind is its type, never a label; no commit prefix in the
  title), and the runbook section "Filing an issue" that `af-ui`, `af-triage` and the sync
  runbook point to; ADR-0072 records the stricter check too. The migration runs before the
  check lands, so core's own open issues stay green.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The issue list reads by type (Priority: P1)

The maintainer opens core's issues on GitHub and sees one kind marker per issue – its type – and
titles in plain words.

**Why this priority**: the router's gate `issue-type-mismatch` and CI `Issue type` read the
type; an issue with a `bug` label and no type is invisible to them (ADR-0040, ADR-0043).

**Independent Test**: `gh issue list --state all --label bug` (and `documentation`,
`enhancement`) is empty; no issue title starts with a Conventional Commits prefix; every issue
has a type.

**Acceptance Scenarios**:

1. **Given** an issue with no type and the label `bug`, **When** the migration runs, **Then** it
   has type Bug and no `bug` label.
2. **Given** an issue titled `feat: router af-factory, …`, **When** the migration runs, **Then**
   its title is `Router af-factory, …` and its type User Story.
3. **Given** an issue with type Bug and the label `bug`, **When** the migration runs, **Then**
   only the label goes.

### User Story 2 - New issues get a type, not a label (Priority: P1)

An agent in core or in a product files an issue into core and sets its type, because every
instruction that files an issue says how.

**Why this priority**: without it the migration is undone by the next product session.

**Independent Test**: every instruction in core that creates an issue names `--type`; none
names a kind label; the runbook has one section on filing an issue.

**Acceptance Scenarios**:

1. **Given** a product session that finds a defect in core, **When** it follows `af-ui`,
   `af-triage` or the sync runbook, **Then** it files the issue into core with
   `gh issue create --repo <owner>/ai-factory-core --type Bug`.
2. **Given** an owner without issue types, **When** `gh` refuses the type, **Then** the issue is
   created without a type and without a kind label (ADR-0043).

### User Story 3 - An issue without a type is named (Priority: P2)

A pull request whose issue has no type, in a repository that offers types, is named by a check,
so the gap is fixed in one command.

**Independent Test**: `scripts/tests/test_check_issue_type.py`.

**Acceptance Scenarios**:

1. **Given** a `fix/42-…` branch whose issue has no type in a repository that offers types,
   **When** CI `Issue type` runs, **Then** it fails and names `gh issue edit 42 --type "Bug"`.
2. **Given** the same issue in a repository that offers no types, **When** the check runs,
   **Then** it passes (ADR-0043).
3. **Given** the types cannot be read, **When** the issue has no type, **Then** the check fails
   with the GitHub error.

### User Story 4 - The review comment is detailed and plain (Priority: P1)

The maintainer reads the review comment of a pull request and sees at once whether the AI review
passed and, below, everything that passed or did not – without process vocabulary.

**Independent Test**: `scripts/tests/test_review_summary.py`.

**Acceptance Scenarios**:

1. **Given** a lean pull request with `Review: round 2 at a7af2bb, verdict pass`, **When**
   `Review summary` runs, **Then** the comment starts with the hidden marker and reads
   `### AI review: passed`, the gate line, and `Record: the pull request description (lean path)
   · round 2 at \`a7af2bb\` · verdict **pass**`.
2. **Given** a full-path record, **When** the comment is rendered, **Then** the per-axis table,
   the findings of the last round, the findings settled earlier and the folded earlier rounds
   are all there, under `### AI review: <verdict>`.
3. **Given** a pull request into `main` or an exempt sync pull request, **When** the comment is
   rendered, **Then** it reads `### AI review: not needed` and one line.
4. **Given** any record, **When** the comment is rendered, **Then** it contains neither
   "advisory" nor an `ADR-`, `FR-` or `NFR-` ID, and never "approved".
5. **Given** an existing comment from an earlier run, **When** the job runs again, **Then** the
   same comment is edited in place (marker `<!-- af-review -->`).

### User Story 5 - Other bot texts are plain (Priority: P3)

The sync pull request body, the sync issue and the fastapi skill-drift issue say what to do,
without ADR numbers aimed at the process.

**Independent Test**: `generator/tests/test_product_sync.py`, `scripts/tests/` for the drift
script.

### Edge Cases

- A closed issue gets the same migration as an open one.
- An issue already typed keeps its type; only its labels and title change.
- A title whose first word is a lowercase identifier (`af-pr …`) keeps its case.
- The local dashboard reads round, verdict and gate from the review comment: it keeps reading
  them from the new text.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every issue of core, open and closed, MUST have a type; the labels `bug`,
  `documentation` and `enhancement` MUST be on no issue; no issue title MUST start with a
  Conventional Commits prefix. Each change MUST be listed in the pull request description.
- **FR-002**: `docs/runbooks/issue-types.md` MUST describe the one way to file an issue (type
  by `--type`, never a kind label, plain title, the fallback of ADR-0043, `--repo` for an issue
  into core from a product), and every skill or runbook in core that files an issue MUST follow
  it.
- **FR-003**: CI `Issue type` MUST fail when the branch's issue has no type and the repository
  offers issue types, naming `gh issue edit <n> --type …`; it MUST pass an untyped issue where
  the repository offers none. GR-GIT-007 (SHOULD) MUST state the rule for every repository.
- **FR-004**: The review comment MUST keep the marker `<!-- af-review -->`, be rendered
  deterministically and keep its full content (gate result, record line, per-axis table,
  findings, settled findings, earlier rounds); its heading MUST be `### AI review: <verdict>`
  and it MUST NOT contain "advisory", ADR, FR or NFR IDs, or a footer that justifies it.
- **FR-005**: The sync pull request body, the sync issue body and the skill-drift issue body
  MUST NOT cite ADR or FR IDs aimed at the process.
- **FR-006**: The local dashboard MUST read round, verdict and gate from the new comment.

### Key Entities

- **Issue type**: Epic, User Story, Bug, Task (ADR-0040, ADR-0043).
- **Review comment**: the comment marked `<!-- af-review -->`, edited in place (ADR-0041).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 core issues without a type, with a kind label or with a commit-prefixed title.
- **SC-002**: The review comment of a passing lean pull request is three lines below the marker
  (heading, gate line, record line) and contains no "advisory" and no ADR, FR or NFR ID.

## Assumptions

- The issue types of `AdamixD` are set up (runbook, 2026-12-02).
- Accepted ADR-0041 and FR-43 prescribe the wording "AI review (advisory)"; ADR-0072, CR-012
  and FR-46 (all `proposed`) record the change.
- Findings tables are the reviewers' content: an ID a finding cites (`GR-…`, `FR-…`) stays.
- The router's gate `issue-type-mismatch` (`scripts/ci/process_rules.py`, owned by T-25) keeps
  ignoring an untyped issue; CI is where it is caught.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #355 | 2026-12-08 | the item, scope and acceptance |
| ADR-0040 | accepted | issue types, no labels that repeat them |
| ADR-0043 | accepted | types per owner, the fallback without a type |
| ADR-0041 | accepted | the review comment and its marker |
| FR-43 | `docs/requirements/requirements.md` | the review comment worded as advisory |
| ADR-0072, CR-012, FR-46 | this pull request | the decisions of Q1 and Q2 |
| `policies/git/POLICY.md` | GR-GIT-007 | the issue rule for every repository |
| `docs/runbooks/issue-types.md` | runbook | the types of `AdamixD` |
