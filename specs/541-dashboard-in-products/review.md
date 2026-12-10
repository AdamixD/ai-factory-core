# Review record: 541-dashboard-in-products

## Round 1 – 2026-12-10 – `2e0c41b7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | generator/factory/product.py:713 | FR-008, SC-003 | `check()` never compares what is on disk under `.factory/dashboard/` with the archive: a file added there without a manifest entry passes `--check`, and sync leaves it in place, although the clarify answer requires an extra file to fail; no test covers it. | fixed in `7b87314d` |
| R1-2 | P1 | standards | generator/factory/product.py:110 | FR-008, FR-004 | `https_fetch` has no test (every test patches it): nothing pins 404 → `None`, another HTTP status → `OSError` and the size cap, on which `--check`'s fail-closed rule rests. | fixed in `7b87314d` |
| R1-3 | P1 | standards | generator/factory/product.py:444 | FR-010, FR-004 | Init's refusal path (`dashboard bundle: <reason>`) has no test showing that a refused bundle stops init before a bundle file, the manifest or the lock is written. | fixed in `7b87314d` |
| R1-4 | P1 | spec | stacks/common/stack.yaml:51 | AC US3/4 | No test shows that `scripts/factory_dashboard.py` is a managed file of a product and that the modules it imports are managed too. | fixed in `7b87314d` |
| R1-5 | P2 | standards | scripts/release.py:633 | – | A failed `git worktree remove --force` in `build_dashboard` is silent, although the docs say the worktree is removed in every case; warn and name the leftover worktree. | fixed in `7b87314d` |
| R1-6 | P3 | standards | scripts/release.py:692 | – | `_publish` takes eleven positional parameters and finds the dashboard asset by its position in a separate list. | fixed in `7b87314d` |
| R1-7 | P3 | standards | generator/factory/product.py:821 | – | `body()` decides whether a bundle is installed from the display text (`startswith("none")`) instead of data on `Report`. | fixed in `7b87314d` |
| R1-8 | P3 | standards | generator/tests/test_product_sync.py:241 | – | `served`, `fetched` and `fetch_failure` are reached through `self.__dict__` instead of being set in `setUp`. | fixed in `7b87314d` |
| R1-9 | P3 | spec | specs/541-dashboard-in-products/spec.md:213 | FR-008 | FR-008 downloads "when the lock has `assets.dashboard`"; the built `--check` downloads on every tagged check (404 = no bundle), which `docs/tech.md` describes; the spec is narrower than the code. | fixed in `7b87314d` |
| R1-10 | P3 | spec | docs/runbooks/product-sync.md:38 | T018 | The report line is `dashboard: …`, the body line `Dashboard: …` with an extra clause; the runbook and `docs/tech.md` say both carry the same line. | fixed in `7b87314d` |
| R1-11 | P3 | spec | specs/541-dashboard-in-products/plan.md:104 | plan.md | The plan's Project Structure still names changes to `generator/factory/init.py` and `generator/tests/test_init.py`, which tasks T015 and T016 moved. | fixed in `7b87314d` |

Verdict: blocked

## Round 2 – 2026-12-10 – `7b87314d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | generator/factory/product.py:427 | FR-008 | Two branches of `stray_bundle_files` have no test: a linked directory under `.factory/dashboard/` (listed, not entered) and a `.factory/dashboard` that is itself a link or a plain file. | fixed in `828585d9` |
| R2-2 | P3 | standards | generator/tests/test_product_sync.py:1561 | – | `HttpsFetch` imports `io` and `urllib.error` inside its methods (`urllib.error` twice), and `answer()` repeats the URL instead of `self.URL`. | fixed in `828585d9` |

Verdict: blocked

## Round 3 – 2026-12-10 – `828585d9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-10 – `4b866394`

Kind: technical – ci: CI `Roadmap` fails because, with US-17 `done`, every item citing FR-34 has ended (ADR-0076), so FR-34 was set `implemented`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | spec | docs/requirements/requirements.md:58 | II, FR-34, ADR-0062 | FR-34 is set `implemented`, but its criterion's product part – graph nodes for the data model's entities and the contract in products (also ADR-0062) – is not built (`dashboard/dashboard.schema.json` node types and `graph()` in `scripts/factory_dashboard.py` have none) and no roadmap item plans it, so the register would state something false. | fixed in `c7dc23bd` |

Verdict: blocked

## Round 5 – 2026-12-10 – `c7dc23bd`

Escalated: 1. Zgoda

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-sonnet-5-5

No findings.

Verdict: pass
