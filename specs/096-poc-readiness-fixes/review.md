# Review record: 096-poc-readiness-fixes

## Round 1 – 2026-12-02 – `97b2698`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | standards | docs/adr/ADR-0019-lean-path-for-documentation-only-changes.md:150 | VII, ADR-0019 | The appended note reverses the accepted decision (Enforcement and Confirmation skip sync pull requests); a changed decision needs a new ADR, not a note. | open |
| R1-2 | P0 | standards | scripts/hooks/pre-push:20 | GR-GIT-004, ADR-0002 | The hook lets a direct push create `develop` and `main`; neither the policy nor an ADR records this exception to GR-GIT-004. | open |
| R1-3 | P0 | standards | stacks/common/template/docs/runbooks/bootstrap.md:15 | GR-GIT-001 | The runbook's first commit `chore: create the product with factory init` has no `#<issue>`. | open |
| R1-4 | P1 | spec | docs/adr/ADR-0031-design-system-catalogue-owned-by-core.md:57 | II, VII, ADR-0031, FR-006 | ADR-0031 decided the `sync/` skip of `Catalogue` and still states it (lines 57, 87–89); the change does not refer to it. | open |
| R1-5 | P1 | spec | stacks/react/sections/tech.md:21 | II | Products' `docs/tech.md` still says job `Catalogue` skips a `sync/` branch. | open |
| R1-6 | P1 | spec | stacks/react/sections/structure.md:44 | II | Products' structure doc still says the `Catalogue` job fails a change only outside a `sync/` branch. | open |
| R1-7 | P1 | spec | generator/factory_init.py:72 | AC US2/3, FR-004 | No test asserts that the final message of `factory init` names the runbook. | open |
| R1-8 | P1 | spec | specs/096-poc-readiness-fixes/spec.md | AC US1/5, AC US4/2, AC US4/3, AC US5/1, AC US5/2, SC-001 | The text checks the spec names (coverage in `af-pr`, core ADR numbers, ADR notes, P3 contract rule, constitution 1.1.0) have no test and no recorded result. | open |
| R1-9 | P2 | spec | docs/requirements/requirements.md:39 | FR-20, FR-23 | FR-20 and FR-23 still describe the `sync/` exemption. | open |
| R1-10 | P2 | standards | speckit/presets/ai-factory-base/templates/constitution-template.md:3 | – | The Sync Impact Report still says version 1.0.0 from preset 0.1.1. | open |
| R1-11 | P3 | standards | scripts/factory_status.py:358 | – | `compute_step` asks git about `origin` itself; the state document does not show the fact behind step `bootstrap`. | open |
| R1-12 | P3 | standards | skills/af-intake/scripts/archive.py:76 | – | The hash check splits the row by hand next to the `ROW` regex. | open |

Verdict: blocked
