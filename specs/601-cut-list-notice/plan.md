# Implementation Plan: The cut-list notice only when GitHub actually cut a list (#601)

**Branch**: `fix/601-cut-list-notice` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/601-cut-list-notice/spec.md`

## Summary

The dashboard contract asks GitHub for one record more than it shows. It marks the open pull request
list or the open issue list as cut only when that extra record arrives. For an open pull request
whose count of changed files exceeds the files GitHub listed, it reads the whole file list once. It
names the pull request only when that read still leaves files out. A new required object
`github.cut` (`pull_requests`, `issues`, `files`) says what was cut, and `github.truncated` becomes
"any of them". The live layer probes one record past its page instead of treating a full page as
cut. `GitHubNotice` renders one line per cut list. Research: [research.md](research.md); the
contract: [data-model.md](data-model.md) and [contracts/github-cut.md](contracts/github-cut.md); how
to check it: [quickstart.md](quickstart.md).

## Technical Context

**Language/Version**: Python 3.14 standard library (`scripts/factory_dashboard.py`); TypeScript 5 /
React 19 (`dashboard/`, Node 26)

**Primary Dependencies**: `gh` (GitHub CLI) for the snapshot's reads, the anonymous GitHub REST API
for the live layer (ADR-0084); the catalogue's `Alert` for the notice

**Storage**: `dashboard.json` (schema 2), described by `dashboard/dashboard.schema.json`

**Testing**: `scripts/tests/test_factory_dashboard.py` (unittest with the `gh` stub, taught `--limit`
and the files endpoint); Vitest (`dashboard/src/api/live.test.ts`, a view test of `GitHubNotice`);
the fixture's schema drift test

**Target Platform**: the static dashboard (local `factory dashboard` and the CI snapshot on Pages)

**Project Type**: a core tool (contract script) and its web application

**Performance Goals**: no extra GitHub call when no list is cut, except one `gh api --paginate` per
open pull request whose files GitHub did not list in full. The live layer makes one extra request
only when it reads a full page of 100 open pull requests.

**Constraints**: schema stays 2 (additive, `cut` required because the generator always writes it, as
`release.since_total` in spec 575). Shared files (`dashboard.schema.json`,
`src/test/dashboard.fixture.json`, `src/lib/text/*`, `docs/tech.md`) get only local, additive edits,
because other dashboard work runs in parallel (T-86, T-91).

**Scale/Scope**: 2 open pull requests and 58 open issues today; one pull request (#596) with 116 files
on GitHub.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 601, Bug #601 – pass.
- II (`docs/` living state): `docs/tech.md` (the contract's `github` part and the live layer)
  updated in the same pull request; specs 200 and 436 stay as merged records – pass.
- III (stable IDs): no new FR, NFR, CR or ADR; cites FR-33, ADR-0062, ADR-0084 – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): the dashboard is core's own application; no generated file changes – pass.
- VI (guardrails are checks): contract tests at, below and above each limit, the failing files read,
  the schema validation of the fixture, live-layer and view tests in CI – pass.
- VII (decisions recorded): the decisions are in research.md and issue #601; no architectural
  decision (the contract stays schema 2, the reads stay `gh`) – pass.
- VIII (English, attributed): artefacts in English; the Polish dictionary is data in its language –
  pass.

Re-check after Phase 1: unchanged – pass.

## Project Structure

### Documentation (this feature)

```text
specs/601-cut-list-notice/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── github-cut.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/factory_dashboard.py            # read_github (limit + 1, changedFiles, full file reads), shape_github (cut), empty_github
scripts/tests/test_factory_dashboard.py # gh stub: --limit, api …/pulls/N/files; tests at, below and above each limit
dashboard/dashboard.schema.json         # github.cut (required)
dashboard/src/domain/dashboard.ts       # the GitHub type gets cut
dashboard/src/api/live.ts               # the probe past a full page; applyOverlay derives cut and truncated
dashboard/src/api/live.test.ts          # exactly 100, 101, overlay of cut files
dashboard/src/lib/view.tsx              # GitHubNotice: one line per cut list
dashboard/src/lib/view.test.tsx         # (new, or the nearest existing view test) the notice's lines
dashboard/e2e/overview.spec.ts          # (review round 1) the cut state in English and Polish, with its baselines
dashboard/parity.rules.test.ts          # (review round 1) the notice's limits against PR_LIMIT and ISSUE_LIMIT
dashboard/src/lib/text/en.ts, pl.ts     # the lines
dashboard/src/test/dashboard.fixture.json  # cut, all false/empty
docs/tech.md                            # the contract's github part; the live layer's cut
```

**Structure Decision**: the existing contract script and dashboard application; no new module.

## Complexity Tracking

None.
