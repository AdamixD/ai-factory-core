# Review record: 547-product-dashboard-pages

## Round 1 – 2026-12-11 – `911157dd`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/common/managed/dashboard.yml:90 | FR-007 (spec 547) | The notice for a failed Pages read ("Pages could not be read (<cause>): nothing published.") names neither the setup step `pages` nor its runbook, as FR-007 requires; the contract and the runbook repeat the gap and the test asserts only the cause. | open |
| R1-2 | P1 | spec | specs/547-product-dashboard-pages/spec.md:110 | AC US1/5 | No test or recorded check shows that the published site's page loads `dashboard.json` from its own directory; the site test checks only where the files sit, and quickstart step 5's manual check has no recorded result. | open |
| R1-3 | P3 | spec | dashboard/src/test/dashboard.fixture.json:2199 | plan.md "Project Structure" | The diff changes files plan.md and tasks.md do not name (the dashboard fixture, `skills/af-factory/references/status.md`, `skills/af-setup/SKILL.md`), and plan.md's Constraints say "no change to `dashboard/`". | open |
| R1-4 | P3 | spec | scripts/factory_status.py:108 | contracts/setup-step-pages.md | The step's `check` text differs in wording from the contract's example. | open |
| R1-5 | P3 | standards | scripts/factory_status.py:832 | – | `pages_fact` reads an answer of `repos/<repo>/pages` that is not an object as `todo` "builds from a branch"; the file's convention turns an unexpected answer into unknown. | open |
| R1-6 | P3 | standards | scripts/factory_status.py:825 | – | An `INTERNAL` repository gets the reason "a private repository never publishes to Pages"; the runbook says "private (or internal)". | open |
| R1-7 | P3 | standards | skills/af-setup/evals/fixture.py:172 | – | The own-repository `repo view` branch repeats the `--json` selection, `--jq` handling and print of the branch above it. | open |

Verdict: blocked
