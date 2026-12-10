# Quickstart: validate the greeting from an analysis (#509)

## Unit tests

```bash
python3 -m unittest discover -s scripts/tests -p 'test_factory_status.py'
```

Expected: the classes `Sync`, `WorkInProgress` and `Brief` pass with the rest.

## By hand in core

```bash
python3 scripts/factory_status.py --brief            # Sync: fetched …; no Stage line unless a stage gate is closed
python3 scripts/factory_status.py --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['schema'], d['sync'], len(d['work']['worktrees']))"
python3 scripts/factory_status.py --brief --offline  # Sync: skipped (offline)
```

## Policy and generated files

```bash
uv run generator/factory_sync.py --check
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list
```

Expected: no drift; `MUST coverage` ok (the interaction rules are `SHOULD`).

## Router evals

Run `session-start-greeting` and `concrete-first-request` from `skills/af-factory/evals/evals.json` in fresh
fixture products (`python3 skills/af-factory/evals/fixture.py --state p1-bugs <dir>`), grading by the
expectations.

## Dashboard

```bash
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
```
