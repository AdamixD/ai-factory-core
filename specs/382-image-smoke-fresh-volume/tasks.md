# Tasks: Image smoke on a fresh PostgreSQL volume

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 The golden step `image smoke, fresh volume` in `stacks/fastapi/golden/golden.py`; run its command on a product from `develop` and record that it fails (red; spec FR-003, SC-001)
- [x] T002 `stacks/fastapi/managed/api/scripts/image_smoke.py`: `db` from the product's values, `--no-recreate`, `migrate` removed before `up app` (spec FR-001, FR-002)
- [x] T003 `docs/tech.md`: the golden run's fresh-volume step (spec FR-004)
- [ ] T004 The checks of `AGENTS.md`: the fresh-volume smoke in a new product, the stack smoke and the golden run of `fastapi`, the init smoke, the template smoke of `react`, the unit tests (spec SC-002, SC-003)
- [ ] T005 The review round (`af-code-review`)
- [x] T006 Review round 1: the golden steps check that `db` is not recreated, that an earlier `migrate` container is not reused, and that no throwaway database is left; `env_files` always passes the overrides (R1-1 to R1-4)
