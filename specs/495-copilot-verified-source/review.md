# Review record: 495-copilot-verified-source

## Round 1 – 2026-12-11 – `5932bafe`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:1634 | Clarification Q7, ADR-0056 | The model-id mismatch Q7 anticipated is found (Copilot `claude-opus-5.5` vs the price table's `claude-opus-5-5`), so every Copilot cost is unknown on the card and on Delivery; Q7 makes it a follow-up Task, but no issue or roadmap item exists and `docs/tech.md` and research R10 cite none. | fixed in `3ac5faf7` |
| R1-2 | P1 | standards | scripts/session_sources/copilot.py:170 | spec 495 Q10, FR-009 | The new `records` gap for a record with only unreadable lines is untested: no Copilot fixture or test has an unparseable JSON line, so the `skipped` count and this gap never run, although the robustness case "unreadable lines" must stay. | fixed in `502f6e12` |
| R1-3 | P3 | spec | specs/495-copilot-verified-source/data-model.md:55 | tasks.md T007 | The "Unknown fields" table still gives a `records` gap for "no known event", while T007, the code and `test_an_empty_chat_is_not_counted` skip such a session. | fixed in `502f6e12` |
| R1-4 | P3 | spec | scripts/session_sources/copilot.py:202 | FR-004 | FR-004 says no step from the feature hook; the adapter passes `speckit-ai-factory-feature` as the key `ai-factory-feature`, which the record treats as the hook (research R5): the outcome matches, the wording differs, and no Copilot test covers the hook. | fixed in `502f6e12` |
| R1-5 | P3 | standards | scripts/session_sources/claude_code.py:21 | – | `COMMAND` repeats the skill-name alternation that `model.STEP_SKILL` now holds, so the rule meant to be one is still written twice. | fixed in `502f6e12` |
| R1-6 | P3 | standards | scripts/tests/test_session_sources.py:196 | – | `test_copilot_steps_count_for_the_gate` inserts into `sys.path` inside the test and never removes it; the module-level setup used elsewhere is cleaner. | fixed in `502f6e12` |

Verdict: blocked

## Round 2 – 2026-12-11 – `3ac5faf7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | specs/495-copilot-verified-source/spec.md:265 | III | The spec artefacts (spec.md:72 and :265, plan.md:54, research.md:66) call ADR-0107 accepted on 2026-12-11 by #589, while its frontmatter and index row on this branch and on `develop` still say `proposed` until #589 merges. | deferred: #588 |
| R2-2 | P3 | spec | docs/tech.md:1635 | ADR-0056 | The follow-up is cited as T-92 (#590); issue #590 exists, but no T-92 row is in `docs/roadmap.md` on `develop`, this branch or an open pull request yet. | deferred: #590 |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `319f21d6`

Kind: technical – ci: CI `Roadmap` and `Review record` failed because the pull request closes #495 while `docs/roadmap.md` still listed T-73 as ready.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | docs/roadmap.md:59 | ADR-0056 | T-73's new note cites "T-92 (#590)", which has no roadmap row yet: the same gap as R2-2, now also in the roadmap row. | deferred: #590 |

Verdict: pass with remarks
