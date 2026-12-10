# Feature Specification: GitHub rulesets on `main` and `develop` (#467)

**Feature Branch**: `feat/467-rulesets`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #467 (roadmap T-67, epic E6 #459, ADR-0089): `main` and `develop` get GitHub rulesets wherever
the plan allows – core's own and every product's – through a script the repository administrator runs, so no
agent or human can push to them, force push, delete them or merge outside the checks, with or without agent
hooks. The script's step goes into the product bootstrap runbook; the emergency step (disable, record in an
issue, enable again) into core's merge-train runbook and the template's bootstrap runbook; the setup list's
`rulesets` step stops waiting for T-67. The maintainer applies the rulesets to core after the merge.

## Clarifications

### Session 2026-12-10 (coordinator as the maintainer's proxy, 2026-12-10)

- Q: Does T-67 take `rulesets` out of the setup list's pending items now, although core's gate
  `setup-incomplete` then blocks new work until the rulesets are applied? → A: Yes, in this change; the merge
  happens only when the maintainer is at hand to apply the rulesets right after, and the hand-over puts the apply
  command and its check first.
- Q: Does the script reach products as a managed file of the common layer? → A: Yes; the pull request says what a
  product sees (a new managed file, not breaking).
- Q: How does the script read workflow YAML when core's scripts use the standard library only? → A: PyYAML pinned
  through `uv run --no-project --with pyyaml==6.0.4`; without PyYAML the script exits 2 printing that command; the
  rest stays standard library.
- Q: Where does the ruleset step go in the product's bootstrap runbook? → A: A sub-step of step 6 "Settings", with
  no renumbering (af-setup cites the step numbers).
- Q: How is the emergency disable done? → A: The script's `--disable` option, and a plain re-run enables again,
  inside the issue-based emergency step of the runbooks.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The administrator protects `main` and `develop` with one command (Priority: P1)

The repository administrator (core's maintainer, or a product's after its bootstrap push) runs one command in
the repository. It reads the repository's workflows, works out which checks report on every pull request into
each branch, and creates – or brings up to date – one ruleset for `develop` and one for `main` with the rules of
ADR-0089. Run again, it changes nothing when nothing changed, and updates the rulesets when a workflow added or
removed a check.

**Why this priority**: it is the server-side block ADR-0089 decides; everything else (runbooks, the setup list)
points at it.

**Independent Test**: on recorded GitHub answers for a repository without rulesets, the command asks GitHub to
create exactly the two rulesets ADR-0089 describes; on recorded answers that already hold them, it asks for no
change.

**Acceptance Scenarios**:

1. **Given** a repository with neither ruleset, **When** the administrator runs the command, **Then** a ruleset
   for `develop` and one for `main` are created, active, with no bypass actor, each refusing deletion and force
   pushes, requiring a pull request with no required approvals, and requiring the derived checks.
2. **Given** the `develop` ruleset, **Then** it requires the head to be up to date with the base and allows only
   squash merges; **given** the `main` ruleset, **Then** it does not require the head to be up to date and allows
   merge commits and squash merges.
3. **Given** both rulesets exactly as the command would write them, **When** it runs again, **Then** it reports
   both unchanged and asks GitHub for no change.
4. **Given** a ruleset of that name whose checks or rules differ (a workflow added a job, or someone edited it
   by hand), **When** the command runs, **Then** it updates that ruleset in place and names what changed.
5. **Given** the option for a dry run, **When** the command runs, **Then** it only reads and prints what it would
   create or update.

---

### User Story 2 - The checks a ruleset requires always report (Priority: P1)

A required check that never reports blocks every merge ("Expected" forever). The command requires only checks
that report on every pull request into the branch, and refuses to go on when a workflow could leave one out.

**Why this priority**: a wrong check list would block the merge train, which ADR-0089 must not change.

**Independent Test**: on workflow files in a temporary directory, the derived check names per branch match the
jobs GitHub would report, and a workflow with a path filter under its trigger is refused.

**Acceptance Scenarios**:

1. **Given** workflows triggered by `pull_request`, **When** the checks are derived, **Then** every job of each
   such workflow whose branch filter admits the branch is required by its displayed name (its `name:`, else its
   id; a job with a fixed matrix once per combination, as GitHub names it). A job skipped by its `if:` still
   reports (skipped counts as passing), so it may be required.
2. **Given** a workflow with `paths:` or `paths-ignore:` under any trigger of its `on:`, **When** the command
   runs, **Then** it refuses with the workflow's name and changes nothing (ADR-0061, ADR-0089).
3. **Given** a workflow whose `pull_request` branch filter names only `develop`, **Then** its jobs are required on
   `develop` only.
4. **Given** a job whose displayed name GitHub computes at run time (an expression in `name:`, a matrix read from
   another job, a reusable workflow), **When** the command runs, **Then** it refuses, naming the job, rather than
   require a name that may never report.
