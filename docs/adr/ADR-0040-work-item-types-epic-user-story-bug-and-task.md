---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0025, ADR-0034
---
# ADR-0040 Work item types – epic, user story, bug and task as native GitHub issue types, the current epic as the parent

## Context and Problem Statement
Every work branch and spec directory carries a GitHub issue number (NFR-06,
ADR-0004, ADR-0006), so one issue is already one branch and, on the full path,
one spec. The kinds
of work exist only in parts:

- the product roadmap has epics `E<n>` and user stories `US-<nn>`, and issues
  exist only for the nearest one to three `ready` items (ADR-0025,
  `skills/af-roadmap/references/roadmap-format.md`);
- a user story has no link to its epic: `After` is a dependency, not membership,
  and the current epic has no row in Now;
- a bug is a defect or a requirements change (ADR-0034); a defect takes `fix/` or
  `hotfix/`;
- work that is neither a story nor a bug (chores, decisions, change requests,
  spikes, the P2 acceptance, the P3 derivation) has issues too, with
  nothing that says what it is;
- issues carry no type: the repository offers GitHub's default types Task, Bug
  and Feature, unused;
- Spec Kit's spec template has "User Story 1..n" inside one spec and `tasks.md`
  labels tasks `[US1]`, which collides with the roadmap's `US-<nn>`; the
  GLOSSARY defines neither epic nor user story.

The maintainer asked, before the formula-maker pilot, for work to be divided into
epics, user stories and bugs, one user story or one bug being one issue. Which
types exist, how do they map to the roadmap and to branches, and where does the
plan live?

## Decision Drivers
- The repository stays the source of truth of the plan (ADR-0025, ADR-0028):
  readable offline by every agent.
- A team sees the same structure on GitHub without reading Markdown.
- Every piece of work has exactly one type; no type is ambiguous.
- Works the same for Claude Code and GitHub Copilot (ADR-0008): through `gh` and
  the GitHub MCP server, both of which set issue types and parents.
- Little to build before the pilot.

## Considered Options
1. Native issue types Epic, User Story, Bug and Task; the current epic's issue is
   the parent of its items; issues still created just in time; the roadmap stays
   the source of truth
2. Native types only, without epic issues or sub-issues
3. Issues and Projects as the plan, the roadmap generated from them
4. Labels (`type:epic` …) instead of native types
5. A Spec Kit extension: community `epic` or `ghp`, or the bundled `github`

## Decision Outcome
Chosen option: "1", because it gives each kind of work a type and the epic a
view on GitHub while the plan, its IDs and its checks stay in the repository.

- **Types.** The owner of the repositories (today the account `AdamixD`; an
  organisation later) defines four issue types: **Epic**, **User Story**,
  **Bug** and **Task**. The default type Feature is not used.

  | Type | What it is | Roadmap ID | Branch |
  |---|---|---|---|
  | Epic | a group of items of one stage or area; never worked on directly | `E<n>` | none |
  | User Story | new behaviour a user sees, from an FR; in core, a new capability of the factory for its developers | `US-<nn>` | `feat/` |
  | Bug | a defect: the code violates a requirement (FR or NFR) that is not deprecated (`af-triage`, ADR-0034) | none | `fix/`, `hotfix/` |
  | Task | any other work: neither new user-visible behaviour (User Story) nor a defect (Bug); chore, refactor, documentation, a decision (ADR), a change request record, a spike, the P2 acceptance, the P3 derivation, a model change without an FR change (ADR-0039), a core sync | `T-<nn>` when it is a roadmap item | `chore/`, `refactor/`, `docs/`, `spike/`, `sync/`, or `feat/` when it adds `contracts/` or code |

- **One item, one issue.** One user story, bug or task is one issue and one
  branch; on the full path also one spec directory (ADR-0004), while the lean
  path keeps its record in the pull request (ADR-0019) and a spike is never
  merged (ADR-0006). Issues are still created just in time, for
  the nearest one to three `ready` items, after the maintainer's yes
  (ADR-0025).
- **The epic as the parent.** When an epic becomes the current one, `af-roadmap`
  proposes its issue (type Epic) and creates it on the maintainer's yes, as for
  the items' issues (ADR-0025); every issue of its items is created as a
  sub-issue (`gh issue create --type "User Story" --parent <epic>`). Now holds
  the current epic's row and its items. Epics in Next and Later get an issue only
  when they become current.
- **Bugs.** `af-triage` creates a defect's issue with type Bug, without a parent.
  A report classified as a requirements change becomes a Task (its type is
  changed, or the issue is created as a Task).
