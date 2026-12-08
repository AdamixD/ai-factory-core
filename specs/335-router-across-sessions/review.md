# Review record: 335-router-across-sessions

## Round 1 – 2026-12-08 – `d7e2296`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/common/template/AGENTS.md | FR-007 (spec 335) | FR-007 requires the product's hand-written `AGENTS.md` part to say that IDs for branches not yet pushed are allocated by whoever coordinates parallel sessions; only core's `AGENTS.md` changed, and neither the template `AGENTS.md` nor `stacks/common/agents-block.md` mentions `next_id.py`. | fixed in `8fa27a5` |
| R1-2 | P1 | spec | skills/af-pr/SKILL.md:44 | AC US2/3 | Scenario US2/3 (`af-pr` lists the `proposed` ADRs and rows a branch adds, non-blocking) has no test and no recorded check. | fixed in `8fa27a5` |
| R1-3 | P1 | spec | skills/af-adr/SKILL.md:35 | AC US3/4 | Scenario US3/4 (`af-adr`, `af-requirements`, `af-roadmap` take new IDs from `next_id.py`) has no test and no recorded eval; `test_next_id.py` covers only the script. | carried: R2-1 |
| R1-4 | P1 | spec | skills/af-grilling/references/product-level.md:33 | AC US4/1, AC US4/3, AC US4/4 | Scenarios US4/1 (product grilling writes `docs/product.md` before the requirements), US4/3 (a change request that alters goals, scope or users updates it) and US4/4 (the bootstrap runbook asks for the visibility) have no test and no recorded check. | fixed in `8fa27a5` |
| R1-5 | P2 | ui | dashboard/src/test/dashboard.fixture.json:1176 | ADR-0037 | No screenshots were captured (the dashboard's dependencies could not be installed within the disk limit); the axis was reviewed from the code only. No code under `dashboard/src/` reads `status.decisions`, so no screen should change. | carried: R2-2 |
| R1-6 | P3 | standards | scripts/factory_status.py:156 | – | `read_decisions` parses the register's Status column with its own regex, beside `roadmap_rules.register` (FR rows only); two parsers of one column can drift. | carried: R2-3 |
| R1-7 | P3 | standards | scripts/next_id.py:276 | – | `gh pr list --limit 200` silently drops pull requests past the 200th while reporting `pull_requests: true`; warn when the limit is reached. | fixed in `8fa27a5` |
| R1-8 | P3 | spec | scripts/next_id.py:515 | – | Plan decision 6 shows every source in the text line (`ADR-0070  (develop ADR-0068; #340 ADR-0069)`); the script prints only the winning source. Align the plan or the output. | fixed in `8fa27a5` |
| R1-9 | P3 | spec | skills/af-factory/evals/fixture.py:11 | – | Plan decision 13 names `docs/<n>-product-requirements` carrying the rows; the fixture builds `docs/<n>-product-description` with `docs/product.md` and the glossary, the rows staying on `develop`. | fixed in `8fa27a5` |
| R1-10 | P3 | spec | specs/335-router-across-sessions/spec.md:75 | – | The spec says core holds 14 `proposed` requirement rows; the base has 15 (14 FR and 1 NFR). | fixed in `8fa27a5` |

Verdict: blocked

## Round 2 – 2026-12-08 – `8fa27a5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | skills/af-adr/SKILL.md:35 | AC US3/4 | US3/4 names `af-adr`, `af-requirements` and `af-roadmap`; only `af-requirements` has a recorded eval that takes a new ID from `next_id.py` (`en-next-id-open-pr`); `af-adr` (ADR) and `af-roadmap` (E, US, T) have none. | fixed in `7fe2882` |
| R2-2 | P2 | ui | dashboard/src/test/dashboard.fixture.json:1176 | ADR-0037 | No screenshots were captured (the dashboard's dependencies could not be installed within the disk limit); the axis was reviewed from the code only. No code under `dashboard/src/` reads `status.decisions`, so no screen should change. | carried: R3-1 |
| R2-3 | P3 | standards | scripts/factory_status.py:156 | – | `read_decisions` parses the register's Status column with its own regex, beside `roadmap_rules.register` (FR rows only); two parsers of one column can drift. | carried: R3-2 |
| R2-4 | P3 | spec | skills/af-grilling/evals/evals.json:16 | – | US4/1 says `docs/product.md` is written before the requirements are recorded; the expectation accepts "before or together with", and the recorded run left everything uncommitted, so the order was not observed. | carried: R3-3 |

Verdict: blocked

## Round 3 – 2026-12-08 – `7fe2882`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | ui | dashboard/src/test/dashboard.fixture.json:1176 | ADR-0037 | No screenshots were captured (the dashboard's dependencies could not be installed within the disk limit); the axis was reviewed from the code only. No code under `dashboard/src/` reads `status.decisions`, so no screen should change. | deferred: #338 |
| R3-2 | P3 | standards | scripts/factory_status.py:156 | – | `read_decisions` parses the register's Status column with its own regex, beside `roadmap_rules.register` (FR rows only); two parsers of one column can drift. | deferred: #338 |
| R3-3 | P3 | spec | skills/af-grilling/evals/evals.json:16 | – | US4/1's "before the requirements are recorded" is not observed: the expectation still accepts the same commit, and the recorded run (before the stricter wording) left everything uncommitted. | deferred: #338 |

Verdict: pass with remarks

## Round 4 – 2026-12-08 – `52182b8`

Escalated: Tak, rundy 4–5 dla #340 i #341 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
