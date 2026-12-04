---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0052 Library skills absorbed into the stack skill – upstream skills only as an eval arm

## Context and Problem Statement
Libraries now ship agent skills: FastAPI in `fastapi/.agents/skills/fastapi` (MIT) and
Pydantic in `.agents/skills/pydantic` (MIT). ADR-0016 assumed that library skills come
from upstream and that core writes only what models do not know.

**FastAPI's skill:**
- was last changed in `b0a616d` (2026-11-18), with 14 changes since June;
- recommends SQLModel over SQLAlchemy, Asyncer, `ty` and FastAPI Cloud, which core does
  not use;
- tells agents to use "an available FastAPI Cloud skill";
- describes features newer than the pinned FastAPI 0.165.1.

Pydantic's skill has no conflicts.

**`tiangolo/library-skills` 0.0.21:**
- links skills from `.venv`;
- its `--check` does not detect content changes;
- its links break without `.venv` or on Windows without symlinks.

**Evidence on context:**
- focused skills help (SkillsBench, arXiv 2602.12670);
- context files rarely help with standard practice (arXiv 2602.11988);
- skills often go unused (Vercel, 2026).

How does core deliver library knowledge to agents?

## Decision Drivers
- No contradictory instructions to agents.
- Core reviews every instruction before it reaches products.
- Works for Claude Code and GitHub Copilot, including Copilot's cloud agent.
- Maintenance proportional to measured benefit.

## Considered Options
1. Copies pinned in core with the conflicting parts removed by a patch, plus a drift
   check
2. `library-skills` links to `.venv` with overrides in the stack skill
3. No library skills; only the stack skill
4. The stack skill absorbs selected upstream parts (with attribution), checks enforce
   the rejected choices, and upstream skills enter only as an eval arm

## Decision Outcome
Chosen option: "4", which combines options 3 and 4 of the independent review of
2026-12-04. Core keeps control of the content at the lowest maintenance cost, and
whether upstream skills help is measured, not assumed.

- **Stack skill:** `af-fastapi` carries the golden path and absorbs only the upstream
  parts models may not know, for example streaming, parameter models, dependency scopes
  and responses. Each part names its source and the FastAPI version from `uv.lock`
  (MIT attribution).
- **Rejected choices are enforced by checks, not prose:**
  - imports of `sqlmodel` and `asyncer` are banned;
  - mypy is the type gate.

  A contradictory hint then costs an iteration, not wrong code on `main`.
- **Eval arm:** the `fastapi` package's evals compare `af-fastapi` alone with
  `af-fastapi` plus the upstream skills. The upstream skills are taken from the tag of
  the version in `uv.lock`, never from a branch, and without patches. The evals measure
  the pass rate and CI violations, with five or more tasks and three or more repetitions.
- **Upstream drift:** when FastAPI or Pydantic is bumped, a core job diffs the upstream
  skill between the two tags, opens an issue and reruns the evals.
- `library-skills` is not used.

### Consequences
- Good: one consistent guidance; no unreviewed instructions arrive with a dependency
  update.
- Good: works without `.venv` or symlinks, so it is portable to Copilot.
- Good: benefit is measured before anything upstream is shipped.
- Bad: absorbed parts age between bumps; mitigated by the drift job.
- Bad: knowledge of new library features reaches agents only through core.

### Confirmation
- The `fastapi` package's evals report both arms.
- A fixture importing `sqlmodel` fails lint.
- **Revisit triggers:**
  - the eval shows a gain of 5 percentage points or more without more CI violations;
    then ship whole upstream skill files from the version tag through a new ADR, still
    without patches;
  - upstream drops or conditions its SQLModel and Asyncer preferences;
  - `library-skills` gains content hashes, and Copilot's cloud agent follows its links.

## Pros and Cons of the Options

### 1. Pinned copies with a patch
- Good: consistent guidance; reviewed content; no `.venv` needed.
- Bad: a patch on a file that changes every two weeks; dangling references; unmeasured
  benefit.

### 2. `library-skills` with overrides
- Good: no fork; content matches the installed version.
- Bad: contradictory instructions side by side; new instructions arrive with a
  dependency bump that reviewers see only as a lockfile diff; links need `.venv`.

### 3. Stack skill only
- Good: no maintenance and no conflicts.
- Bad: misses features newer than the models' training data.

### 4. Absorb, enforce, measure
- Good: control, portability, measured benefit.
- Bad: manual review at each bump.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Evidence: design vault review "Standard FastAPI i jego zapewnienie – strategia
  wdrożenia w core 2026-12-03", section D4 and its independent review (2026-12-04).
- Amends ADR-0016: its "library knowledge" row (the skill shipped with the library,
  not written by core) is replaced by the outcome above for libraries whose skills
  conflict with core's choices or are unmeasured (ADR-0016 is not rewritten).
- Related: ADR-0026, ADR-0048.
