---
domain: git
scope: org
applies-to: always
version: 0.2.0
---
# Policy: git

Always on: commits, branches and pushes have no file path to match, so a path-scoped rule would never load at the moment it applies.

### GR-GIT-001
**MUST** – A commit subject and a pull request title follow Conventional Commits with the issue number after the colon: `<type>[(scope)][!]: #<issue> <description>`.

```text
# Incorrect
Fixed login bug
fix(auth): reject expired refresh tokens (#42)
# Correct
fix(auth): #42 reject expired refresh tokens
```
Rationale: the type drives release notes and versioning; the issue number links the change to its spec; a squash merge keeps the pull request title as the subject.

### GR-GIT-002
**SHOULD** – A commit made with an AI agent ends with a `Co-Authored-By:` trailer naming the agent.

```text
# Incorrect
feat(api): add formula versions (#57)
# Correct
feat(api): add formula versions (#57)

Co-Authored-By: Claude <noreply@anthropic.com>
```
Rationale: reviewers and audits need to see which changes an agent wrote.

### GR-GIT-003
**MUST** – A work branch is named `<type>/<issue>-<slug>`: type is one of `feat`, `fix`, `chore`, `docs`, `refactor`, `spike`, `hotfix`, `sync`; the issue number is not padded; the slug is lowercase kebab-case, and a version in it keeps its dots (`chore/204-release-v0.2.0`). A sync branch is `sync/<issue>-core-vX.Y.Z` (core ADR-0064).

```text
# Incorrect
feature/042_Formula-Versions
# Correct
feat/42-formula-versions
```
Rationale: the type picks the base branch and the number ties the branch to its issue and spec directory.

### GR-GIT-004
**MUST** – Changes reach `main` and `develop` only through a merged pull request. The one exception is their creation: the first push of a new repository creates both (`docs/runbooks/bootstrap.md`, core ADR-0042); the `pre-push` hook refuses every later push to them.

```bash
# Incorrect
git push origin HEAD:develop
# Correct
git push origin feat/42-formula-versions   # then open a pull request
```
Rationale: the pull request is where CI, review and the merge order are enforced.

### GR-GIT-005
**MUST** – A pull request merges only when its head contains the current tip of its base branch and its checks on that head are green. The release pull request `develop → main` may instead hold the base tip's content: merging the base tip into the head gives the head's tree (core ADR-0066).

```text
# Incorrect
PR #57: head is 3 commits behind develop, checks green on the old head -> merge
# Correct
PR #57: branch updated with develop, checks green on the new head -> merge
PR #12 develop -> main: main ahead only by its release merge commit, merge gives develop's tree, checks green on develop -> merge
```
Rationale: green checks on an outdated head say nothing about the code that lands after merge.

### GR-GIT-006
**SHOULD** – A `spike/` branch is never merged; only its outcome (ADR or requirement) lands through a separate branch.

```text
# Incorrect
merge spike/14-claude-target into develop
# Correct
docs/23-adr-claude-target with the ADR from spike/14-claude-target
```
Rationale: spike code is written to learn, not to keep.

### GR-GIT-007
**SHOULD** – An issue's kind is its issue type (Epic, User Story, Bug, Task), never a label such as `bug`, `documentation` or `enhancement`, and its title has no Conventional Commits prefix.

```bash
# Incorrect
gh issue create --label bug --title "fix: catalogue loading state breaks UX-STATE-03"
# Correct
gh issue create --type Bug --title "Catalogue loading state breaks UX-STATE-03"
```
Rationale: the router and CI `Issue type` read the type, not labels; the prefix belongs to the commit and the pull request title. Without issue types on the owner, the issue is created without a type and without a label in its place (core `docs/runbooks/issue-types.md`, "Filing an issue").
