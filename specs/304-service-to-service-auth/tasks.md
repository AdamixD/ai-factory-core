# Tasks: Service-to-service authentication (US-27, US-15b)

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [quickstart.md](quickstart.md)

Paths below are relative to the repository root; `M/` is `stacks/fastapi/managed/api/`, `T/` is
`stacks/fastapi/template/`. Part of each task (plan, "Parts for sub-sessions"): A, B, C or D.

## Phase 1: Setup

- [x] T001 [A] Add `authlib==1.9.11` and the import-linter ignore `app.core.oidc_client -> httpx2` to `T/pyproject.toml`; regenerate `T/uv.lock` (research R1)
- [x] T002 [A] Add `OIDC_TOKEN_MODE`, `OIDC_CLIENT_ID`, `OIDC_CLIENT_KEY`, `OIDC_CLIENT_KEY_ID` placeholders to `T/.env.example` (plan §11)

## Phase 2: Foundational

- [x] T003 [A] Extend `M/app/core/oidc.py`: profile fields `delegation`, `request`, `introspection`; `Principal.inbound_token`; `OidcSettings` token mode and client identity; `check()` rules; discovery cache (plan §1)
- [x] T004 [A] Extend `M/tests/oidc_issuer.py`: discovery endpoints, registered clients, `/token` verifying assertions, the three grants, reference tokens and `/introspect`, `token_source()` helper (plan §5)
- [x] T005 [A] Move `T/app/core/upstream.py` to `M/app/core/upstream.py` and `T/tests/test_upstream.py` to `M/tests/test_upstream.py`; managed docstrings (plan §3, research R8)

## Phase 3: User Story 1 – client credentials (P1)

**Independent test**: `uv run pytest tests/test_oidc_client.py tests/test_upstream.py` in a fresh product.

- [x] T006 [US1] [A] Create `M/app/core/oidc_client.py`: `ClientIdentity`, `identity()`, `TokenCache`, `MemoryTokenCache`, `TokenSource.client_credentials`, `BearerAuth`, `TokenError`, `token_source()` (plan §2, research R5–R7)
- [x] T007 [US1] [A] `oidc-client-credentials` in `M/app/core/upstream.py`: `audience`, `scope`, `parse()` checks, `client()` with `BearerAuth` (plan §3)
- [x] T008 [US1] [A] Tests in `M/tests/test_oidc_client.py` (assertion negatives, cache reuse and expiry, LRU bound, missing identity, token error) and OIDC cases in `M/tests/test_upstream.py` (spec US1, SC-002, SC-003)
- [x] T009 [US1] [A] Drop `client-id` / `client-secret`, require `audience` and `in-idp: true` for OIDC modes in `stacks/common/managed/upstreams.schema.json` (plan §4)

## Phase 4: User Story 2 – delegated calls (P1)

**Independent test**: the delegated cases of `M/tests/test_oidc_client.py` and `M/tests/test_upstream.py` under `local-entra` and `local-ping`.

- [x] T010 [US2] [A] `TokenSource.delegated` (on-behalf-of and token exchange by profile) in `M/app/core/oidc_client.py`; `on_behalf_of` in `M/app/core/upstream.py`; validators set `inbound_token` in `M/app/core/oidc.py` (plan §1–3)
- [x] T011 [US2] [A] Tests: delegated token ≠ inbound, audience of the upstream, user as subject, per-user cache, refusal without a principal, named `test_GR_AUTH_007_…` where they prove the rule (spec US2)
- [x] T012 [US2] [A] Smoke: one client-credentials and one delegated call in `M/tests/test_oidc_smoke.py`; `--new-client-key` in `M/scripts/dev_token.py`; `T/idp/local.json` unchanged (plan §6)

## Phase 5: User Story 3 – introspection (P2)

**Independent test**: `uv run pytest tests/test_oidc.py -k introspection`.

- [x] T013 [US3] [A] `Introspector` and `from_settings` token mode in `M/app/core/oidc.py` (plan §1, research R6)
- [x] T014 [US3] [A] Introspection tests in `M/tests/test_oidc.py`: active, inactive, foreign `iss`, foreign `aud`, no or past `exp`, unreachable endpoint, cache, start-up refusal for `entra` / `local-entra` and without a client identity (spec US3, SC-002)

## Phase 6: User Story 4 – IdP manifest (P2)

**Independent test**: `uv run pytest tests/test_idp_manifest.py`.

- [x] T015 [P] [US4] [B] Create `stacks/common/managed/idp.schema.json` and its managed entry in `stacks/common/stack.yaml` (plan §7)
- [x] T016 [P] [US4] [B] Create `M/tests/test_idp_manifest.py` (schema, roles of the API, OIDC upstream audiences, absent manifest) (plan §7)

## Phase 7: User Story 5 – rules, matrix and interop (P3)

- [x] T017 [P] [US5] [B] GR-AUTH-007 and GR-AUTH-008 in `policies/auth/POLICY.md` (version 0.2.0); run `uv run generator/factory_sync.py` (plan §8)
- [x] T018 [P] [US5] [B] Rule tests in `M/tests/rules/test_oidc_rules.py` with `M/tests/rules/fixtures/GR-AUTH-007/{invalid,valid}.py`; GR-AUTH-008 schema and settings tests; `T/tests/rules/README.md` (plan §8)
- [x] T019 [P] [US5] [B] `skills/af-fastapi/SKILL.md`: OIDC modes, `on_behalf_of`, token mode, manifest, dev key (plan §8)
- [x] T020 [US5] [C] Create `M/tests/test_oidc_matrix.py` (skipped unless `OIDC_MATRIX=1`) (plan §10)
- [x] T021 [US5] [C] Create `stacks/fastapi/interop/keycloak.py` and `.github/workflows/oidc-interop.yml` (Keycloak of research R3); run it locally once (plan §10)
- [x] T022 [US5] [C] Create `stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md`, managed to the product's `docs/runbooks/` (plan §10)

## Phase 8: Golden slice and stack

- [x] T023 [D] Golden: `contracts/idp.yaml`, upstream `ledger` with client and test, mutations for GR-AUTH-007, GR-AUTH-008 and the manifest in `stacks/fastapi/golden/golden.py` (plan §9)
- [x] T024 [A] `stacks/fastapi/stack.yaml`: managed entries with `adopts:`, `backend-contract.upstream-factory` (plan §11)

## Phase 9: Polish

- [x] T025 Docs: `docs/tech.md`, `docs/structure.md`, `stacks/fastapi/sections/tech.md` and `structure.md`; product-sync notes and the mTLS roadmap item handed to the coordinator (plan §11)
- [ ] T026 Run every check of `AGENTS.md`, the fastapi template smoke, the golden run and every `scripts/tests/*.sh` (quickstart)
- [ ] T027 Self-review by `af-code-review` axes; record in `specs/304-service-to-service-auth/review.md`

## Dependencies

T001–T005 before every story; US1 before US2 (same files); US3 after T003–T004; Part B (T015–T019)
runs in parallel with Part A from the start (it uses only the names fixed in the plan); T020–T022
after US1–US3; T023 after A and B; T026–T027 last.

## Implementation strategy

MVP: US1 (client credentials, the report-service pilot's need). Then US2, US3 in this session,
Part B in a sub-session, then matrix, interop, golden and the checks.
