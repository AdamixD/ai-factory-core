# Implementation Plan: `fastapi` stack and `af-fastapi` fixes from the closing pilot

**Branch**: `feat/439-fastapi-pilot-fixes` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

The managed OIDC smoke test takes its persona and role from the product's own `idp/local.json`.
`Principal` gains the user's display name through the IdP profile's `name` claim. The managed
`app.core.jsontypes` gains `JsonDate`. `af-fastapi` (and the gate 3 conftest's docstring) says how a
product's own request limit meets gate 3, and carries the pilot's four patterns: `raiseload()`, a
bulk `update()` bypasses the audit stamp, a named scalar of the canon as a PEP 695 `type` alias,
and an invariant rule bound to a field as a function.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `skills/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, the stack's `sections/`, the managed IdP matrix runbook, `af-fastapi`; the roadmap row of T-56 is set by the coordinator at merge |
| III. Stable IDs | Pass – no new ID |
| VI. `MUST` rules have checks | Pass – no rule changes; GR-AUTH-006's rule test stays green with `name` read in `oidc.py` only |
| VIII. English | Pass |

## Design

### The OIDC smoke test (managed, `stacks/fastapi/managed/api/tests/test_oidc_smoke.py`; finding 1)

- `personas(manifest, issuer_id, roles_claim, name_claim) -> list[Persona]`: the
  `requestMappings` (`requestParam: client_id`, a literal client id) of the token callback whose
  `issuerId` is `issuer_id`, with the roles of the form `<Object>.<Role>` under the profile's roles
  claim; a persona without such a role is left out. `Persona(client, roles, name)`.
- `persona(settings, path=MANIFEST)`: the issuer id is the last path segment of `OIDC_ISSUER`
  (the local issuer serves `http://localhost:8080/<issuerId>`); the service's own `OIDC_CLIENT_ID`
  is left out; the personas keep the manifest's order, and a persona with a name (a user) comes
  before one without (an application; a stable sort); none left → `pytest.fail` naming the
  manifest's path, the issuer and the roles claim.
- The authorised call requires the persona's first role (200) and `absent_role(roles)`, a
  `Smoke.Absent<n>` it does not hold (403), and checks that the principal's roles hold the
  persona's and its `name` is the persona's. The delegated call uses the same persona.
- `candidates(settings, path)` lists the usable personas in that order; a third call test
  validates a token of each and checks its roles and name (`None` for an application such as the
  template's `service`).
- The skip moves from the module to the calls (`@smoke`), so three tests of the persona's choice
  run in every `uv run pytest`, on a manifest of the product's own personas in `tmp_path` (a
  roles claim that is a single string, a pattern client, the service's own client, a later user).
- `stacks/fastapi/stack.yaml` `smoke:` runs the smoke test a second time against the issuer of
  `local-ping` (`OIDC_PROFILE=local-ping`, the `.env` issuer's last segment replaced), so both local
  profiles' personas, names included, are proved in core's template smoke.

### `Principal.name` (managed `app/core/oidc.py`; finding 18)

- `Profile.name: str = "name"` (the OIDC standard claim) for every profile; `"name"` joins the
  `unconfirmed` of `entra` and `ping`.
- `Principal.name: str | None = field(default=None, repr=False)`, the last field (a positional
  construction of the earlier fields keeps working); `Validator.principal` sets it from the claim
  when it is a non-empty string, else `None`. Introspection reads the same claim of the answer.
- `tests/test_oidc.py`: a token with `name` gives it and leaves it out of `repr`; `None`, `""`, a
  number and a list give `None`; introspection gives it too.
- The template's `idp/local.json`: the `local-ping` user personas get a `name` (the `local-entra`
  ones have it; `service` stays without).
- `tests/test_oidc_matrix.py`: the user-token test also asserts `caller.name`; the managed matrix
  runbook names `name` in its results table and in PingFederate's attribute contract. Core's
  Keycloak interop job runs it (Keycloak's default `profile` scope maps `name` into the access
  token of the realm's user, who has a first and last name).

### `JsonDate` (managed `app/core/jsontypes.py`; finding 2)

- `json_date(value)`: a `date` that is not a `datetime`, or a string matching `YYYY-MM-DD`;
  anything else `PydanticCustomError("date_type", …)`. `JsonDate = Annotated[datetime.date,
  BeforeValidator(json_date)]`; the base type keeps `format: date`, and Pydantic's date parser
  still refuses a day that does not exist.
- `tests/test_jsontypes.py`: the accepted and refused forms, the `date_type` error, the schema,
  and the 422 through FastAPI.

### Gate 3 and a request limit (finding 3)

As decided at the grilling (spec Clarifications Q1): no change to gate 3's client. `af-fastapi`
("A request limit and gate 3", beside the upstream fakes) and the managed conftest's docstring say
that a product's own limit is raised for gate 3 in `tests/contract/overrides.py`, that this lifts
it only for gate 3's client, and that the product's own test proves the limit and its 429; the
stack's `sections/tech.md` and `structure.md` name it.

### `af-fastapi` patterns (findings 4–7)

- Step 3 "Repository": `raiseload(Model.relation)`, never the deprecated `noload()` (verified:
  SQLAlchemy 2.1.10 raises `SADeprecationWarning`, an error under `filterwarnings = ["error"]`).
- "Audit columns": a bulk `update()` / `delete()` bypasses the flush stamp; Incorrect/Correct.
- "A scalar the canon names" after "Decimals are strings with a pattern": `type Money = …`
  (verified: a `type` alias exports `$defs/Money` and a `$ref`; the plain alias is inlined).
- "Invariant vectors": the rule as one function bound with `field_validator("<field>")(rule)` on
  the vector's type and the endpoint's schema (verified: a subclass puts the inherited fields and
  their errors first); the gate table's ST202 row names the field validator instead of a model
  validator.
- Also: `JsonDate` with the JSON types; `principal.name` and the product's own personas in
  "Authentication and roles".

### Docs

`docs/tech.md` (the fastapi template smoke's authorised call uses a persona of the product's
manifest), `stacks/fastapi/sections/tech.md` (request types, authentication, contract),
`stacks/fastapi/sections/structure.md` (`jsontypes`, `contract/overrides.py`).

## Breaking change (ADR-0074)

Not breaking: a new field with a default on `Principal` and `Profile`, a new type, a managed test
that accepts more manifests than before (every product passing the old test has `viewer` and
`technologist` with roles, so the new choice finds a persona), and skill text. The pull request
runs `check_breaking.py` and states the reading if a signal fires.

## Tests

- Red: a product with its own personas fails the old smoke test (RS #23, FM #88); `JsonDate`
  and `Principal.name` do not exist.
- Green: the managed tests in a product made from this branch (`uv run pytest`), the fastapi
  template smoke and the golden run, the smoke test against the local issuer with the template's
  personas renamed and their roles changed, under both local profiles; the checks of `AGENTS.md`.
