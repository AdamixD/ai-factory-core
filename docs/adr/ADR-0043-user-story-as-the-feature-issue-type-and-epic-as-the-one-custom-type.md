---
status: proposed
date: 2026-12-02
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0043 User story as GitHub's Feature issue type, Epic as the one custom type

## Context and Problem Statement
ADR-0040 types work with four issue types, Epic, User Story, Bug and Task,
defined by the owner of the repositories, and leaves GitHub's default type
Feature unused. Its review left an open question: can a user account, not an
organisation, define custom issue types at all? Step 0 of the implementing
feature (issue #104, roadmap task F1.18 in the maintainer's vault) found on
2026-12-02:

- `repository.issueTypes` of `AdamixD/ai-factory-core` listed only the
  defaults Task, Bug and Feature; the owner's `user.issueTypes` was refused
  with the `gh` token's scopes (`repo`, `workflow`, `read:org`, `gist`);
- `createIssueType` needs the `admin:org` or `user` scope; after the maintainer
  added `user` to the token, it created the type Epic on the account, and the
  repository now lists Task, Bug, Feature and Epic;
- `gh issue create --type Task` set the type of issue #104 (`gh` 2.103.3);
- GitHub documents that issue forms are read from the default branch, and the
  form key `type:` as a type "defined at the organization level"; it does not
  say whether a form's `type:` works in a repository of a user account.

GitHub describes Feature as "A request, idea, or new functionality"; ADR-0040's
User Story is new behaviour a user sees, from an FR. Which type carries a user
story, and when is the form's `type:` tested?

## Decision Drivers
- Every owner, a user account or an organisation, gets the types with as little
  setup outside the repository as possible (ADR-0040, "Bad: … a new owner must
  define them again").
- One meaning per type; the roadmap and the skills keep one term per kind of
  work.
- Works the same for Claude Code and GitHub Copilot through `gh` and the GitHub
  MCP server (ADR-0008).
- No test repository on the account for a risk that only affects people who open
  issues in the browser.

## Considered Options
1. User story as the default type Feature; Epic as the one custom type
2. Custom types User Story and Epic, as ADR-0040 says
3. Defaults only: user story as Feature, the epic's issue without a type

## Decision Outcome
Chosen option: "1", because three of the four kinds of work then use GitHub's
default types, which every owner has, and only Epic needs a settings change.

- **Types.** A user story's issue has type **Feature**; Bug and Task stay as in
  ADR-0040; **Epic** is the one custom type, defined by the owner (on
  `AdamixD` since 2026-12-02). No custom type "User Story" is created. The
  roadmap, the skills, the issue forms' names and the GLOSSARY keep the term
  user story and the ID `US-<nn>`; the GLOSSARY says its issue type is Feature.
  A Feature issue is created only for a roadmap user story, never for an
  unplanned request or idea (those go through intake or triage).
- **When an owner has no Epic type.** The epic's issue is created without a type
  and with the title `E<n>: <name>`; it stays the parent of its items' issues.
- **The form's `type:`.** The forms in core and the product template set
  `type:` (Feature, Bug, Task). It is tested once, right after the implementing
  feature merges, with `repository.issueTemplates { type }` and one issue
  opened through a form. If GitHub ignores or rejects it, a follow-up pull
  request removes `type:` from the forms; the skills set the type with
  `gh issue create --type` either way.

This refines ADR-0040 wherever it names the issue type of a user story or of
an epic:
- the owner defines one custom type, Epic, not four; "The default type Feature
  is not used" no longer holds;
- the type table's User Story row, the sub-issue command
  (`gh issue create --type Feature --parent <epic>`) and the forms "for User
  Story, Bug and Task" set the type Feature for a user story;
- the epic's issue has type Epic, or, when the owner has no Epic type, no type
  and the title `E<n>: <name>`;
- the Confirmation's test of `type:` moves from before the feature to right
  after it.
Everything else in ADR-0040 stands.

### Consequences
- Good: a new owner needs one custom type, not two; a product repository of an
  owner without Epic still works through the fallback.
- Good: the account settings change is done once and recorded here.
- Bad: the type's name (Feature) differs from the term (user story); the
  GLOSSARY and the issue form carry the mapping.
- Bad: GitHub's Feature also means "a request, idea"; the rule that a Feature
  issue is only a roadmap user story is a convention the skills follow, not a
  check.
- Bad: until the test after the merge, a form's `type:` in a user account's
  repository is unverified; people may briefly see forms that do not set the
  type.

### Confirmation
- Evals of `af-roadmap`: the stub records `--type Feature` for a user story,
  `--type Task` for a task and `--type Epic` (or no type and the title
  `E<n>: …`) for the epic.
- Right after the implementing feature merges: `repository.issueTemplates`
  returns the forms with their types, and an issue opened through a form has
  its type; the result goes into the feature's issue.

## Pros and Cons of the Options

### 1. Feature for user stories, Epic custom
- Good: one settings change per owner; GitHub's defaults used as meant
  ("new functionality").
- Bad: the type's name and the term differ.

### 2. Custom User Story and Epic
- Good: the type's name equals the term; no change to ADR-0040.
- Bad: two custom types per owner, and Feature stays visible and unused next to
  User Story, inviting the wrong choice in the browser.

### 3. Defaults only, the epic without a type
- Good: no settings change for any owner.
- Bad: the epic is recognisable only by its title and its sub-issues; no filter
  by type on GitHub.

## More Information
- Decisions of the maintainer on 2026-12-02 (issue #104): user story as Feature;
  Epic created on the account after adding the `user` scope; the form test after
  the merge, with the reasoning that agents never use the forms and the fallback
  is one small pull request.
- GitHub documentation: syntax for issue forms
  (https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms),
  read 2026-12-02; GraphQL `createIssueType` and `IssueTemplate.type`.
- Refines ADR-0040; does not supersede it. Related: ADR-0008, ADR-0025,
  ADR-0034.
