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
