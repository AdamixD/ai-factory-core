# Quickstart: validating US-32

Prerequisites: Docker (PostgreSQL 16 and the local issuer images), uv, Python 3.12+.

1. Golden model and package (FR-007):
   `python3 scripts/data_model_ddl.py --check --model stacks/fastapi/golden/docs/data-model.md --out stacks/fastapi/golden/docs/generated/schema.sql --config <a factory.yaml with name Golden>`
   and the same for `data_model_package.py` and `data_model_diagram.py` – or, simpler, step 3, which
   runs them in a product.
2. Template smoke (FR-012, SC-003):
   `d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d" && uv run generator/stack_smoke.py --stack fastapi "$d"`
   – the managed `tests/test_audit.py` runs among `uv run pytest`.
3. Golden slice (FR-007–FR-009, SC-001): `python3 stacks/fastapi/golden/golden.py run "$d"` – every
   check `ok`, 18 mutations `caught`, the eval fixtures `ok`, exit 0.
4. Legacy marker gone (SC-002): `grep -rn "Format: legacy" stacks skills/af-fastapi` prints nothing.
5. Core checks: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`, the generator tests,
   `python3 scripts/ci/check_doc_ids.py`.
6. Remove the temporary product: `rm -rf "$(dirname "$d")"`.
