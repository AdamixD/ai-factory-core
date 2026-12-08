# Runbook: issue types of a repository owner

Core and products type every issue Epic, User Story, Bug or Task (ADR-0040).
How to file an issue is in "Filing an issue" below; the rest sets the types up.
Issue types belong to the **owner** of the repositories (a user account or an
organisation), not to a repository, so `factory init` cannot set them up. Do this
once per owner (ADR-0043). It changes the owner's settings: the maintainer runs
it, or an agent runs it on the maintainer's explicit yes.

`AdamixD` was set up on 2026-12-02.

## 1. Check

```bash
gh api graphql -f query='{ repository(owner:"<owner>", name:"<repo>"){ issueTypes(first:25){ nodes{ id name isEnabled } } } }'
```

Done when the list holds Task, Bug, User Story and Epic: nothing to do. GitHub's
defaults are Task, Bug and Feature.

## 2. Scope

Changing types needs the `user` scope (a user account) or `admin:org` (an
organisation) on the `gh` token; daily work does not:

```bash
gh auth refresh -h github.com -s user        # or: -s admin:org
```

## 3. Rename Feature to User Story

Issues that already have type Feature become User Story; check them first
(`gh issue list --search "type:Feature" --state all`).

```bash
gh api graphql -f query='mutation($id:ID!){ updateIssueType(input:{issueTypeId:$id, name:"User Story", description:"New behaviour a user sees, from a requirement; one roadmap item US-<nn>"}){ issueType{ name } } }' -f id=<Feature's id from step 1>
```

## 4. Create Epic

```bash
owner_id=$(gh api graphql -f query='{ repositoryOwner(login:"<owner>"){ id } }' --jq .data.repositoryOwner.id)
gh api graphql -f query='mutation($owner:ID!){ createIssueType(input:{ownerId:$owner, name:"Epic", description:"A group of user stories and tasks of one stage or area; never worked on directly", isEnabled:true, color:PURPLE}){ issueType{ name } } }' -f owner="$owner_id"
```

Done when step 1 lists the four types.

## Without the types

The skills still work: when `gh issue create --type …` is refused because the
owner has no type of that name, the issue is created without a type and keeps its
usual title (a roadmap issue's starts with its ID). The router's gate
`issue-type-mismatch` ignores an issue without a type, and CI `Issue type` lets it pass only
while the repository offers no issue types: once the types are set up, a pull request whose
issue has none fails until `gh issue edit <n> --type …` (ADR-0072).

## Filing an issue

The one way, for skills, runbooks, scripts and people alike (spec 355):

```bash
gh issue create --type <Epic|User Story|Bug|Task> --title "<plain title>" --body-file <file> \
  [--parent <epic issue>] [--repo <owner>/ai-factory-core]
```

- **The kind is the type.** Never `--label bug`, `documentation` or `enhancement`: those
  labels repeat the types (ADR-0040) and the router and CI `Issue type` read only the type.
  A defect is a Bug, new behaviour a User Story, anything else a Task; an Epic only through
  `af-roadmap`.
- **A plain title.** A roadmap item's title starts with its ID (`T-38 …`); any other title says
  what is wrong or needed in plain words, without a Conventional Commits prefix (`fix: …`
  belongs to the commit and the pull request title, not the issue).
- **From a product into core** (a catalogue defect, a check that fails on valid input, a gap in a
  stack): add `--repo <owner>/ai-factory-core` with the core repository the product syncs from;
  the core issue is a Bug for a defect, a Task for a request.
- **Fallback.** Only when `gh` refuses the type because the owner has none of that name: the
  same command without `--type`, and nothing in its place. Any other refusal (authentication,
  network) is an error, not a reason to drop the type.
- **Fixing one.** An issue filed without a type: `gh issue edit <n> --type <type>`; with a kind
  label: `gh issue edit <n> --remove-label bug`; with a prefixed title:
  `gh issue edit <n> --title "<plain title>"`.

`factory sync --pr` (the sync issue) and `scripts/fastapi_skill_drift.py` follow the same rule
in code.