5. **Given** workflows triggered only by `push`, `schedule`, `release`, `workflow_dispatch` or
   `pull_request_target`, **Then** their jobs are not required.

---

### User Story 3 - A plan without rulesets keeps working by convention (Priority: P1)

A private product on GitHub Free has no rulesets. The command says so and exits without an error; the convention
of ADR-0002 applies, and the setup list reads the step as not applicable.

**Why this priority**: products on that plan run the same bootstrap runbook; an error there would stop the setup.

**Independent Test**: on a recorded refusal of the rulesets API for the plan, the command prints that the plan
offers no rulesets and exits 0 without asking for any change.

**Acceptance Scenarios**:

1. **Given** GitHub refuses the rulesets API because of the plan, **When** the command runs, **Then** it prints
   that the convention of ADR-0002 applies and exits 0.
2. **Given** any other refusal (no admin rights, GitHub down), **When** the command runs, **Then** it exits with an
   error that names GitHub's answer and changes nothing further.

---

### User Story 4 - The emergency disable leaves a record (Priority: P2)

In an emergency the maintainer disables a ruleset for the shortest time, records it in an issue (reason, start,
end) and enables it again. The command disables one or both rulesets on request and a normal run enables them;
the runbooks say the order.

**Why this priority**: rare, but ADR-0089 has no bypass actor, so this is the only way through.

**Independent Test**: on recorded answers, the disable option asks GitHub to set the named ruleset's enforcement
to disabled and nothing else; a following normal run sets it active.

**Acceptance Scenarios**:

1. **Given** both rulesets active, **When** the maintainer runs the command with the disable option for
   `develop`, **Then** only the `develop` ruleset is set to disabled.
2. **Given** a disabled ruleset, **When** the command runs without the option, **Then** it is active again.
3. **Given** core's `docs/runbooks/merge-train.md` and the product template's `docs/runbooks/bootstrap.md`,
   **Then** each holds the emergency step: open an issue with the reason and the start, disable, do the one
   thing, enable, close the issue with the end.

---

### User Story 5 - The setup list asks for the rulesets (Priority: P2)

The setup list (spec 513) has kept the `rulesets` step `n/a` "checked once T-67 lands". With T-67, a repository
whose plan offers rulesets but has none covering `main` and `develop` reads the step as `todo`, pointing at the
`Rulesets` section of core's merge-train runbook.

**Why this priority**: it is how af-setup and the router learn the step is open; it was promised in spec 513.

**Independent Test**: the state reader, on recorded answers with no covering ruleset, reports `rulesets` `todo`
with the runbook section; with the plan refusal still `n/a`.

**Acceptance Scenarios**:

1. **Given** no active ruleset covers `main` and `develop` and the plan offers rulesets, **When** the state is
   read, **Then** `rulesets` is `todo`, its reason names the missing branches, and its runbook points at the
   `Rulesets` section of core's `docs/runbooks/merge-train.md` (products link to core's runbooks).
2. **Given** the plan refuses the rulesets API, **Then** `rulesets` stays `n/a` with the convention reason.

### Edge Cases

- A ruleset of another name already covers a branch: the command leaves it alone and names it, since both apply.
- Two workflows have a job of the same displayed name: the name is required once.
- A workflow file that is not valid YAML: the command refuses, naming the file.
- A workflow whose `on:` is a string or a list (`on: pull_request`, `on: [push, pull_request]`): it is triggered by
  `pull_request` without filters.
- A `pull_request` trigger with `types:` that leaves out `opened` or `synchronize` does not report on every new
  head: its jobs are not required, and the command names the workflow.
- A branch filter with patterns (`release/**`, `!main`): matched the way GitHub matches branch filters for the
  two branch names.
- No workflow reports on pull requests into a branch: the ruleset still requires a pull request and leaves out
  the required-checks rule (an empty list is not sent), and the command says so.
- The repository is not a GitHub repository, or `gh` is missing or not signed in: an error naming the cause.
- The command is run from a clone whose workflows differ from the default branch's: the administrator runs it on
  an up-to-date `develop`; the command reads the working tree's `.github/workflows/` and says so.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The command MUST create, or update in place, exactly one ruleset per protected branch (`develop`,
  `main`), found by a fixed name, targeting only that branch, active, with no bypass actor.
- **FR-002**: Each ruleset MUST refuse deletion and non-fast-forward updates, require a pull request with no
  required approvals, and require the derived status checks from GitHub Actions; it MUST NOT restrict branch
  creation, and its required checks MUST NOT block creating the branch (bootstrap push, ADR-0042).
- **FR-003**: The `develop` ruleset MUST require the head to be up to date with the base and allow only squash
  merges; the `main` ruleset MUST NOT require it and MUST allow merge commits and squash merges.
