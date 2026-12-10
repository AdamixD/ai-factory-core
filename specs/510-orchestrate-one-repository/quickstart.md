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
GR-CHAT-008 and GR-CHAT-009; the generator tests (including the new skill-policy cases and
`coordination` in the domain lists) pass; MUST coverage passes and lists no coordination rule
(both are `SHOULD`).

A fresh product:

```bash
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d"
grep -n "GR-CHAT-008" "$d/.factory/policies.md"; ls "$d/.claude/skills/af-orchestrate/references/"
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
