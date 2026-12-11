# Implementation Plan: The product dashboard snapshot on GitHub Pages

**Branch**: `feat/547-product-dashboard-pages` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/547-product-dashboard-pages/spec.md`

## Summary

A product gets a managed workflow `.github/workflows/dashboard.yml` (source
`stacks/common/managed/dashboard.yml`, one `managed:` line in `stacks/common/stack.yaml`). Its job
`Dashboard snapshot` builds `dashboard.json` with the managed `scripts/factory_dashboard.py`, puts it
beside the installed bundle of `.factory/dashboard/` in a site directory of the run, uploads it as the
artefact `dashboard-snapshot`, and decides in one shell step (`Decide the publication`) whether to
publish: the bundle is installed, the event is a push to or a dispatch on `develop`, the repository is
not private, and GitHub says Pages builds from GitHub Actions. Every "no" is a notice and the run
passes. The job `Dashboard on Pages` deploys only on that decision; when its deployment fails, a last
step names the setup step `pages` and the fix of the one setting that is not checked (the
`github-pages` environment). `scripts/factory_status.py` gains the setup step `pages` after
`rulesets`: a local decision (no dashboard workflow → `n/a`) and a reader (visibility from the
repository call it already makes; the Pages site; the `github-pages` environment). The wizard's step
table, the product-sync runbook, `docs/tech.md`, `docs/structure.md` and roadmap row T-86 follow.

## Technical Context

**Language/Version**: Python 3 standard library (`scripts/factory_status.py`, the tests); Bash in the
workflow's `run:` blocks; GitHub Actions YAML.

**Primary Dependencies**: `gh` on the runner and on the developer's machine; the actions core's
`dashboard.yml` already pins (`actions/checkout`, `actions/upload-artifact`,
`actions/upload-pages-artifact`, `actions/configure-pages`, `actions/deploy-pages`), at the same SHAs.

**Storage**: none; the site is a directory under `$RUNNER_TEMP`.

**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (new
`test_dashboard_workflow.py`, extended `test_factory_status.py`); the generator tests and the
`factory init` smoke; `uv run generator/factory_sync.py --check`; the af-setup eval fixture.

**Target Platform**: GitHub-hosted `ubuntu-latest` runners of products (as the other managed jobs).

**Project Type**: platform tooling (a managed workflow and a CLI state script).

**Performance Goals**: the snapshot job adds one `gh api` call to the document build; the setup list
adds at most three calls for the step (the third only for custom branch policies).

**Constraints**: no Node in products (ADR-0062); no write token on a pull request (no
`pull_request_target`, no `workflow_run`); a private repository never publishes (ADR-0062, FR-33);
a setting never fails a run except the hand-changed environment (spec Clarifications, clarify
session); no change to `dashboard/` (except its generated test document, which holds the setup list;
review R1-3), `scripts/factory_dashboard.py`, core's
`.github/workflows/dashboard.yml` or the product template docs (T-66).

**Scale/Scope**: one new workflow (2 jobs), one setup step, about 6 files of docs and tests.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 547, issue #547, roadmap T-86 (row added by this
  pull request through `af-roadmap`) – pass.
- II (`docs/` living state): `docs/runbooks/product-sync.md` (new section), `docs/tech.md` (the
  dashboard's product snapshot), `docs/structure.md` (the new managed workflow),
  `skills/af-setup/references/steps.md` and roadmap row T-86 change in the same pull request – pass.
- III (stable IDs): no new FR, NFR, CR or ADR; the setup step id `pages` is new, the other ids, actors
  and their order stay (spec 513's contract) – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): `skills/af-setup/references/steps.md` is a skill source; the generated
  copies come from `uv run generator/factory_sync.py`, and `--check` stays green – pass.
- VI (guardrails are checks): the publication rule (private, branch, event) is in the workflow's
  conditions and tested by reading and running its steps; the setup step is code with tests – pass.
- VII (decisions recorded): ADR-0062 (publication, distribution), ADR-0101 (setup list), ADR-0100
  (the yes in the session); the spec's Clarifications hold the grilling and the clarify answer – pass.
- VIII (English, attributed, reviewable): artefacts in English; commits with `Co-Authored-By` – pass.

Post-design re-check: unchanged (research R1–R10; no violation).

## Project Structure

### Documentation (this feature)

```text
specs/547-product-dashboard-pages/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── dashboard-workflow.md   # the product workflow: triggers, jobs, decision, notices
│   └── setup-step-pages.md     # the setup list's step pages
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
stacks/common/managed/dashboard.yml      # new: the product workflow (-> .github/workflows/dashboard.yml)
stacks/common/stack.yaml                 # one managed: line after tracker-sync.yml
scripts/factory_status.py                # SETUP_STEPS + local_decision + pages_fact + visibility
scripts/tests/test_dashboard_workflow.py # new: reads and runs the workflow's steps
scripts/tests/test_factory_status.py     # the step's states, the list's order, the calls
skills/af-setup/references/steps.md      # one row of the step table
skills/af-setup/evals/fixture.py         # the stub answers the new step's calls (if its products need it)
skills/af-setup/SKILL.md                 # one line: pages is an agent step
skills/af-factory/references/status.md   # the setup list's order, the pages rules, the call bound
dashboard/src/test/dashboard.fixture.json  # regenerated: the contract script's output holds the setup list
docs/runbooks/product-sync.md            # new section "The dashboard on Pages"
docs/tech.md, docs/structure.md          # local lines
docs/roadmap.md                          # row T-86 (af-roadmap)
```

**Structure Decision**: the managed workflow sits beside the other managed workflows of the common
layer; the setup step follows the shape T-67 gave `rulesets` (a tuple in `SETUP_STEPS`, a local
decision, a reader in `read_setup_facts`).

## Complexity Tracking

No violation.
