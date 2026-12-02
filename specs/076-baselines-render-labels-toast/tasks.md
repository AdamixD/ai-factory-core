# Tasks: Render step without screenshots, Polish baselines of the block, the whole footer after delete

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US1] Test cases without a screenshot directory under `pipefail` in `scripts/tests/test_render_baselines_step.py`; record that they fail on `develop` (SC-001). Red at e5771cb: 4 failures (both workflows, passing and failing re-render: exit 1 without a summary, no `images=`); green after 34a4b51
- [x] T002 [US1] Guard the image count in both workflows (FR-001)
- [x] T003 [US2] `checkState` option `region`; the Polish states use it; close the toast in "after delete"; `docs/tech.md` (FR-002..FR-005)
- [x] T004 [US2] New baselines from the CI run (`npm run e2e:accept -- <run id>`): run 46920896215 (workflow_dispatch at 82ebfa3), six images of the three states; its seventh, `catalogue.spec.ts/select-open-light.png` (213 pixels off by at most 6/255 inside the open Select popup), is rendering noise unrelated to #76 and not taken
- [ ] T005 Checks of `AGENTS.md`; `af-code-review` with axis `ui` on screenshots; `af-pr`
