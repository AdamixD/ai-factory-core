# Implementation Plan: Render step without screenshots, Polish baselines of the block, the whole footer after delete

**Branch**: `fix/76-baselines-render-labels-toast` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

A guard around the image count of the render step, with a test that runs the step under
`pipefail`; a `region` option of `checkState` used by the two Polish states; the toast closed
before "after delete" is checked; new baselines from CI.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (files outside `docs/`) |
| VII. Decisions | Pass – no new decision; ADR-0037 is accepted |
| VIII. English | Pass |

## Design

- `.github/workflows/ci.yml` (`Template smoke`) and `stacks/react/managed/ci.yml` (`Web`):
  `images=0` when `e2e/__screenshots__` is missing, else the `find` count.
- `scripts/tests/test_render_baselines_step.py`: run the step with `bash -e -o pipefail`;
  the `npx` stub creates the screenshot directory only when it renders images; a case without
  any screenshot directory for a passing and a failing re-render.
- `stacks/react/template/e2e/state.ts`: `checkState(page, state, { region })` compares
  `expect(region).toHaveScreenshot(...)` and saves `region.screenshot(...)` for `AF_SCREENSHOTS`.
- `stacks/react/template/e2e/states.spec.ts`: the two Polish states pass
  `{ region: page.getByRole("alert") }` (the error block with its retry).
- `stacks/react/template/e2e/tasks.spec.ts`: after asserting "2 tasks deleted", click the
  toast's "Close toast" and wait until it is hidden, then check "after delete".
- `docs/tech.md`: the visual baselines paragraph names `region`.
- Baselines: push, take the artefact `baselines` of the failing `Template smoke` run with
  `npm run e2e:accept -- <run id>` in `stacks/react/template/`.
