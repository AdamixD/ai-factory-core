# Runbook: issue types of a repository owner

Core and products type every issue Epic, User Story, Bug or Task (ADR-0040).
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
`issue-type-mismatch` ignores an issue without a type.
