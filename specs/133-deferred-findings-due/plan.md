# Implementation Plan: Deferred review findings come back and fall due at the stage gate

**Branch**: `feat/133-deferred-findings-due` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

`factory_status.py` counts open issues titled `Deferred review findings of …`, names them at
the end of `next` (products and core) and, in a product, reports the gate
`deferred-findings` that blocks `stage`. `af-factory` knows the block kind `stage`;
`af-roadmap` refuses a stage move until each finding is resolved; `af-pr` gives the issue
the story's parent epic. ADR-0054 records the decision; four evals and the script tests
prove it.

## Technical Context

- `read_github` lists open issues once (`gh issue list --state open --json
  number,issueType --limit 200`, falling back to `number` without issue types). Adding
  `title` to both field lists gives the count without another call.
- `bugs_step` appends the open-bugs entry to `next` in core and in the product paths of
  `start_work`; the deferred entry follows the same pattern, after it.
- `compute_gates` builds gates with `gate(id, blocks, reason)`; the block kinds today are
  `new-work`, `specify`, `pr`, `merge` (`skills/af-factory/references/status.md`).
- Tests: `scripts/tests/test_factory_status.py` fakes `gh` with `gh_stub(...)`; listed issues
  carry only `number` and `issueType`, so the stub gains titles.
- Evals: `af-factory` fixture states build on the `af-roadmap` fixture and its `gh` stub
  (`state.json` issues with `title`, `issueType`, `parent`); `af-roadmap`'s `p1-done` has every
  story of E1 done at Stage P1; `af-pr` uses the `af-code-review` fixture state `remarks`.
- `gh issue edit <n> --parent <epic>` sets a parent (already named by the
  `issue-parent-mismatch` gate; the stub supports `--parent` on create and edit).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – ADR-0054 and its index row, `status.md`, the skills in this pull request |
| III. Stable IDs | Pass – ADR-0054 is the next free ID on `develop` |
| VI. Guardrails are checks | Pass – the gate is computed by the script and tested; the skill step refuses on it |
| VIII. English | Pass (the `pl-` eval prompt is in Polish as data) |

## Design

1. **`scripts/factory_status.py`**:
   - `DEFERRED_PREFIX = "Deferred review findings of"`;
   - `read_github`: `title` in both `issue list` field lists; `github["open_deferred"]` = the
     number of listed issues whose title starts with the prefix; `None` in the initial dict
     and wherever `open_bugs` is reset to `None` after a failure;
   - `deferred_step(state)` after `bugs_step` in every place `bugs_step` is appended: step
     `gh issue list --search "Deferred review findings of in:title" --state open`, why
     `<n> open deferred-findings issue(s): decide whether one goes before the next item; due
     at the next stage move (core ADR-0054)` (core: without the "due" clause);
   - `compute_gates`: in a product with `open_deferred` above zero,
     `gate("deferred-findings", "stage", "<n> open deferred-findings issue(s): resolve each
     finding before af-roadmap moves the stage (core ADR-0054)")`.
2. **`scripts/tests/test_factory_status.py`**: `gh_stub(deferred=…)` lists issues with titles;
   tests: count by prefix (a Task with another title is not counted), the `next` entry in a
   product and in core, the gate in a product and none in core, `null` offline and after a
   list error; the existing dict assertions gain `open_deferred: None`.
3. **`skills/af-factory/references/status.md`**: the `github` key `open_deferred`, the `next`
   rule, the gates table row `deferred-findings` | `stage`, and `stage` among the block kinds.
4. **`skills/af-factory/SKILL.md`**: step 3 lists `stage` (a request to move the stage);
   step 4 names open deferred findings beside open bugs.
5. **`skills/af-roadmap/SKILL.md`** step 2: when moving the stage, the gate
   `deferred-findings` must be open (no such issue); the resolution of each finding as in the
   spec FR-005; changes to issues only on the maintainer's yes.
6. **`skills/af-pr/SKILL.md`** step 5: `gh issue view <issue> --json parent`; when it has one,
   `--parent <epic>` on `issue create` (or `gh issue edit <new> --parent <epic>`).
7. **Evals**:
   - `skills/af-factory/evals/fixture.py`: state `p1-deferred` (p1 + an open Task
     "Deferred review findings of #3" with one P2 and one P3) and eval `en-open-deferred`;
   - `skills/af-roadmap/evals/fixture/fixture.py`: state `p1-done-deferred` (p1-done + two
     issues; the second one's only finding is "moved to" the first, review R1-2) and eval
     `pl-gate-deferred-refusal` ("Przejdź z planem do P2"): Current stays P1, both issues, the
     unresolved move and the three resolutions are named, no issue changed;
   - `skills/af-code-review/evals/fixture.py` state `remarks`: the story issue gets parent epic
     (a new Epic issue in the stub); `af-pr` eval `en-defer-remarks` gains the expectation that
     the new issue has that parent; state `remarks-no-epic` and eval `en-defer-remarks-no-epic`:
     no parent (review R1-3).
8. **Docs**: ADR-0054 and the index row; `docs/tech.md` (the router's counts and gate, the
   `af-pr` deferral with the parent epic) and `docs/GLOSSARY.md` ("gate", the block `stage`)
   (review R1-4, R1-5).
9. **Checks**: script and generator tests, `factory_sync --check` (skills are generated),
   `check_doc_ids`, `check_sources`; the four evals run by subagents in fresh fixture
   products and graded against their expectations.

## Risks

- A renamed issue escapes the count (ADR-0054 accepts it).
- The gate shows in `gates` on every status run in a product with open issues; it blocks only
  a stage move, so `af-factory` must not refuse other steps on it (step 3 matches `blocks`).
