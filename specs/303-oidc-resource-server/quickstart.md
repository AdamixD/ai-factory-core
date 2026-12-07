# Quickstart: validate US-15a

Prerequisites: Docker running, `uv`, Python 3.13.

1. Unit, negative and rule tests (no Docker):
   `cd stacks/fastapi/template && uv run pytest tests/test_oidc.py tests/rules` – all pass.
2. Template smoke (FR-009..011): `d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d" && uv run generator/stack_smoke.py --stack fastapi "$d"`
   – the local issuer starts healthy, `dev_token service` prints a token, the smoke call answers 200.
3. Golden slice (FR-014, SC-003): `python3 stacks/fastapi/golden/golden.py run "$d"` – every
   step passes and the GR-AUTH-004 and GR-AUTH-006 mutations fail their checks.
4. Product sync adoption (FR-012): `uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator`.
5. Manual: in a product, `docker compose -f api/compose.yaml up -d --wait db idp`, then
   `curl -H "Authorization: Bearer $(uv run python -m scripts.dev_token viewer)" localhost:8000/v1/...`
   answers with data for a reader role and 403 for an author-only operation.
