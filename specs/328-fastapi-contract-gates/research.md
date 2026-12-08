# Research: `fastapi` contract gates from the first pilots (T-29)

Experiments ran on 2026-12-08 in a fresh product (`factory_init.py --stack fastapi` with the golden
overlay; FastAPI 0.165.2, Pydantic 2.14.4, Schemathesis 4.35.0, oasdiff v1.42.0).

## R1 – Roles as scopes in FastAPI's export

- Decision: `require_role` returns `Security(RequireRole(role), scopes=[role])`; the scheme is
  `fastapi.security.OAuth2` with a client-credentials flow and `scheme_name="oauth2"`.
- Evidence: with the router-level `Depends(current_principal)` of `app/routes.py` and a per-operation
  `require_role`, each golden operation exports exactly one requirement, `[{oauth2: [Item.Reader]}]`
  (FastAPI merges the scopes of one scheme). The scheme exports
  `{type: oauth2, flows: {clientCredentials: {tokenUrl, scopes: {}}}}`.
- Alternatives: keep `HTTPBearer` and add `security` in a custom `openapi()` – rejected: a second
  place that must agree with `require_role`.

## R2 – What oasdiff compares

- `openapi: 3.1.0` against `3.1.1` is a difference (`openAPI: from/to`).
- A path-level parameter against the same parameter on the operation is a difference (both the path
  and the endpoint change).
- A component schema no operation references is reported (`components.schemas.deleted`), so planned
  operations' schemas must be pruned.
- The scopes of an `oauth2` flow are compared (`securitySchemes.modified … scopes.deleted`), so the
  export takes the canon's flows after the role check.

## R3 – Leaving planned operations out of gate 3

- Decision: `schema.exclude(func=lambda ctx: "x-planned" in ctx.operation.definition.raw)` on the
  loaded canon in `test_canon.py`.
- Evidence: Schemathesis 4.35's `BaseSchema.exclude(func=…)` removes the operation from
  `get_all_operations()`.
- With every operation excluded pytest exits 5; `gates.py` skips gate 3 with a notice before calling it.

## R4 – Template versions to adopt

`git show v0.2.0:` and `v0.2.1:` give the same files; SHA-256:
- `scripts/gates.py` a1bd7bb74edd9fc658812c0daae39634b14dc8d937cdb6ca779d8553b9674b69
- `scripts/schema_compare.py` d749001efc1fc9faefebbc92ca60ecc4b18828fe1ff39b0ad0a796caa4e2734b
- `tests/contract/conftest.py` 697e0bcbce726143bbf4bf43b689fd7a273f967bc06bf0efab8d25062c2d8dac
- `tests/contract/test_canon.py` e9234142712c6c02699cb9f2f6d5e8943ed32dde301d23ee35e515dca85da8be

## R5 – The token URL

- Decision: a placeholder in the export (`https://identity-provider.invalid/token`); gate 1 takes the
  canon's flows. The identity provider's token endpoint comes from OIDC discovery at run time, which
  US-27 (client credentials) adds; the static export has no network.
- Alternative: derive it per profile in `oidc.py` – rejected here: US-27's scope.

## R6 – Constraints with a validating type

- `Annotated[JsonInt, Field(ge=1)]`, where `JsonInt` wraps `int` in a before-validator, validates the
  bound but exports `"ge": 1` instead of `"minimum": 1` (Pydantic 2.14); `x: JsonInt = Field(ge=1)`
  and `Annotated[int, Field(ge=1), BeforeValidator(...)]` export `minimum`. Any wrapping validator
  behaves the same, so the rule is "constraints on the field"; gate 1 reports the other form.
- `strict=True` refuses `1.0`, which JSON Schema counts as an integer; rejected.
