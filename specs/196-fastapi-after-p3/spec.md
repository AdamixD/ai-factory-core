# Feature Specification: Stack `fastapi` after P3

**Feature Branch**: `feat/196-fastapi-after-p3`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #196 (type User Story, US-05 of core's roadmap, epic E3 #183), narrowed at the
feature grilling of 2026-12-06. Make the `fastapi` stack package (US-04, spec 195) pass the
product's invariant vectors (the backend clause of FR-29), give it the named decimal type
`Percent3`, and add the common glue for products that provide `ui` and `api` (a dev proxy, the
API base URL, a root `compose`), proven by the `[react, fastapi]` template smoke; update
`af-fastapi` and move FR-29 to `implemented`. Decided by ADR-0016, ADR-0047, ADR-0048,
ADR-0050, ADR-0051 and ADR-0055; ADR-0063 (proposed) is context only.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #196)

- Q: Scope of US-05? → A: (1) a pytest invariant-vector runner in the `fastapi` template,
  (2) the named decimal type `Percent3`, (3) common glue for products providing `ui` + `api`,
  (4) the template smoke for `[react, fastapi]`, (5) an `af-fastapi` update for these, (6) FR-29
  to `implemented` once the backend clause passes. The generated web client moves to US-23
  (Now, in v0.2.0); the ADR-0050 spike moves to T-21 (Next; waits for formula-maker's canon to
  follow ADR-0051 – its `Percent` is `type: number` – and to carry `x-invariants`).
- Q: #246 (status of a failing upstream)? → A: 502/504 problems for operations served from an
  upstream are recorded as ADR-0063 `proposed`; the implementation is US-24 (Next, #246).
  Nothing of it is implemented here; `af-fastapi` keeps its "stay 500 until the canon names it"
  rule, citing ADR-0063 as proposed only if needed.
- Q: Root compose in the `[ui, api]` glue? → A: The root `compose.yaml` includes
  `{{api.directory}}/compose.yaml` (PostgreSQL 16 pinned by digest, ADR-0055) and carries a
  comment slot for the local OIDC server that US-15 adds. No OIDC server now.
- Q: CI for `ui` + `api` products? → A: No new job. The existing core matrix entry
  `react fastapi` of `Template smoke (fastapi)` additionally runs the react smoke on the
  combined product and checks the glue: `docker compose config` on the root compose and one
  request through the web dev proxy to the API (`/v1/...` or health through the proxied
  prefix). Products get no new workflow here; a shared product job (client drift) is decided
  in US-23.
- Q: Shape of the pytest runner? → A: It mirrors the vitest runner
  `stacks/react/template/src/test/vectors.ts`: it reads the product-root `tests/vectors/*.json`
  (the files the vitest runner reads), validates each against
  `.factory/schemas/invariant-vectors.schema.json`, requires `invariant` to equal the file stem
  and case names to be unique, checks two-way parity between the files and a Python registry of
  invariants (the counterpart of `src/domain/invariants.ts`), runs each case through
  `pytest.mark.parametrize` and asserts `errorCode` (valid → none), never a message; a case
  that carries only a message without `errorCode` is rejected; decimal inputs are strings.
  Self-tests on fixtures like `vectors.test.ts`. The template without a domain has an empty
  registry and no vector files and passes.
- Q: `Percent3`? → A: In `app/core/decimals.py`, built on the existing `DecimalString`: a
  percent 0–100 with at most 3 decimals; string-only input (a JSON number → 422
  `problem+json`), serialised as a string, JSON Schema forced to the canon's `type: string` +
  `pattern` (+ `format: decimal`) so gate 1 passes. The golden slice uses it with a vector file
  where "12.345" passes and "12.3456" fails in pytest; in the `[react, fastapi]` smoke the same
  vector file passes in vitest too (ADR-0051 confirmation).
- Q: Dev proxy and API base URL? → A: Generic names, no package names (`factory sync --check`
  forbids `react` / `fastapi` as words in another package and in `stacks/common`). The react
  `vite.config.ts` reads `API_ORIGIN` (and the optional `API_PATHS`, a comma list, default
  `/v1`) from the product-root `.env` (`loadEnv` on the parent directory with the prefix `API_`,
  so nothing reaches the client bundle) and, when it is set, proxies those paths to it. The
  client `src/api/client.ts` prefixes requests with `import.meta.env.VITE_API_BASE_URL`
  (default "" = same origin). The glue `stacks/common/<glue dir>/` writes the root
  `compose.yaml`, a root `.env.example` with `API_ORIGIN=http://localhost:{{api.dev-port}}`
  and a local-development runbook. Only `.env.example` may be committed (GR-SEC-002). The
  `fastapi` package already declares `dev-port: 8000`; the backend contract table in
  `stacks/README.md` gets the rows.
- Q: Generator changes? → A: `generator/factory/init.py` already has `glue_values` /
  `add_glue`; US-05 adds the `glue:` entry in `stacks/common/stack.yaml` and the glue
  directory. Shared generator files are touched minimally, if at all. `policies/`, the
  generator's policy and guardrail code and `dashboard/` are not touched (other sessions own
  them).

