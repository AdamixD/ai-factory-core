---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0040
---
# ADR-0043 Issue types set up per owner – GitHub's Feature renamed to User Story, Epic added, one fallback

## Context and Problem Statement
ADR-0040 types work with four issue types, Epic, User Story, Bug and Task,
defined by the owner of the repositories, and leaves GitHub's default type
Feature unused. Its review left an open question: can a user account, not an
organisation, define issue types at all, and how? Step 0 of the implementing
feature (issue #104, roadmap task F1.18 in the maintainer's vault) found on
2026-12-02:

- `repository.issueTypes` of `AdamixD/ai-factory-core` listed only the
  defaults Task, Bug and Feature, and they are the owner's own copies (their IDs
  carry the owner's ID, and `user.issueTypes` returns them);
- `createIssueType` and `updateIssueType` need the `admin:org` or `user` scope;
  the `gh` token had neither, and reading `user.issueTypes` was refused;
- after the maintainer added the `user` scope, `createIssueType` created Epic and
  `updateIssueType` renamed Feature to User Story; the repository now lists Task,
  Bug, User Story and Epic, and the one issue that had type Feature (#106) shows
  User Story;
- `gh issue create --type Task` set the type of issue #104 (`gh` 2.103.3);
- GitHub documents that issue forms are read from the default branch, and the
  form key `type:` as a type "defined at the organization level"; it does not
  say whether a form's `type:` works in a repository of a user account.

How does an owner get the four types, what happens where an owner lacks one, and
when is the form's `type:` tested?

## Decision Drivers
- One name per kind of work in the roadmap, the skills, the GLOSSARY, the forms
  and GitHub: agents (ADR-0008) pass the type by name.
- No type that invites the wrong choice: GitHub's Feature means "A request,
  idea, or new functionality", while a user story is only a planned roadmap item.
- Little setup per owner, written down once, because `factory init` cannot do
  it (ADR-0040).
- No test repository on the account for a risk that only affects people who open
  issues in the browser.

## Considered Options
1. Rename the default Feature to User Story and create Epic; one fallback for a
   missing type
2. Create User Story and Epic as new types and disable Feature
3. Use Feature for user stories and create only Epic

## Decision Outcome
Chosen option: "1", because it gives one name per kind of work with the least
setup: Epic needs a settings change on every owner anyway, and renaming Feature
in the same step leaves no unused type beside User Story.

- **Setup per owner.** The owner (the account `AdamixD` today; an organisation
  later) renames the default type Feature to **User Story** (`updateIssueType`)
  and creates **Epic** (`createIssueType`); Bug and Task stay as GitHub ships
  them. This needs a token with the `user` scope (a user account) or
  `admin:org` (an organisation) and is a settings change made by the maintainer
  or on the maintainer's explicit yes. A runbook in `docs/runbooks/` gives the
  commands. `AdamixD` was set up on 2026-12-02. The type names are those of
  ADR-0040, unchanged.
- **Fallback.** When the owner has no type of the needed name, the issue is
  created without a type; its title starts with its roadmap ID as every roadmap
  issue's title does (`<ID> <item>`), and an epic's issue stays the parent of its
  items' issues.
- **The form's `type:`.** The forms in core and the product template set
  `type:` (User Story, Bug, Task). It is tested once, right after the
  implementing feature merges, with `repository.issueTemplates { type }` and one
  issue opened through a form. If GitHub ignores or rejects it, a follow-up pull
  request removes `type:` from the forms; the skills set the type with
  `gh issue create --type` either way.

This refines ADR-0040 in three places: the types are four, but two of them come
from GitHub's defaults (Bug, Task), one from renaming the default Feature (User
Story), and one is created (Epic), so "The default type Feature is not used"
becomes "the default type Feature is renamed to User Story"; an owner without a
type uses the fallback above; and the Confirmation's test of `type:` moves from
before the feature to right after it. Everything else in ADR-0040 stands.

### Consequences
- Good: one name per kind of work everywhere; no unused Feature type in the
  browser.
- Good: the setup is two calls per owner, recorded in a runbook.
- Good: a repository of an owner without the types still works through the
  fallback.
- Bad: the setup still lives outside the repository and needs a token scope
  that daily work does not.
- Bad: issues that already had type Feature become User Story by the rename; on
  a new owner, check them first.
- Bad: until the test after the merge, a form's `type:` in a user account's
  repository is unverified; people may briefly see forms that do not set the
  type.

### Confirmation
- `repository.issueTypes` of a repository lists Task, Bug, User Story and Epic
  after the setup (checked for `AdamixD/ai-factory-core` on 2026-12-02).
- Evals of `af-roadmap`: the stub records `--type "User Story"`, `--type Task` and
  `--type Epic`, and the fallback without a type when the stub has no such type.
- Right after the implementing feature merges: `repository.issueTemplates`
  returns the forms with their types, and an issue opened through a form has
  its type; the result goes into the feature's issue.

## Pros and Cons of the Options

### 1. Rename Feature, create Epic
- Good: one setup step per owner covers both missing types; no unused type.
- Bad: renaming changes the type of existing Feature issues.

### 2. Create User Story and Epic, disable Feature
- Good: existing Feature issues keep their type.
- Bad: three calls per owner instead of two; a disabled type stays in the
  owner's settings.

### 3. Feature for user stories, only Epic created
- Good: one call per owner.
- Bad: two names for one kind of work; agents following ADR-0040 pass
  `--type "User Story"` and fail; GitHub's Feature invites unplanned ideas.

## More Information
- Decisions of the maintainer on 2026-12-02 (issue #104): create the types on
  the account after adding the `user` scope; first user stories as Feature, then,
  after a critical analysis, the rename of Feature to User Story; the form test
  after the merge, because agents never use the forms and the fallback is one
  small pull request.
- GitHub documentation: syntax for issue forms
  (https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms),
  read 2026-12-02; GraphQL `createIssueType`, `updateIssueType` and
  `IssueTemplate.type`.
- Refines ADR-0040; does not supersede it. Related: ADR-0008, ADR-0025,
  ADR-0034.
