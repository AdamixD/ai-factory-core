# Stack packages

A product is built from the common layer and zero or more stack packages
(ADR-0022, ADR-0024). Packages are building blocks (ADR-0047): the shape of a product
follows from what its packages provide, packages never name each other, and the glue
between them lives in the common layer. `factory init` and `factory sync` enforce the
mechanical part of this contract; the rest is checked in review.

## The package contract

A package is `stacks/<name>/` with:

| Part | Content |
|---|---|
| `stack.yaml` | `schema: 1`, `directory` (one path segment), `provides`, `file-classes`, `managed`, `smoke`; optional `dev-port`, and `catalogue` for a UI |
| `template/` | copied once to `<directory>/` by init, or by `factory_stack.py add` for a stack added later |
| `sections/tech.md`, `sections/structure.md` | appended to the product's `docs/` files by init (or `factory_stack.py add`) |
| `managed/` | files listed under `managed:`, copied by init until product sync owns them |

Init and sync refuse a `stack.yaml` that breaks its shape (generator/factory/profile.py, ADR-0064):
the package name (`<name>`) and `directory` match `[a-z][a-z0-9-]*`; each `managed:` entry is
`{from: <core path>, to: <product path>}` with an optional `adopts: [<sha256>, …]` – earlier
contents core shipped at `to` (for example a template stub) that product sync replaces without a
conflict (spec 303) – both paths relative POSIX paths without `..`, `\`, a leading
`/` or an empty or `.` segment; and a `from` that exists must resolve inside core (a symlink out of
core is refused).

Rules:

1. **Capabilities.** `provides:` lists what the package gives a product:
   - `ui` – a user interface: the prototype stages P1 and P2, the UI skills
     (`provides:ui` scope), file class `ui` and a `catalogue`;
   - `api` – a backend: the package uses `directory: api`, and a product has at most one
     (init and sync refuse "two packages provide `api`"; a second backend is a separate
     product).

   A product without `ui` gets the stages without the prototype; with `api` and without
   `ui`, P3 derives the contract and its mock for consumers. The old key `ui: true` is
   refused.
2. **No names.** No file under `stacks/<name>/` (nor under `stacks/common/`) names another
   package as a word; `factory sync --check` in core fails on it. Packages meet only at the
   shared canons: `contracts/openapi.yaml`, `docs/data-model.md` with the generated
   `docs/generated/schema.sql`, the invariant vectors `tests/vectors/*.json` and `policies/`
   by file class. The check matches whole words without regard to case, so a package name
   must not be a word its neighbours need (a file extension, a runtime): choose a distinct
   name, or change the check in the same pull request that adds the package.
3. **Glue in the common layer.** What only a combination needs (a dev proxy, `compose`, a
   shared CI job) is a `glue:` entry of `stacks/common/stack.yaml`:

   ```yaml
   glue:
     - {needs: [ui, api], template: glue/ui-api}
   ```

   Init copies `stacks/common/<template>/` to the product root when the product provides
   every capability in `needs`, replacing `{{<capability>.directory}}` and
   `{{<capability>.dev-port}}` with the providing package's values; a placeholder no
   package declares is refused. The glue `[ui, api]` writes the root `compose.yaml`
   (including `{{api.directory}}/compose.yaml`), the root `.env.example` and
   `docs/runbooks/local-development.md`. Its root `.env` gives the UI's dev server
   `API_ORIGIN` (`http://localhost:{{api.dev-port}}`) and the optional `API_PATHS`
   (comma-separated path prefixes, default `/v1`), which it proxies to that origin; the
   UI's API client takes an optional base URL from its own environment
   (`VITE_API_BASE_URL`, default the same origin). A backend declares its `dev-port`.
4. **Smoke.** `smoke:` holds the commands core CI `Template smoke` and the product workflow
   run in `<directory>/`. The core matrix covers only combinations products use (ADR-0047
   rule 8).

## The backend contract

Every package that provides `api` proves in its `smoke` (ADR-0047 rule 6) and declares in
`stack.yaml` under `backend-contract:` for each proof `{file: <path relative to the package>,
step: <a command of its smoke:>}` – the file that gives the proof and the smoke step that runs
it – or `{pending: "#<issue>"}` while an open item adds it. The generator test
`test_backend_contract.py` fails a package that lacks a key, names a missing file or names a
step its `smoke:` does not run.

| Key | Proof | Source |
|---|---|---|
| `must-checks` | a CI step or test named with the ID of every `MUST` rule that applies to it (file classes, `provides:`; CI `MUST coverage` in core, `docs/tech.md`) | ADR-0016, ADR-0058 |
| `contract-gates` | the contract gates | ADR-0050 |
| `vectors` | a runner for the invariant vectors `tests/vectors/*.json` in the package's tests over the registry of invariants | ADR-0016, FR-29 |
| `schema-comparison` | the schema comparison after migrations against `docs/generated/schema.sql` | ADR-0039 |
| `log-format` | log entries in the format of `policies/logging/log-entry.schema.json` | ADR-0047 |
| `upstream-factory` | the upstream client factory | ADR-0049 |
| `auth-extension-point` | an authentication extension point | ADR-0045 |
| `api-paths` | `dev-port` in `stack.yaml`; the API under `/v1` and `/health` outside it, served by the dev server the `[ui, api]` glue proxies to | ADR-0047, spec 196 |
| `compose-db` | a managed `<directory>/compose.yaml` with the service `db` (PostgreSQL pinned by digest), which the `[ui, api]` glue includes | ADR-0055, spec 195 |
| `image` | a managed container image definition built from the product root: a base pinned by digest, locked runtime dependencies only, a non-root user, the production server as its command, and the product's system packages with a licence and a reason each | ADR-0075 |
| `migrate-step` | the migrations run by the image as their own command, under a database lock, never at the application's start | ADR-0039, ADR-0075 |
| `readiness` | `/ready` beside `/health`, outside `/v1` and the exported schema: 200 when the database answers and its migrations are not behind the code, a 503 problem document otherwise; never a check of the identity provider | ADR-0075 |

A new backend joins by meeting this table, without changes to other packages, the process
or the stage skills. Interchangeability is proven only once a second backend exists.

## Adding a package

1. Write `stack.yaml` with `provides:` and the parts above; keep the package free of other
   package names.
2. Add `sections/`, `template/` and, for a backend, the proofs of the table in `smoke:`.
3. Run `uv run generator/factory_sync.py --check`, the generator tests and the template
   smoke (`AGENTS.md`, "Checks").

A product made by init gets a package later with `uv run generator/factory_stack.py add
<stack> --root <core> --product <dir>` (ADR-0047 rule 7, `docs/tech.md` "Adding a stack to a
product"): the template, sections and newly enabled glue once, then product sync. The result
equals init with the package appended to `stacks:`, so a package needs nothing extra for it.