### Session 2026-12-06 (agent decisions, no maintainer available; smallest design consistent with the ADRs)

- Agent decision: the golden slice replaces its `Share` alias with `Percent3` (the field stays
  `share`, the canon is unchanged). Its vector file is `tests/vectors/share.json`, because the
  canon already names `x-invariants: [share]`; error codes `share-format` (pattern) and
  `share-type` (not a string, for example the JSON number `12.5`). The golden slice adds
  `docs/domain-model.md` with the rule `BR-01` the file cites and runs `check_vectors.py`
  among its checks, so its canon and vector file are checked like a product's.
- Agent decision: the Python registry is `api/app/invariants.py` (`INVARIANTS: dict[str,
  Check]`, empty in the template); the check type and `pydantic_check(adapter, codes)` (the
  counterpart of `zodCheck`: the first Pydantic error type maps to the error code, an unmapped
  type raises) live in `api/app/core/invariants.py`; the runner is `api/tests/vectors.py`, its
  self-test `api/tests/test_vector_runner.py`, the product's run `api/tests/test_invariants.py`.
  Files are validated with `jsonschema` 4.26.0, already a dev dependency of the template.
- Agent decision: in the `[react, fastapi]` smoke the vitest registry entry for `share` is
  written by core's CI step (core may name both packages); no file of either package names the
  other.
- Agent decision: the proxy check requests an unknown path under `/v1` through the web dev
  server and requires the API's `application/problem+json` answer (Vite's own fallback answers
  HTML), so it needs no database and no domain.
- Agent decision: the combined matrix entry installs Node and runs the react smoke without
  `AF_BASELINES` (screenshot comparison skipped, axe still runs); the react `Template smoke`
  keeps comparing the baselines in its pinned container.
- Agent decision: `VITE_API_BASE_URL` is read from `web/`'s own environment (Vite's default
  `envDir`), not from the root `.env.example`; it is typed in `src/vite-env.d.ts` and
  documented in the react sections. The root `.env.example` holds only `API_ORIGIN` and a
  commented `API_PATHS`.
- Agent decision: the backend contract table gets one new row `api-paths` (the package
  declares `dev-port`, serves its API under `/v1` and `/health` outside it – what the glue's
  proxy relies on); the `vectors` row is declared with the pytest runner instead of
  `pending: "#196"`. Rule 3 of `stacks/README.md` names the generic environment variables.
- Agent decision: no generator code changes; that `[fastapi]` alone and `[react]` alone get no
  glue is asserted by `test ! -e compose.yaml` in the existing CI steps, and the glue content by
  the combined smoke.
