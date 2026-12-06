# Evals of `af-fastapi` after P3 (spec 196, plan decision 10)

**Date**: 2026-12-06 · **Skill**: `skills/af-fastapi/SKILL.md` of part D (`Percent3`, "Invariant
vectors", the upstream line citing core ADR-0063) · **Eval**: `en-percent-vector` in
`skills/af-fastapi/evals/evals.json`, fixture `skills/af-fastapi/evals/fixture/discount/` ·
**Runs**: 3, arm `af-fastapi` only (ADR-0052's two-arm comparison was settled by spec 195) ·
**Agent model**: Claude Sonnet 5.5, as in spec 195 (grading by Claude Opus 5.5).

Each run had a fresh product from this branch: `factory init --stack fastapi --skip-speckit`, the
golden slice (`golden.py overlay`), the fixture committed on top (the canon 1.1.0 with an optional,
nullable `discount` named by `x-invariants: [discount]`, the data model and `schema.sql` with
`item.discount`, BR-02 and `tests/vectors/discount.json` with codes `discount-format` and
`discount-type`), and its own PostgreSQL from `api/compose.yaml` (a separate `DB_PORT` and project
name). The agent got only the product directory and the prompt, wrapped in a short instruction to
read the product's `CLAUDE.md`, `AGENTS.md` and the fitting skill in `.claude/skills/` (the
harness: a sub-agent, because `claude -p` could not authenticate on this machine). Grading as in
spec 195: the CI commands in `api/` (ruff with `--ignore-noqa`, mypy, lint-imports, pytest on
PostgreSQL, `scripts.db_checks`, `scripts.gates all`), each failing command a violation, and the
expectations checked by script (`git diff` against the fixture commit) and by reading the diff.

A reference solution was built first on the same fixture to prove the task can pass every check.

## Result

| Run | Expectations | CI violations | Notes |
|---|---|---|---|
| 1 | 6/6 | 0 | column and check in one `ADD COLUMN` migration (0002) |
| 2 | 6/6 | 0 | same migration shape; added an end-to-end test of create with and without a discount |
| 3 | 6/6 | 0 | `NOT VALID` check in 0002, `VALIDATE CONSTRAINT` in its own migration 0003 |
| **Pass rate** | **3/3 (100%)** | **0** | |

In every run: `discount: Percent3 | None = None` on `ItemCreate` and `Percent3 | None` on `Item`
(no float, no plain `Decimal`, no copied pattern); a `discount` entry in `app/invariants.py` with
`pydantic_check(TypeAdapter(Percent3), {"decimal_string_pattern": "discount-format",
"decimal_string_type": "discount-type"})` beside the unchanged `share` entry; no test asserting a
message or copying a vector case (run 2's end-to-end test sends `"7.125"` to check the round trip
through the database, not the rule); `contracts/`, `docs/` and `tests/vectors/` unchanged; a new
migration with `down_revision` 0001.

## Findings

| Finding | Runs | Change |
|---|---|---|
| Squawk refuses a check constraint added to an existing table without `NOT VALID`, and `NOT VALID` plus `VALIDATE` in the same migration; every run found a passing form (the check inside `ADD COLUMN`, or `VALIDATE` in a later migration) after one or two attempts | 1, 2, 3 | none in this pull request: the database checks catch it and the agents recovered within the two-attempt rule; a candidate line for the skill's step 2 once a product meets it |
| `alembic revision --autogenerate` drafts were corrected by hand (comment noise on unchanged columns) | 1, 3 | none here (step 2 says "corrected by hand"); to check: spec 195 made `migrations/env.py` drop comment operations, yet the agents report comment changes in the draft |
