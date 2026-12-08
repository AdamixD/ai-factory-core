# Quickstart: validate service-to-service authentication (US-27)

## Unit and negative tests (no Docker)

```bash
d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d"
cd "$d/api" && uv sync --locked && uv run pytest tests/test_oidc_client.py tests/test_upstream.py tests/test_oidc.py tests/test_idp_manifest.py tests/rules
```

Expected: client credentials and both delegation mechanisms reach a fake upstream with a token
for its audience; assertion negatives (signature, `aud`, `exp`, replayed `jti`) and
introspection negatives (inactive, foreign `iss`, foreign `aud`, no `exp`, unreachable) refuse;
a second call makes no token request.

## Stack smoke (local issuer)

```bash
uv run generator/stack_smoke.py --stack fastapi "$d"
```

Expected: `tests/test_oidc_smoke.py` makes one client-credentials and one delegated call with
tokens of the local issuer.

## Golden slice

```bash
python3 stacks/fastapi/golden/golden.py run "$d"
```

Expected: every gate passes; the GR-AUTH-007, GR-AUTH-008 and manifest mutations fail their checks.

## Interop against Keycloak (core)

Run the steps of `.github/workflows/oidc-interop.yml` locally (Docker): the realm script, the
container, then `OIDC_MATRIX=1 uv run pytest tests/test_oidc_matrix.py` in the product's `api/`.
Expected: every flow passes.

## Matrix against a real tenant

`docs/runbooks/idp-compatibility-matrix.md` of the product (managed; core's source is
`stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md`).
