# Change requests – ai-factory-core

Changes to the requirements after the baseline: the requirement was accepted.
The `af-requirements` skill maintains it; the format is in its
`references/change-requests.md`.

Rules:
- IDs `CR-NNN` are never reused; new rows are appended with the next free ID on `develop`.
- Type: `add`, `change` or `withdraw`. Status: `proposed → accepted | rejected`.
- The register's Source column, `docs/roadmap.md` and acceptance records cite a change
  request by its ID; CI (`Document IDs`) rejects duplicate and unknown CR IDs.

| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |
|---|---|---|---|---|---|---|---|
| CR-001 | The review gate checks the record rule by rule, the lean path has a checked review line, and a review comment shows the result in the pull request | change | FR-19 → FR-25 | ADR-0041 (accepted by the maintainer 2026-12-02) | `scripts/ci/check_review_record.py`, `scripts/ci/review_summary.py`, `.github/workflows/review.yml`, `af-code-review`, `af-pr`, `docs/tech.md` | #91 | accepted |
| CR-002 | Work is typed: the roadmap keeps the current epic with its user stories and tasks and finished epics in Done, and creates typed sub-issues; triage treats an NFR violation as a defect and types bugs and requirements changes | change | FR-14 → FR-26, FR-21 → FR-27 | ADR-0040, ADR-0043 (both accepted by the maintainer 2026-12-02) | `af-roadmap`, `af-triage`, `af-requirements`, `af-factory`, `af-prototype`, `scripts/ci/check_roadmap.py`, `scripts/factory_status.py`, issue forms, GLOSSARY, `docs/tech.md` | #106 | accepted |
| CR-003 | The data model has three levels with fixed formats: the conceptual model from product grilling, the logical model and DDL generated from it and checked in CI; the logical model changes through `af-derive-model` from P3 to P5 | change | FR-16 → FR-28 | ADR-0038, ADR-0039 (accepted by the maintainer 2026-12-02) | `af-grilling`, `af-derive-model`, `af-requirements`, `af-roadmap`, `af-factory`, `af-code-review` axis `data`, `scripts/data_model_ddl.py`, product CI `Data model`, file class `data`, eval fixtures, GLOSSARY, `docs/tech.md`, `docs/structure.md` | #110 | accepted |
| CR-004 | A user-visible defect is at least P1 and may move to a Bug (`bug:`); rounds after the third are narrow, one escalation covers rounds 4 and 5, and the gate and the review comment check and show both | change | FR-25 → FR-30 | ADR-0056 (accepted by the maintainer 2026-12-05) | `af-code-review` (severity, `axis-ui.md`, rounds, statuses, `review-record.md`), `af-pr`, agent `af-reviewer`, `scripts/ci/check_review_record.py`, `scripts/ci/review_summary.py`, eval fixtures, GLOSSARY, `docs/tech.md`, `AGENTS.md` | #170 | accepted |
| CR-005 | Core keeps its roadmap in the `af-roadmap` format with its own stages (KM2–KM5), checked in its CI and read by the router, whose roadmap gates apply to core as to a product | change | FR-26 → FR-31 | ADR-0044 (accepted by the maintainer 2026-12-02) | `af-roadmap` (scope, core stages, `roadmap-format.md`), `af-factory` (`paths.md`, `status.md`), `scripts/ci/check_roadmap.py`, `scripts/factory_status.py`, core CI `Roadmap`, eval fixtures, `docs/roadmap.md`, GLOSSARY, `docs/tech.md`, `AGENTS.md` | #184 | accepted |
| CR-006 | Release versioning gets its own requirement – the version computed from the commits, a `CHANGELOG.md` section from a release-prep pull request, an annotated tag with the notes and a GitHub Release – and a pull request that changes only the root `CHANGELOG.md` takes the lean path | change | FR-32, NFR-08 → NFR-10 | ADR-0060 (proposed); maintainer in the grilling of #198, 2026-12-05 | `scripts/merge-pr.sh` or a release script beside it, `cliff.toml`, `CHANGELOG.md`, `.github/` release pull request template, `scripts/ci/check_spec_artifacts.py`, `af-merge`, `docs/runbooks/release.md`, `docs/tech.md` (pin, release versioning), `AGENTS.md` (lean path); roadmap T-17, US-12 | #218 | proposed |
