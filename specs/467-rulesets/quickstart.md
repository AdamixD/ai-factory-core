# Quickstart: GitHub rulesets on `main` and `develop`

## Tests (recorded answers only)

```bash
uv run --no-project --with pyyaml==6.0.4 python -m unittest scripts/tests/test_setup_rulesets.py
python3 -m unittest scripts/tests/test_factory_status.py
```

Expected: all pass; the first covers create, unchanged, update, disable, the plan refusal, other refusals, the
check derivation and every refusal of `contracts/cli.md`.

## Dry run against core (read only; anyone with read access)

```bash
uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --dry-run
```

Expected on core today: 25 required checks per branch; both rulesets `create`; exit 0; no write.

## Apply (the maintainer, as administrator, after the merge)

```bash
uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py
git push --no-verify origin HEAD:develop   # from a throwaway commit: GitHub must refuse it
```

Expected: both rulesets created; a second run prints both `unchanged`; the push is refused by GitHub
("protected branch" / repository rule violations); the next `scripts/merge-pr.sh` run into `develop` merges as
before; `python3 scripts/factory_status.py --json` reads `rulesets` `done`.
