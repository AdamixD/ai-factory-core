# Quickstart: validating T-29

Prerequisites: Docker, uv, Node not needed.

1. Unit tests of the gates in a fresh product:
   ```bash
   d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d"
   uv run generator/stack_smoke.py --stack fastapi "$d"
   ```
   Expected: the smoke passes; `tests/test_gates.py` covers planned operations, folding, lifting,
   pruning, the oauth2 role check and the P5 refusals.
2. The golden slice: `python3 stacks/fastapi/golden/golden.py run "$d"`. Expected: every check ok
   (the canon has `openapi: 3.1.1`, a path-level parameter, a planned `deleteItem` and `oauth2`
   roles), every mutation caught, including "a planned operation the application exposes" and "an
   operation whose role differs from the canon".
3. The contract-first path (SC-001), by hand in the product of step 1 after the golden overlay: mark
   every operation `x-planned: T-1`, remove the routers, models and migrations, set the roadmap stage
   to P3: `uv run python -m scripts.db_checks` and `uv run python -m scripts.gates all` pass with
   notices; set the stage to P5: both fail.