- **Roadmap IDs.** `docs/roadmap.md` gains `T-<nn>` for technical items; `E<n>`
  and `US-<nn>` keep their meaning; IDs are never reused. The roadmap stays the
  source of truth; when an issue and the roadmap disagree, the roadmap wins and
  `af-roadmap` corrects the issue (ADR-0025).
- **Names.** The GLOSSARY defines epic, user story, bug, task and defect. A
  "User Story N" inside a Spec Kit spec is a scenario of the one roadmap item
  the spec implements; Spec Kit's templates stay as they are.
- **Issue forms.** Core and the product template ship
  `.github/ISSUE_TEMPLATE/` forms for User Story, Bug and Task, each setting its
  type; epics are created by `af-roadmap`.
- **Scope.** Core and products. Core keeps no roadmap file: its issues get the
  same types, and an epic is optional for work that spans several pull requests.
- **Not adopted.** No labels that repeat the types, no GitHub Project as the
  plan, no Spec Kit extension.
- **When.** One feature in core before the formula-maker pilot: the types on the
  account (a settings change made by the maintainer or on the maintainer's
  explicit yes), the forms, `af-roadmap`, `af-triage`, the roadmap format,
  `check_roadmap.py`, `factory_status.py`, the `gh` stub and the evals, the
  GLOSSARY, and the amendment of FR-14 and FR-21 through `af-requirements`.

### Consequences
- Good: every piece of work has one type, visible on GitHub and in the roadmap;
  the current epic shows its progress as sub-issues.
- Good: the plan stays in the repository, checked by CI and readable offline.
- Good: `gh` and the GitHub MCP server set types and parents, so both agents
  use the same mechanism.
- Bad: issue types live in the owner's settings, outside the repository; a new
  owner (an organisation) must define them again, and `factory init` cannot.
- Bad: the epic's issue and its sub-issues can drift from the roadmap between
  runs of `af-roadmap`; the roadmap wins.
- Bad: one more ID series (`T-<nn>`) and a changed roadmap format: the check,
  `factory_status.py`, the stub and the evals change.
- Neutral: Spec Kit's "User Story N" keeps its name inside specs; the GLOSSARY
  carries the difference.

### Confirmation
- CI `Roadmap`: `T-<nn>` accepted; Now holds exactly one epic row when it holds
  items.
- Evals of `af-roadmap` (the stub records `--type` and `--parent`) and of
  `af-triage` (`--type Bug`).
- The formula-maker pilot creates the current epic and its user stories as
  sub-issues.
- Before the feature: whether an issue form's `type:` works in a repository of a
  user account is tested once; if not, the forms omit it and the skills set the
  type.

## Pros and Cons of the Options

### 1. Native types, the current epic as the parent
- Good: types and hierarchy on GitHub, the plan in the repository.
- Bad: settings outside the repository; a format change before the pilot.

### 2. Native types only
- Good: the smallest change: two skills, the stub and the evals.
- Bad: no view of an epic on GitHub; the link between a story and its epic stays
  implicit.

### 3. Issues and Projects as the plan
- Good: familiar boards; no file format.
- Bad: rejected in ADR-0025: needs the network and permissions to read the plan,
  a flood of tickets for unsettled work, the plan outside the repository.

### 4. Labels
- Good: work on every owner and every GitHub edition.
- Bad: duplicate GitHub's native types; free text that drifts; no hierarchy.

### 5. A Spec Kit extension
- Good: an existing package.
- Bad: as of 2026-12-02 none fits: the community `epic` requires Spec Kit below
  1.2.0 (core pins 1.4.5), `ghp` is at 0.1 and needs its own CLI, and the bundled
  `github` creates one issue per task of `tasks.md` and needs the GitHub MCP
  server.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #84 (issue #82); acceptance recorded in issue #85.
- Decision of the maintainer on 2026-12-02 (option 1, the definition of Task,
  `T-<nn>`, core and products); issue #82.
- Research in the maintainer's vault: "Podział epic, user story i bug na GitHub
  Issues 2026-12-02". GitHub documentation: managing issue types
  (https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/managing-issue-types-in-an-organization),
  sub-issues, at most 100 per parent and 8 levels
  (https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues);
  `gh` 2.103.3 has `issue create --type` and `--parent`.
- Related: FR-14, FR-21, NFR-06, ADR-0004, ADR-0006, ADR-0008, ADR-0019, ADR-0025,
  ADR-0028, ADR-0034, ADR-0039.
- Refines ADR-0025 (issues of the current epic, `T-<nn>`) and ADR-0034 (issue
  types of triage); does not supersede either.
- Depends on ADR-0039 (pull request of issue #81), which merges first.
