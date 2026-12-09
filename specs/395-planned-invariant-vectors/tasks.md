# Tasks: A vector waits for its planned operation

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 Golden slice: the planned `PATCH /v1/items/{itemId}`, `ItemNote`, `BR-02`, `tests/vectors/note.json` and the mutation; record that the vector runner fails on `develop` (red; spec FR-004, SC-001)
- [x] T002 `stacks/fastapi/template/tests/vectors.py` and `test_invariants.py`: planned invariants wait for their entry (spec FR-001, FR-002)
- [x] T003 `stacks/fastapi/template/tests/test_vector_runner.py` (spec FR-003)
- [x] T004 `af-derive-model` step 7, `af-fastapi`, `docs/tech.md`, the stack's sections (spec FR-005)
- [ ] T005 The checks of `AGENTS.md`: the stack smoke and the golden run of `fastapi`, the unit tests (spec SC-002, SC-003)
- [ ] T006 The review round (`af-code-review`)
