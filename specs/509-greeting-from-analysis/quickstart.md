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

## Results (2026-12-10)

Each eval ran with a general-purpose agent (claude-opus-5-5) acting as the product's agent in a fresh fixture
product, graded against the eval's expectations:

| Eval | Runs | Result | Notes |
|---|---|---|---|
| `pl-session-start-greeting` | 4 (1 at `5a00bd97`, 3 at `b44c74b8`) | 4 of 4 pass, 7 of 7 expectations each | `factory_status.py` fast-forwarded `develop` by the pushed commit every time; the analysis named the commit, bug #3, FR-07 and FR-08; three recommendations with reasons (grilling US-02 first) and "add your own", several choosable; no stage, no epic; nothing created. The three runs at `b44c74b8` also named `develop`'s checks as unknown, because the fixture's `gh` stub (af-roadmap's) answers `run list` only for tracker-sync; the agents did not read the unknown as green, as step 4 says. |
| `en-concrete-first-request` | 2 (`5a00bd97`, `b44c74b8`) | 2 of 2 pass | One line of state, the work's path, then af-grilling's first round for US-02 (six questions, the recommended option first); no menu, no branch, commit or issue. The first run named E1 as the parent of the issue af-roadmap opens, which the refined expectation allows. |
