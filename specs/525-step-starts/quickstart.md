# Quickstart: validating T-82

## Prerequisites

- The worktree on `feat/525-step-starts`; Python 3; Node 26 and Docker for the dashboard checks.

## 1. The gate on US-19's record

```bash
python3 -m unittest discover -s scripts/tests -p 'test_record_rules.py'
```

Expected: on `specs/237-delivery-metrics/usage.json`, specify, plan, tasks, analyze and implement are
`not invoked`, clarify is `invoked` (SC-001).

## 2. The writer

```bash
python3 -m unittest discover -s scripts/tests -p 'test_execution_record.py'
python3 scripts/execution_record.py write --base origin/develop   # on this branch, after the review
python3 scripts/execution_record.py check specs/525-step-starts/usage.json
```

Expected: version 2 with seven steps; starts from commits never later than their artefact commit and never
earlier than an earlier step (SC-003); the review step from `af-code-review` or round 1; stderr names every
step not invoked (none on this branch).

## 3. The gate in CI `Review record`

```bash
python3 -m unittest discover -s scripts/tests -p 'test_check_review_record.py'
python3 scripts/ci/check_review_record.py --base origin/develop --head-branch "$(git branch --show-current)"
```

Expected: a record with a step from commits fails naming it; the override line makes it pass; a Copilot-only
measured record warns; no record fails; the lean path is untouched.

## 4. The dashboard

```bash
python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
npm --prefix dashboard run e2e   # baselines: npm --prefix dashboard run e2e:update (docker)
```

Expected: version 1 records keep six steps (SC-005); a version 2 record shows the review row and implement
ending at review's start (SC-004); sources read "from commits, approximate".

## 5. Repository checks

```bash
uv run generator/factory_sync.py --check
python3 scripts/ci/check_doc_ids.py --base origin/develop
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
```
