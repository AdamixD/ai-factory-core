# Quickstart: validate US-29 (PR 1)

Prerequisites: Python 3.12+, `uv`; Docker only for the optional PostgreSQL run. From the repository
root of core.

1. **Unit tests** (lint per GR-DATA MUST, package bytes, headers, determinism, configuration,
   legacy mode, contract check, sync exemption):
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_*.py'
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   ```
   Expected: all pass; `test_gr_data_001_…` … `test_gr_data_013_…` each fail their minimal model
   with exactly that ID.
2. **Golden fixture**: regenerate the service-order package into a temporary directory and compare
   with `scripts/tests/fixtures/data-model/service-order/expected/` (the tests do this; by hand):
   ```bash
   f=scripts/tests/fixtures/data-model/service-order; t="$(mktemp -d)"
   python3 scripts/data_model_ddl.py --model $f/data-model.md --config $f/factory.yaml --out "$t/schema.sql"
   python3 scripts/data_model_package.py --model $f/data-model.md --config $f/factory.yaml --schema "$t/schema.sql" --out-dir "$t/pkg"
   diff -r "$t/pkg" $f/expected/data-model && diff "$t/schema.sql" $f/expected/schema.sql; rm -rf "$t"
   ```
3. **The format's example on PostgreSQL 16** (what CI `Data model` runs): extract the rental-desk
   block of `skills/af-derive-model/references/data-model-format.md`, generate, and
   `psql -v ON_ERROR_STOP=1 -f schema.sql` against a `postgres:16` container.
4. **Product**: `d="$(mktemp -d)/p"; uv run generator/factory_init.py --product smoke --skip-speckit "$d"`;
   copy the rental-desk example to `$d/docs/data-model.md`; in `$d` run both scripts, then both
   with `--check` (pass), edit one CSV byte (`--check` fails with GR-DATA-012), add `enum(a, b)` to a
   column (fails with GR-DATA-008).
5. **Legacy mode**: put today's rental-desk example (previous format) with
   `Format: legacy – migrating in #1` into `$d/docs/data-model.md`: `--check` of both scripts
   passes with one `WARN FR-42` and no package; remove the marker: both fail naming the marker.
6. **Contract**: with the fixture's `model.json` in `$d/docs/generated/data-model/`, a contract
   path parameter `serviceOrderKey` makes `python3 scripts/ci/check_contract.py` fail with
   GR-DATA-013.
7. **Stack and coverage**: the fastapi template smoke and `golden.py run` stay green (AGENTS.md,
   "Checks"); `check_must_coverage.py --list` shows GR-DATA-001…013 covered in layer `common`;
   `uv run generator/factory_sync.py --check` passes.