- Agent decision: `af-fastapi` gets one new eval task (a business rule with a `Percent3` input,
  its vector file and registry entry); only the `af-fastapi` arm runs, 3 runs, recorded in
  `evals.md` of this spec (ADR-0052's two-arm comparison was settled by spec 195).
- Agent decision: no `CHANGELOG.md` edit (the release-prep pull request writes it, ADR-0060);
  the roadmap row US-05 goes to `in progress`, then `done` with this pull request; FR-29 goes to
  `implemented` in the same pull request.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The backend passes the product's invariant vectors (Priority: P1)

A developer of a product that reached P3 implements the domain in `api/`. The same vector files
`tests/vectors/*.json` that the prototype passes in vitest now run in pytest against the
backend's own types through a registry of invariants; a missing entry, a missing file, a wrong
validity or a wrong error code fails the backend's tests.

**Why this priority**: the backend clause of FR-29 and ADR-0047's backend contract; without it
the business rules agreed at P1–P3 reach the backend unchecked.

**Independent Test**: the runner's self-tests on fixtures in the template; the golden slice's
`share.json` in core's smoke.

**Acceptance Scenarios**:

1. **Given** the template without a domain (empty registry, no vector files), **When** pytest
   runs, **Then** it passes.
2. **Given** a vector file whose invariant has no registry entry, **When** pytest runs,
   **Then** it fails, naming the file and the registry; **Given** an entry without a file,
   **Then** it fails, naming the expected file.
3. **Given** a case with a wrong validity or a wrong error code, **When** pytest runs, **Then**
   that case fails with its file, case name and expected versus actual.
4. **Given** a file that breaks the managed schema (for example an invalid case with only a
   `message` and no `errorCode`), an `invariant` that differs from the file name, or two cases
   with one name, **When** pytest runs, **Then** it fails and the file's cases do not run.
5. **Given** the golden slice's `tests/vectors/share.json`, **When** core's smoke runs pytest,
   **Then** "12.345" passes and "12.3456" fails with `share-format`.

---

### User Story 2 - A percent with three decimals as a named type (Priority: P1)

A developer declares a percent field with `Percent3` instead of writing a pattern; the
exported schema equals the canon's string with a pattern, and a number sent as JSON is refused.

**Why this priority**: ADR-0051; the first pilot domain (formula-maker) is full of such values.

**Independent Test**: template tests of `Percent3`; gate 1 on the golden slice.

**Acceptance Scenarios**:

1. **Given** a model with a `Percent3` field, **When** the schema is exported, **Then** the
   field is `type: string` with the pattern and `format: decimal`, and gate 1 passes against
   the golden canon.
2. **Given** a request with the JSON number `12.5` for that field, **When** it is posted,
   **Then** the answer is a 422 `application/problem+json`.
3. **Given** "100", "0" and "12.345", **When** they are validated, **Then** they pass and
   serialise back as strings; "100.001", "-1" and "12.3456" fail.

---

### User Story 3 - A `[ui, api]` product runs locally as one (Priority: P1)

A developer creates a product with `--stack react --stack fastapi`. The product root gets a
`compose.yaml` that includes the API's database, a `.env.example` that points the web dev
server's proxy at the API's dev port, and a local-development runbook; the web client calls the
API through the proxy without a base URL, and can take one for other origins.

**Why this priority**: blade-maker and formula-maker are `[react, fastapi]`; P4 needs the web
and the API running together.

**Independent Test**: core `Template smoke (fastapi)` for `react fastapi`.

**Acceptance Scenarios**:

1. **Given** `factory init --stack react --stack fastapi`, **When** it runs, **Then** the
   product root has `compose.yaml`, `.env.example` and `docs/runbooks/local-development.md`,
   with the API's directory and dev port filled in.
2. **Given** that product, **When** `docker compose config` runs in the root, **Then** it
   succeeds and shows the service `db`.
3. **Given** the root `.env` copied from `.env.example`, the API on its dev port and the web
   dev server, **When** a request for a path under `/v1` goes to the web dev server, **Then**
   the API answers it (`application/problem+json`).
4. **Given** `--stack fastapi` alone or `--stack react` alone, **When** init runs, **Then** no
   root `compose.yaml` and no root `.env.example` are written.
5. **Given** no `API_ORIGIN`, **When** the web dev server runs, **Then** it proxies nothing
   and the mocks work as before; **Given** `VITE_API_BASE_URL`, **When** the client calls,
   **Then** requests go to that origin.
6. **Given** core, **When** `factory sync --check` runs, **Then** the name check passes (no
   package name in the glue or in another package).

---

### User Story 4 - One vector file, two stacks (Priority: P2)

The maintainer sees in core's smoke that one vector file passes in vitest and pytest alike,
the confirmation ADR-0051 asks for.

**Why this priority**: proves that decimal strings travel unchanged between the stacks.

**Independent Test**: the `react fastapi` matrix entry runs vitest on the golden vector file.

**Acceptance Scenarios**:

1. **Given** the golden slice laid over the combined product and a vitest registry entry for
   `share`, **When** the web tests run, **Then** the same `share.json` passes in vitest.

---

### User Story 5 - Agents know the vectors and `Percent3` (Priority: P2)

An agent building a domain slice with `af-fastapi` declares percents with `Percent3`, adds a
registry entry for every vector file and never asserts a message.

**Why this priority**: ADR-0052; the checks catch mistakes, the skill avoids them.

**Independent Test**: the skill's new eval task, three runs.

**Acceptance Scenarios**:

1. **Given** a business rule with a vector file and a percent input, **When** the agent
   implements it with `af-fastapi`, **Then** it uses `Percent3`, adds the registry entry and
   pytest passes.

### Edge Cases

- A vector file whose cases need a type the backend lacks: the entry raises on an unmapped
  error type, so a vector never passes by accident.
- `API_PATHS` with several prefixes (`/v1,/auth`): each is proxied; an empty `API_ORIGIN`
  proxies nothing.
- A `[ui, api]` product whose web runs on another origin in production: `VITE_API_BASE_URL`;
  mocks match same-origin paths only, so it stays empty in development.
- The root `.env` is ignored by git; `check_env_files.py` keeps rejecting any other committed
  `.env*` file.
- A failing upstream answers 500 (ADR-0063 is proposed; US-24 changes it).
- A product created as `[react]` that adds `fastapi` later: US-03.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The `fastapi` template MUST run the product-root `tests/vectors/*.json` in
  pytest: schema validation against `.factory/schemas/invariant-vectors.schema.json`,
  `invariant` equal to the file stem, unique case names, two-way parity with the registry
  `app/invariants.py`, one parametrised test per case asserting validity and `errorCode`.
- **FR-002**: The runner MUST have self-tests on fixtures (correct file, no files, wrong
  validity, wrong code, malformed file, message instead of a code, file without entry, entry
  without file), like `src/test/vectors.test.ts`.
- **FR-003**: `app/core/decimals.py` MUST export `Percent3` (0–100, at most three decimals) on
  `DecimalString`: strings only, serialised as strings, JSON Schema `type: string`, `pattern`,
  `format: decimal`; a JSON number MUST give a 422 `problem+json`.
- **FR-004**: The golden slice MUST use `Percent3`, carry `tests/vectors/share.json` ("12.345"
  valid, "12.3456" invalid) with its registry entry and domain rule, and pass every gate,
  pytest and `check_vectors.py`.
- **FR-005**: `stacks/common/stack.yaml` MUST have the glue entry `{needs: [ui, api]}` whose
  directory writes the root `compose.yaml` (including `{{api.directory}}/compose.yaml`, a
  comment slot for US-15's OIDC server), `.env.example`
  (`API_ORIGIN=http://localhost:{{api.dev-port}}`) and `docs/runbooks/local-development.md`.
- **FR-006**: The react template's `vite.config.ts` MUST proxy `API_PATHS` (default `/v1`) to
  `API_ORIGIN` read from the product root with the prefix `API_` only when it is set;
  `src/api/client.ts` MUST prefix requests with `VITE_API_BASE_URL` (default same origin).
- **FR-007**: No file under `stacks/<package>/` or `stacks/common/` MUST name another package
  (`factory sync --check`).
- **FR-008**: Core `Template smoke (fastapi)` for `react fastapi` MUST run the react smoke on
  the combined product, `docker compose config` on the root compose, one request through the
  web dev proxy to the API, and vitest on the golden vector file; `[fastapi]` and `[react]`
  products MUST get no glue.
- **FR-009**: `stacks/fastapi/stack.yaml` MUST declare `backend-contract: vectors` with the
  runner and its smoke step and the new `api-paths` row; `stacks/README.md` MUST list the row
  and the glue's environment variables.
- **FR-010**: `af-fastapi` MUST teach `Percent3`, the registry and the vector rules, stay
  under 500 lines and keep the 500 rule for failing upstreams; its evals MUST get a task for
  them.
- **FR-011**: `docs/tech.md`, `docs/structure.md` and the stack sections MUST describe the
  runner, `Percent3` and the glue; FR-29 MUST move to `implemented`.

### Key Entities

- **Invariant registry (backend)**: `api/app/invariants.py`; each vector file's invariant
  name mapped to a check that wraps the domain type and returns an error code.
- **Vector file**: `tests/vectors/<invariant>.json` at the product root, the format of the
  managed schema; shared by every stack's runner.
- **Glue `[ui, api]`**: `stacks/common/glue/ui-api/`, written to the product root by init.
- **`Percent3`**: a named decimal type of the `fastapi` template.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: One vector file gives the same verdict in both stacks: "12.345" passes and
  "12.3456" fails in pytest and vitest in core's smoke.
- **SC-002**: Each of the three parity and format failures (file without entry, entry without
  file, message-only case) fails the backend's tests.
- **SC-003**: A `[react, fastapi]` product made by init answers a request through the web dev
  proxy from the API, and its root compose is valid; `[fastapi]` and `[react]` products get no
  root compose.
- **SC-004**: Every check of `AGENTS.md` and every CI job passes on the branch, including
  `factory sync --check` and the golden mutations.
- **SC-005**: FR-29 is `implemented` and `backend-contract: vectors` is no longer pending.

## Assumptions

- US-04 (#195) is merged; its golden slice and gates are the base.
- No product workflow changes here; a shared `[ui, api]` product job is decided in US-23.
- The generated web client, MSW on generated schemas and the client drift check are US-23;
  502/504 is US-24; the ADR-0050 spike is T-21; the OIDC server in compose is US-15; adding a
  stack to an existing product is US-03.
- Docker Compose v2.20 or later (`include:`) on the developer's machine and the runners.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #196 | issue body; feature grilling 2026-12-06 | scope, acceptance, clarifications |
| US-05, US-23, US-24, T-21 | `docs/roadmap.md` @ 24c8e9f | the split of US-05 |
| FR-29 | `docs/requirements/requirements.md`, status accepted | the backend clause |
| ADR-0016 | accepted | invariant vectors shared by stacks |
| ADR-0047 | accepted | glue in the common layer, no package names, backend contract |
| ADR-0048 | accepted | `fastapi` after P3 |
| ADR-0050 | accepted | gate 1 against the exported schema |
| ADR-0051 | accepted | decimals as strings, confirmation in both stacks |
| ADR-0055 | accepted | PostgreSQL 16 by digest in compose |
| ADR-0063 | proposed | context: failing upstreams stay 500 here |
| `specs/195-fastapi-stack/` | `develop` @ ff68a9a | the package this spec extends |
| `stacks/react/template/src/test/vectors.ts` | `develop` @ ff68a9a | the runner the pytest runner mirrors |
