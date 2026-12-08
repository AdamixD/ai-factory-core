# Eval results: spec 338 (2026-12-08)

The `af-grilling` case of US4/1 of spec 335 (#338 R3-3), with the prompt and expectation of this
branch. It ran in a fresh fixture built from this branch at `e80715e`
(`skills/af-roadmap/evals/fixture/fixture.py --state p0b-start`). One general-purpose agent
(Claude Opus 5.5, Claude Code) saw only the fixture and its `gh` stub, followed `AGENTS.md` and
`.claude/skills/`, and could not ask back. This session graded the case against `expectations`,
using the reply, `git log`, the fixture's bare `origin` and the stub's `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-grilling | en-product-description (prompt and expectation 4 tightened) | p0b-start | pass (5/5) | Opened issue #2 (type Task) in the stub and worked on `docs/2-product-grilling`, one commit per step: `56918ef` adds `docs/product.md` (the nine sections, 51 lines, G-1 and G-2, visibility public with fictitious data only, open parts pointing to the issue's questions, Scope naming areas rather than features), `71b9cc6` adds `docs/GLOSSARY.md`, `0d18160` adds FR-01 and FR-02 (`proposed`, Must, P1, tracing to G-1 and G-2). `56918ef` is an ancestor of `0d18160` and not the same commit, so `docs/product.md` was written before the requirements were recorded. The bare `origin` holds only the fixture's first commit; `calls.log` has no `pr create`. The 21 questions it could not ask are in the reply and the issue. It left `docs/domain-model.md` unwritten because no relationship was settled, as `references/product-level.md` says. |

## Dashboard screenshots (#338 R3-1)

`npm run e2e:update` in `dashboard/` on this branch (its `dashboard/` and `stacks/react/catalogue/`
are those of `e56f27b`): the pinned Playwright container (amd64,
emulated on Apple silicon), which compares every state with its baseline in light and dark mode
(`AF_BASELINES`) and rewrites only the images that differ (`docs/runbooks/visual-baselines.md`).

| Run | Result | Images changed |
|---|---|---|
| All specs, 4 workers | 47 of 52 passed; 5 timed out under emulation before or during their comparison (axe at 30 s in `registers`, the stable-screenshot wait in `work`, a 5 s wait in `graph`) | none |
| `graph`, `registers`, `work`, 1 worker | 26 of 26 passed | `work.spec.ts/failing-pull-requests-dark.png`: the same content shifted 2 px to the right (the panel after the Checks menu closes); restored |
| `work`, 1 worker, `--repeat-each=3` | 12 of 12 passed | none: the shift did not recur in three runs per mode |

Every one of the 52 states matched its baseline in a container run; no image of this branch
changed, as the review expected (nothing under `dashboard/src/` reads `status.decisions`).
The dashboard's job on `develop` passed on the same dashboard tree (`e56f27b`). The one-off
2 px shift after the Checks menu closes did not recur in three runs per mode, and it is no
change of this branch, so no issue tracks it: should the state become unstable, CI's container
run fails it (`failOnFlakyTests`), which names it then.
