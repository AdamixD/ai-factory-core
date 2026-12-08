# Feature Specification: Product sync, merge train and bootstrap fixes from the first pilots (T-28, T-32)

**Feature Branch**: `chore/327-sync-train-pilot-fixes` (first `fix/327-…`, renamed because #327 is a Task, ADR-0040)

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #327 (roadmap T-28, epic E4 #277) with its sub-issues #298, #299, #307 and
#322, and issue #331 (roadmap T-32) with its sub-issue #320, folded into this spec by the
coordinating session (2026-12-08) because the bootstrap runbook lives in the template
(`stacks/common/template/docs/runbooks/bootstrap.md`) and cannot take the lean path. Product
syncs, the merge train and the bootstrap of a new product work for every product without hand
steps that the documents do not name.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer's answers relayed by the coordinating session)

- Q: (#298) How does the merge train merge the first sync pull request of a product created
  before US-13, whose exempting checks fail once? → A: it does not: the path is removed (no
  override flag in the train). `factory init` gives every new product the exemption helper and
  `core-sync.yml`, formula-maker's first sync is done (7c07dbe) and no other such product
  remains. A short ADR (ADR-0070) amends ADR-0064's "First sync of an older product". Should
  such a product appear, it has no supported sync path and the maintainer opens a core issue
  first. Nothing merges with red checks, and GR-GIT-005 gets no exception (review round 1,
  R1-1, the maintainer: "B: bez merge na czerwono (Recommended)"). The product-sync runbook
  (section 4) says so; #298 closes with this reason.
- Q: (#299) How does a sync bring a product in line with GR-SEC-002 (`.env` ignore rules)? →
  A: sync detects missing rules (the same test as CI `Secrets`) and lists them in the sync
  pull request body under "Required product changes" and in its output; it never writes
  `.gitignore` (a file outside the manifest would remove the ADR-0064 exemption). The
  product makes the change in its own pull request. The fastapi first-sync product changes
  stay in the runbook.
- Q: (#307) How does `Core sync` start on public product repositories, where GitHub blocks
  `pull_request_target` by default? → A: `Core sync` stays on `pull_request_target`
  (ADR-0064 unchanged). The runbooks name the exact repository Actions policy that allows it,
  and the merge train names that policy when a pull request has no `Core sync` run. No new
  permission for the sync App.
- Q: (#322, part 1) Which path does a pull request that adds a product to
  `.github/sync-products.json` take? → A: the full path with a minimal spec: a `chore/` Task.
  The lean boundary stays as it is (constitution principle I, NFR-10, ADR-0019, ADR-0060);
  the sync-app runbook says so. (The maintainer first chose the lean path, then chose this
  once he saw that it would amend the constitution and NFR-10.)
- Q: (#322, part 2) How does a product added to the list after a release, or created from an
  older tag, get the current release? → A: by a dispatch of `Product sync` with the current
  tag and `product` = that repository (dry run first, then the real run on the maintainer's
  yes); the local sync stays the fallback.
- Q: (#320, step 2) Which remote URL does the bootstrap use? → A: the protocol `gh` is set
  up for (`gh config get git_protocol -h github.com`): `sshUrl` for `ssh`, otherwise the HTTPS
  `url` with `gh auth setup-git`.
- Q: (#320, step 7) How does the base `develop` get a CI run the merge train accepts, when
  the first push starts none? → A: step 7 dispatches every product workflow that has
  `workflow_dispatch` on `develop` and waits for them. The merge train's check of the base
  counts `workflow_dispatch` runs only when the base commit has no `push`, `pull_request` or
  `pull_request_target` run at all. The repository Actions policy is set before the first
  push (a settings step ahead of the push).

### Research (2026-12-08)

- The first push of both pilots started no workflow: formula-maker (repository created
  2026-12-02 21:18:48Z) and report-service (2026-12-07 15:48:52Z). Their init commits have no
  GitHub Actions check suite from the push, not even a `startup_failure`; only the later
  `workflow_dispatch` runs. The Claude app's check suite was queued at push time, so GitHub
  processed the push.
- GitHub's default policy for public repositories, enforced from 2026-12-02, blocks only
  `pull_request_target`. A blocked event still creates a run that ends in `startup_failure`
  (core-sync on 2026-12-07). So the events policy is not the cause of the missing push runs;
  the cause is unknown, and step 7's dispatch plus the train's exception cover it.
- Since #227 the train ignores `workflow_dispatch` runs, so an init commit with only
  dispatched runs reads as "no checks" and the train refuses the first pull request into
  `develop`.

### Checks (2026-12-08)

- Bootstrap steps 2 and 7 (AC US3/4) were run in a product made by `factory init --stack react
  --stack fastapi` from this branch, with a stub `gh`. With `git_protocol` set to `ssh`, the
  remote is the `sshUrl`. With `https`, or with nothing set, it is the HTTPS `url`, and
  `gh auth setup-git` runs. Step 7 dispatched `ci.yml`, `fastapi.yml` and `react.yml` on
  `develop`. It skipped `core-sync.yml` and `review.yml`, which have no `workflow_dispatch`.
  The real first push and the train's acceptance of the dispatched runs are confirmed at the
  next product bootstrap (the train's side is covered by `scripts/tests/test_checks_state.sh`).
- `event_policy_note` was run against the real API on 2026-12-08: no note for
  formula-maker (policy `allowed-events`), and the "create one" note for core (public, no
  policy).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A sync pull request names the product changes it needs (Priority: P1)

The maintainer syncs a core release into a product whose `.gitignore` does not ignore `.env`
files. The sync pull request says, before CI runs, which ignore rules the product must add and
that they go in the product's own pull request; the sync never edits `.gitignore`.

**Why this priority**: formula-maker#57 failed CI `Secrets` and needed a manual commit no
document named (#299).

**Independent Test**: sync into a test product without the rules: the pull request body and
the sync output list them; sync into a product with the rules: no such section.

**Acceptance Scenarios**:

1. **Given** a product whose `.gitignore` does not ignore `.env`, **When** sync opens its pull
   request, **Then** the body has a "Required product changes" section naming `.env`,
   `.env.*` and `!.env.example` and the rule GR-SEC-002, and `.gitignore` is unchanged.
2. **Given** a product that already ignores `.env`, **When** sync runs, **Then** the body has
   no such section.
3. **Given** the local run without `--pr`, **When** the rules are missing, **Then** the sync
   output names them too.

---

### User Story 2 - A missing `Core sync` run names its cause (Priority: P1)

On a public product repository, the merge train refuses a pull request with no `Core sync`
run. The refusal names the repository Actions policy that must allow `pull_request_target`,
and the runbooks name the same policy for new products and products added to the sync list.

**Why this priority**: formula-maker#59 and report-service#5 waited a night for a setting no
document named (#307).

**Independent Test**: the train's test with a stubbed GitHub: no `Core sync` run and no
policy allowing the event → the refusal names the policy; a policy that allows it → the
refusal says the run is missing without blaming the policy.

**Acceptance Scenarios**:

1. **Given** a product whose base has `core-sync.yml`, a head with no `Core sync` run, and no
   repository Actions policy allowing `pull_request_target`, **When** the train runs,
   **Then** it refuses and says which policy to create and where the runbook describes it.
2. **Given** the same, but a policy that allows the event, **When** the train runs, **Then**
   it refuses as today, without naming the policy as the cause.
3. **Given** the policies cannot be read (no permission, an API error), **When** the train
   refuses, **Then** it says it could not read them and still names the runbook section.

---

### User Story 3 - The runbooks match what a maintainer does (Priority: P2)

The maintainer adds a product to the sync list, bootstraps a new product, or merges a sync
pull request, following only the runbooks.

**Why this priority**: the pilots needed coordinator knowledge for each of these (#298, #320,
#322).

**Independent Test**: read the runbooks against the steps the pilots took; the train's test
counts dispatched runs on a base commit that has no other run.

**Acceptance Scenarios**:

1. **Given** the merge train and a base commit whose only runs are `workflow_dispatch` runs,
   **When** they are green, **Then** the base counts as green; a base commit with a `push`
   run still ignores its dispatched runs.
2. **Given** the sync-app runbook, **When** the maintainer adds a product, **Then** it names
   the full path for the list entry, the Actions policy, the App installation and the dispatch
   with the current tag (dry run, then real).
3. **Given** the product-sync runbook, **When** the maintainer reads section 4, **Then** it
   no longer tells them to override checks; it says a product created before US-13 has no
   supported sync path and needs a core issue first (ADR-0070).
4. **Given** the bootstrap runbook, **When** the maintainer runs steps 2 and 7 on a machine
   without SSH keys for GitHub, **Then** the push works and the base gets a CI run the merge
   train accepts.

### Edge Cases

- `.gitignore` is missing entirely: the same "Required product changes" section.
- `.env` is ignored by another pattern (e.g. `.env*`): no section (the check is git's, not a
  text match).
- The sync pull request is reopened or rerun: the section is rewritten from the current state.
- A base commit with a dispatched run and a push run: only the push run counts (#227 holds).
- The head of a pull request never counts dispatched runs; the exception is the base's only.
- A base commit with dispatched runs only, one of them red: the base is red.
- The train's policy read is refused (a fine-grained token without the permission): the
  refusal stays, with a note that the policy could not be read.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Product sync MUST test, on the product tree it writes, whether `.env` is ignored
  as CI `Secrets` tests it (GR-SEC-002), and when it is not, MUST list the missing rules
  under "Required product changes" in the sync pull request body and in its report.
- **FR-002**: Product sync MUST NOT write, create or change the product's `.gitignore`.
- **FR-003**: The merge train MUST, when it refuses a pull request because `Core sync` is
  missing, read the repository's Actions policies and, if none allows `pull_request_target`,
  name the policy to create and the runbook section; if they cannot be read, say so.
- **FR-004**: The merge train MUST keep refusing a pull request with no `Core sync` run from
  the base's `pull_request_target` run (ADR-0064); FR-003 changes only the message.
- **FR-005**: The merge train MUST, for the base branch only, count `workflow_dispatch` runs
  of the base commit when that commit has no `push`, `pull_request` or `pull_request_target`
  run; otherwise it keeps ignoring them (#227).
- **FR-006**: `docs/runbooks/product-sync.md` section 4 MUST drop the override and name no merge
  with red checks: a product created before US-13 has no supported sync path and needs a core
  issue first (ADR-0070); the sync pull request body MUST say the same for a first sync without
  the exemption helper.
- **FR-007**: `docs/runbooks/sync-app.md` MUST name, for adding a product: the full path with
  a minimal spec (`chore/` Task) for the list entry, the repository Actions policy, the App installation, and the dispatch with the current release
  tag (dry run, then real on the maintainer's yes), also for a product created from an
  older tag.
- **FR-008**: The bootstrap runbook template MUST set the repository Actions policy before the
  first push, choose the remote URL by `gh`'s protocol (step 2), and in step 7 dispatch every
  product workflow on `develop` and wait for it.
- **FR-009**: ADR-0070 is written as `proposed` (amends ADR-0064, first sync of an older
  product).

### Key Entities

- **Required product change**: a change sync cannot make because the file is the product's;
  named with its rule and the exact lines.
- **Repository Actions policy**: a repository setting with a rule that lists the allowed
  workflow events; for products it allows `push`, `pull_request`, `pull_request_target`,
  `schedule` and `workflow_dispatch`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A sync into a product without the `.env` rules opens a pull request whose body
  names the fix; no undocumented manual commit is needed (0 in the next sync).
- **SC-002**: A missing `Core sync` run on a public product names its cause in one refusal
  message, without reading other documents.
- **SC-003**: Adding a product to the sync list and a first bootstrap each follow one runbook
  section, with no step the pilots needed that it does not name.
- **SC-004**: Every member issue (#298, #299, #307, #320, #322) is closed by this pull
  request, each with its "Expected" or the decision recorded here.

## Assumptions

- No product created before US-13 remains (formula-maker synced; report-service run1 archived;
  run2 and later products are made by `factory init` from v0.3.0).
- The Actions policies REST API (`/repos/{owner}/{repo}/actions/policies`) answers for the
  maintainer's `gh` token, as checked on formula-maker on 2026-12-08.
- Track D (T-22) edits only the visibility part of the bootstrap runbook; this spec edits its
  steps 2 and 7 and the Actions policy (coordination of 2026-12-08).
- `scripts/ci/sync_exemption.py` (track A) is not changed; the exemption already covers a sync
  pull request; the `.gitignore` change goes in a separate product pull request.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #327 | T-28, 2026-12-08 | scope, acceptance |
| #331 | T-32, 2026-12-08 | folded scope (#320) |
| #298 | formula-maker#57, 7c07dbe | first sync override, removed |
| #299 | formula-maker#57, c7aa813; comment from US-15a | required product changes |
| #307 | formula-maker#59, runs 47914579597 / 47992850406; policy 26717 | Actions policy for `pull_request_target` |
| #320 | report-service run1 US-01 | bootstrap steps 2 and 7 |
| #322 | report-service run1 US-01 | sync list path, release order |
| ADR-0064 | accepted | sync exemption, `Core sync` on `pull_request_target`, first sync |
| ADR-0019, ADR-0060 | accepted | lean path boundary (unchanged) |
| #227 | spec 227 | the train ignores `workflow_dispatch` runs |
| ADR-0021 | accepted | product sync, `Product sync` workflow |
| ADR-0042 | accepted | bootstrap push |
| FR-07, NFR-10 | requirements register | product sync, spec artefacts boundary |
| https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target | read 2026-12-08 | default policy for `pull_request_target` on public repositories |
| https://docs.github.com/en/rest/actions/policies | read 2026-12-08 | reading repository Actions policies |
