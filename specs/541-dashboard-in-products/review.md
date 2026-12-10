# Review record: 541-dashboard-in-products

## Round 1 – 2026-12-10 – `2e0c41b7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | generator/factory/product.py:713 | FR-008, SC-003 | `check()` never compares what is on disk under `.factory/dashboard/` with the archive: a file added there without a manifest entry passes `--check`, and sync leaves it in place, although the clarify answer requires an extra file to fail; no test covers it. | open |
| R1-2 | P1 | standards | generator/factory/product.py:110 | FR-008, FR-004 | `https_fetch` has no test (every test patches it): nothing pins 404 → `None`, another HTTP status → `OSError` and the size cap, on which `--check`'s fail-closed rule rests. | open |
| R1-3 | P1 | standards | generator/factory/product.py:444 | FR-010, FR-004 | Init's refusal path (`dashboard bundle: <reason>`) has no test showing that a refused bundle stops init before a bundle file, the manifest or the lock is written. | open |
| R1-4 | P1 | spec | stacks/common/stack.yaml:51 | AC US3/4 | No test shows that `scripts/factory_dashboard.py` is a managed file of a product and that the modules it imports are managed too. | open |
| R1-5 | P2 | standards | scripts/release.py:633 | – | A failed `git worktree remove --force` in `build_dashboard` is silent, although the docs say the worktree is removed in every case; warn and name the leftover worktree. | open |
| R1-6 | P3 | standards | scripts/release.py:692 | – | `_publish` takes eleven positional parameters and finds the dashboard asset by its position in a separate list. | open |
| R1-7 | P3 | standards | generator/factory/product.py:821 | – | `body()` decides whether a bundle is installed from the display text (`startswith("none")`) instead of data on `Report`. | open |
| R1-8 | P3 | standards | generator/tests/test_product_sync.py:241 | – | `served`, `fetched` and `fetch_failure` are reached through `self.__dict__` instead of being set in `setUp`. | open |
| R1-9 | P3 | spec | specs/541-dashboard-in-products/spec.md:213 | FR-008 | FR-008 downloads "when the lock has `assets.dashboard`"; the built `--check` downloads on every tagged check (404 = no bundle), which `docs/tech.md` describes; the spec is narrower than the code. | open |
| R1-10 | P3 | spec | docs/runbooks/product-sync.md:38 | T018 | The report line is `dashboard: …`, the body line `Dashboard: …` with an extra clause; the runbook and `docs/tech.md` say both carry the same line. | open |
| R1-11 | P3 | spec | specs/541-dashboard-in-products/plan.md:104 | plan.md | The plan's Project Structure still names changes to `generator/factory/init.py` and `generator/tests/test_init.py`, which tasks T015 and T016 moved. | open |

Verdict: blocked
