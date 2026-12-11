# Feature Specification: A product on an older core merges its sync pull request through the train (#640)

**Feature Branch**: `fix/640-sync-from-older-core`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #640 (P1): products on core `v0.3.x` cannot merge the sync pull request to the current core
release through their merge train. ai-factory-report-service #64 and ai-factory-formula-maker #106 (both on
`v0.3.5`, syncing to `v0.4.0`) are parked on two core defects:

1. **The exemption is decided by the base's helper.** `Spec artefacts`, `Catalogue` and `Review record` (and
   `Review summary`) take `scripts/ci/sync_exemption.py` from the merge base, so a product decides with the
   helper of the release it is leaving. `v0.3.5`'s helper does not know `.github/skills/speckit-*/**`, which
   `v0.4.0` installs (#463, #479), and refuses the exemption for the 10 Copilot Spec Kit files; `v0.4.0`'s helper
   says `exempt=true` on the same diff.
2. **The relay needs the bot on `develop`.** The managed `tracker-sync.yml` (new in `v0.4.0`) checks out `develop`
   on a pull-request event and runs `scripts/tracker_sync.py`, which a `v0.3.x` `develop` does not have, so
   `Relay` fails on every pull request until the sync is merged – which that failure prevents.

The fix ships in `v0.4.1` and must unblock products still on `v0.3.5`, whose base helper core cannot change.

## Clarifications

### Session 2026-12-11 (af-grilling; the maintainer)

- Q: Where do the exempting checks take the helper on a `sync/<N>-core-vX.Y.Z` head? → A: From core at the tag.
  On such a head (the tag: see the recorded plan answer below), the step takes `scripts/ci/sync_exemption.py`
  from the public core repository at that tag – the constant repository `AdamixD/ai-factory-core`, as `Core sync`
  uses, without a token. Every other head takes the merge base's helper, as today. When the tag's helper cannot be
  fetched, the merge base's helper decides (fail closed). The pull request's own code never decides. Rejected:
  the head's helper guarded only by `Core sync` (a pull request would change the rule for itself, against
  ADR-0064), and an intermediate `v0.3.6` release (two syncs per product, a release off `develop`, and the relay
  still needs `v0.4.1`).
- Q: (speckit-plan, recorded) Which tag names the core version to fetch? → A: The `vX.Y.Z` of the branch name, not
  the lock: the step then reads no content of the head, and the tag's helper refuses unless the head's lock names
  the same tag (ADR-0064), so the outcome is the one the maintainer chose.
- Q: Why does this reach a product still on `v0.3.5`? → A: GitHub runs a `pull_request` workflow from the pull
  request's merge ref, so the sync pull request to `v0.4.1` runs `v0.4.1`'s `ci.yml` and `review.yml`; the base's
  `Core sync` (`pull_request_target`) proves those files are exactly the tag's. No change to the base is needed.
- Q: How does the relay behave when the checked-out commit has no `scripts/tracker_sync.py`? → A: It passes with a
  notice that the Jira overlay is not synced yet and dispatches nothing – after a pull-request event and after a
  push alike. Rejected: skipping the relay on a sync head by its name (ADR-0042: a branch name never turns a
  check off).
- Q: How is the decision recorded? → A: A short ADR, status `proposed`, that refines ADR-0064's rule "product CI
  always puts the merge base's copy next to them"; ADR-0112 (number from the coordinator).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product on `v0.3.5` merges its sync to `v0.4.1` through its own train (Priority: P1)

The coordinator runs a product's merge train on the sync pull request to `v0.4.1` that `Product sync` opened. The
product's `develop` is on `v0.3.5`. `Spec artefacts`, `Catalogue` (react) and `Review record` pass as skipped
under ADR-0064, `Relay` passes with its notice, and the train merges once every other check is green.

**Why this priority**: both pilot products are stuck on `v0.3.5` today; no core release reaches them until this
works (the bug).

**Independent Test**: on the diffs of report-service #64 and formula-maker #106, the helper of the tag the head's
lock names says `exempt=true` where the base's says `exempt=false`; the workflow tests show the step picking the
tag's helper on a sync head.

**Acceptance Scenarios**:

