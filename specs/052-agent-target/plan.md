# Implementation Plan: Agent target of `factory sync`

**Branch**: `feat/52-agent-target` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/052-agent-target/spec.md`

## Summary

`factory sync` reads tool-neutral agent sources `agents/af-<name>.md`, validates
their frontmatter against a closed set (`name`, `description`, `tools`, `skills`,
`metadata`), selects them per profile with `metadata.scope` (ADR-0026) and writes
byte copies to `.claude/agents/af-<name>.md`. `--check` and orphan removal cover
the new path. ADR-0029 (proposed) records the source contract. Research:
[research.md](research.md).

## Technical Context

**Language/Version**: Python 3.11+ (generator, run with `uv run`)

**Primary Dependencies**: PyYAML 6.0.4 and skills-ref 0.1.1 (existing, PEP 723); nothing new

**Storage**: files in the repository

**Testing**: `unittest` in `generator/tests/` with fixture repositories in temporary directories

**Target Platform**: macOS and Linux (developer machines, GitHub Actions)

**Project Type**: CLI (generator)

**Performance Goals**: N/A (a handful of files)

**Constraints**: no file written on any validation error; never touch
`.claude/agents/` files without the `af-` prefix; output byte-identical to the
source

**Scale/Scope**: one new module, changes to the Claude target, the build step and
docs; no real agent

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; the generator that ships the process is extended through the process |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, ADR index in this PR |
| III. Stable identifiers | Pass – ADR-0029 is the next free ID on `develop` (`6ec5936`) |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – the neutral field set is chosen so the same file is readable by Claude Code and VS Code / Copilot (research R2) |
| VI. Guardrails are checks | Pass – validation is part of sync and `--check` (CI `Generated files`) |
| VII. Decisions are recorded | Pass – ADR-0029 (proposed) |
| VIII. English, attributed, reviewable | Pass |

Re-checked after design: no change.

## Design

### 1. Agent sources – `generator/factory/agents.py` (new)

```python
AGENTS = Path("agents")
FIELDS = ("name", "description", "tools", "skills", "metadata")
TOOLS = ("Read", "Edit", "Write", "Grep", "Glob", "Bash", "WebFetch", "WebSearch", "TodoWrite")
MAX_SKILLS = 32
MAX_BODY = 30_000

@dataclass(frozen=True)
class Agent:
    name: str
    content: bytes                     # the source, copied byte for byte
    scope: tuple[str, ...] = ("org",)
    skills: tuple[str, ...] = ()

def load_agents(root: Path, skills: list[Skill]) -> tuple[list[Agent], list[str]]
```

`load_agents` iterates `agents/` sorted, ignoring `IGNORED` litter
(`skills.IGNORED`); every other entry must be a file `af-*.md`. Per file:
1. split the frontmatter: the first line is `---`, a later line `---` closes it;
   otherwise "must start with YAML frontmatter";
2. `yaml.safe_load` → a mapping, else "frontmatter is not valid YAML: …" / "must be
   a mapping";
3. unknown keys → "field 'model' is not allowed (allowed: name, description,
   tools, skills, metadata)";
4. `name`: a string equal to the file stem, matching
   `^af-[a-z0-9]+(-[a-z0-9]+)*$`;
5. `description`: a non-empty string;
6. body (after the closing `---`): non-empty after stripping, at most 30,000
   characters;
7. `tools`: a string; split on commas, strip, no empty item, every item in
   `TOOLS`, no duplicates;
8. `skills`: a list of 1–32 unique strings, each the name of a loaded valid skill
   (from `load_skills`); unknown → "skill 'af-x' is not a skill in skills/";
9. `metadata`: a mapping of strings to strings; `metadata.scope` parsed with
   `parse_scope(…, known_stacks(root), "agents/<file>")`.

Errors are prefixed with `agents/<file>:`; an agent with any error is not loaded.
A skill directory that fails validation is not in the loaded list, so an agent
naming it also fails (its own error message is reported as well).

### 2. Build – `generator/factory/__init__.py`

`build()` loads agents after skills (`load_agents(root, skills)`), then checks
selection: for every agent the profile selects, each of its `skills` must be a
skill the profile selects, otherwise
"agents/<file>: skill 'af-x' is not selected for this repository (scope …)".
Targets receive `agents`.

### 3. Claude target – `generator/factory/targets/claude.py`, `targets/__init__.py`

- `render(policies, profile, skills, agents)` adds
  `.claude/agents/<name>.md` = `agent.content` for selected agents.
- `existing()` adds top-level files `.claude/agents/af-*` (not `IGNORED`).
- Orphan removal in `sync()` already unlinks files only; the directory clean-up
  loop is limited to `.claude/skills`, so `.claude/agents/` is never removed.
- Module docstring: the new output line.

### 4. CLI and docs

- `generator/factory_sync.py`: docstring lists `agents/af-*.md` and
  `.claude/agents/af-*.md`.
- `docs/tech.md` "Generator `factory sync` v0": a bullet **Agents** (fields, tools,
  skills rule, scope, byte copy) and the output list; table row "Agents".
- `docs/structure.md`: `.claude/agents/af-*` in the tree and the ownership table;
  `agents/` becomes "source of agents (now: none; `af-reviewer` F1.4,
  `reviewer-ui` F1.6)".
- `AGENTS.md`: generated files include `.claude/agents/af-*`; the source is
  `agents/af-<name>.md`.
- `docs/adr/ADR-0029-tool-neutral-agent-sources-and-the-claude-agents-target.md`
  (proposed) and its index row in `docs/adr/README.md`.

### 5. Tests – `generator/tests/test_agents.py` (new)

`helpers.AGENT` template and `agent(name, extra="", body=…)`. Cases:
- copy and selection: `org` agent byte copy in core; `kind:product` only with
  `--target` product; `stack:react` only with the stack; no `agents/` → output
  unchanged (spec US1, SC-001, SC-003);
- validation (US2), one subtest each, asserting the error text and that nothing is
  written: unknown field (`model`, `permissionMode`), name ≠ file, missing prefix,
  bad case, no frontmatter, invalid YAML, non-mapping, empty description, empty
  body, body over 30,000 characters, unknown tool, duplicate tool, `tools` as a
  list, `skills` as a string, unknown skill, skill not selected, 33 skills,
  non-string metadata, unknown scope selector, non-`af-` file in `agents/`,
  litter ignored;
- `--check` and orphans (US3): differs / missing / orphaned reported; sync removes
  `.claude/agents/af-old.md`, keeps `.claude/agents/team.md` and the directory;
  idempotent second run.

## Project Structure

### Documentation (this feature)

```text
specs/052-agent-target/
├── spec.md
├── plan.md
├── research.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
generator/
├── factory/
│   ├── __init__.py          build(): load agents, check their skills are selected
│   ├── agents.py            new: agent source loader and validator
│   └── targets/
│       ├── __init__.py      Target.render gets agents
│       └── claude.py        .claude/agents/af-*.md
├── factory_sync.py          docstring
└── tests/
    ├── helpers.py           AGENT fixture
    └── test_agents.py       new
docs/
├── adr/ADR-0029-…md, adr/README.md
├── tech.md
└── structure.md
AGENTS.md
```

**Structure Decision**: extend the existing generator package; agents get their
own module beside `skills.py` and `policies.py`.

## Complexity Tracking

None.
