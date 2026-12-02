# Tasks: Render step without screenshots, Polish baselines of the block, the whole footer after delete

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 [US1] Test cases without a screenshot directory under `pipefail` in `scripts/tests/test_render_baselines_step.py`; record that they fail on `develop` (SC-001)
- [ ] T002 [US1] Guard the image count in both workflows (FR-001)
- [ ] T003 [US2] `checkState` option `region`; the Polish states use it; close the toast in "after delete"; `docs/tech.md` (FR-002..FR-005)
- [ ] T004 [US2] New baselines from the CI run (`npm run e2e:accept -- <run id>`)
- [ ] T005 Checks of `AGENTS.md`; `af-code-review` with axis `ui` on screenshots; `af-pr`
