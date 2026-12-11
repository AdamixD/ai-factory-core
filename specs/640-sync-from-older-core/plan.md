# Implementation Plan: A product on an older core merges its sync pull request through the train (#640)

**Branch**: `fix/640-sync-from-older-core` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/640-sync-from-older-core/spec.md`

## Summary

Two managed workflow fixes, shipped in core `v0.4.1`:

1. The four steps that place `sync_exemption.py` next to an exempting check (`Spec artefacts`, `Catalogue`,
   `Review record`, `Review summary`) take it, on a head `sync/<N>-core-vX.Y.Z` whose merge base has
   `core-sync.yml`, from public core at the tag
   `vX.Y.Z` (one `curl` of `raw.githubusercontent.com/AdamixD/ai-factory-core/refs/tags/vX.Y.Z/…`, no token), and
   otherwise from the merge base as today; a failed download warns and falls back to the merge base. The helper's
   logic is unchanged; the tag's helper requires the head's lock to name the same tag. Because a `pull_request`
   workflow runs from the merge ref, the sync pull request to `v0.4.1` runs these steps in a product still on
   `v0.3.5`, and the base's `Core sync` proves the workflow files are the tag's (research D1–D3).
2. The `tracker-sync` relay passes with a notice and dispatches nothing when the checked-out commit has no
   `scripts/tracker_sync.py` (research D5).

A `proposed` ADR refines ADR-0064's "the merge base's copy" rule; the runbook and `docs/tech.md` follow.

## Technical Context

**Language/Version**: GitHub Actions YAML with bash steps; Python 3.12 standard library (the helper and tests)

**Primary Dependencies**: `curl` and `git` on `ubuntu-latest` runners; the public raw content host of GitHub

**Storage**: N/A

**Testing**: `unittest` workflow tests that read the managed YAML and run its `run:` blocks in throwaway git
repositories with stub `curl` (`scripts/tests/test_core_sync_job.py`, `scripts/tests/test_tracker_sync_workflow.py`);
a local replay of both helpers on the real sync pull requests' diffs (quickstart)

**Target Platform**: product CI on GitHub-hosted runners; core's own generated `review.yml` and `tracker-sync.yml`

**Project Type**: process tooling (managed CI files of the factory)

**Performance Goals**: one extra HTTPS request of ~10 KB per exempting step on a sync head only

**Constraints**: no token or secret, no code of the head runs before the helper is placed, the core repository is a
constant (ADR-0064); `develop` stays fix-only for `v0.4.1` (patch)

**Scale/Scope**: 3 managed sources (`stacks/common/managed/ci.yml`, `review.yml`, `tracker-sync.yml`) and
`stacks/react/managed/ci.yml`; 2 generated core copies; tests; 1 ADR; runbook and tech docs

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | Bug #640, branch `fix/640-…`, full Spec Kit path | pass |
| II. `docs/` is the living state | runbook `product-sync.md` and `docs/tech.md` updated in this pull request | pass |
| III. Stable identifiers | ADR number from the coordinator (`next_id.py` across parallel branches) | pass |
| IV. No fork of Spec Kit | no file under `.specify/` except `feature.json` written by the specify step | pass |
| V. One source, two agents | managed sources edited; core's copies regenerated with `factory_sync.py` (ADR-0098) | pass |
| VI. Guardrails are checks | the rule stays in a tested helper; workflow tests pin the source of the helper | pass |
| VII. Decisions are recorded | a `proposed` ADR refining ADR-0064; ADR-0064 itself unchanged | pass |
| VIII. English, attributed | artefacts in English; `Co-Authored-By: Claude` | pass |

Post-design re-check: unchanged, pass.

## Project Structure

### Documentation (this feature)

```text
specs/640-sync-from-older-core/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/helper-source.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
stacks/common/managed/ci.yml             Spec artefacts: the helper-source block
stacks/common/managed/review.yml         Review record, Review summary: the same block
stacks/react/managed/ci.yml              Catalogue: the same block
stacks/common/managed/tracker-sync.yml   Relay: notice and exit 0 without the bot
.github/workflows/review.yml             generated copy (factory_sync.py)
.github/workflows/tracker-sync.yml       generated copy (factory_sync.py)
scripts/ci/sync_exemption.py             docstring only: where product CI takes it from
scripts/ci/check_catalogue_changes.py    docstring only
scripts/ci/check_review_record.py        docstring only
scripts/tests/test_core_sync_job.py      the helper-source block: identical in the four steps, run with stub curl
scripts/tests/test_tracker_sync_workflow.py   the relay without the bot
docs/adr/ADR-0112-*.md, docs/adr/README.md    the decision (ADR-0112, refines ADR-0064 and ADR-0110)
docs/runbooks/product-sync.md            section 4: helper source; the stale sync pull request of an older release
docs/tech.md                             the exemption paragraph names the helper's source
```

**Structure Decision**: no new script; the selection lives inline in the four steps (a script would be head code
choosing its own rule). A test keeps the four blocks byte-identical.

## Complexity Tracking

None.