1. **Given** a head `sync/<N>-core-v0.4.1` whose lock names `v0.4.1` and whose diff stays within the files of the
   sync, **When** `Spec artefacts`, `Catalogue` or `Review record` runs, **Then** it decides with `v0.4.1`'s helper
   from core and passes as skipped (ADR-0064).
2. **Given** the same pull request on a product whose `develop` has no `scripts/tracker_sync.py`, **When** `Relay`
   runs, **Then** it passes with a notice and dispatches nothing.
3. **Given** a sync head whose diff also carries a product file, **When** the checks run with the tag's helper,
   **Then** the exemption is refused, as today.

---

### User Story 2 - A pull request still cannot change the rule for itself (Priority: P1)

A contributor edits `scripts/ci/sync_exemption.py` in a pull request, or names a sync branch and a lock tag to
get the exemption. The exempting checks never run the pull request's copy of the helper.

**Why this priority**: the reason the helper came from the merge base (ADR-0064) must hold after the fix.

**Independent Test**: the workflow tests read every step that places the helper: it comes from the merge base or
from the constant core repository at a validated tag, never from the head's tree.

**Acceptance Scenarios**:

1. **Given** a head that is not `sync/<N>-core-vX.Y.Z`, **When** the checks run, **Then** the helper comes from the
   merge base, as today (none there: nothing is exempt).
2. **Given** a sync head whose lock names another tag than the branch, or no lock, **When** the checks run,
   **Then** the tag's helper refuses the exemption, as the merge base's does today.
3. **Given** a sync head whose branch names a valid tag that core does not have, or a network failure, **When**
   the checks run, **Then** a warning names the failed fetch and the merge base's helper decides.
4. **Given** a sync head whose lock names an older core than the merge base's lock, **When** the tag's helper
   decides, **Then** it refuses the exemption (a sync never downgrades core, ADR-0064).

---

### User Story 3 - Relay never blocks a pull request before the overlay arrives (Priority: P2)

Any pull request, or a push to `develop` or `main`, in a product whose checked-out commit has no
`scripts/tracker_sync.py` gets a green `Relay` with a notice.

**Why this priority**: besides the sync itself, any other pull request opened before the sync merges hits the same
failure; afterwards the bot exists and the relay works as before.

**Independent Test**: the workflow test reads the relay step: without the bot it prints a notice and exits 0
before reading the tracker.

**Acceptance Scenarios**:

1. **Given** a `develop` without `scripts/tracker_sync.py`, **When** a pull-request event runs `Relay`, **Then** it
   passes with the notice and dispatches nothing.
2. **Given** a `develop` with the bot and `external-tracker: jira`, **When** `Relay` runs, **Then** it dispatches as
   before (ADR-0109, ADR-0110).

---

### Edge Cases

- The tag's helper is older than the base's: impossible for an exempt pull request, because the tag's helper
  refuses a lock older than the merge base's; the fallback never widens the exemption.
- The lock at the head is not valid JSON: the tag's helper refuses with "not valid".
- A product made before US-13 (no `core-sync.yml` and no helper at the merge base): no `Core sync` would prove
  the head's files, so the tag's helper is not used and nothing is exempt, as before (ADR-0070; review R1-2).
- The tag exists but has no `scripts/ci/sync_exemption.py` (a core before US-13): no helper from the tag, the
  merge base's decides.
- The open `v0.4.0` sync pull requests (#64, #106) keep `v0.4.0`'s workflows, so they stay red; they are closed
  and `Product sync` of `v0.4.1` opens new ones (runbook).
- The merge train's own exemption check for a red base (`sync_exemption_of` in `scripts/merge-pr.sh`, ADR-0077)
  still takes the base's helper; it matters only on a red `develop` and is out of scope here (Bug #635 owns the
  script).
