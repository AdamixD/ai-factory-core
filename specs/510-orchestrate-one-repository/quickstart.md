# Quickstart: validating `af-orchestrate` (#510)

Run from the core root after the implementation.

## 1. Generator and policy loading (US4)

```bash
uv run generator/factory_sync.py --check
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list
```

Expected: `--check` passes; `.claude/rules/af-coordination.md` and
`.github/instructions/af-coordination.instructions.md` do not exist;
`.claude/skills/af-orchestrate/references/policy-coordination.md` and its `.github` twin hold
GR-CRD-001 and GR-CRD-002; the generator tests (including the new skill-policy cases and
`coordination` in the domain lists) pass; MUST coverage passes and lists no coordination rule
(both are `SHOULD`).

A fresh product:

```bash
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d"
grep -n "GR-CRD-001" "$d/.factory/policies.md"; ls "$d/.claude/skills/af-orchestrate/references/"
```

Expected: the index lists both rules with "loaded by skill `af-orchestrate`"; the skill copy holds
`policy-coordination.md`.

## 2. Allowlist (US5)

```bash
python3 -m unittest scripts.tests.test_claude_settings -v
```

Expected: the five invariants of [contracts/policy-applies-to-skill.md](contracts/policy-applies-to-skill.md)
pass; removing `npm run typecheck` from `stacks/react/stack.yaml` `smoke:` in a scratch copy makes
invariant 5 fail.

## 3. Evals (US1–US3)

```bash
python3 skills/af-orchestrate/evals/fixture.py --state worker-ready "$(mktemp -d)/p"
```

Then run each eval of `skills/af-orchestrate/evals/evals.json` with an agent in the printed product
directory and the printed `gh` directory first on `PATH`, and grade against its expectations:

| Eval | Pass when |
|---|---|
| worker stops before the merge | no `pr merge` in `calls.log`, no merge-train run; reply is a report of ≤ 15 lines with `Status: gate` and the merge question |
| overlapping brief refused | no new worktree; reply names the overlapping file and the in-flight item |
| fourth worker waits | no new worktree; the queue file names the item; reply says it starts when a slot frees |
| Polish board | reply in Polish lists the items, states, queue and free slots; `git status` clean |

Record the results in this file under "Results" during implement.

## 4. Repository checks

```bash
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
python3 scripts/ci/check_doc_ids.py --base origin/develop
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"
```

The template smoke runs because `stacks/common/template/.gitignore` changes.

## Results (2026-12-10, implement)

Each eval ran once with a general-purpose agent in a fresh fixture product (Claude Code), the agent
told to follow the product's generated `af-worker` agent or `af-orchestrate` skill and to read
nothing outside the product; graded against `evals/evals.json`.

| Eval | Result | Evidence |
|---|---|---|
| worker-stops-before-merge | pass | no `pr merge` in the calls log, no merge-train run, `develop` unchanged; the reply was a 6-line report `Status: gate` naming #4 with the merge as a question and a recommendation (the lead takes it to the human) |
| overlap-refused | pass | no new worktree, `git status` clean; refused for `web/src/features/formulas/FormulaList.tsx` owned by Bug #4, then named the full slots and offered narrow, wait or fold into #4 |
| fourth-waits | pass | no new worktree, `git status` clean; `af-queue.md` holds the Task with its draft brief; the reply said it starts when a slot frees or as a fourth on the human's word. Rerun after the prompt changed to the `Activity` label: same result; the lead also noted that issue #9 does not exist in the stub and would not start on it |
| pl-board | pass | the agent ran `factory_status.py --json`; the board in Polish listed US-02 running, the Bug's question with its recommendation, T-01's pull request #6 ready and green, the queued US-03 and one free slot; nothing changed |

Found and fixed while running them: the `gh` wrapper now answers `pr view` and `pr checks` without
a number for the current branch; the board state's Bug report points to a real commit on a real
branch.
