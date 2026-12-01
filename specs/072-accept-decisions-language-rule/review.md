# Review record: 072-accept-decisions-language-rule

## Round 1 – 2026-12-01 – `e1ffa27`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | AGENTS.md:25 | FR-004, AC US2/1 | Core `AGENTS.md` still opens its Rules with "Everything in this repository is in English", contradicting the new rule further down and constitution VIII 1.2.0. | fixed in `94d9cd7` |
| R1-2 | P2 | spec | .specify/memory/constitution.md:7 | FR-003 | The Sync Impact Report says "Templates requiring updates: none" although the product constitution template changes in the same pull request. | fixed in `94d9cd7` |
| R1-3 | P2 | spec | skills/af-intake/SKILL.md:18 | FR-004, II | The skill still calls `docs/sources/**` "the one exception to English in the repository". | fixed in `94d9cd7` |
| R1-4 | P3 | standards | stacks/common/template/AGENTS.md:31 | – | The new bullet and the unchanged sentences after it both say override reasons are quoted verbatim. | fixed in `94d9cd7` |

Verdict: blocked

## Round 2 – 2026-12-01 – `1b8a5c3`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | specs/072-accept-decisions-language-rule/spec.md:56 | AC US2/1, AC US2/2, AC US2/3 | The User Story 2 scenarios have no test and no recorded check that the four texts state the same language rule. | fixed in `397b0a8` |
| R2-2 | P3 | spec | speckit/presets/ai-factory-base/templates/constitution-template.md:4 | FR-004 | The template's Sync Impact Report still names preset `ai-factory-base` 0.1.0 (also in the installed copy). | fixed in `397b0a8` |

Verdict: blocked

## Round 3 – 2026-12-01 – `397b0a8`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | scripts/tests/test_language_rule.py:41 | – | The kinds-of-data assertions search the whole file, so a text that dropped them from its rule would still pass (the Sync Impact Report and other sections contain the words); limit them to the rule's paragraph. | open |
| R3-2 | P3 | standards | scripts/tests/test_language_rule.py:37 | – | `TEXTS[:2] + TEXTS[3:]` skips core `AGENTS.md` without saying why; the alternation on line 32 is redundant. | open |

Verdict: pass with remarks