- **FR-004**: The required checks of a branch MUST be every job, by its displayed name, of every workflow
  triggered by `pull_request` whose branch filter admits the branch; a job with a fixed matrix once per
  combination.
- **FR-005**: The command MUST refuse, changing nothing, when a workflow has `paths:` or `paths-ignore:` under
  `on:` (ADR-0089), or when a candidate job's displayed name cannot be known before it runs.
- **FR-006**: When GitHub refuses the rulesets API because of the plan, the command MUST say that the convention
  of ADR-0002 applies and exit 0; any other refusal MUST exit non-zero with GitHub's answer.
- **FR-007**: A run whose result equals the current rulesets MUST ask GitHub for no change and report both
  unchanged.
- **FR-008**: A dry run MUST only read from GitHub and print the rulesets it would create or update.
- **FR-009**: A disable option (`--disable`, for one branch or both) MUST set the enforcement of the named
  ruleset(s) to disabled and change nothing else; a run without it MUST set them active.
- **FR-010**: The command MUST never handle a token itself: it calls GitHub through the administrator's signed-in
  `gh`.
- **FR-011**: The product template's `docs/runbooks/bootstrap.md` MUST hold the ruleset step as a sub-step of
  step 6 "Settings" (after the bootstrap push, no renumbering), and the emergency step; core's
  `docs/runbooks/merge-train.md` MUST hold the emergency step.
- **FR-012**: The command MUST reach products as a managed file of the common layer, so the product's runbook
  step can run it.
- **FR-013**: The setup list's `rulesets` step MUST read `todo` when the plan offers rulesets and none covers
  `main` and `develop`, with its runbook pointing at the `Rulesets` section of `docs/runbooks/merge-train.md`.
- **FR-014**: `docs/tech.md` and `docs/structure.md` MUST describe the rulesets layer and the script.
- **FR-015**: A run that reads the workflows (every run but `--disable`, which an emergency must not make wait
  for a dependency) MUST exit 2 without PyYAML and print the `uv` command that provides it; everything else it
  uses is the standard library.

### Key Entities

- **Ruleset**: per protected branch – name, target branch, enforcement (active or disabled), the rules (deletion,
  non-fast-forward, pull request with allowed merge methods, required status checks with the up-to-date policy),
  no bypass actors.
- **Required check**: the displayed name of a GitHub Actions job that reports on every pull request into the
  branch.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On recorded answers, one run on a repository without rulesets produces exactly two create requests
  whose content matches every rule of ADR-0089; a second run on the result produces zero change requests.
- **SC-002**: For core's own workflows, every derived required check appears in the checks of a recent pull
  request into that branch (none would wait as "Expected").
- **SC-003**: A plan without rulesets ends the command with exit code 0 and no change request, in every recorded
  case of that refusal.
- **SC-004**: After the maintainer applies the rulesets to core, a direct push to `develop` (with `--no-verify`)
  is refused by GitHub, and the next merge-train merge into `develop` succeeds without any change to the train.

## Assumptions

- The command is run by the repository administrator, signed in to `gh` with admin rights; agents may prepare it
  and run it only with a dry run (ADR-0089, ADR-0100).
- Reading workflows needs a YAML parser; the command is run through `uv` with PyYAML pinned (clarified above; the
  administrator has `uv` from `factory init`).
- The rulesets are named `ai-factory: develop` and `ai-factory: main`; other rulesets are left alone.
- The merge train (`scripts/merge-pr.sh`), product sync, the bootstrap push and the release need no change
  (ADR-0089); applying the rulesets to core is the maintainer's step after the merge.
- af-setup (`skills/af-setup/`) changes only in its two `rulesets` lines (the administrator's command, the
  agent's `--dry-run`, the runbook link; review R1-2, coordinator as the maintainer's proxy, 2026-12-10); its
  step 5 stays with Bug #568.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #467 | issue body, 2026-12-10 | scope and acceptance |
| ADR-0089 | accepted, 2026-12-10 | the rules, who applies them, the emergency step |
| ADR-0088 | accepted | guards that hold without agent hooks |
| ADR-0002 | accepted | the convention and the merge train that stay |
| ADR-0042 | accepted | the bootstrap push creates both branches |
| ADR-0061 | accepted | no `paths:` under `on:`; skipped jobs report |
| ADR-0066 | accepted | the release head may lack `main`'s tip |
| NFR-03, NFR-04 | `docs/requirements/requirements.md` | merges only through the train; no direct pushes |
| US-48, spec 513 | `specs/513-setup-list/data-model.md`, FR-008 | the `rulesets` step leaves `PENDING` |
| T-67, E6 | `docs/roadmap.md` | the item |
| GitHub rulesets | https://docs.github.com/en/rest/repos/rules (read 2026-12-10) | the API and rule shapes |
