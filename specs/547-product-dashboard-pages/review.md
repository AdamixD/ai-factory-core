# Review record: 547-product-dashboard-pages

## Round 1 – 2026-12-11 – `911157dd`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/common/managed/dashboard.yml:90 | FR-007 (spec 547) | The notice for a failed Pages read ("Pages could not be read (<cause>): nothing published.") names neither the setup step `pages` nor its runbook, as FR-007 requires; the contract and the runbook repeat the gap and the test asserts only the cause. | fixed in `3da0cbee` |
| R1-2 | P1 | spec | specs/547-product-dashboard-pages/spec.md:110 | AC US1/5 | No test or recorded check shows that the published site's page loads `dashboard.json` from its own directory; the site test checks only where the files sit, and quickstart step 5's manual check has no recorded result. | fixed in `3da0cbee` |
| R1-3 | P3 | spec | dashboard/src/test/dashboard.fixture.json:2199 | plan.md "Project Structure" | The diff changes files plan.md and tasks.md do not name (the dashboard fixture, `skills/af-factory/references/status.md`, `skills/af-setup/SKILL.md`), and plan.md's Constraints say "no change to `dashboard/`". | fixed in `3da0cbee` |
| R1-4 | P3 | spec | scripts/factory_status.py:108 | contracts/setup-step-pages.md | The step's `check` text differs in wording from the contract's example. | fixed in `3da0cbee` |
| R1-5 | P3 | standards | scripts/factory_status.py:832 | – | `pages_fact` reads an answer of `repos/<repo>/pages` that is not an object as `todo` "builds from a branch"; the file's convention turns an unexpected answer into unknown. | fixed in `3da0cbee` |
| R1-6 | P3 | standards | scripts/factory_status.py:825 | – | An `INTERNAL` repository gets the reason "a private repository never publishes to Pages"; the runbook says "private (or internal)". | fixed in `3da0cbee` |
| R1-7 | P3 | standards | skills/af-setup/evals/fixture.py:172 | – | The own-repository `repo view` branch repeats the `--json` selection, `--jq` handling and print of the branch above it. | fixed in `3da0cbee` |

Verdict: blocked

## Round 2 – 2026-12-11 – `3da0cbee`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/tests/test_dashboard_workflow.py:287 | AC US1/5 | The built-bundle test skips without `dashboard/dist`, and CI's `Sources` job, which runs `scripts/tests`, builds no dashboard, so the sub-path check never runs in CI; the test does not say so. | fixed in `d629c235` |
| R2-2 | P3 | standards | scripts/tests/test_dashboard_workflow.py:291 | – | The test imports `functools`, `shutil`, `threading`, `urllib.request` and `http.server` in its body while the file imports at module level, and `class Quiet` follows the line above it without a blank line. | fixed in `d629c235` |
| R2-3 | P3 | spec | skills/af-factory/references/status.md:146 | FR-010 (spec 547) | The `pages` rules there name only "a private repository never publishes to Pages" and not the internal reason or the unknown case of an answer that is not an object, which the delta added. | fixed in `d629c235` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `d629c235`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/tests/test_dashboard_workflow.py:293 | – | The new docstring cites "(review R2-1)", an ID that means something only inside this pull request's review record; the reason for the skip, already given, is enough. | deferred: #602 |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `003061a5`

Kind: technical – ci: CI `Init smoke` failed on the merged branch because its offline setup-list assertion in `.github/workflows/ci.yml` did not expect the new step `pages`.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | .github/workflows/ci.yml:488 | tasks.md T017 | The change to the `Init smoke` setup-list assertion serves the spec, but neither plan.md nor tasks.md names `.github/workflows/ci.yml`. | deferred: #602 |

Verdict: pass with remarks

## Round 5 – 2026-12-11 – `5d66d564`

Kind: technical – base merge: develop's T-66 (#606, the `vscode` setup step) conflicted with the `pages` setup step in `scripts/factory_status.py`, its tests, `.github/workflows/ci.yml`, `docs/tech.md`, `skills/af-setup/SKILL.md` and `skills/af-factory/references/status.md`; both sides were kept and the generated copies regenerated.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
