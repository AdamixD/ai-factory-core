# Implementation Plan: `af-orchestrate` for one repository

**Branch**: `feat/510-orchestrate-one-repository` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/510-orchestrate-one-repository/spec.md`

## Summary

Add the coordination protocol of ADR-0100 as a core skill. `skills/af-orchestrate/` (SKILL.md, a
brief template and the report contract in `references/`, evals with a fixture) tells the lead how to
start at most three items on disjoint files, each in a worktree detached at `develop` with its brief
in the worktree's git directory, how to read reports, run gates in its own session, queue the
fourth item and show the board from `factory_status.py --json` `work`. `agents/af-worker.md` is the
portable worker (ADR-0091). `policies/coordination/POLICY.md` holds GR-CHAT-008 and GR-CHAT-009
(`SHOULD`) with the new `applies-to: [skill:af-orchestrate]`: the generator renders them into the
skill's generated copies instead of an always-on rules file. `.claude/settings.json` gains an
allowlist of routine commands (core's, the common layer's and each stack's documented checks) and
deny rules that close what the push allow rule could reach; a new test guards its drift. One router
line, `.worktrees/` in two `.gitignore` files, docs and the roadmap row follow. Implementation starts
only after US-45 (#509) merges and `develop` is merged into this branch.

## Technical Context

**Language/Version**: Python 3.11+ (`generator/`, run by `uv` with PyYAML 6.0.4 and skills-ref 0.1.1);
Python 3.12 standard library (`scripts/`, `scripts/tests/`, the eval fixture); Markdown (skill, agent,
policy); JSON (`.claude/settings.json`)
**Primary Dependencies**: `generator/factory/policies.py`, `generator/factory/targets/{__init__,claude,copilot}.py`,
`generator/factory/__init__.py` (`build_with_sources`), `generator/factory/index.py`,
`scripts/ci/check_must_coverage.py`; `scripts/factory_status.py` `work` (US-45, read only);
`skills/af-factory/evals/fixture.py` and `skills/af-roadmap/evals/fixture/gh_stub.py` (used, not edited)
**Storage**: files only; the lead's records are untracked files in git directories (research §4)
**Testing**: `unittest` in `generator/tests/` (new `test_skill_policies.py`; `test_policies.py` domain
lists), `scripts/tests/test_claude_settings.py` (new), skill evals (agent-run, recorded in
`quickstart.md`), `factory sync --check`, `MUST coverage`, React init smoke
**Target Platform**: core and every product (Claude Code and the Copilot harness)
**Project Type**: process skill + generator change of core
**Performance Goals**: N/A
**Constraints**: ADR-0091 neutral wording (no `Agent`, `task`, `runSubagent`, no paths inside
`.claude/`, `.github/skills|agents|instructions|hooks`); files owned by other sessions untouched
(`generator/factory_init.py`, `generator/factory/init.py`, `.github/workflows/ci.yml`, `AGENTS.md`, the
gated skills, `scripts/factory_status.py`; `skills/af-factory/SKILL.md` one line only, after US-45);
`docs/tech.md` only this item's rows and sections, no reflow
**Scale/Scope**: 1 skill (3–4 files + evals), 1 agent, 1 policy, 5 generator files, 2 tests new,
1 test changed, settings, 2 `.gitignore`, 4 docs, roadmap row

## Research

See [research.md](research.md). In short:
- Allow rules use `:*` for trailing arguments and `feat/*` globs for pushes; deny rules are added for
  refspecs onto `main`/`develop`, force and `--no-verify` anywhere, because the glob would reach them.
- Stack commands are allowlisted verbatim from each stack's `smoke:`; a test keeps them in step.
- `applies-to: [skill:<name>]` reuses the "no globs → no rules file" branch of both targets and adds
  one render into the skill's copy; `MUST coverage` treats it like `always`.
- The brief and report live in the worktree's git directory, the queue in the common git directory.
- Evals use the af-factory fixture plus a `gh` wrapper for `pr view` and `pr checks`.

## Constitution Check

- I (spec-driven, built with itself): full path, spec 510, issue #510 – pass.
- II (`docs/` living state): `docs/tech.md`, `docs/structure.md`, `policies/README.md`,
  `docs/GLOSSARY.md` and the roadmap row in the same pull request – pass.
- III (stable IDs): GR-CHAT-008 and GR-CHAT-009 as given by the coordinator; no new FR, NFR or ADR
  (grilling Q3) – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): the skill, agent and policy are authored once; both targets generate
  them, including the skill-loaded rules – pass.
- VI (guardrails are checks): both rules are `SHOULD`, labelled as such; the intro names when
  GR-CHAT-008 becomes `MUST`; `MUST coverage` handles the new `applies-to` – pass.
- VII (decisions recorded): Clarifications; ADR-0100 already records the decision; no ADR status
  changes – pass.
- VIII (English): every artefact in English; the Polish eval prompt is data (ADR-0023) – pass.

Post-design re-check: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/510-orchestrate-one-repository/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── brief-and-report.md
│   └── policy-applies-to-skill.md
├── checklists/requirements.md
└── tasks.md            # /speckit-tasks
```

### Source Code (repository root)

```text
skills/af-orchestrate/
├── SKILL.md                      # lead's procedure: start, check, queue, board, reports, gates
├── references/
│   ├── brief.md                  # the brief template and the overlap check
│   └── report.md                 # stop points and the report format
└── evals/
    ├── evals.json                # 4 evals (US1–US3)
    └── fixture.py                # states worker-ready, in-flight-3, board; gh wrapper
agents/af-worker.md               # the portable worker (ADR-0091)
policies/coordination/POLICY.md   # GR-CHAT-008, GR-CHAT-009 (SHOULD), applies-to [skill:af-orchestrate]
generator/factory/policies.py     # parse skill:<name> (Policy.skill)
generator/factory/__init__.py     # unknown skill / path clash errors in build
generator/factory/targets/__init__.py  # skill_policy_files() shared by both targets
generator/factory/targets/claude.py    # render into .claude/skills/<skill>/references/
generator/factory/targets/copilot.py   # render into .github/skills/<skill>/references/
generator/factory/index.py        # "Applies" line for a skill-loaded policy
scripts/ci/check_must_coverage.py # applies(): skill-loaded like always
generator/tests/test_skill_policies.py  # new
generator/tests/test_policies.py  # "coordination" in the domain lists (after US-45)
scripts/tests/test_claude_settings.py   # new: the five invariants
.claude/settings.json             # permissions.allow; added deny rules
.gitignore, stacks/common/template/.gitignore   # .worktrees/
skills/af-factory/SKILL.md        # one line (after US-45)
docs/tech.md, docs/structure.md, policies/README.md, docs/GLOSSARY.md, docs/roadmap.md (US-46 row)
```

**Structure Decision**: the skill sits beside the router in `skills/`; generated copies come from
`factory sync`. The policy is the first skill-loaded one; the mechanism is general.

## Phases for tasks

1. Generator: parse, validate, render, index, coverage; tests (independent of US-45).
2. Policy and agent sources; `factory sync`.
3. Skill and references; evals and fixture (needs US-45's `work` for the board).
4. Settings allowlist and its test; `.gitignore` lines.
5. Router line, docs, glossary, roadmap row (after US-45).
6. Checks, evals run, review.

## Complexity Tracking

None.
