---
domain: git
scope: org
applies-to: always
version: 0.4.0
---
# Policy: git

Always on: commits, branches and pushes have no file path to match, so a path-scoped rule would never load at the moment it applies.

### GR-GIT-001
**MUST** – A commit subject and a pull request title follow Conventional Commits with the issue number after the colon: `<type>[(scope)][!]: #<issue> <description>`. A pull request title also fits its head branch: its type is one the branch type allows (`feat/` feat or fix; `fix/` fix, ci, test or build; `chore/` chore, ci, test or build; `docs/` docs; `refactor/` refactor; `hotfix/` fix; `sync/` and `spike/` chore; head `develop` chore), its only scope is `chore(release)`, which a release-prep branch `chore/<N>-release-vX.Y.Z` and head `develop` require, and its description is written for the change, not copied from the issue title; one longer than 70 characters warns.

```text
# Incorrect
Fixed login bug
fix(auth): reject expired refresh tokens (#42)
docs: #42 add formula versions          (on feat/42-formula-versions)
fix(api): #42 reject expired refresh tokens
# Correct
fix: #42 reject expired refresh tokens   (on fix/42-expired-tokens)
feat: #42 add formula versions          (on feat/42-formula-versions)
chore(release): #57 v0.4.0              (on chore/57-release-v0.4.0)
```
Rationale: the type drives release notes and versioning, so it must agree with the kind of work the branch holds; the issue number links the change to its spec; a squash merge keeps the pull request title as the subject; the release notes drop every scope, so the area belongs in the description, and the release tooling finds a release by its `chore(release)` title.

### GR-GIT-002
**SHOULD** – A commit made with an AI agent ends with a `Co-Authored-By:` trailer naming the agent (for example Claude or GitHub Copilot).

```text
# Incorrect
feat: #57 add formula versions
# Correct
feat: #57 add formula versions

Co-Authored-By: <agent name> <agent's noreply address>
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

### GR-GIT-008
**SHOULD** – A change that is breaking for the repository's consumers (core ADR-0074: for core, the products that sync it; for a product, its API clients, its data in production and its operators) carries `!` after the type in the pull request title, and the description says what a consumer does about it.

```text
# Incorrect
feat: #57 rename the order field total to amount
# Correct
feat!: #57 rename the order field total to amount
```
Rationale: the merge train makes the title the squash subject; git-cliff lists it as **Breaking:** and raises the version (core ADR-0060), and a consumer learns from the changelog and the sync pull request what to change. The script sees only part of the definition, so the author judges the rest.

### GR-GIT-009
**MUST** – A pull request into `develop` whose diff has a failing breaking-change signal of core ADR-0074 carries `!` in its title, or a line `Not breaking: <reason>` in its description.

```text
# Incorrect (docs/generated/schema.sql drops column work_order.notes_text)
fix: #61 drop the unused notes column
# Correct
fix!: #61 drop the unused notes column
```
Rationale: `scripts/ci/check_breaking.py` (CI `Commit messages`) reads the signals a script can tell for certain – in a product a destructive change of the generated DDL, in core a DDL fixture of an unchanged model or a managed path, policy, skill, agent or capability that goes – and fails without the mark; `Not breaking:` records a false alarm for review instead of a wrong `!`.