- Core itself never gets a sync pull request; its generated `review.yml` copy changes with the managed source
  and keeps working (a core head is never a sync head).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Each managed step that places the exemption helper next to a check (`Spec artefacts` in
  `stacks/common/managed/ci.yml`, `Catalogue` in `stacks/react/managed/ci.yml`, `Review record` and
  `Review summary` in `stacks/common/managed/review.yml`) MUST, on a head matching `sync/<N>-core-vX.Y.Z` whose
  merge base has `.github/workflows/core-sync.yml` (so the base's `Core sync` proves the head's files), take
  the helper from `AdamixD/ai-factory-core` at the tag `vX.Y.Z` of the branch – the helper itself exempts only when
  the head's `.factory/factory.lock` names that same tag – and otherwise the merge base's helper as today.
- **FR-002**: The core repository MUST be a constant of the workflow, never read from the lock or the pull
  request; the fetch MUST use no secret and no credentials, read the lock only as data, and never run code from
  the head before the helper is placed.
- **FR-003**: When the tag's helper cannot be fetched, the step MUST emit a warning naming the tag and place the
  merge base's helper (none: nothing is exempt).
- **FR-004**: The managed `tracker-sync.yml` relay MUST, when the checked-out commit has no
  `scripts/tracker_sync.py`, print a notice that the overlay is not synced yet, dispatch nothing and pass.
- **FR-005**: Core's generated copies of the managed files (`.github/workflows/review.yml`,
  `.github/workflows/tracker-sync.yml`) MUST be regenerated from the sources (ADR-0098).
- **FR-006**: `docs/runbooks/product-sync.md` MUST describe where the helper comes from and the path of a product
  on an older core whose sync pull request to an earlier release stays red (close it; the newer release's sync
  pull request replaces it). `docs/tech.md` MUST name the helper's source where it describes the exemption.
- **FR-007**: The decision MUST be recorded in an ADR (`proposed`) that refines ADR-0064.
- **FR-008**: Each step of FR-001 MUST print in its log where the helper it placed came from (core at the tag, the
  merge base, or none), so a reader of a red or skipped check sees which rule decided.

### Key Entities

- **Exemption helper** (`scripts/ci/sync_exemption.py`): decides ADR-0064's exemption; its logic does not change
  in this fix (its docstring names the new source).
- **Target tag**: the `vX.Y.Z` of a sync head's branch name; the head's `.factory/factory.lock` must name it for the helper to exempt.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On the diffs of report-service #64 and formula-maker #106, the helper of the head's tag (`v0.4.0`)
  says `exempt=true` and the base's (`v0.3.5`) `exempt=false`, reproduced locally.
- **SC-002**: The four steps' tests show no path by which the head's copy of the helper is placed.
- **SC-003**: A product on `v0.3.5` needs no manual step besides closing the stale `v0.4.0` sync pull request to
  merge its `v0.4.1` sync through the train (0 overrides, 0 hand merges, ADR-0070).
- **SC-004**: `Relay` passes on every pull request into a `develop` without the bot.

## Assumptions

- Core stays public (ADR-0046), so a product reads it without a token, as `Core sync` does.
- Release tags of core are not moved after publication (ADR-0060).
- A helper of core `>= v0.2.0` refuses a lock older than the merge base's (ADR-0064 since #199), so the tag's
  helper never widens the exemption by naming an old tag.
- `Product sync` of `v0.4.1` opens new sync pull requests `sync/<N>-core-v0.4.1` in both products (runbook
  section 5); the `v0.4.0` ones are closed by hand.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #640 | issue body and comment, 2026-12-11 | the two defects, the failing checks of report-service #64 and formula-maker #106 |
| ADR-0064 | Decision Outcome, "One decision, one script", "`Core sync` runs as on the base branch" | the exemption and why the helper came from the merge base |
| ADR-0070 | Decision Outcome | no override in the train: the fix must turn the checks green |
| ADR-0042 | Decision Outcome | no exemption by branch name alone |
| ADR-0046 | Decision Outcome | core is public and read without a token |
| ADR-0098 | Decision Outcome | core's generated copies of managed files |
| ADR-0109 | "Triggers" | the relay after a pull-request event |
| ADR-0110 | Decision Outcome | the relay after a push |
| #463 | US-43, PR #479 | `.github/skills/speckit-*/**` added to the Spec Kit paths in `v0.4.0` |
| FR-07 | register row (implemented) | sync pull requests from core into products |
| https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows#pull_request | GITHUB_SHA of `pull_request` | the workflow runs from the merge ref |
