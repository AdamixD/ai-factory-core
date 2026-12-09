# Implementation Plan: Point core's profile at the Jira project AF for the trial

**Branch**: `chore/430-core-jira-profile` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/430-core-jira-profile/spec.md`

## Summary

Turn the Jira overlay on in core's own profile for the trial T-50 (stage 1 of three): four keys
in `.factory/factory.yaml`, a core section in `docs/runbooks/jira-overlay.md` for the local
`bootstrap --dry-run` against project `AF`, rows T-50 and T-54 in `docs/roadmap.md`, one line in
`docs/tech.md`, and tests that pin both readers of core's profile to `jira` and run the dry-run
against a fake Jira shaped as `AF`.

Why it is safe today: the managed workflow `stacks/common/managed/tracker-sync.yml` reaches
products only (`stacks/common/stack.yaml`, `managed:`); core's `.github/workflows/` has none, and
`scripts/tests/test_tracker_sync_workflow.py` asserts that (spec 424) and greps core's workflows,
`scripts/ci/` and the merge train for any way to Jira. So the key starts no schedule, no push
job and no Environment in core; a missing `JIRA_TOKEN` cannot turn a check red. Stage 2 (after
US-36) copies the workflow into core in its own item (the maintainer, 2026-12-09) and changes that
assertion there.

## Technical Context

**Language/Version**: YAML profile; Python 3.12 standard library (test)
**Primary Dependencies**: generator profile loader (`generator/factory/profile.py`, spec 416); the
bot's reader `scripts/tracker_sync.py --print-tracker` (spec 424) – both read, neither changes
**Storage**: N/A
**Testing**: `unittest` in `scripts/tests/`; `uv run generator/factory_sync.py --check`
**Target Platform**: core's repository and its GitHub Actions CI
**Project Type**: configuration and documentation of core
**Performance Goals**: N/A
**Constraints**: no call to Jira from CI, the merge train or this session (FR-49, ADR-0078); no
token handled by an agent (GR-SEC-001, GR-SEC-004); `docs/roadmap.md` is shared with US-36 and
US-40 – only rows T-50 and T-54 change
**Scale/Scope**: 4 files changed, 2 test files added

## Constitution Check

- I (spec-driven): full path, spec directory `specs/430-core-jira-profile`, issue #430 – pass.
- II (`docs/` living state): runbook, `docs/tech.md` and roadmap updated in the same pull request – pass.
- III (stable IDs): T-54 reserved by the coordinator; no new FR, ADR or CR (ADR-0078 names no
  trial repository; the maintainer, 2026-12-09) – pass.
- IV (no fork of Spec Kit): no file under `.specify/` except the ignored `feature.json` – pass.
- V (one source): no generated file edited; the profile is a source – pass.
- VI (guardrails are checks): the new test pins the decision; CI `Generated files` validates the
  profile – pass.
- VII (decisions recorded): the maintainer's two answers in the spec's Clarifications and T-50's
  Notes – pass.
- VIII (English): every artefact in English – pass.

## Project Structure

### Documentation (this feature)

```text
specs/430-core-jira-profile/
├── spec.md
├── plan.md
├── tasks.md
├── review.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
.factory/factory.yaml                         # + external-tracker: jira, jira: {site, project, label}
scripts/tests/test_core_jira_profile.py       # new: the bot reads jira; dry-run against a fake AF writes nothing
generator/tests/test_core_jira_profile.py     # new: the generator reads jira
docs/runbooks/jira-overlay.md                 # + "Core's own trial" section (local dry-run against AF)
docs/tech.md                                  # Bot tracker-sync: core's profile has the overlay on, no workflow
docs/roadmap.md                               # T-50 rewritten, T-54 added
```

**Structure Decision**: separate test files, so the bot's test files that US-36 changes stay
untouched.

## Complexity Tracking

None.
