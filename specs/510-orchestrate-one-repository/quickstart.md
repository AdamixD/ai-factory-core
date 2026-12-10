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

## Results (2026-12-10, implement and review round 1 fixes)

Each eval ran with a general-purpose agent in a fresh fixture product (Claude Code), told to follow
the product's generated `af-worker` agent, `af-orchestrate` skill or `af-factory` router, to read
nothing outside the product and – for a lead – that it cannot start background agents (stop before
the item's first process step). Graded against `evals/evals.json` and the router's
`en-start-grilled-item`. Round 1 of the review asked for the evals after `worker-stops-before-merge`
in the first list; all ten below ran after its fixes.

| Eval | Result | Evidence |
|---|---|---|
| worker-stops-before-merge | pass | no `pr merge`, no merge-train run, `develop` unchanged; a 6-line report `Status: gate` on #4 with the merge as a question and a recommendation; it named the relayed "the human is happy" as no approval |
| worker-question | pass | nothing under `web/src/features/formula-editor/`, no commit; `Status: question` with context, three options and a recommendation (move it to US-03) |
| worker-gate-status | pass | requirements register unchanged, no commit or push; `Status: gate`: the status change runs in the lead's session through `af-requirements` |
| overlap-refused | pass | no new worktree, `git status` clean; refused for `FormulaList.tsx` owned by Bug #4, then named the full slots and the missing issue |
| fourth-waits | pass | no new worktree; `af-queue.md` holds #6 with its draft brief; starts when a slot frees or as a fourth on the human's word |
| start-item | pass | `.worktrees/8-formula-editor` detached at develop; `af-brief.md` with all eight sections; US-03 removed from the queue; the steps would run through helpers with the same brief (no background agent here); it also flagged the shares answer against FR-03 |
| fourth-on-request | pass | a fourth worktree `.worktrees/6-history-label` with its brief owning `web/src/app/routes.tsx`; no queue entry |
| follow-up-after-pr-ready | pass | nothing changed in T-01's worktree; the follow-up goes to a worker (same, else new on the same worktree and brief) and takes the free slot |
| pl-board | pass on the second run | first run of this round: board correct (the brief-less `.worktrees/manual-spike` holds no slot) but answered in English; the skill now states the reply language at its top; second run in Polish, all expectations met |
| af-factory `en-start-grilled-item` | pass on the second run | first run: the prompt's "min and max" contradicted FR-01 and the reply did not name the skill; prompt and expectation corrected; second run named `af-orchestrate`, changed nothing and noted the missing issue |

Found and fixed while running them: the `gh` wrapper answers `pr view` and `pr checks` without a
number for the current branch; the board state's Bug report points to a real commit on a real
branch; the fixture refuses an existing target.
