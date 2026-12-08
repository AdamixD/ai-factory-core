# Implementation Plan: One definition of a breaking change, and a check that it carries `!`

**Branch**: `feat/332-breaking-change` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

ADR-0074 defines a breaking change once, for core (its consumers are the products that sync it)
and for products (API clients, data in production, operators). A managed, standard-library
script `scripts/ci/check_breaking.py` reads the pull request's diff from the merge base for the
signals a script can tell, chosen by `kind:`, and fails an unmarked FAIL signal in CI
`Commit messages` of core and products. Policy `git` gains GR-GIT-008 (SHOULD) and GR-GIT-009
(MUST); NFR-12 comes through CR-013. The 0.y.z rule is unchanged (a comment in `cliff.toml`);
`product-sync.md` §4 follows ADR-0068 (R4-3); the roadmap notes are joined with "; " (R3-6).

## Technical Context

**Language**: Python 3 standard library (the check and its tests); YAML (workflows); Markdown.
**Dependencies**: none new; git only.
**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`
(`test_check_breaking.py`: throwaway repositories per case); `check_must_coverage.py --list`;
`factory_sync.py --check`; the init smoke of AGENTS.md for the managed file.
**Constraints**: the script is managed in products, so it must pass on a product's data and read
no core path there; paths and contents are read through `process_rules` (`git_status_paths`,
`git_paths`, `git_text`: `core.quotepath=off`, UTF-8 whatever the locale; a quoted path exits 2)
and `git show` decoded as UTF-8; CI runs with the C locale.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; grilling decisions in Clarifications |
| II. `docs/` is the living state | Pass – ADR-0074, NFR-12, CR-013, CR-009's impact, `tech.md`, `structure.md`, the runbook |
| VI. Guardrails are checked | Pass – GR-GIT-009 is one deterministic check, named by the CI step in both layers (ADR-0058) |
| VII. Decisions are recorded | Pass – ADR-0074 (`proposed`) |
| VIII. English | Pass; the maintainer's answer quoted verbatim in Polish (ADR-0037) |

## Design decisions

1. **Diff** (`Diff`): `git merge-base <base> <head>`, then `git diff --no-renames --name-status`
   through `process_rules.git_status_paths`;
   a rename is a deletion plus an addition, so a moved skill or policy still signals. Contents
   at either side come from `git show <rev>:<path>` (missing → None).
2. **Core signals**: S1 a modified `schema.sql` whose model (`<dir>/data-model.md`, or
   `<dir>/docs/data-model.md`) exists at the base and, with its config, is unchanged; W5 when
   the model or config changed too; S2 `to:` values of `stacks/*/stack.yaml` lost, a deleted
   `policies/<domain>/POLICY.md`; S3 a deleted `skills/<name>/SKILL.md` or `agents/af-<name>.md`;
   S4 `provides:` values lost; W1 a changed workflow or script that `managed:` names
   (`.yml`, `scripts/ci/`, `scripts/data_model*.py`) or under `stacks/*/managed/` (workflow or
   `scripts/`); W2 `stacks/common/managed/*.schema.json`; W3 more `**MUST**` lines in a policy;
   W4 `generator/factory/profile.py`. The `managed:` lists are read with a regular expression on
   the inline form `- {from: …, to: …}` that every `stack.yaml` uses.
3. **Product signals**: P1 parses `CREATE TABLE <name> (` … `);` of the generated DDL into
   column → (type, NOT NULL, default or identity) and compares base and head; P2 any change of
   `contracts/openapi.yaml` that existed at the base; P3 keys of `.env.example` lost.
4. **Verdict**: `!` (`^[a-z]+(\(...\))?!: `) passes with notices; else a FAIL signal fails unless
   the body has `^Not breaking: *\S` (multiline); WARN prints `::warning::`. Exit 0/1/2.
5. **CI**: one step in `Commit messages` of `.github/workflows/ci.yml` and
   `stacks/common/managed/ci.yml`, `if: base.ref != 'main'`, the body through `PR_BODY` and
   `--body="$PR_BODY"`; the step name cites GR-GIT-009 (MUST coverage evidence).
6. **Managed**: `stacks/common/stack.yaml` copies the script to products.
7. **Docs**: ADR-0074 with `refines: ADR-0060, ADR-0064, ADR-0068` and their "Refined by" cells;
   the rules in `policies/git/POLICY.md` (version 0.3.0) and `factory sync`; `af-pr` step 3 and 6;
   the PR templates' title comment; `tech.md` (Commit messages section, checks list),
   `structure.md`, `AGENTS.md` checks; `product-sync.md` §4; `cliff.toml` comment.

## Project Structure

```text
scripts/ci/check_breaking.py            new, managed
scripts/tests/test_check_breaking.py    new
.github/workflows/ci.yml, stacks/common/managed/ci.yml, stacks/common/stack.yaml
policies/git/POLICY.md → .claude/rules/af-git.md (generated)
skills/af-pr/SKILL.md → .claude/skills/af-pr/SKILL.md (generated)
docs/adr/ADR-0074-*.md, docs/adr/README.md, docs/requirements/{requirements,changes}.md
docs/runbooks/product-sync.md, docs/tech.md, docs/structure.md, docs/roadmap.md, AGENTS.md
cliff.toml, .github/pull_request_template.md, stacks/common/template/.github/pull_request_template.md
```
