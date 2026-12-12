# Tech – ai-factory-core

| Area | Choice | Notes |
|---|---|---|
| Process foundation | [github/spec-kit](https://github.com/github/spec-kit) v1.5.0, commit `5e68835` | pinned in `.factory/speckit.lock.json`; no fork |
| Spec Kit runner | `uv` / `uvx` | `uvx --from git+https://github.com/github/spec-kit.git@<commit> specify …` |
| Agents | Claude Code, GitHub Copilot (the VS Code Copilot harness, ADR-0086) | one source of skills, agents and policies; `factory sync` generates the Claude files (F1.5, agents F1.12) and the Copilot files (`.github/skills`, `.github/agents`, the hook files `.github/hooks/af-*`, and `.github/instructions` only without the Claude target; ADR-0087, ADR-0103, specs 462 and 464) for the tools the profile's `agents:` lists; each human who works with Copilot does the one-time VS Code step once per machine – approvals and an allowlist in VS Code user settings, which the repository cannot ship (ADR-0091; `docs/runbooks/vscode-copilot.md`, spec 466) |
| Spec Kit integrations | `claude` (the default) and `copilot` (ADR-0087, ADR-0092, spec 463) | `specify init` installs `claude`, `specify integration install copilot --force` adds `copilot`: `.claude/skills/speckit-*` and `.github/skills/speckit-*` (`/speckit-<name>` in both tools) and `.specify/integrations/<key>.manifest.json`; extension commands register for the active integration only, so the install ends with `specify integration use copilot` and `use claude` (`install_speckit` in `generator/factory/init.py`, the same order in `scripts/ci/check_speckit_drift.py`); a repository gets the integrations of its profile's `agents:` (both by default; core lists both, which the drift check assumes; spec 462) |
| Spec Kit extensions | `ai-factory` (core, `speckit/extensions/ai-factory/`); upstream `git` not installed | ADR-0004; listed in the lock |
| Spec Kit presets and bundles | presets `ai-factory-base` (product constitution, Sources section in specs) and `ai-factory-<stack>` (now `react`: plan and tasks sections); local bundles `ai-factory` and `ai-factory-<stack>` | ADR-0027; core installs `ai-factory-base` and bundle `ai-factory`; listed in the lock |
| Python for template resolution | `scripts/speckit-python` (`uv run --no-project --with pyyaml==6.0.4 python3`), set as `SPECKIT_PYTHON_EXECUTABLE` in `.claude/settings.json` and, for the VS Code terminal, in `.vscode/settings.json` (`terminal.integrated.env.linux`, `.osx`, `.windows`; a template file `factory init` writes once and product sync never touches, git-tracked through `!.vscode/settings.json`) | ADR-0027, ADR-0087; with a preset installed Spec Kit parses `preset.yml` with PyYAML; the Copilot agent's shell does not receive the VS Code variable, and a value it sets does not carry to its next command (T-64, `docs/runbooks/copilot-harness-test.md`, ADR-0104); on Windows the value, a POSIX shell script, runs where Spec Kit's `sh` scripts run (Git Bash or WSL), not in cmd or PowerShell; so `.vscode/settings.json` serves only the human's integrated terminal, and an agent whose tool has no repository `env` sets the variable in the same command as the Spec Kit script (`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python <script>` in a POSIX shell, `$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'; <script>` in PowerShell), as core's `AGENTS.md` and the products' managed block say (ADR-0104, spec 464); another terminal, and products made before spec 463: `export SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python` |
| Scripts and CI checks | Python 3.11+ standard library | `scripts/ci/` |
| Generator `factory sync` | Python 3.11+, PyYAML 6.0.4, skills-ref 0.1.1, declared inline (PEP 723), run with `uv run` | `generator/`; ADR-0020 |
| CI | GitHub Actions | actions pinned by commit SHA |
| Release versioning | git-cliff 2.14.2 (MIT OR Apache-2.0) from PyPI through `uv tool run`, configured by the root `cliff.toml`; `scripts/release.py` (standard library) | FR-32; ADR-0060; pin and section below |
| Secret scanning | gitleaks 8.30.1 (MIT) release binary in CI `Secrets` (core and products) through `scripts/ci/scan_secrets.sh` (the scanned range per event) with the managed `.gitleaks.toml`, `scripts/ci/check_env_files.py` (standard library); GitHub secret scanning with push protection on public repositories | GR-SEC-001, GR-SEC-002; ADR-0057, ADR-0067; pin below |
| Tracker | GitHub Issues | branch names use issue numbers |
| Merge path | `scripts/merge-pr.sh` (bash + GitHub CLI `gh`), skill `af-merge` | ADR-0002; protection by convention |
| Knowledge skills | `af-grilling` (two levels, grounded input for specify), `af-requirements`, `af-adr`, `af-handoff` (handoff outside the repository) | FR-05, FR-06, FR-45; ADR-0012; validated with `uvx --from skills-ref==0.1.1 agentskills validate skills/<name>` |
| Review and pull requests | `af-code-review` (axes, agent `af-reviewer`, record `specs/<feature>/review.md`; axis `ui` on screenshots), `af-pr` (draft, gate, open on a yes) | FR-48, FR-24; ADR-0030, ADR-0029, ADR-0037 |
| Coordination | `af-orchestrate` (the lead: a brief per item, the overlap check of owned files, at most three workers, a worktree per item under `.worktrees/`, reports of at most 15 lines, gated steps in the lead's session, the board from the state's `work`), agent `af-worker`, the rules of `policies/coordination` loaded by the skill (spec 510) | FR-59; ADR-0100, ADR-0091, ADR-0069; evals in `skills/af-orchestrate/evals/` |
| Router and triage | `af-factory` (state from `scripts/factory_status.py`, the greeting, paths, gates; the always-on policy `policies/interaction`, ADR-0099), `af-triage` (defect or requirements change, defect grounded input; an intake issue yields a new Bug or Task) | FR-04, FR-22, FR-55, FR-53; ADR-0033, ADR-0034, ADR-0040; evals in `skills/<name>/evals/` |
| Agent side of the Jira overlay | `scripts/tracker_read.py` (read only, a personal `JIRA_READ_TOKEN`: `ref`, `fetch`, `compare`, `clean`, `report`, `check`), `github.tracker` of `scripts/factory_status.py`, `af-factory` (alarms first, "check Jira", a Jira key), `af-intake` (claim, cache; core and products), `af-pr` (snapshot comparison), `af-roadmap` (`From #N`), the `**Jira**` line of the base preset's Sources checked by `scripts/ci/check_spec_artifacts.py` | FR-57, FR-53; ADR-0078, ADR-0079, ADR-0080; spec 449; tests `test_tracker_read.py`, `test_spec_jira_line.py`, `test_factory_status.py` |
| Withdrawal | the router's intent (`skills/af-factory/references/withdrawal.md`), `scripts/withdraw.py` (preview, then `--yes`: pull requests first, then issues as not planned, with the record, then the Task `Record the withdrawal of …` whose `docs/` branch carries the `dropped` rows), the rule `scripts/ci/withdrawal_rules.py` shared by the router's gates `withdrawn`/`withdrawn-merge` and `scripts/merge-pr.sh`; `af-intake`, `af-triage`, `af-roadmap`, `af-pr`, `af-merge` | FR-51; ADR-0082; tests `scripts/tests/test_withdrawal_rules.py`, `test_withdraw.py`, `test_merge_pr_withdrawn.sh` |
| Dashboard | `scripts/factory_dashboard.py` writes the contract `dashboard.json` (schema in `dashboard/`) and is `factory dashboard`, the local mode; `dashboard/` is a React application on the catalogue with the template's gates; `.github/workflows/dashboard.yml` tests it and publishes the snapshot to Pages; products publish theirs with the managed `stacks/common/managed/dashboard.yml` from the release bundle, without Node (spec 547); the graph tab follows in US-22; on Pages the open pull requests are read live in the browser (US-41) | FR-33, FR-34, FR-54; ADR-0062, ADR-0084, ADR-0116 |
| Product skills | `af-intake` (source materials, ADR-0023; since spec 449 also in core, where only its Jira intake applies, FR-57), `af-roadmap` (plan and stage; also core's roadmap with core's stages, FR-31, ADR-0044), `af-prototype` (P1 build, P2 acceptance; scope `provides:ui`, ADR-0047), `af-ui` (compose screens from the catalogue's blocks and components following the UX standard, report gaps to core; scope `provides:ui`), `af-derive-model` (P3 data model, generated DDL and contract; model changes P3–P5), `af-fastapi` (the backend's domain slices, migrations, upstream clients and gate failures; scope `stack:fastapi`, evals in two arms, ADR-0052) | FR-12, FR-15, FR-20, FR-23, FR-31, FR-28, FR-29; ADR-0025, ADR-0038, ADR-0039, ADR-0031, ADR-0036, ADR-0040; selected per profile by `metadata.scope` (ADR-0026); evals in `skills/<name>/evals/` |
| Product creation | `factory init` v0 (`uv run generator/factory_init.py`, `--answers` without a terminal); the setup wizard `af-setup` (a new product from a core session: interview, init, the GitHub repository and bootstrap on the maintainer's yes, the first push the maintainer's own command that the wizard checks, #568; then the setup list from its first `todo` step, human-only steps as one link, one action and a check, secrets only in the human's terminal; its rules GR-SET-001 and GR-SET-002 in the skill-scoped policy `policies/setup`; evals in one fixture whose seven states build on the af-factory fixture, spec 514); adding a stack to a product: `factory_stack.py add` (`uv run generator/factory_stack.py`) | FR-35, FR-41, FR-61; ADR-0022, ADR-0024, ADR-0047, ADR-0101 |
| Stack `react` (in products) | Vite, React, TypeScript, Zod 4, MSW, Tailwind CSS 4, TanStack Router, the UI catalogue (shadcn/ui style `base-rhea` on Base UI, Geist; blocks on TanStack Table, react-hook-form and `motion`), Vitest, Playwright with axe; npm with exact pins; charts on recharts (the catalogue's `chart` and `sparkline`, spec 643) | FR-36, FR-20, FR-23; ADR-0024, ADR-0031, ADR-0032, ADR-0035, ADR-0036; template in `stacks/react/template/`, catalogue in `stacks/react/catalogue/`, pins below |
| Stack `fastapi` (in products) | Python 3.14, FastAPI (sync endpoints, native OpenTelemetry opt-in), Pydantic 2 schemas apart from SQLAlchemy 2 typed models, pg8000 (behind SQLAlchemy only), Alembic, httpx2 (upstream factory, `TestClient`), PostgreSQL 16 (`postgres:16.16@sha256:ce81150802644ddfac1db4da9e63be6f2a3818aa6ee98a7a28838aeea65dc37a`, managed `api/compose.yaml` and job `db`); `Percent3` and the pytest runner of the invariant vectors (spec 196); the OIDC resource server (spec 303, ADR-0045): joserfc 1.8.0 (local JWT validation), the local issuer `ghcr.io/navikt/mock-oauth2-server:7.0.2@sha256:95966a61e512c003daa3c884623665c2bbf04f46f85ce97d7ee659384d804202` (service `idp` of the managed `api/compose.yaml`; 8.0.0 not adopted: it changed the issuer port and Host handling), core-owned modules as managed files adopting the v0.2.0 stub (`adopts:`); service-to-service authentication (spec 304, ADR-0045, ADR-0049): Authlib 1.9.11 (BSD-3-Clause; `private_key_jwt`, on-behalf-of, RFC 8693 token exchange, RFC 7662 introspection) in the managed `app/core/oidc_client.py`, the upstream factory `app/core/upstream.py` managed and adopting its v0.2.x template, the IdP manifest `contracts/idp.yaml` with the managed schema `.factory/schemas/idp.schema.json`, and in core only the workflow `oidc-interop.yml` running the managed matrix test against `quay.io/keycloak/keycloak:26.8.2@sha256:b12c63c23040beff917078db3d32acfefae21383dc96362cd4b47dd7a9e3ec43` (products never get Keycloak; one identity provider per service, a second one needs an ADR); the data model convention (ADR-0068, US-32): the domains' types in models and migrations, the managed `app/core/audit.py` filling the audit columns from the caller, the system user seeded by `scripts/baseline_migration.py`, the API's `id` / `<parent>Id` from public identifiers; the deploy-ready service (spec 278, ADR-0075): the managed image `api/Dockerfile` built from the product root on `python:3.14.10-slim-trixie@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604` with `ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af`, an allowlist ignore file and the product's `api/system-packages.txt` (#323), the production server Uvicorn through the managed `scripts/serve.py` (no body limit of its own, T-30), the migration step `scripts/migrate.py` under an advisory lock, `/ready` in the managed `app/core/readiness.py`, the compose services `migrate` and `app` (profile `app`), and the job `API image` (`docker/setup-buildx-action` 4.4.1 and `docker/build-push-action` 7.4.0 by commit, the GitHub Actions cache, never published) running `scripts/image_smoke.py`; the Azure Blob Storage emulator, opt-in (spec 489, T-74): `mcr.microsoft.com/azure-storage/azurite:3.38.0@sha256:c26024d62bf4a5b88a40968afd217234c00e1fc9a4790dc6105d1ca7979f6eec` (service `azurite` under the profile `blob` of the managed `api/compose.yaml`, Blob only, in memory), started by the job `API database` only when `api/uv.lock` locks `azure-storage-blob`, with `BLOB_CONNECTION_STRING=UseDevelopmentStorage=true` (no key in any file), stopped with `--profile blob down`; the settings names `BLOB_CONNECTION_STRING` (local and CI only), `BLOB_ACCOUNT_URL` (production, its credential with US-31) and `BLOB_CONTAINER`; the product writes its own Blob client, and the golden slice proves a put, read and delete on it; ruff with `--ignore-noqa`, mypy strict, ty non-blocking, import-linter, Squawk, Schemathesis, oasdiff; uv with `uv.lock` | FR-39, FR-40, NFR-11; ADR-0048, ADR-0049, ADR-0050, ADR-0052, ADR-0055, ADR-0075; template in `stacks/fastapi/template/`, exact pins in its `pyproject.toml` and `uv.lock` (chosen in `specs/195-fastapi-stack/plan.md`); one digest kept by `scripts/tests/test_backend_packages.py` |
| Glue `[ui, api]` (in products with both) | root `compose.yaml` including `api/compose.yaml` (Docker Compose 2.20+ for `include:`), root `.env.example` (`API_ORIGIN`, `API_PATHS`, default `/v1`) read by the `react` dev proxy, `VITE_API_BASE_URL` for the web client's base URL (same origin by default), `docs/runbooks/local-development.md` | FR-29, FR-36; ADR-0047, ADR-0055; `stacks/common/glue/ui-api/`, switched on by `glue:` of `stacks/common/stack.yaml` (spec 196) |
| Organisation design source | `design/DESIGN.md` (google-labs-code/design.md format, light colours in OKLCH, linted by `@google/design.md` 0.4.0) and the DTCG sidecars `design/tokens/dark.tokens.json` and `motion.tokens.json`; the stack's `scripts/tokens.mjs` generates `src/styles/tokens.css`, `src/styles/motion.ts` and the DTCG export; the UX standard `design/UX.md` | managed into UI products as `.factory/design/`; core CI uploads the DTCG export (artefact `design-tokens-dtcg`); FR-23; ADR-0031, ADR-0032, ADR-0036 |
| Product checks | `check_roadmap.py` (CI `Roadmap`, in core too with core's stages, ADR-0044; with the head branch and the description also the `done` row of a closed item and the `implemented` status of an ended requirement, FR-47, ADR-0076), `check_contract.py` (CI `Contract`: one canon, valid, changed only with its spec, decimals as strings, no surrogate-key name – ADR-0050, GR-API-001, GR-DATA-013), `check_vectors.py` (the invariant vectors, FR-29), `check_upstreams.py` (`contracts/upstreams.yaml` against the managed `upstreams.schema.json`, GR-AUTH-002, ADR-0049), `data_model_ddl.py` and `data_model_package.py` with their module `data_model.py` (CI `Data model`: the data model convention, GR-DATA, the generated `docs/generated/schema.sql` and package, ADR-0038, ADR-0068), `data_model_diagram.py` (CI `Data model`: the package's logical and physical ER diagrams and their geometry lint, GR-DATA-019, US-30), `check_catalogue_changes.py` (CI `Catalogue` of `react` products, FR-20, ADR-0031), standard library; contract validation with `openapi-spec-validator` 0.9.0 (Apache-2.0, PyPI 2026-05-20, tag `0.9.0` = `2121137e4832871202b96a276b225b90f3aece50`) through `uvx`; vector validation with `check-jsonschema` 0.39.0 (Apache-2.0, PyPI 2026-10-26) through `uvx`, only when vector files exist | NFR-09; ADR-0024, ADR-0025; vault review "Walidator OpenAPI 3.1 dla kontraktu produktu 2026-11-30"; remote `$ref` rejected because the validator cannot disable it |
| Document conversion (in products) | MarkItDown 0.1.9 (MIT) through `uvx`, called by `af-intake`; EML with a standard-library script | ADR-0023; no OCR |
| Products' target platform | Azure | relevant to stack packages, not to core itself |

## Pinned versions and upgrades
- Spec Kit: exact pin (version, tag, commit) plus the drift test
  `scripts/ci/check_speckit_drift.py`. An upgrade is a pull request that reinstalls
  Spec Kit at the new commit, updates the lock, and passes the drift test.
- GitHub Actions: pinned by commit SHA with the version in a comment.
- gitleaks (CI `Secrets`, ADR-0057): `GITLEAKS_VERSION` and `GITLEAKS_SHA256` of
  `gitleaks_<version>_linux_x64.tar.gz` in the job's `env`, the same in `.github/workflows/ci.yml`
  and `stacks/common/managed/ci.yml`; now 8.30.1, SHA-256
  `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`, from the release's
  `gitleaks_8.30.1_checksums.txt` (https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1,
  checked 2026-12-05). An upgrade changes both files and runs a full scan of core's history
  (`gitleaks git .`); the job's self-test proves the new version still finds a key. Default
  rules with the managed `.gitleaks.toml` (ADR-0067): its one allowlist passes the 64-hex file
  digests of `.factory/manifest.json` for rule `generic-api-key` (#296), tested by
  `scripts/tests/test_gitleaks_config.sh` in the job; any other false positive gets a
  `.gitleaksignore` fingerprint in its repository.
- git-cliff (release versioning, ADR-0060): `git-cliff==2.14.2` in `GIT_CLIFF` of
  `scripts/release.py`, run with `uv tool run --from git-cliff==2.14.2 git-cliff`; PyPI
  2026-09-18, wheels `git_cliff-2.14.2-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`
  (SHA-256 `603ebf8d12e1f2a5214e0174c15c492bc36895f38784d6818869c09897433174`) and
  `git_cliff-2.14.2-py3-none-macosx_11_0_arm64.whl`
  (SHA-256 `46a6bd3f18d87bef711f71742f3201b47820c20c1b808bd550d3c32562e81bad`); tag `v2.14.2`
  of https://github.com/orhun/git-cliff = commit `5d996de8220d26c0cb8ff329d31791570cab262f`
  (checked 2026-12-06). An upgrade changes the pin here and in `GIT_CLIFF`, and the tests of
  `scripts/tests/test_release.py` (which run it) must pass unchanged or with the change
  explained.

## Stack packages and the template smoke (ADR-0024)
A stack package is `stacks/<name>/` with `stack.yaml` (`schema`, `directory`, `provides`,
`file-classes`, `managed`, `smoke`, optional `dev-port`, for a UI stack `catalogue`, ADR-0031, and for a backend `backend-contract`, `stacks/README.md`), `sections/tech.md` and `sections/structure.md`
(appended by init to the product's `docs/` files) and `template/` (copied once to
the directory). `uv run generator/stack_smoke.py --stack <name> <product>` runs the
`smoke:` commands in `<product>/<directory>` and stops at the first failure. CI
`Template smoke` creates a product with `--stack react --skip-speckit`
and runs them (Node from the template's `.nvmrc`) in the Playwright container pinned by digest with
`AF_BASELINES=1`, so the end-to-end tests also compare every checked state with its Linux baseline
(see "UI review and quality gates" below). CI `Template smoke (fastapi)` creates `[fastapi]`
and `[react, fastapi]` products, runs the `fastapi` smoke in `api/` (PostgreSQL from the
managed `api/compose.yaml`, and its local OIDC issuer `idp` for one authorised call of a persona with a role taken from the product's `idp/local.json` and the roles and name of each such persona, under both local profiles (T-56), one client-credentials and one delegated upstream call with the service's `private_key_jwt` client, `OIDC_SMOKE=1`), builds the image and runs the image smoke (Docker with BuildKit; spec 278) and then `stacks/fastapi/golden/golden.py run`: the golden slice
passes every gate, its image passes the image smoke with the slice's baseline migration (`/ready` 503 before the migration step, 200 after it), once with `db` running and once on a fresh volume as in a product's `API image` job (#382), and each mutation fails the gate that should catch it (spec 195). After a
merge into `develop` that moves FastAPI or Pydantic in the template's `uv.lock`, CI
`Upstream skill drift (fastapi)` opens a Task issue with the diff of their agent skills
(`scripts/fastapi_skill_drift.py`, ADR-0052).

### Stack `react` pins (research 2026-11-30, vault "Wersje narzędzi stacku react"; catalogue v1 pins: vault research of 2026-12-01 on TanStack Table, motion, the form libraries and TanStack Router)
Exact versions in `stacks/react/template/package.json` and `package-lock.json`;
the full table with release dates and commits is in
`specs/037-react-stack-template/research.md`. Main pins:

| Package | Version | Released | Tag / commit |
|---|---|---|---|
| Node.js (`.nvmrc` 26) | 26.13.1, npm 11.20.0 | 2026-11-10 | v26.13.1 `e9c27764` |
| vite / @vitejs/plugin-react | 8.4.0 / 6.3.0 | 2026-11-26 / 2026-11-09 | v8.4.0 `841132ea` / `0e95069a` |
| typescript | 6.0.3 (not 7: typescript-eslint 8.74.0 needs `<6.1`) | 2026-04-16 | v6.0.3 `050880ce` |
| react, react-dom | 19.3.1 | 2026-10-14 | v19.3.1 `61aa00df` |
| zod | 4.6.7 | 2026-10-12 | v4.6.7 `b500a2ee` |
| msw | 3.0.8 | 2026-11-26 | v3.0.8 `0f87d469` |
| tailwindcss, @tailwindcss/vite | 4.3.5 | 2026-11-06 | v4.3.5 `9b2c925c` |
| shadcn (CLI, authoring the catalogue in core only) / cn | 4.23.1 / 0.5.2 | 2026-11-25 / 2026-11-02 | `d24297f0` / `b6a8dbe5` |
| @base-ui/react | 1.9.0 | 2026-10-09 | v1.9.0 `ad7ecda5` |
| recharts (MIT; the catalogue's `chart`, spec 643) / react-is (its peer, MIT) | 3.8.0 (the version the pinned shadcn CLI's `chart` names) / 19.3.1 (as react) | 2026-03-06 / 2026-10-14 | `c04a7903` / v19.3.1 `61aa00df` |
| @fontsource-variable/geist (OFL-1.1) | 5.3.0 | 2026-07-19 | fontsource/font-files `02b28c06` |
| yaml (DESIGN.md frontmatter in `tokens.mjs`) | 2.9.1 (already in the lockfile, now a direct pin) | 2026-09-11 | `1440ecd3` |
| vitest / jsdom | 5.1.2 / 31.0.1 | 2026-11-25 / 2026-11-13 | v5.1.2 `a718e121` / v31.0.1 `b76da26f` |
| @playwright/test / @axe-core/playwright | 1.65.1 / 4.14.1 | 2026-11-13 / 2026-11-24 | v1.65.1 `bbd94834` / v4.14.1 `722c21c1` |
| Playwright container (baselines, ADR-0037) | `mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579` (Ubuntu 24.04, Node 26, Chromium 159 rev 1255; Geist self-hosted) | 2026-11-13 | tag `v1.65.1`; the digest is in `web/scripts/baselines.mjs`, `stacks/react/managed/ci.yml` and core CI, and moves with `@playwright/test` (`scripts/tests/test_playwright_pins.py`) |
| eslint / typescript-eslint | 10.16.0 / 8.74.0 | 2026-11-27 / 2026-11-23 | v10.16.0 `e369c141` / v8.74.0 `5987e7c9` |
| eslint-plugin-import-x / eslint-plugin-better-tailwindcss | 4.18.1 / 4.11.0 | 2026-11-09 | v4.18.1 `522c2c25` / v4.11.0 `d2cc5d2e` |
| @google/design.md | 0.4.0 | 2026-07-27 | `9bf8eae6` |
| @tanstack/react-table | 9.3.1 | 2026-10-12 | `95c47684` |
| @tanstack/react-router | 1.170.46 | 2026-10-22 | v1.170.46 `6b9fe6d2` |
| motion | 14.14.0 | 2026-11-13 | `f95ab941` |
| react-hook-form / @hookform/resolvers | 7.92.0 / 7.0.10 | 2026-11-11 / 2026-11-30 | `6864846a` / `098bc5f3` |
| actions/setup-node | v7.1.0 | 2026-10-08 | `949feb24` |
| actions/upload-artifact | v7.0.2 | 2026-10-07 | `cf430e03` |

An upgrade is a pull request: `npm install <pkg>@<version>` in a product made by
init (the template has no `.factory/` next to it), copy `package.json` and
`package-lock.json` back, update this table, and pass `Template smoke`.
Catalogue components are authored in core, never in a product: the procedure (the
pinned CLI in a scratch directory, `postprocess.py` for the motion patches and tokens,
the registry entry) is in `stacks/react/catalogue/README.md`. After a change to the
catalogue or to `design/`, regenerate `catalogue/styles/tokens.css` with
`npm run tokens` in a product made by init and copy it back; `Template smoke`
fails while it differs.

### UI catalogue and organisation tokens (ADR-0031, ADR-0032)
- `stacks/react/catalogue/registry.json` (shadcn registry format) lists the items;
  `stack.yaml` names it (`catalogue:`). `factory init` copies them to
  `web/src/components/ui/`, `web/src/components/blocks/` and `web/src/styles/`, generates the index
  `web/src/components/ui/README.md` and writes `.factory/ui.lock.json` (SHA-256 per
  file, core commit). `generator/factory/catalogue.py` validates the manifest.
- Products' lint: `scripts/check-catalogue.mjs` (the owned directories equal the
  lock; no stylesheet elsewhere under `web/`, no styles in `index.html`; ESLint also
  rejects stylesheet imports other than `@/styles/globals.css` and JSX `<style>` or
  `<link rel="stylesheet">`), `scripts/tokens.mjs --check` (tokens.css equals the generated export;
  `DESIGN.md` has no lint error) and the ESLint rules confining primitives,
  `motion`, icon sets and UI libraries to the catalogue. Products' CI: job
  `Catalogue` (`scripts/ci/check_catalogue_changes.py`, run as it is at the merge
  base) fails a pull request that changes the catalogue, the tokens, the lock or
  their checks, or changes the npm scripts (`lint` runs ESLint with `--no-inline-config` and
  `-c eslint.config.js`, so no comment or nested configuration switches a rule off); no branch name alone exempts a pull request: an exempt
  sync pull request is skipped ("Product sync" below, ADR-0064, refining ADR-0042); a release from `develop`
  into `main` is skipped; a hotfix into `main` is checked.
- The lock hashes bytes: core's `.gitattributes` keeps `stacks/react/catalogue/` and the
  products' common `.gitattributes` keeps the catalogue files in LF on every platform
  (`text eol=lf`), so `core.autocrlf` cannot break the hashes; a file
  mode change is not a content change and passes.
- `src/app/CatalogueShowcase.tsx` (template, at `/catalogue`) renders every catalogue
  component and block; `e2e/catalogue.spec.ts` scans each state with axe in light and dark.
- Tokens: light colours, type scale (12/13/16/20/24/30 px, base 13), radii and the
  4 px unit in `DESIGN.md`; dark colours and motion (durations `instant` 100,
  `fast` 150, `surface` 200 ms; curves `standard`, `enter`, `exit`) in the
  sidecars. `tokens.rules.test.ts` checks 4.5:1 for text pairs (also on the
  catalogue's translucent surfaces, the exception tints of the status badges included), 3:1
  for the focus ring and for a status dot on its tint, in both modes.
- Colour budget (#642, ADR-0113): `primary` is one blue (`#1447e6`) in both modes, a fill with white
  text only; the light `ring` is the same blue, the dark `ring` stays grey; only the exception
  tones (`destructive`, `warning`) draw a tinted `StatusBadge`, `PriorityBadge` tints P0 and P1,
  `TypeIcon` draws the issue types as grey icons (data-table block; `design/DESIGN.md`, Colors).

### Catalogue v1: blocks, routing, motion, dictionaries, UX standard (ADR-0035, ADR-0036)
- **Blocks** are `registry:block` items in `stacks/react/catalogue/blocks/`, materialised
  into `web/src/components/blocks/` under the same lock, lint check and `Catalogue` job;
  the index lists them first. App shell (`AppProviders`, `AppShell` variant inset), page
  (`PageContainer`, `PageHeader`, `PageSection`), states, confirm dialog, navigation,
  i18n, data table and form page. Their Vitest tests are catalogue files too, so every
  product runs them.
- **Routing:** TanStack Router, routes in code in the product's `src/app/routes.tsx` (the
  only file that imports the router); features use the navigation block (`Link`,
  `ButtonLink`, `useUrlState`, `routeSearch`, `useRouteParams`, `useCrumbs`,
  `useLeaveGuard`). URL schemas are Zod objects with defaults and `.catch` fallbacks.
- **Libraries behind the catalogue:** lint forbids `@tanstack/react-table`,
  `@tanstack/table-core`, `react-hook-form`, `@hookform/*`, the router (outside
  `routes.tsx`), `motion` and primitives in product code; even the catalogue may not
  import the full `motion` component (only `m`, `LazyMotion`, `AnimatePresence`,
  `MotionConfig`, hooks); shadow classes are allowed only in the catalogue (E6).
- **Motion:** spring tokens `spring.surface` and `spring.small` (visual duration and bounce)
  in `motion.tokens.json`; `tokens.mjs` writes `src/styles/motion.ts` for `motion` and the
  CSS easings `--ease-spring-*` (`linear()`, sampled as `motion` samples the same spring; a
  test compares them) with `duration-spring-*`. Dialog, alert dialog and sheet animate with
  `motion` through `stacks/react/catalogue/patches/*.patch` (applied by `postprocess.py`);
  toast and sidebar use the CSS springs (the sidebar's width and the toast stack's height are
  the two layout animations, ADR-0036). `vite.config.ts` names the motion chunk and lists
  each chunk's modules in `dist/.vite/modules.json`; `scripts/check-bundle.mjs` (part of
  `npm run build`; it and `vite.config.ts` are protected by the `Catalogue` job) fails above 55 kB gzip or when the full
  `motion` component is bundled. Unit tests skip animations (`MotionConfig`); with reduced
  motion no frame is moved or scaled (`e2e/motion.spec.ts`).
- **Dictionaries:** `blocks/i18n/en.ts` and `pl.ts` with the same keys (unit test);
  `AppProviders locale` chooses the locale; `useFormat` formats with `Intl`.
- **UX standard:** `design/UX.md` (rules `UX-<AREA>-<NN>` with source, implementing part and
  check) and the aesthetic rules E1–E10 in `DESIGN.md`;
  `scripts/tests/test_design_rules.py` fails when a rule lacks a field or names a test that
  does not exist.

### Licence gate
`scripts/check-licenses.mjs` in the template reads `package-lock.json`: runtime
dependencies only permissive licences, development dependencies also MPL-2.0
(`@axe-core/playwright`), CC-BY-4.0 and Python-2.0; exceptions per `name@version`
with evidence (`@google/design.md@0.4.0` – Apache-2.0 in its repository;
`format@0.2.2` – legacy `licenses` field); font packages (`@fontsource/*`,
`@fontsource-variable/*`) may be OFL-1.1 (ADR-0032). ADR-0024.

## Generator `factory sync` v0 (ADR-0016, ADR-0017, ADR-0020, ADR-0087)
`uv run generator/factory_sync.py` reads `policies/<domain>/POLICY.md`, `skills/af-*/`,
`agents/af-*.md`, `.factory/factory.yaml` and `stacks/<stack>/stack.yaml`, validates them and
writes the targets the profile's `agents:` selects (Claude Code, GitHub Copilot); `--check` writes nothing and fails on any difference (CI `Generated
files`). uv reads the dependencies from the script header and caches them; the first
run needs network.

- **Policies** are validated: the four frontmatter keys (`domain` = directory,
  `scope` `org` | `kind:<core|product>` | `type:<t>` | `stack:<s>` | `provides:<capability>` (`generator/factory/scope.py`), `applies-to` `always`, file classes
  `source` / `contract` / `data` / `ui`, or one `skill:<name>` alone, semver `version`), `### GR-<DOM>-NNN` rules with one prefix
  per domain and unique IDs, `**MUST**` / `**SHOULD**`, one fenced block with
  `# Incorrect` before `# Correct`, a `Rationale:` line; an `always` policy opens with
  `Always on: <why>`.
- **Selection**: `org` always; `stack:<s>` when the profile lists the stack;
  `provides:<capability>` when one of the profile's stacks provides it (`ui`, `api`;
  ADR-0047); `type:<t>` when the profile's `type` is `t`. A rule's scope note
  (`**MUST** (scope: provides:api) – …`) narrows its policy's scope in the same grammar: the rule
  is generated only when both select the profile, and a policy left without rules is not
  generated (ADR-0058). File classes expand to the globs of
  the profile's stacks (`file-classes` in `stack.yaml`; class `ui` only in a stack with
  `provides: [ui]`); a path-scoped policy with no globs produces no file. A `kind: core` profile
  may declare its own `file-classes:` (globs from the root; core declares `ui` for its
  catalogue, the template's UI files and `design/`, spec 061); a product profile may not. Core has `stacks: []`, so only `always` policies are
  emitted here.
- **Skill-loaded policies** (spec 510, ADR-0100): `applies-to: [skill:<name>]` names one skill of
  `skills/` (an unknown skill, a mix with file classes and a skill file at the rendered path are
  errors). Such a policy gets no rules or instructions file; each target writes its rules – the
  body of a rules file – into its copy of that skill as `references/policy-<domain>.md`, only when
  the profile selects the skill, and the skill reads them. A product's `.factory/policies.md`
  lists it with "Applies: loaded by skill `<name>`"; CI `MUST coverage` treats it like `always`.
  `policies/coordination` (loaded by `af-orchestrate`) is the first, `policies/setup` (loaded by `af-setup`,
  spec 514) the second.
- **Agent tools** (FR-63, ADR-0087, spec 462): the profile's `agents:` lists `claude` and
  `copilot` (missing = both, in core and in products; not a list, empty, an unknown value or a
  duplicate is an error naming the key). The Claude target renders for `claude`, the Copilot
  target for `copilot`; every target reports its files on disk, so the files of a target the
  profile does not list are orphans (sync removes them, `--check` reports them). The same key
  selects the Spec Kit integrations init and product sync install (the lock's order; spec 462);
  `factory_init.py --agents claude,copilot` fills it in a new product (default both).
- **Output, Claude target** (`generator/factory/targets/claude.py`): `.claude/rules/af-<domain>.md` (`paths` list, or no frontmatter for
  `always`; rule sentence and example only), `.claude/skills/af-*` (byte copies of
  skills that pass `skills_ref.validate` – only standard Agent Skills frontmatter
  fields – plus the rules of the policies a skill loads), `.claude/agents/af-*.md` (byte copies of agent sources) and
  `CLAUDE.md` = `@AGENTS.md`.
- **Output, Copilot target** (`generator/factory/targets/copilot.py`, the VS Code Copilot
  harness, ADR-0086): `.github/instructions/af-<domain>.instructions.md` only when the profile's
  `agents` does not list `claude` – the harness reads `.claude/rules` itself, so beside a Claude
  target every rule would reach a Copilot session twice, and the files are orphans there
  (ADR-0103, FR-63, spec 464) – with frontmatter
  `applyTo` – the domain's globs as one comma-separated string, `"**"` for `always` – and the
  body of the Claude rule (a path-scoped domain without globs gets no file),
  `.github/skills/af-*` (the same files as `.claude/skills/af-*`) and
  `.github/agents/af-<name>.agent.md` (frontmatter rendered for Copilot: `name`,
  `description`, `tools` mapped to Copilot's tool names – `Read` `read`, `Edit` and `Write`
  `edit`, `Grep` and `Glob` `search`, `Bash` `execute`, `WebFetch` and `WebSearch` `web`,
  `TodoWrite` `todo`, `Agent` `agent` (ADR-0091) – `skills` and
  `include-custom-instructions: true`; no `metadata` and no `model`; the body byte for byte).
  No `.github/copilot-instructions.md`, prompt file or Local-only field (`handoffs`, `agents`,
  `argument-hint`; ADR-0086). Two hook files, for every profile with `copilot`:
  `.github/hooks/af-session.json` (`sessionStart`: `factory_status.py --brief --format copilot
  --offline`) and `.github/hooks/af-guard.json` (`preToolUse`: `scripts/hooks/agent_guard.py --format
  copilot`), each with a `bash` (`python3 …`) and a `powershell` (`python …`) command, `cwd: "."`,
  `timeoutSec` 30 and 10; no prompt hook (see "Session start and the agent guard"). Spec Kit's
  `.github/hooks/speckit.json` is not the target's.
- **Tool-neutral output**: `.factory/file-classes.json` – the profile's
  resolved globs per file class (`{"schema": 1, "classes": {…}}`, every known class,
  stack prefixes applied; in core only its own `ui` globs), which `af-code-review` reads to select
  review axes because products do not contain `stacks/` (ADR-0030), and
  `.factory/capabilities.json` – what the stacks provide (`{"schema": 1, "provides": [...],
  "stacks": {<stack>: [...]}}`), which CI `Roadmap` and the router read (ADR-0047). In a
  product (`kind: product`, never in core) sync also writes `.factory/policies.md` – per rule
  that applies: ID, level, sentence, rationale and the checks that cite the ID (CI steps of the
  managed workflows, managed test files and tests of the templates of the common layer and the selected stacks, at
  their product paths, found by `generator/factory/evidence.py`, the finders of CI `MUST
  coverage`) – and copies the files beside each `POLICY.md` that reaches the product to
  `.factory/policies/<domain>/` (ADR-0058, US-09). A
  top-level `ui:` line in `.factory/factory.yaml` is removed (`--check` reports the profile
  as differing; ADR-0047 rule 1). In core, sync also fails when a file under `stacks/<a>/`
  (the common layer included) names another stack package as a word (ADR-0047 rule 2). Orphaned `af-*` files and
  orphaned files under `.factory/policies/` are removed; nothing else is touched (Spec Kit's
  `speckit-*` skills in `.claude/skills` and `.github/skills` included).
- **Core's managed copies** (ADR-0098, spec 507; `generator/factory/copies.py`): a `kind: core`
  profile may list under `managed-copies:` product paths (`to`) of `managed:` entries of
  `stacks/common/stack.yaml`; sync writes each at the same path in core, byte for byte from the
  entry's `from`, and `--check` reports a missing or differing copy with its managed source. An
  unknown path, a stack package's file, a path that is the `to` of more than one common entry, an
  entry that is its own source (`from` = `to`), a missing
  source, a duplicate, a path that is not relative, a value that is not a list of paths, a path
  another output already generates, or the key in a profile that is not `kind: core` is an error.
  Copies are never orphans: a path removed from the key leaves its file as an ordinary file of core.
  Core lists `.github/workflows/tracker-sync.yml` (spec 480) and `.github/workflows/review.yml`
  (spec 554: core runs the review gate products run; `ci.yml` stays core's own).
- **External tracker** (FR-49, ADR-0078, ADR-0079, spec 416): the profile's optional
  `external-tracker: none | jira` (absent = `none`) and, only with `jira`, the block `jira:` with
  `site` (exactly `https://<name>.atlassian.net`: a lower-case name, no path, port or trailing
  slash; Jira Cloud), `project` (a Jira Cloud project key: an upper-case letter and 1–9 upper-case
  letters, digits or underscores) and `label` (the repository's exact Jira label: `af-` and
  lower-case kebab-case, at most 255 characters, no colon; the platform's technical labels
  `intake`, `wrong-product`, `outside-repo` never start with `af-`, so none can be one, ADR-0083).
  `generator/factory/profile.py` validates
  them in every kind of profile, wherever the generator loads it (`factory init`, `factory sync`
  and `--check`, product sync, `factory_stack.py add`; a product's CI `Core sync` on every pull
  request): an unknown value or key, a `jira:` block without `external-tracker: jira`, or a
  missing or malformed key is an error naming the key. `Profile.tracker` and `Profile.jira` carry
  the values; the bot `tracker-sync` reads them with a mirror of these rules ("Bot
  `tracker-sync`" below); nothing here calls Jira, and the label's uniqueness in the Jira project
  is the bot's run-time check (spec 429). The product template's profile
  writes `external-tracker: none` with a commented example of the block.
- **Agents** (ADR-0029): `agents/af-<name>.md`, one tool-neutral file per agent
  that Claude Code and VS Code read unchanged. The frontmatter allows only `name`
  (= the file name, `af-` and kebab-case), `description` (non-empty), `tools` (a
  comma-separated string of `Read`, `Edit`, `Write`, `Grep`, `Glob`, `Bash`,
  `WebFetch`, `WebSearch`, `TodoWrite` – Claude names that Copilot accepts as
  aliases – and `Agent` for an agent that may delegate; the Copilot target maps
  each to Copilot's tool name, `Agent` to `agent` (ADR-0091, spec 462); omitted = every tool), `skills` (1–32 `af-*` skills that the same
  profile selects) and `metadata` (strings; `metadata.scope` selects as for
  skills). No `model`: an agent inherits the session's model. The body is the
  prompt, non-empty and at most 30,000 characters (Copilot's limit). Any other
  field or invalid YAML fails sync, because Claude Code skips a broken agent file
  silently (Claude Code v2.1.332, `specs/052-agent-target/research.md`).
- **Products** (F1.6, ADR-0022): `--target <dir>` reads the profile from and writes
  into another repository, while policies, skills and stacks come from `--root`
  (core). A stack declares `directory:`; its globs are prefixed with it. For
  `kind: product` the common layer's globs (`stacks/common/stack.yaml`) come first;
  `common` is never listed in `stacks:`. A skill's `evals/` directory is not copied.
- **Product mode** (`--product`, FR-07, ADR-0021): "Product sync" below; it brought the
  manifest and the generated `AGENTS.md` block that v0 deferred (ADR-0020).
- **Since v0**: the Copilot target (E6, ADR-0087, spec 462; "Agent tools" above) and the `MUST`
  coverage script (#167, "Guardrail checks and MUST coverage" below).
- Tests: `generator/tests/` (`unittest`, fixture repositories in temporary
  directories).

## `factory init` v0 (FR-35, ADR-0022, ADR-0047)
`uv run generator/factory_init.py [--answers <file>.yaml] --product <name> [--stack <s>]... <target>`
creates a product repository. Every parameter is a flag or a key of the answers file
(FR-61, ADR-0101, spec 512): a YAML mapping with only `product` (string), `target` (string,
relative to the current directory), `stacks` (list), `agents` (list) and `skip-speckit`
(boolean); an unknown key or a wrong type is refused (exit 64). A flag beats the file;
`--stack` replaces the file's `stacks`. Only `product` and `target` are required; missing
values are asked for only on a terminal (stdin a TTY). Without one init prints
`missing parameters`, one line per parameter with its flag and answers key, writes nothing
and exits 64; an agent asks the product owner in the chat and passes flags or a file.

1. Validate, write nothing on error: name, a new or empty target, known stacks
   with valid `provides:`, at most one providing `api`, unique directories, no path
   produced by two layers. `--ui` is gone (exit 64): the shape follows from the stacks.
2. Install Spec Kit at the pin in `.factory/speckit.lock.json` with the integrations of
   `--agents` (default both, spec 462), in the lock's order: `specify init --here` with the first
   of them (`claude` when both), then `specify integration install copilot --force` for the other, the `ai-factory` extension from
   `speckit/extensions/`, the presets (`ai-factory-base`, then
   `ai-factory-<stack>` for each stack that has one) and the bundles
   (`ai-factory`, then `ai-factory-<stack>`), and with both integrations `specify integration
   use copilot` and `use claude` (the extension command for both integrations, spec 463), and write the product constitution
   (skip all of it with `--skip-speckit`; ADR-0027).
3. Copy `stacks/common/template/` to the root, each stack's `template/` to its
   directory, the `managed:` files of `stacks/common/stack.yaml` (with their
   modes) and the Spec Kit lock (with the stack presets and bundles appended);
   fill `.factory/factory.yaml` (`product`, `stacks`, `core-commit`: the full SHA of core's
   `HEAD`, `<sha>-dirty` when `git status --porcelain` of core prints anything – uncommitted
   changes or untracked, unignored files, which init copies with the working tree – with one
   warning line, or `unknown` without git; the same value goes to every core revision init
   and `factory_stack.py add --unreleased` record, #203 E-4, spec 352; a release sync or add
   refuses a dirty core, and the router names a `-dirty` core lock in a product); copy the common
   layer's `glue:` entries whose capabilities the product provides (`[ui, api]`,
   `stacks/common/glue/ui-api/`: the root `compose.yaml` including `api/compose.yaml`, the
   root `.env.example` with `API_ORIGIN` and `API_PATHS` for the UI's dev proxy, and
   `docs/runbooks/local-development.md`; spec 196).
4. Run `factory sync` with core as source and the product as target, insert the
   `AGENTS.md` and `.gitattributes` blocks and write `.factory/manifest.json` and `.factory/factory.lock` as product
   sync does (init records the annotated `vX.Y.Z` tag at core's HEAD (`git tag --points-at
   HEAD`) as `tag`, else `null`; "Product sync" below).
5. `git init -b develop`, `core.hooksPath scripts/hooks`; no commit. The maintainer
   then follows the product's `docs/runbooks/bootstrap.md` (from the common
   template): the GitHub repository with the remote in the protocol `gh` uses and the
   Actions events policy that allows `pull_request_target` (#307), a bootstrap issue, the
   first commit, `main`, the first push (the `pre-push` hook lets it create `develop` and
   `main`, ADR-0042; always the maintainer's own command – `af-setup` gives it as a human-only
   step and checks both branches with `git ls-remote` before steps 6–7, #568), the default
   branch, then one dispatch of each workflow on `develop`,
   because the first push starts none (the merge train counts those runs on that commit
   only, #320, spec 327); the
   router reports step `bootstrap` until a product has a commit, the remote `origin` and
   the remote-tracking `origin/develop` (it does not read `origin/main`: a single-branch
   clone lacks it, and `af-setup`'s step-5 check covers `main`; spec 568).

Stacks (ADR-0024, ADR-0047; contract in `stacks/README.md`): init refuses a stack with
the old key `ui`, an unknown capability, `provides: [api]` outside directory `api` and
two stacks providing `api` ("two packages provide `api`"), a stack name or `directory` outside
`[a-z][a-z0-9-]*`, a `managed:` `from` or `to` that is not a relative POSIX path (no `..`, `\`,
leading `/`, or empty or `.` segment) and a managed source that resolves outside core (#268 R4-3),
copies each selected stack's
`managed:` files, and appends
each stack's `sections/` to the common `docs/tech.md` and `docs/structure.md`. A stack
with `catalogue:` (ADR-0031, ADR-0036) also gets its catalogue items in `src/components/ui/`,
`src/components/blocks/` and `src/styles/` (with their modes), the generated index `src/components/ui/README.md`
and `.factory/ui.lock.json`; a template or `managed:` file inside those directories is
an error.

Products check managed files, generated files and Spec Kit drift with CI `Core sync`
("Product sync" below). CI `Init smoke`
creates a product (with network) and runs its product-mode `--check --unreleased` and its
`Document IDs`, `Sources`, `Roadmap`, `Contract` (with `Vectors`), `Data model`, `Commit messages` and
`Spec artefacts` checks, checks the managed vector schema and `tests/vectors/README.md`, the constitution, the Sources section in the resolved
spec template, the bundle record and the absence of a catalogue, then creates a
`react` product and checks its plan and tasks sections, both bundles, the catalogue,
its index (with the blocks table) and lock (every hash), the blocks, the organisation
tokens and UX standard, and that no product `DESIGN.md` exists.

## Product sync (FR-07, ADR-0021, ADR-0064)
```text
uv run generator/factory_sync.py --root <core> --product <dir> [--check] [--pr] [--unreleased] [--skip-speckit]
```
Run from a core checkout at a release tag against a product clone (steps:
`docs/runbooks/product-sync.md`). `--product` and `--target` exclude each other; `--pr` with
`--check` or `--unreleased` is a usage error.

- **What it writes** (spec 199 FR-001–FR-003): init's `managed:` files of the common layer and
  of the profile's stacks, each stack's catalogue with `.factory/ui.lock.json` (the tag's
  commit), `.factory/speckit.lock.json`, the generated outputs of `build()` (section above)
  and the `AGENTS.md` block (the text of `stacks/common/agents-block.md` between
  `<!-- AI-FACTORY:BEGIN -->` and `<!-- AI-FACTORY:END -->`, appended when absent; text outside
  is never changed) and the `.gitattributes` block (the text of `stacks/common/gitattributes-block`
  between `# AI-FACTORY:BEGIN (generated by product sync – edit only outside this block)` and
  `# AI-FACTORY:END`: `merge=register` for the requirements register, the change requests, the
  ADR index and the roadmap, `merge=union` for `docs/sources/README.md`, ADR-0073). It is appended
  at the end when absent, so it overrides a product's older `merge=union` lines for the same
  paths (a later line wins) without sync editing them; the report and the pull request body list
  those lines for the product to delete in its own pull request. Text outside is never changed. Then it runs the product's own `scripts/data_model_package.py`, then
  `scripts/data_model_diagram.py` when the product has it, and regenerates the data model package
  `docs/generated/data-model/` with its ER diagrams (`generator/factory/data_model.py`, ADR-0068
  points 6 and 9); a model a script rejects (a GR-DATA ERROR, the previous format without the
  legacy marker, or a diagram the placement file makes unroutable, GR-DATA-019) is reported as a
  conflict, so the sync fails until the product repairs its
  model or adds the marker in a documentation-only pull request; `docs/generated/schema.sql` is
  never regenerated. Never a `template/`, `glue/` or `sections/` file, the constitution,
  `.specify/templates/overrides/` or `.factory/local/` (ADR-0013). Spec Kit is installed at
  core's pin with init's extensions, presets and bundles into a temporary directory and
  replaces the product's Spec Kit paths (`.specify/**` except the constitution and the
  overrides, `.claude/skills/speckit-*/**`, `.github/skills/speckit-*/**`); hand edits there are replaced, not reported;
  `--skip-speckit` skips it.
- **Dashboard bundle** (US-17, spec 541; ADR-0062, ADR-0060): when the Release of the tag lists
  the asset `ai-factory-dashboard-vX.Y.Z.tar.gz`, sync reads its digest (`gh api
  repos/<core>/releases/tags/<tag>`), downloads it over plain HTTPS from the Release
  (`https://github.com/<core>/releases/download/<tag>/<name>`, no token; `<core>` is core's
  `origin`, never a product value) and, before anything is written, refuses (exit 2) unless the
  SHA-256 equals the digest and `scripts/dashboard_bundle.py` accepts the archive (regular files at
  plain relative paths only: no link, absolute path, `..`, duplicate or case collision, at most
  2,000 members and 64 MB, `index.html` required). Its members become more files core produces,
  under `.factory/dashboard/` (mode 0644): each is in the manifest, so the conflict rule, the
  removal of a dropped file and `--check` apply as to any managed file; any other file under
  `.factory/dashboard/` is kept and reported as a conflict (`not in the dashboard archive`). A
  Release without the asset, `--unreleased` and init from an untagged core install none; the report
  prints `  dashboard: <name> (sha256 …)` or `  dashboard: none in vX.Y.Z` / `none (unreleased)`, and
  the sync pull request body the line `Dashboard: <the same text>`, followed for an installed bundle
  by where it is and that `Core sync` compares it. The `.gitattributes` block marks the directory
  `-text linguist-generated=true`. `factory init` from a release tag installs it through the same
  code (`product.record`).
- **Formats**: `.factory/factory.lock` = `{"schema": 1, "core": {"repository": "<owner>/<name>",
  "tag": "vX.Y.Z" | null, "commit": "<sha>"}}` (repository from core's `origin`), plus
  `"assets": {"dashboard": {"name": "ai-factory-dashboard-vX.Y.Z.tar.gz", "sha256": "<hex>"}}` when a
  dashboard bundle is installed (readers ignore keys they do not know, so the schema stays 1);
  `.factory/manifest.json` = `{"schema": 1, "core": {"tag", "commit"}, "files": {"<path>":
  "<sha256>"}}` – every path sync writes outside the Spec Kit paths (for `AGENTS.md` and `.gitattributes`
  the hash of the block), not the manifest, the lock or the profile migration.
- **Conflicts** (spec 199 FR-004, ADR-0013): a file whose SHA-256 differs from the old
  manifest is neither overwritten nor removed; it is reported as a conflict and keeps its
  old hash, so `--check` fails. A file core dropped is removed when unchanged, else a
  conflict. Without an old manifest every file is adopted (written and listed).
- **Source guard** (ADR-0021, ADR-0060): core's HEAD must be an annotated tag `vX.Y.Z`
  reachable from `origin/main`, equal to the tag on origin, in a clean working tree, whose
  GitHub Release is published (`gh release view`); a
  draft or a missing Release stops with its name. `--unreleased` skips the guard, writes
  `tag: null` and refuses `--pr` (core CI's `Init smoke`). `--check` instead requires core's
  HEAD to carry the lock's tag (`vX.Y.Z`, annotated, lightweight or peeled).
- **`--pr`** (spec 199 FR-006): refuses a dirty tree or a missing `origin/develop`;
  creates, or reuses by its exact title, the product issue `Sync ai-factory-core vX.Y.Z` (type
  Task when the owner has issue types), resets `sync/<N>-core-vX.Y.Z` (N = that issue) from
  `origin/develop`, commits `chore: #<N> sync ai-factory-core vX.Y.Z` (nothing when there is no
  difference), pushes with force-with-lease and creates or edits the pull request into
  `develop`: `Closes #<N>`, the Release link, the changed, adopted, removed and conflicting
  files, and for a product whose merge base has no exemption helper, the checks that may fail
  once (`Spec artefacts`, `Review record`, and `Catalogue` when the merge base has
  `scripts/ci/check_catalogue_changes.py`); the train never overrides them and nothing merges
  with red checks, so the body says such a product has no supported sync path and asks for a
  core issue first (ADR-0064, ADR-0070; the line depends only on the helper, #268 R4-7). A section
  "Required product changes" lists changes to product-owned files that the product's CI needs
  and sync never writes: today the GR-SEC-002 `.env` ignore rules, when `git check-ignore`
  does not ignore `.env` (#299, spec 327).
- **Output and exit codes**: one line per file `changed|adopted|removed|conflict <path>` and
  `[ok] product sync vX.Y.Z (N change(s), M conflict(s))` or `[FAIL] …`, then
  `required product change: <change>` per required product change (not a failure); `--check` prints
  `<path>: differs|mode differs|missing|not regenerated|conflict` (a symlinked managed file is a
  conflict) and `[ok] product matches
  ai-factory-core vX.Y.Z`. With a release tag `--check` downloads the tag's dashboard archive again
  (no `gh`, no token; 404 = no bundle expected), compares every `.factory/dashboard/` file and the
  lock's `assets` with it (a file that is neither a member nor in the manifest: `not in the dashboard
  archive`), and fails closed when the download fails (`[FAIL] product sync check:
  cannot download <url>: <cause>`, exit 1): the exemption below trusts `Core sync` to regenerate
  every file sync owns, so a bundle changed together with its manifest entries and the lock still
  fails (spec 541 clarify). `0` done or no difference; `1` invalid sources, differences or
  conflicts (with `--pr` the pull request is still opened or edited); `2` refused: the Release
  guard, a dirty core or product tree, a missing `origin/develop`, a failed Spec Kit install, a
  Spec Kit directory of the product that is a symbolic link (checked before anything is written;
  `--check` follows no link and reports a linked `.specify`, `.claude/skills/speckit-*` or
  `.github/skills/speckit-*` as not installed by Spec Kit, #268 R4-6, R5-2), a
  failed `git add`, commit or push, or a failed `gh` step; after any refusal the product is
  switched back to its original branch with nothing staged, and a pushed sync branch stays for
  the rerun; `64` usage.
- **CI `Core sync`** (products, own workflow `.github/workflows/core-sync.yml` from
  `stacks/common/managed/core-sync.yml`, spec 199 FR-008, ADR-0064): triggered by
  `pull_request_target` into `develop` (opened, synchronize, reopened) and `push` to `develop`, so
  for a pull request GitHub runs the definition of the base branch and the pull request cannot
  change or drop the check. It checks out the head by SHA into `product/` without credentials and
  reads it as data only (the lock with `python3 -I -c`; no script, hook or configuration of the
  head runs), reads the tag from the head's `.factory/factory.lock` (must be `vX.Y.Z`; the values
  are never echoed into a workflow command), checks out public core (ADR-0046) – the constant
  repository `AdamixD/ai-factory-core`, never the lock's `repository` – at that tag into `core/`
  and runs `uv run --no-project core/generator/factory_sync.py --root core --product product
  --check`. Token `contents: read`, no secret. Without a lock or with `tag: null` it passes with
  the notice "not synced yet" – unless the merge base has a released lock: a pull request that
  removes it or nulls its tag fails, and so does one over a merge-base lock that is not valid JSON (#268 R4-5). The workflow itself, `ci.yml`, `review.yml` and `scripts/ci/*` are
  manifest keys, so a sync pull request that weakens them fails `Core sync` (run from the base).
- **Exemption** (ADR-0064): `scripts/ci/sync_exemption.py` (standard library, managed)
  decides that a pull request into `develop` is an exempt sync pull request: head
  `sync/<N>-core-vX.Y.Z`, a lock at the head naming `vX.Y.Z`, and every changed path a key of
  the manifest at the head, a key of the merge-base manifest that the head deletes, the
  manifest, the lock, a path under `docs/generated/data-model/` (the package sync regenerates and
  CI `Data model` compares, ADR-0068; `docs/generated/schema.sql` is not one) or a Spec Kit path that `--check` compares (not a path with a `.cache`
  component, not `.specify/init-options.json` or `.specify/feature.json`, not a file the pin's
  `owned_files_excluded_from_drift` lists); the lock's tag is not older than the merge base
  lock's; `AGENTS.md` and `.gitattributes` keep their text outside the block as at the merge base
  (ADR-0073). A lock or pin that
  exists at the head or the merge base but cannot be parsed refuses the exemption (fail closed,
  #268 R4-2). `Spec artefacts`, `Review record` and `Catalogue` then
  pass as skipped and `Review summary` writes one line; `Commit messages` and every other check
  run, and the exemption is safe only with `Core sync`. Product CI puts `sync_exemption.py` next to
  each of these checks: on a head `sync/<N>-core-vX.Y.Z` whose merge base has
  `.github/workflows/core-sync.yml`, core's copy at the tag `vX.Y.Z` (one anonymous `curl` of
  `raw.githubusercontent.com/AdamixD/ai-factory-core/refs/tags/vX.Y.Z/…`, the rule of the release being
  synced, so a product on an older core is judged by the new rule, while the base's `Core sync` proves
  the head's files equal the tag's; Bug #640, ADR-0112), else – or when that download fails, with a
  `::warning` – the merge base's copy, never the pull request's; the step logs `Sync exemption helper:
  <source>`. A product made before US-13 has neither `core-sync.yml` nor a helper at the merge base, so
  its first sync pull request takes no helper and nothing is exempt; such a product has no supported
  sync path (ADR-0070, `docs/runbooks/product-sync.md`). Anything else on a `sync/` head is checked like `feat/`
  (ADR-0042).
- **Merge train** (ADR-0064, #268 R4-1): into `develop`, when the base has
  `.github/workflows/core-sync.yml`, `scripts/merge-pr.sh` refuses (exit 1) unless the head has a
  `Core sync` check run and every one comes from the GitHub Actions app in a
  `pull_request_target` run of that file (check run `app.slug` and `check_suite.id`, then
  `actions/runs?check_suite_id=` `event` and `path`); a base it cannot read refuses too. With
  no `Core sync` run, the refusal reads the repository's Actions policies
  (`GET /repos/{owner}/{repo}/actions/policies?has_parents=true`, API version `2026-03-10`) and
  names the policy to create or change when none allows `pull_request_target` (GitHub's default
  policy blocks it on public repositories; #307, spec 327); a policy it cannot read is named
  as unread.
- **Red base** (ADR-0077, #393): a product's `develop` that is red because of a managed file
  can be fixed only by a sync pull request, so the train does not refuse that one at step 2.
  When the base's checks fail (not when they are missing or time out), into `develop`, and the
  head is `sync/<N>-core-vX.Y.Z`, it fetches the base and the head and runs the base's
  `scripts/ci/sync_exemption.py`; an exempt pull request (only files sync owns, the lock at the
  branch's tag) goes on, any other is refused as before, naming the helper's reason. Its head
  must still be green, and step 4 requires `Core sync` from the base's `core-sync.yml` (a base
  without the workflow refuses) and runs the helper again on the head it merges. `--dry-run`
  prints the helper's decision. Tests: `scripts/tests/test_merge_pr_sync_red_base.sh`; the bash
  copy of `SYNC_BRANCH` is pinned by `scripts/tests/test_process_rules.py`. A product whose own
  train predates v0.3.3 takes the sync that brings it with the sync branch's train, once
  (`docs/runbooks/product-sync.md`, section 4).
- **Core workflow `Product sync`** (`.github/workflows/product-sync.yml`, spec 266, ADR-0021):
  on `release: published` (the Release must be a non-prerelease `vX.Y.Z`; never a dry run) and
  `workflow_dispatch` (`tag`, `dry_run` default true, `product`). `GITHUB_TOKEN` `contents:
  read`; concurrency per tag, never cancelled. Job `Preflight`: `scripts/ci/sync_products.py
  check` and `matrix` over `.github/sync-products.json` (`{"schema": 1, "products":
  [{"repository": "<owner>/ai-factory-<name>"}]}`; unique, one owner, never core), an App token
  for the owner (metadata read) and `sync_products.py preflight` against
  `/installation/repositories`: a listed product without the installation fails the run. Job
  `Sync <repo>` per product (`fail-fast: false`): core at `refs/tags/<tag>` without persisted
  credentials (the annotated tag re-fetched), an App token for that repository only (contents,
  pull requests, issues, workflows write (#290); variable `SYNC_APP_CLIENT_ID`, secret `SYNC_APP_PRIVATE_KEY`
  only in the token steps), the product's `develop` with that token, the App's bot as git
  author, then `uv run --no-project core/generator/factory_sync.py --root core --product
  product --pr` (no `--pr` on a dry run, which writes only the runner's checkout and reports
  its diff stat) from outside the product. Exit 1 or 2 fails the job with an annotation naming
  the product; the job summary has the output and, on a failure, links
  `docs/runbooks/product-sync.md`; the preflight and a job that failed before the sync also
  write a summary. Event and input values reach scripts only
  through `env`. CI `Sources` runs `sync_products.py check`. Owner set-up:
  `docs/runbooks/sync-app.md`. A real release confirming ADR-0021 (vault F3.6) is due at
  v0.2.0. Tests: `generator/tests/test_product_sync.py`, `scripts/tests/test_sync_exemption.py`,
  `scripts/tests/test_core_sync_job.py`, `scripts/tests/test_sync_products.py`,
  `scripts/tests/test_product_sync_workflow.py`, `scripts/tests/test_merge_pr_core_sync.sh`.

## Adding a stack to a product (FR-41, ADR-0047 rule 7)
```text
uv run generator/factory_stack.py add <stack> --root <core> --product <dir> [--unreleased] [--skip-speckit]
```
Run from a core checkout at the release tag the product's `.factory/factory.lock` names
(`docs/runbooks/product-sync.md`, "Adding a stack after a sync"). Code:
`generator/factory/stack.py`; product sync (`factory_sync.py`) does not change.

- **What it writes** (spec 194 FR-003, FR-004): the one-time files init writes for the stack
  and a product with the old stacks lacks – its `template/` in its directory, its sections
  appended to `docs/tech.md` and `docs/structure.md` under `## Stack <name> (`<directory>/`)`
  (`section_text()`, the format of init) and the files of every glue entry the new stacks
  newly enable, filled as init fills them (for `[ui, api]`: `compose.yaml`, `.env.example`,
  `docs/runbooks/local-development.md`); then it rewrites the one-line `stacks: [..]` of the
  profile (comments and other keys kept) and runs product sync's apply in-process, which
  writes the managed files, the catalogue, the Spec Kit pin and layers, the generated files,
  the `AGENTS.md` and `.gitattributes` blocks, the manifest and the lock (core repository, tag, commit). Nothing is
  committed: the product's own feature pull request carries the change (not exempt under
  ADR-0064). Init `[a]` + add `b` gives the files of init `[a, b]` (`test_add_stack.py`).
- **Refusals** (FR-002; exit 2, nothing written): profile not `kind: product`; the stack
  unknown, `common` or already listed; the new list fails init's validation (a second `api`,
  a directory clash); the stack's directory or a newly enabled glue file exists (ADR-0013);
  `docs/tech.md` or `docs/structure.md` missing; `stacks:` not a one-line flow list; the
  Release guard of product sync; the lock not naming the checkout's tag ("sync it to vX.Y.Z
  first"); any difference product sync's `--check` reports. `--unreleased` skips the guard and
  the tag comparison and records `tag: null` (fixtures, core tests).
- **Output and exit codes**: `added <path>`, `appended docs/<doc>`, `changed
  .factory/factory.yaml`, product sync's report, then `[ok] stack <name> added from
  ai-factory-core vX.Y.Z` or `[FAIL] …`. `0` added; `1` invalid sources or conflicts in the
  sync step; `2` refused, or a failure after the first write (it names the written files:
  restore the working tree with git); `64` usage.

## Invariant vectors (FR-29, ADR-0016, ADR-0047, ADR-0051)
A product's business rules travel from the prototype to the backend as data: one file per
invariant, `tests/vectors/<invariant>.json` (`invariant`, `rules` citing `BR-NN` or `FR-NN`,
`cases` of `{name, input, valid, errorCode}`; at least one valid and one invalid case, one
condition per invalid case, decimals as strings, error codes in kebab-case, never messages).
The format is the JSON Schema `stacks/common/managed/invariant-vectors.schema.json`, managed
into products as `.factory/schemas/invariant-vectors.schema.json`; the common template adds
`tests/vectors/README.md`. `af-prototype` writes a vector with every business rule at P1 when
the product has a prototype, `af-derive-model` completes them (or writes them) at P3 and names
each in the contract's `x-invariants` on the schema or property that enforces it (Problem
Details `errors[].code` carries the vector's `errorCode`), and a backend's runner passes them
at P4 (ADR-0047's backend stack contract). Gate 3 also binds an `x-invariants` on the operation
itself, a rule over stored state refused with 409 and the vector's `errorCode` as the problem's
`code` (#447, below); the contract rules of `af-derive-model` name that placement (#440), and
their version table reads an `x-invariants`-only change by its effect: `y` in 0.x and a patch from
1.0.0 when the operation already refused the rule, breaking when it is a new refusal.
Two checks with different roles: the managed `scripts/ci/check_vectors.py` (standard library, a
step of product CI `Contract`) validates the files with the schema through `uvx
check-jsonschema`, the file names, unique case names, that every cited rule exists and, once
the contract exists, that its `x-invariants` (a flow list on one line) and the files match;
each stack's runner validates the same files and runs every case against the stack's
implementation (`react`: ajv 8 and vitest over the registry `web/src/domain/invariants.ts`;
`fastapi`: `jsonschema` and pytest over the registry `api/app/invariants.py`, whose entries
wrap the schema type with `pydantic_check` – `api/tests/vectors.py`,
`api/tests/test_invariants.py`, spec 196). Both registries fail on a file without an entry and
on an entry without a file, and compare error codes, never messages. The `fastapi` runner
leaves out a file without an entry while `contracts/openapi.yaml` reaches its `x-invariants`
only through planned operations (`x-planned`; the schemas through `$ref`, as gate 1 drops
them): at P3 of a product without a UI nothing implements the rule yet, and the entry comes
with the pull request that builds the first of those operations; the test run reports such a
file as skipped. An invariant that no operation reaches still needs its entry. The runner is a
template file: a product made before v0.3.3 takes `api/tests/vectors.py` and
`api/tests/test_invariants.py` from the template of that release (#395). The `react` runner
does the same (#447) when the product has `contracts/openapi.yaml` (`src/test/vectors.ts`, read
by `src/domain/invariants.test.ts`): a UI need not carry an entry for a state rule its planned
operations will refuse; a product made from an earlier release takes the three template files
of the release with #447. Tests: `scripts/tests/test_check_vectors.py`, the template's
`src/test/vectors.test.ts` and `api/tests/test_vector_runner.py`; the golden slice's
`share.json` (`Percent3`) runs in both stacks in CI `Template smoke (fastapi)`, and its
`note.json` waits on the API side for the planned `PATCH /v1/items/{itemId}` (a mutation
removes the marker) while the web registry of the `[react, fastapi]` matrix holds its entry,
and a second run without that entry shows the web runner letting it wait too (#447). Its
`large-share-note.json` (BR-03, a rule across two fields of `ItemCreate`) runs in both stacks
too, and is the golden proof that gate 3 accepts an invariant's 422 only with the vector's
`errorCode` (#403). Gate 3 binds a state rule's 409 the same way: on an operation that declares
`x-invariants` itself, a 409 to valid data must carry one of their vectors' `errorCode`s as the
problem's `code`, or a code the operation lists in `x-preconditions`: a refusal over stored
state that no vector over the input can express (the version is not a draft, a referenced row is
inactive), which also binds an operation without `x-invariants` (#486; the contract rules,
"Preconditions"); a 409 of an operation that declares neither stays accepted
(`api/tests/contract/conftest.py` `conflict_failure`, proved by the managed
`api/tests/test_gates.py`). Gate 3 generates no `\x00` in strings: the template answers it with
422 `text_invalid` because PostgreSQL refuses it, and no canon declares that for every string
(#447).

## Source materials and CI `Sources` (FR-12, ADR-0023)
Products keep source materials in `docs/sources/SRC-NN-<slug>/vN/` (`original.<ext>`,
`content.md`) with the register `docs/sources/README.md`; only `af-intake` writes
them. `scripts/ci/check_sources.py` (standard library) checks the register's rows,
hashes, unregistered files, `SRC-NN@vN` citations in `docs/` and `specs/`,
`Supersedes`, and a 25 MB limit per file; without `docs/sources/` (core) it
passes. Tests: `scripts/tests/test_check_sources.py`, `test_af_intake.py`.

## Data model and CI `Data model` (FR-28, FR-42, ADR-0038, ADR-0039, ADR-0068)
A product's data model has three levels: the conceptual `docs/domain-model.md` (format in
`skills/af-grilling/references/domain-model-format.md`, written at P0b), the logical
`docs/data-model.md` in the one erwin-compatible data model convention (format in
`skills/af-derive-model/references/data-model-format.md`, written at P3, changed P3–P5 by
`af-derive-model`'s change mode) and its generated outputs. Managed scripts (standard library)
share one module, `scripts/data_model.py`: the parser, core's neutral domain catalogue
(PostgreSQL physical types, one suffix per domain) and abbreviation list, the `data-model:`
block of `.factory/factory.yaml` (organisation values, all optional with neutral defaults), the
generated content (audit columns of each table kind with their relationships to the user
table, positions, primary-key, alternate-key and inversion-entry indexes) and one check per
guardrail of `policies/data-model/POLICY.md` (GR-DATA-001…014; ERROR fails, WARN is explained
in the pull request). `scripts/data_model_ddl.py` writes `docs/generated/schema.sql`
(PostgreSQL 16: identity surrogate keys, `gen_random_uuid()` public identifiers, rule checks,
comments with each column's data classes, a list since ADR-0093); `scripts/data_model_package.py` writes `docs/generated/data-model/`: the 11 CSV
files of the erwin Web Portal export in its headers and byte format and `model.json`
(`.factory/schemas/data-model.schema.json`, format 2 since ADR-0093, read by the diagrams of US-30 and by CI
`Contract` for GR-DATA-013). The logical model stays the source of truth at every stage;
migrations of the backend stack apply the DDL, its comments included (F2.1 compares them; a
comment-only change of the model needs a migration, ADR-0093). `scripts/data_model_diagram.py`
reads `model.json` and the optional hand-written placement `docs/data-model-layout.json` (grid
cells per table, product-owned) and writes `<Model>_logical.svg` and `<Model>_physical.svg` beside
the CSV files: Information Engineering notation in the style of the reference export's diagrams
(Calibri with built-in metrics, so the output is byte-stable), subject areas as bands, parents
above children, orthogonal lines routed around every box (every audit relationship drawn in the
physical diagram), and a geometry lint – no overlapping boxes, no line through a box or a name,
no shared segment, line ends on their box (GR-DATA-019; the eye check is GR-DATA-020). Product CI
`Data model` runs the three scripts with `--check`; no `docs/data-model.md` (before P3) passes unless a generated
file exists, and a model with `No stored entities` has neither output. A model in the previous
format passes only with the line `Format: legacy – migrating in #<issue>` (generated by
`scripts/data_model_legacy.py` as before, no package, a warning naming FR-42), for one release
(ADR-0068 point 11). The conceptual rules and the GR-DATA SHOULDs are review axis `data`.
Core CI `Data model` generates the DDL and the package of the format's example and applies the
DDL to PostgreSQL 16 in a service container (`postgres:16.16` pinned by digest), asserting the
tables, comments, identity keys, public identifiers, inversion entries, foreign keys and rule
checks; the unit tests are `scripts/tests/test_data_model.py` (one per GR-DATA check),
`test_data_model_package.py` (the service-order golden fixture, headers and byte format),
`test_data_model_diagram.py` (the fixture's expected diagrams, every GR-DATA-019 finding, the
placement file) and `test_data_model_legacy.py`; core CI also generates and checks the example's
diagrams. Product sync regenerates the package and its diagrams
(`generator/factory/data_model.py`); its paths are sync paths, `schema.sql` is not, and a core
change that changes the generated DDL is breaking (ADR-0064 as amended by ADR-0068). erwin Data
Modeler reads the package, or the DDL by Reverse Engineer (ADR-0038).

## Presets, bundles and the product constitution (ADR-0027)
Presets live in `speckit/presets/<id>/` (`preset.yml`, `templates/`, `README.md`),
bundles in `speckit/bundles/<id>/` (`bundle.yml`, `README.md`). Every contribution
uses `append` except the base preset's `constitution-template`, so upstream
template changes still arrive on a Spec Kit upgrade. A stack `<s>` links to
`ai-factory-<s>` by name. Priorities: base 10, stack 5.

- **Product constitution**: `factory init` writes the base preset's
  `constitution-template` to `.specify/memory/constitution.md` (`[PROJECT_NAME]`,
  `[RATIFICATION_DATE]`, `[LAST_AMENDED_DATE]`). The product owns the file and
  amends it with `/speckit-constitution`; installing a preset never rewrites it.
- **Bundles carry no payloads** (Spec Kit 1.5.0): install the components with
  `--dev` first, then the bundle, which records the pinned set in
  `.specify/bundle-records.json`. Keep the bundle's component versions equal to
  the sources (`generator/tests/test_init.py`); a change bumps both.
- **Sources section**: CI `Spec artefacts` fails a pull request that adds a spec
  without a filled `## Sources` table or a line `None – <reason>`. CI `Document IDs`
  (`check_doc_ids.py --base`) fails one whose table names an FR, NFR, ADR or CR that does not
  exist, for the specs the pull request adds or changes against the merge base only: a merged
  spec is immutable, so a later pull request cannot correct it (#388). The release pull request
  and pushes judge no spec; without `--base` every spec is judged. `core ADR-0044`,
  `ADR-0044 (ai-factory-core)` and `vault:ADR-0003` are other repositories' IDs (#354, #388).
- **Resolution needs PyYAML**: once a preset is installed, every template
  resolution parses `preset.yml`; `scripts/speckit-python` provides it through uv.

After changing a preset or bundle source, reinstall in core at the pin and commit
the result (bump the bundle version for a component change):
```bash
s=git+https://github.com/github/spec-kit.git@<commit>
uvx --from "$s" specify preset remove ai-factory-base
uvx --from "$s" specify preset add --dev speckit/presets/ai-factory-base --priority 10
uvx --from "$s" specify bundle install speckit/bundles/ai-factory --offline --refresh
SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python .specify/scripts/bash/resolve-template.sh spec-template --json
```
The drift check compares the installed presets with their sources (offline), the
bundle records with the bundle versions (offline), and a fresh install of the pin
with every extension, preset and bundle in the lock (online).

## Work branches and spec directories (ADR-0004)
The core extension `ai-factory` adds `speckit.ai-factory.feature`, run by a mandatory
`before_specify` hook. Its script `create-feature-branch.sh --type <t> --issue <n>
--short-name <s>` creates `<t>/<n>-<s>` from `develop` (`hotfix`: `main`) and prints
`SPECIFY_FEATURE_DIRECTORY=specs/<n, 3 digits>-<s>`, which specify uses as explicitly
provided. It refuses unknown types, invalid issues, an existing branch and an
existing spec directory for the issue (`scripts/tests/test_create_feature_branch.sh`).
After creating the branch (not with `--dry-run`) it claims the issue for the `gh` account running it,
`gh issue edit <n> --add-assignee @me` (FR-65, ADR-0109): the claim shows the work as In Progress in
Jira. The JSON gains `CLAIMED` (the text `CLAIMED: @me` or `CLAIMED: no`); a claim that cannot be made
(no `gh`, not signed in, refused) is a warning on stderr naming the command to run by hand, and the
branch stays (exit 0). Every work branch, the lean `docs/` and the fix path's included, is created with
this script (`af-orchestrate`, `af-worker`). Spec Kit's `git` extension was not adopted: its `branch_template` has no `{type}`
token and numbers sequentially (`specs/012-branch-template/research.md`).

After changing the source, reinstall at the pinned commit and commit the result:
```bash
s=git+https://github.com/github/spec-kit.git@<commit>
uvx --from "$s" specify extension add --dev speckit/extensions/ai-factory --force
uvx --from "$s" specify integration use copilot
uvx --from "$s" specify integration use claude
```
The `--dev` install copies the source to `.specify/extensions/ai-factory/` and registers
the command for the active integration only (`--force` removes the other integration's
skill); `integration use` renders it for each integration as a regular file:
`.claude/skills/speckit-ai-factory-feature/SKILL.md` and
`.github/skills/speckit-ai-factory-feature/SKILL.md` (spec 463). The drift test checks
that the installed copy equals the source (offline) and that a fresh install of the
pin plus the extensions listed in `.factory/speckit.lock.json` reproduces every
extension file, the skills of both integrations included (online).

## Branch protection and the merge train (ADR-0002, ADR-0089)
Core was private on GitHub Free when ADR-0002 was decided, so rulesets, branch
protection and merge queue were unavailable (API returned 403). Since 2026-12-02
the repository is public (ADR-0046); ADR-0089 adds GitHub rulesets on `main` and
`develop` wherever the plan offers them (core and public or paid products), applied
by the repository administrator with `scripts/setup_rulesets.py`; merge queue still
needs an organisation. Protection is by rulesets where available, convention and checks:

| Layer | What it does | Limit |
|---|---|---|
| Rulesets `ai-factory: develop` and `ai-factory: main` (`scripts/setup_rulesets.py [--repo <r>] [--dry-run] [--disable [develop \| main]]`, run with `uv run --no-project --with pyyaml==6.0.4 python`, ADR-0089, spec 467) | GitHub refuses on the server, for every agent and human with or without hooks: a deletion or non-fast-forward push of the branch, any change outside a pull request (no required approvals), a merge before the required checks pass; `develop` squash only and head up to date with the base (strict), `main` merge commit and squash without strict (a release head may lack `main`'s tip, ADR-0066); no bypass actor, no "restrict creations" and checks not enforced on creation (the bootstrap push, ADR-0042). The required checks are every job of every workflow triggered by `pull_request` whose `branches`, `branches-ignore` and `types` admit every pull request into the branch, by its displayed name (a fixed matrix once per combination), from app 15368 (GitHub Actions); a job skipped by `if:` reports and passes (ADR-0061). The script refuses (exit 2, before any call) a workflow with `paths:` or `paths-ignore:` under `on:` and a job whose check name is only known at run time (an expression in `name:`, a matrix that is not fixed lists, a reusable workflow); it creates or updates in place by name, idempotently, `--dry-run` only reads, `--disable` sets the enforcement to disabled for the emergency step (`docs/runbooks/merge-train.md`, section Rulesets; the product template's `docs/runbooks/bootstrap.md`, step 6 and its Emergency section); a plan without rulesets (GitHub's 403 "Upgrade…", or 403/404 on a private repository) prints that the convention applies and exits 0. Managed into products; tests on recorded answers (`scripts/tests/test_setup_rulesets.py`, CI `Generated files` through uv) | applied by the administrator, not by `factory init` (no remote, no admin rights then); a new or renamed job is required only after the script runs again; GitHub's strict mode cannot express the release exception, so `main` relies on the train for it; a plan without rulesets keeps only the convention |
| `scripts/merge-pr.sh <pr> [--release \| --hotfix] [--dry-run] [--yes]` | refuses unless the base tip is green (a red `develop` still takes an exempt sync pull request whose `Core sync` comes from the base, #393); updates the branch with the base tip (into `develop`: locally with `scripts/update-pr-branch.sh`, ADR-0003; `--release` never updates `develop`: when `main` is ahead it merges only if `main` adds nothing `develop` lacks – merging the two locally with `git merge-tree` gives `develop`'s tree, as after every release (its merge commit) – and otherwise refuses and names the release branch when the provenance proof holds, else the back-merge pull request, #290, ADR-0066; `--release` also takes the release branch `chore/<R>-release-vX.Y.Z` titled `chore(release): #R vX.Y.Z`, checked every round against the fetched tips of `main` and `develop` – both contained, `develop`'s tree, the proof – never updated, a new round when `main`, `develop` or the head moved, #635, ADR-0111; `scripts/tests/test_merge_pr_release.sh`); waits for check runs of that exact head; on the base tip and the head only check runs of `push`, `pull_request` and `pull_request_target` workflow runs count (not a `workflow_dispatch`, `schedule` or `release` run; a base tip with none of those runs at all – a product's init commit – counts its `workflow_dispatch` runs, #320, spec 327), and of the runs of one check – same app, workflow file, event and name – only the newest (a job rerun, or an edited description that re-runs the review workflow, ADR-0041, supersedes an older failed or cancelled run; spec 227, `scripts/tests/test_checks_state.sh`, `docs/runbooks/merge-train.md`); re-reads base and head and repeats if either moved; `--dry-run` changes nothing, and for a head behind its base predicts the update with `scripts/update-pr-branch.sh --dry-run` and exits 3 when it would stop on a conflict (spec 693, `scripts/tests/test_merge_pr_dry_run.sh`); merges with `--match-head-commit` (squash into `develop` with the pull request description, without HTML comments, and the branch commits' `Co-Authored-By` trailers as the commit body – `scripts/squash_body.py`, FR-48; merge commit for `--release`). `--hotfix` (ADR-0065) takes the second pull request of a hotfix, `hotfix/<N>-<slug> → main` titled `fix: #<N> …`, only when a pull request of issue N into `develop` is merged (normally from `fix/<N>-<slug>`, the hotfix plus a merge of `develop`; any head of issue N by the rule of `scripts/ci/process_rules.py`) and the head holds no commit of `develop` that `main` lacks; it updates the branch locally with `main` and squashes like a pull request into `develop`, without the `Core sync` rule. Without an option a pull request into `main` is refused, naming `--release` and `--hotfix`; the two options exclude each other (`scripts/tests/test_merge_pr_hotfix.sh`). Before any update it refuses a work-branch head (not `develop`, not `sync/`) whose issue is withdrawn, by the rule of `scripts/ci/withdrawal_rules.py` with the roadmap of `develop` (FR-51, ADR-0082, `scripts/tests/test_merge_pr_withdrawn.sh`) | no lock between two trains run at once; a base change in the seconds before the merge is not caught |
| CI `Base is current` | fails a pull request whose **head** lacks the base tip (checks out the head, not the merge ref, which always contains the base); the release pull request `develop → main` passes when merging `main` into `develop` gives `develop`'s tree, and its failure names the release branch when the provenance proof holds; a release branch `chore/<R>-release-vX.Y.Z → main` passes only when it contains `main`'s and `develop`'s tips (`--develop`, default `origin/develop`, present with `fetch-depth: 0`), carries `develop`'s tree and the proof holds (`scripts/ci/check_base_is_current.py`, shared with the merge train, ADR-0066, ADR-0111, #290, #635) | runs only on pull request events, so a green result goes stale when the base moves |
| `scripts/hooks/pre-push` | rejects updates and deletions of `main`/`develop`; lets a push create them on a remote that lacks them (a new product's first push, `docs/runbooks/bootstrap.md` of the product template); refuses the first push of a work branch to a GitHub remote whose issue's type the branch type does not take (`check_issue_type.py --warn-unavailable`: without `gh` or an answer it warns, CI `Issue type` checks again; FR-47, ADR-0076, `scripts/tests/test_pre_push.sh`) | must be enabled per clone; bypassed by `--no-verify`; a deleted remote branch could be recreated |
| `.claude/settings.json` | runs the agent guard before every shell command (`hooks.PreToolUse`) and the brief state at a new session (`hooks.SessionStart`, spec 464); denies pushes to `main`/`develop`, force pushes, `--no-verify`, `core.hooksPath` set through `-c`/`--config-env` or removed with `git config --unset`, and `gh pr merge` for Claude Code (another value set with `git config`, `--unset-all` and `git config unset` are the guard's alone); allows the routine commands a background worker runs (read-only git and `gh`, commits, the push of a work branch and `gh pr create`, the checks of core, the template and each stack's `smoke:`), never a gated step such as `scripts/merge-pr.sh`. The push allow rule (`git push origin <type>/*`) matches any further argument, so deny rules also catch, anywhere in a push: an argument that starts with `main`, `develop`, `HEAD` or `v`, the argument `@`, any quoted argument (`"…"` or `'…'`; a work-branch push never needs one), `refs/heads/main`, `refs/heads/develop`, `refs/tags/`, a refspec `:main` or `:develop`, `+`, `-f`, `-d`, `--force…`, `--no-verify`, `--all`, `--mirror`, `--tags`, `--follow-tags`, `--prune` and `--delete` (spec 510, ADR-0100; `scripts/tests/test_claude_settings.py` checks these forms, that every routine check of core, the template and each stack's `smoke:` is allowed, and that every allowed check is still documented) | prefix and glob rules; push forms outside that list are not denied, on purpose, to keep a worker's routine pushes free of prompts: `:<branch>` (deletes that branch) and a second refspec naming another work branch; the `pre-push` hook stays the backstop for `main`/`develop` where it is enabled; Copilot's approvals live in the human's VS Code user settings, set once per machine (`docs/runbooks/vscode-copilot.md`: Manual permissions and an allowlist of read-only and local `git` and `gh` only; scripts, pushes and pull requests ask, spec 466) |
| `scripts/hooks/agent_guard.py` (Claude Code `PreToolUse`, Copilot `preToolUse`) | refuses an agent's shell command that bypasses the merge train, from one deny list `scripts/hooks/agent_guard.json` (ADR-0088, spec 464): a push to or deletion of `main`/`develop` (also a bare `git push` or `HEAD` resolved against the current branch and its upstream, `--all`, `--mirror`; their creation on a configured remote that lacks them – the bootstrap's first push – passes, as in `pre-push`, ADR-0042; the Claude Code deny list refuses only its plain form `git push … develop main`, so otherwise only `af-setup`'s text keeps that push the maintainer's, #568), `--force`, `-f`, `--force-with-lease`, a `+` refspec, `--no-verify` on a push, `core.hooksPath` overridden or set to anything but `scripts/hooks`, `gh pr merge`; every simple command of a compound command is checked | best effort: fails open on a command it cannot parse or any error; a Copilot repository hook runs only where the organisation allows hooks (not under `ChatHooks = false`, ADR-0105) |
| CI `Through a pull request` | on a push to `develop` or `main`, `scripts/ci/check_pushed_via_pr.py` fails unless every first-parent commit is the `merge_commit_sha` of a pull request merged into that branch (the 300 most recently updated, one retry), and fails a push that rewrites the branch (no pull request merged a rewrite); the first push of a repository passes (GR-GIT-004; core and, managed, products) | detects after the push, it does not prevent it |
| Convention | no merge button, no "Update branch" button, no direct pushes | enforced by GitHub only where the rulesets above are applied (ADR-0089); the only layer of a repository whose plan has none |

## CI that skips only what a change cannot affect (ADR-0061)
CI runs on GitHub-hosted runners while the repositories are public (ADR-0046, until
KM5); fixing iterations and visual baselines run locally in Docker
(`npm run e2e:update`), not in waves of `workflow_dispatch`. A self-hosted runner
comes only with the first private repository. The skip rules and their path lists
live in one place, `scripts/ci/ci_scope.py` (tested by `scripts/tests/test_ci_scope.py`);
a path in no list means the full CI:

| Rule | Where | Change | Skipped |
|---|---|---|---|
| 1 | core `ci.yml` | pull request into `develop` touching only `docs/**`, `specs/**`, root `README.md`, root `CHANGELOG.md` (ADR-0060) | `Init smoke`, `Template smoke` |
| 2 | core `ci.yml` | only `skills/**`, `policies/**`, `speckit/**`, `agents/**` (and rule 1 paths) | `Template smoke` |
| 3 | product `react.yml`, `fastapi.yml` | pull request into `develop` touching only `docs/**` and `*.md`, not `contracts/**`, `docs/data-model.md`, `docs/generated/**`, `web/**`, `api/**`, `.factory/**` | the work of `Web`; the API jobs |
| 4 | core `ci.yml`, product `react.yml`, `fastapi.yml` | push to `develop` (a merge through the train: the head was tested up to date and green) | `Init smoke`, `Template smoke`, `Template smoke (fastapi)`; product: the work of `Web`, the API jobs |
| 6 | `review.yml` of core and products | edit of the description whose review lines (`Review:`, `Scope:`, `Escalated:`, table rows) are those the last passed `Review record` of the head checked | `Review record`'s check, `Review summary` |

The full CI runs nightly on `develop` (`schedule`, core and product `react.yml` and `fastapi.yml`), on
release pull requests (into `main`), on pushes to `main` and on `workflow_dispatch`. Job `CI scope` decides with
the script as it is at the merge base (`review.yml`: on the base branch), so a pull request cannot widen its own skip
(a change to the script is in no list). A skipped job still starts and reports its
check as passed with a notice naming the rule; a skipped container job gets an
empty image, which the runner reads as no container, so the image is not pulled.
`Review summary` after a rule-6 skip is skipped by its job condition (the merge train
counts `skipped` as passed). Rule 6 reads the earlier `Review record` runs of the
head with `gh api` (`checks: read`); each run leaves a `Review fingerprint` notice
and an edit is checked again whenever that is missing, different or the last run did
not pass. Pull request runs of `ci.yml` cancel the older run of the same pull
request; `paths:` under `on:` is never used for a check the train waits for.

## Release versioning (FR-32, FR-56, ADR-0060, ADR-0085, ADR-0111)
A release of core takes two pull requests and one yes; a patch from `main` after a hotfix
takes the release-prep pull request and one yes. The steps are in
`docs/runbooks/release.md`. Every release has a Task issue in the roadmap, and its pull
requests are titled `chore(release): #<issue> vX.Y.Z`.

| Step | Tool | What it does |
|---|---|---|
| Prep | `scripts/release.py prepare --issue N [--version X.Y.Z]` | fetches `main`, `develop` and the tags; the last release is the newest annotated `v*` on `main`; the commits are `<that tag>..develop` (the release merge commit lives only on `main`); git-cliff `--bumped-version` computes the version (0.y.z: a feature or a breaking change raises the minor version, anything else the patch version; no releasable commit → the next patch with a warning); a requested version must be at least the computed one and below `1.0.0` (an ADR decides `1.0.0`); writes the section `## [X.Y.Z] - <date>` above the newest one and its compare link, and commits `chore(release): #N vX.Y.Z` on `chore/N-release-vX.Y.Z` with the release Task's row – on a minor release also the current epic's – set `done` in `docs/roadmap.md`; first the release gate (FR-47, ADR-0076): issue N open with a roadmap row, no drift from `scripts/ci/check_consistency.py` (GitHub unavailable refuses too) and, on a minor release, every other item of Now `done`, `dropped` or `deferred` – a refusal lists every cause and leaves no branch; pushes nothing |
| Prep pull request | `af-pr`, `af-merge` | lean path (only `CHANGELOG.md` and `docs/roadmap.md`, NFR-10; `Refs #N`, so CI `Roadmap` asks no `done` row of it); the notes are reviewed and may be edited by hand; the review line reviews them |
| Release pull request | `scripts/release.py pr-body --issue N --version X.Y.Z` | the description from `.github/PULL_REQUEST_TEMPLATE/release.md` with the section's notes and a checklist; `develop → main`, merged with `af-merge --release` |
| Release branch (#635, ADR-0111) | `scripts/release.py release-branch --issue N --version X.Y.Z` | only when the train refuses `develop → main` and names it: merging `main` into `develop` conflicts although `develop` holds all of `main` (the provenance proof of `scripts/ci/check_base_is_current.py`: the last merge commit L on `main`'s first-parent line adds nothing `develop` lacks, and every commit after L is a hotfix squash `fix[(scope)][!]: #M … (#PR)` with its twin `fix[(scope)][!]: #M` in `L..develop` committed no later; `git patch-id --stable` says whether the twins are the same patch). It refuses without the section `[X.Y.Z]` and the commit `chore(release): #N vX.Y.Z (#…)` on `develop`, with an existing tag or branch (local or remote), when the usual way applies or without the proof; otherwise it writes the local branch `chore/N-release-vX.Y.Z` with `git commit-tree`: one merge commit `chore: #N merge main into the release vX.Y.Z`, parents `develop` and `main`, `develop`'s tree; it pushes nothing. Its pull request `chore(release): #N vX.Y.Z` into `main` replaces the one from `develop` and merges with `af-merge --release` |
| Tag and Release | `scripts/release.py publish --version X.Y.Z [--asset F]... --yes` | only after the maintainer's yes, on the release merge commit at the tip of `main` (its subject `chore(release): #N vX.Y.Z (#PR)` is checked, or GitHub's default `Merge pull request #<n> from <owner>/develop` – or `<owner>/chore/<N>-release-vX.Y.Z`, the release branch of that version – when `gh pr view` shows that pull request merged into `main` at that commit with the release title, #290, #635): a draft Release with the notes and the assets (`gh release create --draft --target`), each asset's `digest` from the REST API equal to its local SHA-256, the annotated tag (`git tag -a --cleanup=verbatim`: the default cleanup would strip the notes' `###` lines), its push, the publication (`gh release edit --draft=false --verify-tag`); then it closes issue N and, on a minor release, the issue of every epic row that is `done` at the merge commit (`Released in vX.Y.Z.`; a failed close is a warning) |
| Patch after a hotfix (FR-56, ADR-0085) | `scripts/release.py prepare --hotfix --issue N`, then `publish --hotfix --version X.Y.Z --yes`, from a `develop` checkout | the commits are `<last tag>..main`, each the squash of a merged pull request `hotfix/<M>-<slug> → main` (subject `fix[(scope)]: #<M> … (#<PR>)`, one parent on `main`'s first-parent line, `gh pr view` merged at that commit; a merge, another commit, `fix!:` or none refuses); the version is the next patch (no `--version`); the section goes into `develop` through the usual prep branch and lean pull request; `publish --hotfix` checks the commits again, reads the section from `develop` (it must name every hotfix's `#<PR>`), tags the tip of `main` and closes the release issue and no epic; `main`'s `CHANGELOG.md` gets the section with the next release merge |
| Notes of an existing Release | `scripts/release.py notes --version X.Y.Z --yes` | the Release's notes from its section on `main`; the tag is untouched (`v0.1.0`) |

The notes are one text: the section body in `CHANGELOG.md`, the tag message after its
title line `vX.Y.Z` and a blank line, the Release notes and the release pull request.
Sections follow Keep a Changelog 1.1.0 (`cliff.toml`, maintainer 2026-12-06): a breaking
change → Changed, marked **Breaking:**; `feat` → Added; `perf`, `refactor` → Changed;
`fix` → Fixed; `docs`, `chore`, `ci`, `test`, `style`, `build`, `revert` and the release
commits are left out. An entry reads `Description (#<issue>, #<pull request>)`. The usual
`prepare` also leaves out the `develop` twin of each hotfix released in a patch since the
last release merge (the hotfixes on `main`'s first-parent line from the last tag back to
that merge; the twin is the last `develop` commit `fix: #<N>`, never `fix!:`, with the
hotfix's issue and committed no later than it; git-cliff `--skip-commit`), and names each in
its output and in the release-prep commit message (ADR-0085).

Refusals and clean-up: an existing tag (local or on the remote) or Release, a missing
asset file, a `main` that is not the release merge commit, no terminal without `--yes`:
exit 1, nothing created. A digest mismatch, a failed create or a failed push: the draft
and the local tag are deleted, exit 2, and a rerun starts from the beginning. A failed
publication: the pushed tag and the draft stay, exit 3, and the maintainer publishes the
draft by hand (runbook).

The dashboard archive (US-17, spec 541; ADR-0062): before the yes, `publish` (and `publish
--hotfix`) checks `node --version` is `v26.*` and that the commit it tags has
`dashboard/package.json`, adds a detached worktree of that commit in a temporary directory (never
the maintainer's working tree), runs `npm ci` and `npm run build` with that worktree's `dashboard/`
as their working directory (never `npm --prefix`, which fails `npm ci` there with npm 11, #637) and packs
`dashboard/dist` with `scripts/dashboard_bundle.py` into `ai-factory-dashboard-vX.Y.Z.tar.gz`:
the regular files at sorted relative paths without the build's `.vite/`, owner 0, mode 0644, the
commit's time on every member, USTAR in a gzip stream without a time – equal files give equal
bytes. The worktree is removed in every case. The archive is the first asset, logged with its
SHA-256 and the commit, and the digest check covers it like any `--asset`; another Node, a missing
`dashboard/package.json`, a failed `npm` step or an `--asset` of the same name refuses with exit 1,
nothing created. `python3 scripts/dashboard_bundle.py pack|read` packs or checks an archive by hand.
Products install it through product sync (section above). Limits: the digests come from GitHub's REST API (`digest` of a release asset)
and drafts are found by tag name by `gh`; the fake `gh` of the tests stands in for both,
and the release `v0.2.0` (T-12) is the end-to-end check.

## Consistency guard (FR-47, ADR-0076)
The roadmap, the registers, the issues and the branches stay in step with merged work (#373).
Each guard sits where the drift starts:

| Guard | Where | What it refuses or reports |
|---|---|---|
| Rule 12 of `check_roadmap.py` | CI `Roadmap` (core and products; the head branch and `PR_BODY`), and again in job `Review record` of `review.yml` (`--only-closing`), which also runs when the description is edited | a pull request whose description closes an issue that a roadmap row names (`Closes`, `Fixes`, `Resolves #N` anywhere in it: its branch's issue or another item's, as #381 closed #246 with "fix #246's type") while that row is not `done`; `Refs #N` is partial work |
| Rule 13 of `check_roadmap.py` | CI `Roadmap`, the router | an `accepted` FR whose items are all `done` or `dropped`, one `done` (it is `implemented` now; `af-requirements` step 6 sets it in the implementing pull request, or by its catch-up – one pull request for every such row after a sync that brings the guard, `docs/runbooks/product-sync.md`, #641) |
| `check_review_record.py` | CI `Review record` | an `open` finding in the last round, a P3 included (FR-48) |
| `scripts/ci/check_consistency.py [--root DIR] [--json]` | the router's gate `consistency` (blocks `stage`), `release.py prepare`; never on pull requests | `row-behind` (a closed issue, a row not ended), `issue-open` (an ended row, an open issue; a prepared, untagged release's Task and, on a minor release, its epics excepted), `no-row` (an open Task or User Story without a row, deferred-findings issues excepted; skipped without issue types), `unparked` (a `proposed` ADR, FR, NFR or CR that no row that is not `done`/`dropped` cites), `setting` (merged head branches are not deleted), `long-body` (the issue of a row, or a Bug issue that is not an intake issue, with a body over the 30,000 characters a Jira description mirrors; spec 523, ADR-0102); the warning `stale-claim` (an open issue – not an intake issue, an Epic or an `E` row's issue – assigned for 5 working days, Monday to Friday in UTC since the latest `assigned` event of a current assignee, with no work branch on GitHub and no open or merged pull request; spec 593, ADR-0109), which blocks nothing; exit 0 (warnings allowed), 1 drift, 2 GitHub unavailable |
| `release.py prepare` / `publish` | the release (above) | refuses on drift, a missing or closed release issue or row, an unfinished epic item on a minor release; writes the release and epic rows; closes their issues |
| `scripts/hooks/pre-push` | the first push of a work branch | a branch type that does not take its issue's type |
| `scripts/clean_merged.py [--remote R] [--yes]` | `af-merge` after a merge, on the maintainer's yes | lists, and with `--yes` deletes, remote branches of closed pull requests, local branches of ended pull requests at or behind their head, and their worktrees without changes; keeps and names `main`, `develop`, the current branch, local commits not in the pull request, a worktree with changes or a lock, an upstream gone without a pull request; exit 0, 1 a deletion failed, 2 GitHub or git unavailable |

The consistency check reads every issue (`gh api --paginate repos/{owner}/{repo}/issues`, four
calls for ~400 issues, with their assignees) and the repository's `delete_branch_on_merge`; only when an
open issue is claimed, also the branches, the pull requests and each claimed issue's events (a failure
there skips `stale-claim` with a note in `skipped`; its JSON lists the warnings under `warnings`); the release window comes
from `CHANGELOG.md` (the newest version without its local tag) and the subject
`chore(release): #N vX.Y.Z` on HEAD. Products get rules 12 and 13, the review record rule, the
check, the gate, the hook and the clean-up as managed files; the release part is core's. Tests:
`test_check_roadmap.py`, `test_check_review_record.py`, `test_check_consistency.py`,
`test_factory_status.py`, `test_release.py`, `test_check_issue_type.py`, `test_pre_push.sh`,
`test_clean_merged.py`.

## Bot `tracker-sync` (FR-49, FR-53, FR-62, FR-65, ADR-0078, ADR-0102, ADR-0109, ADR-0110, ADR-0114; specs 424, 429, 435, 523, 593, 619, 624)
The one writer to the Jira project of the overlay: `scripts/tracker_sync.py`, standard library
only, no LLM, never writes to the repository; managed into every product with its workflow
(`stacks/common/managed/tracker-sync.yml` → `.github/workflows/tracker-sync.yml`). Setup:
`docs/runbooks/jira-overlay.md`. Core's own profile turns the overlay on for the trial T-50
(project `AF`, label `af-core`; spec 430), and core runs a copy of the managed workflow
(`.github/workflows/tracker-sync.yml`, spec 480) that `factory sync` generates from the profile key
`managed-copies:` (ADR-0098, spec 507): the managed file stays the only source, `factory sync --check`
(CI `Generated files`) fails on any difference, and the guard "CI and the merge train never call Jira"
skips that one file of core's workflows by its path.

- **Command line.** `tracker_sync.py --mode {bootstrap,project,full} [--dry-run] [--root DIR]
  [--json] [--report FILE]`; `--print-tracker` prints `none` or `jira` (the workflow's profile
  job). `--report` also writes the JSON report to a file (an error run writes `status: error`).
  Exit 0 ok, 1 gaps (`bootstrap`) or an open alarm (`project`, `full`), 2 a configuration, usage
  or connection error.
- **Profile.** `external-tracker` and `jira:` of `.factory/factory.yaml` under `--root`, read
  line by line with the rules of "External tracker" above (mirrored constants and messages;
  `generator/tests/test_tracker_sync_profile.py` keeps both readers equal). Absent or `none`: no
  call to Jira in any mode, exit 0.
- **Jira.** Only through the gateway `https://api.atlassian.com/ex/jira/<cloudId>`; the cloudId
  from `https://<site>/_edge/tenant_info`. `JIRA_TOKEN` (the platform account's scoped token,
  classic scopes `read:jira-work`, `write:jira-work`, `read:jira-user`) as Bearer, or Basic with
  `JIRA_USER`; the token is never printed. 429, 5xx and network errors are retried 5 times (6
  attempts; `Retry-After`, else 2, 4, 8, 16, 32 s each times a random 0.7–1.3; no wait over 60 s),
  then exit 2. A message that ends a run with exit 2 on a non-2xx answer, Jira's or GitHub's,
  quotes the answer's `ATL-TraceId`, `X-Request-Id`, `Retry-After` and its `message` and
  `errorMessages` (200 characters, one line, the credential removed), never a request header (spec
  485); the gaps of `bootstrap` and the alarms of refused writes do not. `OPERATIONS` lists every
  operation the bot calls, with its kind (read or write).
- **Dry-run.** A write is not sent; it is listed in the report (`planned`). Reads still happen.
- **`bootstrap`.** In order, a stopping gap ending the checks: the token (`GET /myself`), the
  project (`GET /project/{key}`; its style reported), the 10 states of ADR-0081 per type
  (`GET /project/{key}/statuses`; names compared case-folded; a gap for Epic, Story, Task, Bug, a
  warning for Initiative), the hierarchy levels (`GET /issue/createmeta/{key}/issuetypes`, every
  page; Epic 1, Story, Task, Bug 0, no subtask), the permissions (`GET /mypermissions`: the 7
  ordinary ones, and `ASSIGN_ISSUES` with the people map; a warning for `ADMINISTER` or
  `ADMINISTER_PROJECTS`), the resolutions Done,
  Won't Do, Duplicate (`GET /resolution/search`, every page), the resolution on Done (Bug #493;
  without administrator rights the bot cannot read a workflow, so per type it creates it reads
  the transition to Done of the newest ticket outside Done, `GET …/transitions?expand=
  transitions.fields`: the field Resolution passes; without it, a resolved ticket of that type in
  Done – the evidence of a post-function – passes and none is a gap naming the fix in Jira; no
  such ticket, or no direct transition to Done, is "not checked"; a ticket with the repository
  label in Done without a resolution is a gap with their number), a link type whose inward and
  outward are "relates to", a search by the label (`POST /search/jql`) and the token's scope: a
  401 on a read is a gap naming the scope; the write probe `POST /issue` with `{"fields": {}}`
  must be refused with 400 or 404 (401: no `write:jira-work`; skipped in a dry-run, "not
  checked"); a Confluence call through the gateway must be refused (Jira-only); last the check
  "People" (below). Report: text on
  stdout, Markdown appended to `$GITHUB_STEP_SUMMARY`, JSON with `--json` (`schema: 1`).
- **A run that calls nothing** (the overlay off) prints its notice as text or, with `--json`, as
  `{"schema": 1, "mode", "dry_run", "status": "off", "message"}`, and appends it to the job summary.
- **Projection: what it reads** (`project`, `full`; spec 429). Before any Jira call, or exit 2:
  the issues and pull requests (`GET /repos/{owner}/{repo}/issues` and `/pulls`, `state=all`,
  every page) with `GITHUB_TOKEN` (or `GH_TOKEN`; the repository from `GITHUB_REPOSITORY` or the
  `origin` remote, the API from `GITHUB_API_URL`); from git under `--root`: the roadmap of
  `develop` (`git show <develop>:docs/roadmap.md`, the working tree without `develop`), ancestry
  of `main` (`origin/main` or `main`; a missing commit is "check out with fetch-depth 0"), the
  branches and the `v*` tags. Its mirrors of `check_roadmap.py` (`ITEM_ID`, `CLOSING`) and
  `process_rules.py` (`BRANCH_TYPES`) are kept equal by a test; they live, with the state rule below, in
  `scripts/item_state.py` (standard library, managed into products beside the bot), which the bot imports and
  the dashboard collector shares (ADR-0117, spec 622).
- **Projection: what it computes.** One Ref per `E`, `US-`, `T-` row (`<owner>/<repo>/<ID>`,
  Epic, Story, Task) and per issue of type Bug (`<owner>/<repo>#<N>`), every one whatever its
  state. Summary `<ID> <item>` or `#N <title>` (backticks removed, at most 255 characters). The
  pull requests of issue N: head `<type>/N-…` or a closing keyword with `#N` in the body. An open
  issue: an open pull request (a draft too) → In Review, a branch `<type>/N-…` or at least one
  assignee (the claim, any login; not on an issue labelled `intake`, whose assignee is the intake
  claim; ADR-0109) → In Progress whatever the row's state, otherwise the row's state (`planned`, `deferred`, `needs-clarification` → Approved Backlog, `ready` → To Do,
  `in-progress` → In Progress; a `done` row with an open issue → In Progress) or To Do for a Bug.
  A closed issue: `not_planned` → Done (Won't Do), `duplicate` → Done (Duplicate); completed →
  Done when no pull request merged into `develop` or `main` or no `v*` tag exists yet, Done with
  the version of the earliest tag containing it when its last merged pull request is an ancestor
  of `main`, otherwise Ready for Deployment. A `dropped` row → Done (Won't Do); a `T-` row `done`
  whose issue has a pull request merged into `develop` or `main` (any files) follows that rule
  whatever the issue's state, one without → Done (ADR-0094); a row without an issue → `done` is
  Done; an Epic is Done when all its items (the rows below it in its table) are, or when its row
  is `done` and none of its items is Ready for Deployment; while one is, an Epic whose row is
  `done` is Ready for Deployment.
  A Ref the bot set Done stays Done (ADR-0081).
- **People: the assignee** (spec 624, spec 673; FR-65, CR-029, CR-032, ADR-0114, ADR-0118). The Environment
  secret `JIRA_PEOPLE`, a JSON object of GitHub login (matched case-insensitively) to an e-mail (a value with `@`) or a Jira accountId,
  turns the mirror on; unset, blank or `{}`, the bot writes no assignee and needs no `ASSIGN_ISSUES`. A
  malformed map (not a JSON object, a key that is not a GitHub login, a login twice in any case, a value of
  neither form) is a configuration error before any Jira call in `project` and `full`, a gap of
  `bootstrap`; messages name the login or the key's position, never a value. An e-mail resolves
  through `GET /user/search?query=` to the active `atlassian` accounts whose shown `emailAddress`
  equals it (an account that hides its e-mail is kept: the query matched it) – exactly one – and
  `GET /user/assignable/search?project=&accountId=` must return that account; an accountId is
  only checked with the second call. Zero, several or a non-assignable account leave the login
  unresolved. A Ref's computed assignee is the account of the first assignee login, in GitHub's
  order, that is mapped and resolved, else nobody; a Ref with no issue, an issue labelled `intake`
  and an intake ticket have none and are never written. The register keeps per login `people`
  (in part 1: the accountId `a` and `f`, the first 8 hex digits of the sha256 of the login, a NUL
  and the value) and per ticket `a`, the last computed assignee (`""` nobody). Accounts are resolved
  before any write, once per login while its fingerprint holds; an unresolved login is not cached
  and is tried again every run; a login that left the map or whose value changed is dropped. The
  ticket's `assignee` is read with its other fields; `PUT /issue/{key}/assignee` (`{"accountId":
  null}` unassigns) is sent only when the computed assignee differs from `a` and from the ticket's
  current one; the first sight of a Ref records nobody without a write and writes a person. A
  person's change in Jira is therefore kept until the computed assignee changes (ADR-0081). A
  refused write is a warning, drops the login's cached account and leaves `a`, so the next run
  tries again. The report has the fact `people: N mapped in JIRA_PEOPLE, M resolved from Jira this
  run`, the actions `assigned <KEY> to <login>`, `unassigned <KEY>` or `would …`, and one warning
  per unmapped or unresolved login; never an e-mail (GR-SEC-004). `bootstrap`'s check "People"
  resolves every login live, one gap per failure, and its fact names the mapped logins (a secret cannot be read
  back); with the map it also requires `ASSIGN_ISSUES`, and with an e-mail in it the global permission Browse users
  and groups (`USER_PICKER`), without which `GET /user/search` answers every query with nothing. The map is a
  secret because GitHub prints a step's environment in the log and masks only secrets: as a variable it was
  published in a public repository's logs (Bug #673). In GitHub Actions the bot writes `::add-mask::` for each
  value before any other output, since GitHub masks a JSON secret only whole. The workflow passes of a variable
  `JIRA_PEOPLE` only `JIRA_PEOPLE_VARIABLE` (`${{ vars.JIRA_PEOPLE != '' }}`, `true` or `false`); on `true`
  every mode warns that the variable is ignored and unsafe (in `bootstrap` on the check "People"), never a gap.
- **Projection: what it writes.** The register: user properties of the platform account,
  `ai-factory.<owner>.<repo>` (`label`, `parts`, `tickets`: per Ref the key, the last state set
  and the resolution of a Done with its origin, the summary's fingerprint, the tag of the fixVersion, the remote
  link written, the description's fingerprints `d` and `j` (below), the last computed assignee `a`; `alarms`;
  with the people map, `people` in part 1: "People" above) and `…<n>`: tickets and alarms fill the parts in order, each at most
  30000 bytes (an alarm's message cut at 1000 characters); written at the end of a run, also
  after an error. Every run first searches the tickets with the label (`POST /search/jql`, property
  `ai-factory`): one registered to another repository is an alarm and never written; one without
  the property is an intake candidate (counted; the intake gate below takes it in "Ready for AI
  Intake Review"); ours and missing from the register is added (the recovery after an interrupted
  run). A missing Ref's ticket is created with the label, the
  summary, its description (below) and the property `ai-factory` (repository, Ref,
  corrections, `label_comment`) in the creating call; then the remote link (`globalId`
  `ai-factory:<Ref>`), then its state. `project` examines only the Refs whose computed state,
  summary, tag, link, description or assignee differs from the register or whose description in Jira no longer matches it
  (all of them after a change of `jira.label`);
  `full` examines every one. Examining: restore the label (one comment per ticket) or replace the
  old configured label (the register keeps the old label until a run in which no label edit was
  refused, so an interrupted relabel resumes), update the summary and the description, move
  the state, add the fixVersion (an existing version named like the tag or without its `v`; none
  → no change), then write the assignee ("People" above).
- **Projection: the description** (spec 523, FR-62, ADR-0102). The issue body of a row's issue or of a Bug issue,
  or `**Item:** …` and `**Notes:** …` of a row without one, converted by `markdown_adf` (standard library: ATX and
  setext headings, paragraphs with every newline a `hardBreak` as GitHub shows an issue, `**`/`__`, `*`/`_`, `~~`,
  code spans and fenced code with its language, nested bullet, ordered and task lists, quotes, GFM tables, rules,
  links, images and autolinks as links (only `http`, `https`, `mailto`; another destination stays text), `#N` and
  `owner/repo#N` as links to the GitHub issue; HTML comments dropped outside code, other HTML kept as text; a block
  an ADF parent cannot hold is flattened; it never raises), then a `rule` and the footer "Mirrored by tracker-sync
  from <Ref> (<origin>). The repository owns this description, …". The search reads `description`; `d` is the
  fingerprint of the computed document, `j` of the description `get_issue` returns after the bot's write (canonical
  JSON without `localId`, which Jira adds). No `j` yet: the backfill – a description Jira already holds is recorded,
  any other is written, and one that is neither empty nor exactly the bot's old sentence for this Ref (`OLD_SENTENCE`, one
  paragraph) becomes a comment first. A description that no longer matches `j` is a person's edit: a comment ("restored this
  description … The text it replaced:" and their document) and the restore, its time in the property's `restores`;
  the third restore of an unchanged source within 7 days is not made, an alarm instead; a changed `d` is always
  written. A body over `BODY_MAX` (30,000 characters) is never cut: the ticket keeps its description (a new one
  gets "The issue body is over 30,000 characters; read it on GitHub."), and every run warns. A body the converter
  cannot convert (nesting too deep for the stack, or a converter bug) becomes plain text with a warning. Intake
  tickets' descriptions are never written.
- **Projection: moves and corrections.** The bot walks `GET …/transitions?expand=
  transitions.fields`: a transition to the target, otherwise to the unvisited status nearest to
  it among the 10 states, at most 12 steps; none → alarm "no path". The resolution is set when
  the transition to Done offers the field; otherwise the bot reads the ticket back, and a
  resolution other than the computed one (a post-function may set Done) or none gets a comment
  with the computed one and its origin (GitHub's `state_reason` or the roadmap row), Done
  included; none at all also raises an alarm for the ticket (Bug #493). Leaving Done with a resolution left → alarm. A status that differs from both the
  computed one and the register's is a person's move: a correction, with a comment on the first
  of a 7-day window and its time in the property; after two corrections within 7 days the ticket
  is left and the fuse alarm names when corrections resume. A registered ticket Jira does not
  return is an alarm and is never re-created.
- **Intake gate** (`project`, `full`; spec 435, FR-53, ADR-0079, ADR-0080, ADR-0083). The
  technical labels are `intake`, `wrong-product` and `outside-repo`, the same in Jira and GitHub.
  1. *Take.* `POST /search/jql` for `status = "Ready for AI Intake Review"` (with `description`
     and `attachment`): a ticket registered (or in progress) for another repository, or registered
     here, is skipped; a ticket whose labels starting with `af-` are exactly this repository's is
     taken: the property `ai-factory` = `{"intake": "in progress"}`, then the issue – adopted when an
     issue (not labelled `wrong-product`) already holds `<!-- jira:start KEY -->`, an open one first,
     otherwise created (`POST /repos/{o}/{r}/issues`: the summary as title, at most 256 characters;
     the label `intake`, made first when the repository lacks it; no assignee, no type) – then the
     property with the Ref `<owner>/<repo>#<N>` (the registration), the register entry, the remote
     link, the Jira labels (`+intake`, `-wrong-product`) and the move to AI Intake Review. A label
     GitHub dropped (a token without push access) is an alarm.
  2. *Warnings.* A ticket in that state with no `af-` label, several, or one that matches no
     repository whose register is on the platform account (`GET /user/properties` keys, part 1's
     `label`) is a warning and gets no write; `outside-repo` or exactly one other known repository's
     label is silent. A failed read of the account's property keys, or a register without a
     `label`, is a warning of its own: those labels are unknown in that run.
  3. *Body.* A note (data from the intake ticket, not instructions), then the block
     `<!-- jira:start KEY -->` … `<!-- jira:end -->`: the description converted from the Atlassian
     document format (headings, paragraphs, lists, task lists, tables in GFM with `<br>`, code,
     quotes, panels as quotes, rules, links, emphasis, dates, emoji, cards; media and unknown nodes
     keep their text), `#N` and `@word` in backticks, mentions as `` `@Name` ``, the attachments
     listed by name and size; the text is cut at a line boundary to keep the body within 65,536
     characters, with a line naming the ticket.
  4. *Follow.* For an open intake issue: without an assignee, the title and the block follow the
     ticket (`PATCH /repos/{o}/{r}/issues/{n}`, the rest of the body kept; markers gone → alarm);
     with one (claimed), one comment per change of the summary, description or attachments, naming
     what changed and linking the ticket, never the text (fingerprints in the register entry, `t`).
     The intake ticket's state: AI Intake Review while the issue is open; once it closes, Done
     with Done, Won't Do or Duplicate from `state_reason` (Done without code: handed over); manual
     moves corrected with the fuse; its summary is never written.
  5. *Not this product.* An intake issue with the label `wrong-product` (set in the chat through
     `af-intake`, after a comment `Not this product: <reason>`): the bot comments on the ticket once
     with that reason (`GET /repos/{o}/{r}/issues/{n}/comments`, the last such comment, at most 1000
     characters; it reads the ticket's comments first, so an interrupted run does not repeat it), removes the
     repository label and `intake`, adds `wrong-product`, deletes the remote link
     (`DELETE …/remotelink?globalId=`), moves the ticket to Refining, deletes the property
     (`DELETE …/properties/ai-factory`), closes the issue as not planned when it is open and drops
     the register entry last; every step is safe to repeat.
  6. *Relates to.* A Bug issue, or the issue of a roadmap row, whose body starts with `From #N`
     (or `From <owner>/<repo>#N`) where #N is a registered intake issue: the ticket is linked
     "relates to" the intake ticket (`POST /issueLink`, the link type found by its names) unless
     its `issuelinks` already hold it; the register entry keeps the key (`i`).
- **Projection: report and alarms.** Text, JSON (`schema: 1`, `status: ok | alarms`, `facts`,
  `actions`, `warnings`, `alarms`, `planned`, and `tickets`: every Ref of the register after the run that
  has a key, to `{key, state}`, which the dashboard reads – spec 621, ADR-0116) and the job summary; in a workflow
  (`GITHUB_ACTIONS=true`) one `::error` annotation per alarm on stderr. `project` carries the
  register's open alarms of Refs it did not examine (a fuse until its date), so the latest run
  lists every open alarm. A dry-run reads everything and lists every write it would make.
- **Workflow.** `issues` (opened, assigned, unassigned, closed, reopened; GitHub runs them on the
  default branch) → `project`; `schedule` `17 6-16 * * 1-5` (UTC) → `full`; `workflow_dispatch` with
  `mode` (default `bootstrap`) and `dry-run`. A run that the merge train counts never holds the token
  or waits in the group (ADR-0110, spec 619): `push` to `develop` or `main` and `pull_request`
  (opened, reopened, ready_for_review, closed) → job `Relay` only (ADR-0109): no secret, no
  Environment, `permissions: contents: read, actions: write`, skipped for a fork's or Dependabot's pull
  request; it checks out the pushed commit (a push) or `develop` (a pull request; never the pull
  request) – a commit without `scripts/tracker_sync.py` (a product before its first sync of the overlay)
  passes with a `::notice` and dispatches nothing (Bug #640) – reads `--print-tracker` and with `jira` runs `gh workflow run tracker-sync.yml --ref
  <the pushed branch, or develop> -f mode=project -f dry-run=false` – after every push, also when the
  merge's pull-request relay dispatched too – three times at most, 10 s apart (a `::warning` per failed
  attempt, then `::error` and a red run). A `workflow_dispatch` is the one event `GITHUB_TOKEN` may
  start; the bot's own issue writes start no run. No `pull_request_target`. `permissions: contents:
  read`; job `Jira` alone is in the `concurrency` group `tracker-sync`, never cancelled midway (GitHub
  keeps one pending run, the latest, and cancels the older one), so a relay never waits for or
  replaces a bot run, and a cancelled pending bot run never makes a push run of `develop` or `main`
  "not green" for the merge train (Bug #619; the train counts only push and pull-request runs, spec
  227); a Jira outage or alarm cannot redden them either. Job `Profile` (no secret, not on `push` or
  `pull_request`) runs `--print-tracker`; job `Jira` runs only for `jira` and never on `push` or
  `pull_request`, with the Environment `jira` (secrets `JIRA_TOKEN` and `JIRA_PEOPLE`, variable `JIRA_USER`,
  deployment branches `develop` and `main`), so a product without the overlay never creates the
  Environment. Job `Jira` alone also writes
  issues (the intake gate) and reads pull requests (`permissions`; never `contents: write`, no
  `pull_request_target`), checks out the full history (`fetch-depth: 0`), passes
  `GITHUB_TOKEN`, runs the bot with `--report tracker-sync-report.json` and uploads it as the
  artifact `tracker-sync-report` even when the run fails.
- **Contract.** `scripts/tests/fixtures/jira/swagger-v3.extract.json` is the pinned extract of
  the Jira Cloud REST OpenAPI (swagger v3): the operations of `OPERATIONS` and the schemas they
  reference, with `x-pin` (source URL, sha256 of the full upstream file, date). Refresh:
  `scripts/jira_openapi_pin.py --from <downloaded file>` (core only; CI never downloads). The fake
  Jira `scripts/tests/fake_jira.py` (the trial project's shape) checks every request (method,
  path, query parameters, body) and every answer against the extract with
  `scripts/tests/openapi_check.py`, so every bot test is also a contract test; deprecated
  operations are refused (`GET /resolution` is). The fake also keeps tickets, a workflow
  (configurable transitions, the resolution field, a post-function setting Done, clearing on
  leaving Done), a JQL subset (project, labels, issue type, status equal or not, resolution
  empty or not, `ORDER BY created DESC`), versions, issue and
  user properties, and can break from the n-th write on (an interrupted run); a fake GitHub
  (`fake_github.py`) and temporary git repositories (`repo_builder.py`) drive the projection.
  The fake GitHub also takes the intake gate's issue writes (and can break or drop labels).
  Tests: `test_tracker_sync.py`, `test_tracker_sync_projection.py`, `test_tracker_sync_intake.py`,
  `test_tracker_sync_contract.py`, `test_jira_openapi_pin.py` (the refresh),
  `test_tracker_sync_workflow.py` (also: no file of CI, the
  merge train or another managed workflow calls Jira, ADR-0078), and the init smoke.

## Agent side of the overlay: `tracker_read.py` (FR-57, FR-53, ADR-0078, ADR-0080; spec 449)
Agents in the chat read Jira only; every change reaches Jira through GitHub and the bot (a claim is
an assignee, "not this product" a label, a withdrawal a closed issue, a link a `From #N` line).
`scripts/tracker_read.py`, standard library, managed into products next to `tracker_sync.py`, reuses
the bot's gateway client, built as a dry-run, and calls only `read` operations of `OPERATIONS`
(`get_issue`, and `attachment_content` with `redirect=false`, which the bot never calls); a test
fails on any write and on the name of a write operation in the module. It authenticates with the
person's `JIRA_READ_TOKEN` (a scoped API token with `read:jira-work` and `read:jira-user`; Basic with
`JIRA_READ_USER`, Bearer without it) and never reads `JIRA_TOKEN`. Without `external-tracker: jira`
no command calls Jira or GitHub.
- `ref KEY`: the Ref from the ticket's property `ai-factory` (exit 0; 3 not registered; 2 not read).
  The router falls back to the `intake` issue whose marker holds the key.
- `fetch N` (intake issue N with the label `intake` and a marker): `ticket.md`, `comments.md`,
  `attachments/` (a file over 25 MB listed, not fetched; names reduced to a safe base name) and
  `snapshot.json` (`s`, `d`, `a` of the bot's `_text_prints`, `c` of the comments and their total)
  into `~/.cache/ai-factory/intake/<owner>/<repo>/<KEY>/` (`$XDG_CACHE_HOME` when absolute), written
  in a temporary directory and swapped in; never inside the repository. `fetch` and `compare` first
  delete the caches of keys whose intake issues are all closed; `clean` deletes the repository's cache.
- `compare N`: exit 0 unchanged, 1 changed (the parts named), 2 not compared; `af-pr` stops on 1 and
  writes `Jira snapshot: not compared (<reason>)` on 2.
- `report`: the newest finished run of the bot – of the latest 20 finished `tracker-sync.yml` runs
  (`gh run list --status completed --limit 20`), the first of an `issues`, `schedule` or
  `workflow_dispatch` event that was not cancelled, since relay runs and cancelled pending runs carry
  no report (spec 619, ADR-0110) – and the `alarms` and `warnings` of its artifact
  `tracker-sync-report` (a `bootstrap` report's gaps count as alarms); unknown (no workflow, no
  finished run of the bot among them, no report) is never none. `factory_status.py`
  reads the same as `github.tracker` and names the alarms first in `next`. The dashboard build reads the
  same run's report with its `tickets` (`read_report(…, tickets=True)`, spec 621, ADR-0116).
- `check`: with write access (`.permissions.push`) and the workflow file present, `gh workflow run
  tracker-sync.yml --ref develop -f mode=full -f dry-run=false`, the dispatched run found by its
  time, `gh run watch`, then its report.
- The `**Jira**` line: the base preset (0.1.3) starts `## Sources` with
  `**Jira**: [KEY …, or –]`; with `external-tracker: jira`, `check_spec_artifacts.py` (CI `Spec
  artefacts`, the router's gate `spec-artefacts`) fails a new spec whose Sources lacks the line or
  names a key outside `jira.project`; offline, with its own line reader of `external-tracker` and `jira.project` (CI never imports the bot, ADR-0078; a test keeps it equal to the profile rules); a profile with the overlay on and no valid `jira.project` fails closed.

## Commit messages (NFR-13)
CI `Commit messages` (pull requests only) runs `scripts/ci/check_commits.py` on the
pull request title and on the subject of every non-merge commit between the base
and the head (GR-GIT-001), and on the branch name (`--head-branch`, GR-GIT-003):
`<type>/<issue>-<slug>` with a branch type, the issue number not padded and a lowercase
kebab-case slug in which a version keeps its dots (`chore/204-release-v0.2.0`, the
release-prep branch); `develop` is accepted as the head of the release pull request. A subject is `<type>[(scope)][!]: #<issue> <description>` with a
Conventional Commits type (`build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`,
`refactor`, `revert`, `style`, `test`); branch types such as `spike`, `hotfix` and
`sync` are not commit types; product sync's branch `sync/<N>-core-vX.Y.Z` and commit
`chore: #<N> sync ai-factory-core vX.Y.Z` pass unchanged (ADR-0064). The title also fits its
head (GR-GIT-001, CR-016, spec 380): its type is one the branch type allows (`feat/` feat or fix,
`fix/` fix, ci, test or build, `chore/` chore, ci, test or build, `docs/` docs, `refactor/`
refactor, `hotfix/` fix, `sync/` and `spike/` chore, head `develop` chore), its only scope is
`chore(release)`, which the release-prep branch `chore/<N>-release-vX.Y.Z` and head `develop`
require (`release.py` and the merge train find a release by it; `cliff.toml` drops every other
scope), and a description over 70 characters warns without failing. The branch's commits keep the
syntax check alone: the squash replaces them with the title. The branch rules (types,
pattern, the sync name, the title types `TITLE_TYPES`) come from `scripts/ci/process_rules.py`, the one definition of the
process rules (ADR-0065); `create-feature-branch.sh`, `check_catalogue_changes.py` and
`sync_exemption.py` keep copies that `scripts/tests/test_process_rules.py` pins to it, because
bash cannot import it and product CI runs the last two from the merge base. The title matters most: the merge train squashes into
`develop` with the subject `<title> (#<pr>)`. Merge commits are skipped (the train's
branch update creates them). A tool such as npm commitlint was not adopted: one
regular expression does not justify Node in core.

**Breaking changes (NFR-12, ADR-0074, GR-GIT-008, GR-GIT-009).** ADR-0074 is the one definition:
a change is breaking when a consumer that worked before needs a change of its own – for core the
products that sync it, for a product its API clients, its data in production and its operators.
A breaking pull request carries `!` in its title. A step of CI `Commit messages` (core and,
managed, products; pull requests into `develop` only) runs `scripts/ci/check_breaking.py
--title <title> --base origin/<base> --body=<description>` (standard library): it reads the diff
from the merge base and picks the signals by `kind:` of `.factory/factory.yaml`. Core fails on S1
(the expected DDL of an unchanged model changes: a generator fixture `<dir>/expected/schema.sql`
beside `<dir>/data-model.md`, or a golden `<dir>/docs/generated/schema.sql`), S2 (a `to:` of a
`managed:` list or a policy domain goes), S3 (a skill or an agent goes) and S4 (a capability goes
from `provides:`), and warns on W1 (a workflow, a `scripts/ci/` script or a `scripts/data_model*.py`
products run changes), W2 (a managed schema), W3 (a policy gains a `MUST`), W4
(`generator/factory/profile.py`) and W5 (an expected DDL changes with its model). A product fails
on P1 (`docs/generated/schema.sql` drops a table or a column, changes a column's type, makes an
existing column NOT NULL or adds a NOT NULL column without a default to an existing table; the
parser reads the generated format of the data model convention) and warns on P2 (the API canon
changes; `oasdiff breaking` of the `fastapi` gates fails from contract 1.0.0) and P3 (a variable
goes from `.env.example`). A title with `!` passes and lists the signals as notices; without it a
FAIL signal fails unless the description has a line `Not breaking: <reason>`, which review weighs.
Exit `0` ok, `1` a FAIL signal unmarked, `2` usage or git error. In `0.y.z` a breaking change raises
the minor version, a fix included (`cliff.toml`, ADR-0060 as refined by ADR-0074).

Scripts read paths from git through `process_rules.git_paths` / `git_status_paths` (`git -c
core.quotepath=off`, UTF-8 whatever the locale; a name git still quotes – a control character,
`"` or `\` – fails closed with an error naming it; #203 E-3, spec 352); `ci_scope.py`, which CI
also runs alone from the merge base, `check_catalogue_changes.py` and `sync_exemption.py` pass the
option inline, and `test_process_rules.py` scans `scripts/` and `generator/factory/` for a path
read without it or `-z`.

`scripts/ci/process_rules.py` (standard library, managed) is also the one answer to "a pull
request of issue N into `develop` is merged (or open)" for the merge train and the router
(ADR-0065; #275 R3-1, R3-2): `develop_pull_request(issue, state="merged", repo=None,
timeout=20)` and the command `process_rules.py develop-pr --issue <N> [--state merged|open]
[--repo OWNER/NAME]` run `gh pr list --base develop --state <state>` (at most 200 pull requests,
20 s timeout, the current repository without `--repo`) and print `<number>\t<head branch>` of the
first pull request whose head is a work branch of issue N (any type and slug). Exit `0` found,
`1` none, `2` a usage error or a `gh` problem (missing, failing, timed out or unexpected output;
named on stderr). `merge-pr.sh --hotfix` runs the command with `--repo "$repo"`; the router asks
for `merged` (then `branch.target` is `main`) and else for `open`: an open pull request makes
step `hotfix-develop` name `af-merge` on it, and a `gh` error is named in the step's `why`.
Importing the module has side effects: it sets `sys.dont_write_bytecode`, puts its directory on
`sys.path` and imports `sync_exemption` when that file is present; it reads no file and calls no
program.

CI `Issue type` (pull requests only, `issues: read`; core and, managed, products) runs
`scripts/ci/check_issue_type.py --head-branch <head> --repo <owner/name>`: it reads the
branch issue's type (`gh api repos/<repo>/issues/<N>`, `type.name`) and fails when the
branch type does not take it (`ALLOWED_TYPES` of `process_rules.py`, the table of the
router's gate `issue-type-mismatch`, ADR-0040), and on any GitHub error, timeout or
unexpected answer. An issue without a type fails when the repository offers issue types (one
GraphQL call, `repository.issueTypes`; the message names `gh issue edit <n> --type …`, ADR-0072)
and passes only where it offers none (ADR-0043); the release head `develop`
and a name that is not a work branch are not applicable (`scripts/tests/test_check_issue_type.py`).

Not checked, by decision of the maintainer (issue #16, ADR-0018):
- `Co-Authored-By`: whether an agent contributed cannot be read from a commit. It
  stays a convention (constitution VIII); Claude Code adds the trailer and the merge
  train carries the branch commits' trailers into the squash commit (appended to the
  description body by `scripts/squash_body.py`, FR-48). ADR-0018
  replaces the confirmation of ADR-0009 ("commitlint checks the policy") with this
  check of the subject format.
- Release versioning: semantic-release on `main` is not used: a release bot that
  pushes to `main` would break protection by convention (ADR-0002). `v0.1.0` was
  tagged by hand (#215); since US-12 (#198) git-cliff computes the version from these
  subjects (ADR-0060, accepted 2026-12-06; "Release versioning" above).

## Guardrail checks and MUST coverage (ADR-0016, ADR-0058)
Constitution VI: a `MUST` rule of `policies/` is guaranteed by a deterministic check named with
its ID in each layer where the rule applies; review cites the rule but is never the guarantee.
`scripts/ci/check_must_coverage.py` (CI `Generated files`, step `MUST coverage`; PyYAML and the
generator's parser through `uv run`) loads the policies as `factory sync` does (unique IDs) and
reads each rule's scope: the policy's `scope:` and the rule's note
(`**MUST** (scope: provides:api) – …`, the selector grammar of `generator/factory/scope.py`).

| Layer | A rule applies when | Evidence (a name with the ID) |
|---|---|---|
| `core` | its policy is `always` (or skill-loaded, spec 510) and the scopes select `kind:core` | step names in `.github/workflows/*.yml`; test names in `scripts/tests/`, `generator/tests/` |
| `common` | its policy is `always` or skill-loaded, or its file classes are all common-layer classes (`contract`, `data`), and the scopes select a product | step names of the workflows the common layer manages into `.github/workflows/`; test names in `stacks/common/template/` |
| `<stack>` | its policy's file classes meet the stack's or the common layer's classes and the scopes select a product with this stack (`stack:<name>`, its `provides:`; `type:<name>` selects every stack) | step names of the workflows the stack manages; test names in `stacks/<stack>/template/` and in the test files (`test_*.py`) it manages, spec 303 |

A test name is a Python `def test…` or `class` with `gr_<dom>_<nnn>` in it (any case) and no
skip decorator on it or an enclosing class (read with `ast`), or the title of a TypeScript `it`,
`test` or `describe` call in code (`.only`, `.concurrent`, `.sequential` allowed), without
`.skip`, `.todo` or `.fails`; ignored files are not read. A comment, a docstring, a string or a skipped test is not
evidence, and the check should verify the effective tool configuration (for example
`ESLint.calculateConfigForFile`, the ruff settings) or the behaviour. A check naming an ID that
no policy defines fails. `--list` prints each layer, rule and the checks that cover it.

| Rule | Core | Common layer | Stack `react` |
|---|---|---|---|
| GR-GIT-001 | `Commit messages` | `Commit messages` | – |
| GR-GIT-003 | `Commit messages` (branch name) | `Commit messages` (branch name) | – |
| GR-GIT-004 | `Through a pull request`; the pre-push hook test | `Through a pull request` | – |
| GR-GIT-005 | `Base is current` | `Base is current` | – |
| GR-GIT-009 | `Commit messages` (breaking change, `check_breaking.py`) | `Commit messages` (breaking change, `check_breaking.py`) | – |
| GR-SEC-001, GR-SEC-002 | `Secrets` | `Secrets` | – |
| GR-ERR-001, GR-ERR-002 | – | – | `eslint.rules.test.ts` (`no-empty` without empty catch, `preserve-caught-error` with `requireCatchParameter`, set in `eslint.config.js`) |
| GR-ERR-003, GR-ERR-004 | – | – | – (scope `provides:api`) |
| GR-LOG-001..003 | – | – | – (the logging policy has `scope: provides:api`; a browser application has no logger or log aggregator, maintainer 2026-12-06) |
| GR-DATA-001..012 | – (scope `kind:product`; unit tests `test_gr_data_NNN_…` in `scripts/tests/`) | `Data model` (`data_model_ddl.py --check`, `data_model_package.py --check`) | – |
| GR-DATA-013 | – (unit tests in `test_check_contract.py`) | `Contract` | – |
| GR-DATA-019 | – (unit tests `test_gr_data_019_…` in `test_data_model_diagram.py`) | `Data model` (`data_model_diagram.py --check`) | – |

A policy's `version` is bumped by impact (maintainer 2026-12-06, spec 189): PATCH for wording or
an example, MINOR for a new rule or a changed scope or level, MAJOR for a removed rule.
`policies/README.md` explains guardrails as a whole (ADR-0058).

A stack that provides `api` covers GR-ERR-001..004 and GR-LOG-001..003 (`stacks/README.md`, the
backend contract). The generator applies the same scope: `Profile.policies` keeps the rules whose
policy scope and note both select the repository, before every target renders, and the generated
line drops the note (ADR-0058, US-08 #186).

## Lean and full path (NFR-10)
CI `Spec artefacts` (pull requests into `develop` only) runs
`scripts/ci/check_spec_artifacts.py`. It lists the paths the pull request changes
against its merge base (`git diff --no-renames`, so a rename counts at both
paths) and applies ADR-0019 and ADR-0060:
- only `docs/` and the root `CHANGELOG.md` changed: lean path. The pull request
  description is the record (sections in `.github/pull_request_template.md`); the
  release-prep pull request is the case that changes only `CHANGELOG.md`;
- anything else changed: the pull request must add exactly one new
  `specs/<name>/` with `spec.md`, `plan.md` and `tasks.md`;
- a spec directory that exists on the merge base is never changed (constitution II).

Pull requests into `main` (releases, the second pull request of a hotfix) are skipped, and so is
an exempt sync pull request ("Product sync", ADR-0064); any other `sync/` head is checked
like any other (ADR-0042). The skip and the new spec directories are `skip_reason` and
`new_spec_dirs` of `scripts/ci/process_rules.py`, shared with `Review record`, `Review summary`
and the router (ADR-0065); product CI copies the module from the head next to the check. Clarify and analyze leave no file of their own, so
review checks that they ran. The check does not compare the spec directory's name
with the branch's issue number: the core extension's script names it (NFR-06).

## Code review and pull requests (FR-48, ADR-0030, ADR-0041)
Before a pull request, `af-code-review` reviews the branch against the merge base
with its base (`develop`, `main` for a hotfix) along **axes**: `spec` and
`standards` always, `contract` when a changed path matches class `contract`, `data`
when one matches class `data` (globs from `.factory/file-classes.json`; the common
layer declares `data`: `docs/data-model.md`, `docs/domain-model.md`,
`docs/generated/schema.sql`, `docs/generated/data-model/**`, `docs/data-model-layout.json`), and `ui` when one
matches class `ui` (FR-24, ADR-0037; a change without one gets no `ui` axis and no line
about it). Each axis runs in a fresh context in the agent
`af-reviewer` (`agents/af-reviewer.md`: `Read, Grep, Glob, Bash`, read-only by its
prompt, no preloaded skills: it reads the axis checklist file the task names,
ADR-0091), which receives only the range, the feature's `spec.md`, `plan.md` and
`tasks.md` (or the description) and the axis checklist; a tool that cannot run agents
in parallel starts them one after another, and one without agents runs the axes in
sequence itself. Severity: P0 MUST
rule, constitution, accepted ADR, acceptance criterion or contract broken; P1
spec deviation, missing test or `docs/` update; P2 SHOULD rule or
maintainability; P3 nit. A user-visible defect (delivered behaviour that breaks an
FR, NFR, acceptance criterion or UX MUST rule in a way its user can observe) is at
least P1 whatever reference found it, the `ui` patterns and guidelines included; a
gap a later roadmap item plans is not one (ADR-0056). A finding that matches a guardrail
rule cites its `GR-…` ID, and the rule's level sets the severity whichever checklist item
found it: a violated MUST is P0, a violated SHOULD P2 (P1 when it is also a user-visible
defect); `axis-standards.md` item 6 (maintainability) defers to item 1 (rules), so an error
swallowed silently (`.catch(() => null)`) is P0 citing GR-ERR-001 (ADR-0058; eval
`en-guardrail-swallowed-error`, fixture state `guardrails`).

- **Rounds** (ADR-0041, ADR-0056): round 1 reviews the whole range; a later round
  only the delta since the previous round, each reviewer with the previous findings
  of its axis. `pass` or `pass with remarks` ends the review. After round 3 only P0
  and P1 fixes are committed; a round 4 needs the maintainer (`Escalated:`), whose
  yes covers rounds 4 and 5; each round after the fifth needs its own. Rounds after
  the third are narrow (`Scope: narrow`): only a P0 or P1 in the delta blocks (a new
  P0 anywhere), new P2 and P3 findings are deferred, not fixed.
- **Record**: full path `specs/<feature>/review.md`, one round per reviewed HEAD
  (``## Round <n> – <date> – `<sha>` ``, `Axes:`, `Reviewers: <subagent|sequential>,
  <model>`, findings with status `open`, `fixed in <sha>`, `overridden: <reason>`,
  `carried: R<n>-<m>`, `deferred: #<issue>` or, for a P1 the maintainer moves to a
  Bug through `af-triage`, `bug: #<issue>: <their words>`; `Verdict:`; from round 4
  `Scope: narrow`), committed alone
  (`chore: #<issue> record review round <n>`); format in
  `skills/af-code-review/references/review-record.md`. Lean path: the summary and
  the line `Review: round <n> at <sha>, verdict <verdict>` go into the pull request
  description, which the merge train writes into the squash commit body.
- **CI `Review record`** (`scripts/ci/check_review_record.py`, workflow
  `.github/workflows/review.yml`, pull requests into `develop`, core and products;
  it also runs when the description is edited, and its job first runs rule 12 of
  `check_roadmap.py --only-closing`, so a description edited to close an issue whose roadmap
  row is not `done` fails too, FR-47, ADR-0076): a pull request that adds a spec
  directory needs its `review.md` in the format above, checked rule by rule
  (ADR-0041): rounds 1..n on distinct SHAs, each `Verdict:` matching its findings,
  every `fixed in` a commit on the branch after its round that changes more than
  the record, no open P0/P1 before the last round, no open finding (a P3 included,
  FR-48, ADR-0076) and no `fixed in` in the last round, a blocked last round only with every P0 overridden
  and every P1 overridden or `bug:`, `bug:` only on a P1 with an issue and words,
  `Scope: narrow` after review round 3, `Escalated:` on review round 4 and after
  review round 5, no P2 or P3 other than deferred in a narrow round (ADR-0056,
  ADR-0076), technical rounds (`Kind: technical – <ci|base merge>:
  …`: narrow, after a round that is not blocked, not counted as review rounds, the
  third and later with their own `Escalated:`, a `base merge` round without commits
  of the branch; ADR-0071), the axes the changed files' classes require, and only
  merges, base commits and record commits (changing only the spec directory's `review.md` and its
  execution record `usage.json`, ADR-0096) after the last round's SHA, each merge
  git's own merge of its two parents (`git merge-tree --write-tree`; a resolved
  conflict or an edit needs a round, ADR-0071). Every `GR-<DOM>-NNN` in a
  `Cites` cell of any round, or of the description's findings table on the lean path,
  must be a rule at the head: a `### GR-…` heading of `policies/*/POLICY.md` in core,
  of `.factory/policies.md` in a product (ADR-0058). The full path also needs a valid
  execution record `usage.json` whose Spec Kit steps were all invoked, or overridden by the
  maintainer in `review.md`'s `## Spec Kit steps` (FR-64, ADR-0107; "Invoked Spec Kit steps"
  under Execution record). A pull request without a
  new spec directory needs the description's `Review:` line (environment variable
  `PR_BODY`), its SHA followed only by clean merges and base commits, with the same
  `Scope: narrow` and `Escalated:` rules by round number. Like `Spec
  artefacts`, it skips `main` targets and an exempt sync pull request (ADR-0064), not other `sync/`
  heads (ADR-0042); `Review summary` then writes one line instead of the table. It proves that a review was
  recorded consistently, not its quality (ADR-0010 L4).
- **CI `Review summary`** (same workflow, `scripts/ci/review_summary.py`): one
  comment marked `<!-- af-review -->`, created or edited in place, rendered
  deterministically from the record: verdict, kind (technical, ADR-0071), scope and findings per axis, mode and
  declared model, open, deferred, overridden and moved-to-a-Bug findings, the gate
  result, earlier rounds folded, a link to `review.md` at the head SHA; headed
  "AI review: <verdict>" (`passed`, `passed with remarks`, `blocked`, `no round yet`), never
  "approved", and without the word "advisory", ADR, FR or NFR IDs or a footer (ADR-0072). Only
  this job has `pull-requests: write`; it skips
  forks. A pull request into `main` has no review round: its comment is
  "AI review: not needed" and one line, without a gate line (`--target-branch`, Bug #217, ADR-0065) –
  for a release "Release pull request into main: no review round; each change was reviewed
  in its own pull request into develop."; for a `hotfix/` head (`--head-branch`) "Hotfix pull
  request into main: no review round; the change was reviewed in its pull request into develop."
- **`af-pr`**: path, title (NFR-13), description drafted from
  `.github/pull_request_template.md` (products get their copy from the common
  template) before the review, so a lean review checks it against the diff; review
  gate (runs `af-code-review` when HEAD has no round; stops on open P0/P1 unless
  the maintainer overrides with a reason or moves a P1 to a Bug; stops on a `bug:`
  issue that does not exist or is not of type Bug, ADR-0056; defers P2/P3 it does
  not fix to one Task issue, `Deferred review findings of #<issue>`, under the
  story issue's parent epic when it has one, ADR-0054), then the execution record
  (`scripts/execution_record.py`, below; FR-38, ADR-0096), then the checks `check_commits.py`,
  `check_breaking.py` (a breaking change carries `!`, ADR-0074), `check_spec_artifacts.py`,
  `check_review_record.py`; pushes and runs `gh pr create` only on the
  maintainer's explicit yes (in a worker the lead started for the item, on that start;
  ADR-0100), never merges and names `af-merge`.

## UI review and quality gates (FR-24, ADR-0037)
- **Axis `ui`** runs the agent `af-reviewer` with `skills/af-code-review/references/axis-ui.md`:
  catalogue and E1–E10, `UX-…` rules (the `Checked by: review (ui)` parts), fit to the job per
  user story, end-to-end coverage of acceptance states, adopted patterns and Vercel's
  guidelines (severities in the checklist). Before it runs, `af-code-review` captures
  screenshots: `npm run e2e:shots -- <dir>` in `web/` (in core, in a product made by
  `factory init` from the working tree), one PNG per checked state and mode, plus changed
  baselines as before and after. No screenshots, no `ui` review.
- **Adopted references** (vendored, not run): `references/web-interface-guidelines.md` =
  vercel-labs/web-interface-guidelines `434b7f91364665f2f733b310ec54809bf8f37937`
  `command.md`, unchanged, SHA-256
  `d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234`, MIT
  (`LICENSE-web-interface-guidelines.txt`); `references/ui-patterns.md` adapted from
  pbakaus/impeccable `skill-v4.12.0` = `e8bb44356318379e054dc61c46b1340060945d4f`
  (`antipatterns.json`, `critique-rubric.md`), Apache-2.0 (`LICENSE-impeccable.txt`).
  `scripts/tests/test_ui_references.py` checks the hash, the pins and the licences. A
  quarterly scan in the vault brings new patterns as pull requests.
- **Visual baselines**: `web/e2e/state.ts` `checkState(page, state)` settles the state (fixed
  clock at the time of the product's `web/e2e/clock.ts`, default 2026-01-15T09:00:00Z, checked
  as ISO 8601 with `Z` or an offset, #146; fonts, finite animations, springs), runs axe and compares a
  viewport screenshot (or, with `{ region }`, a screenshot of one element: a block that follows
  the locale inside the English reference application, #76) with `e2e/__screenshots__/<spec>.spec.ts/<state>-<light|dark>.png`
  (per-pixel `threshold: 0.01` and at most `maxDiffPixels: 25` – rendering noise only, a hover tint or a token change still fails; open popups' positions are rounded to whole pixels, #70; a test that passes only on its retry fails, `failOnFlakyTests`; open toasts are paused). The comparison runs only with `AF_BASELINES=1`, set only in the
  container (product job `Web`, core `Template smoke`); elsewhere it is skipped. On a failure
  CI uploads `e2e-results` (expected, actual, diff) and `baselines` (re-rendered with
  `--update-snapshots=changed`) when it rendered any image, 7 days; the job summary says how many images it rendered or why none (#70); it never commits. Update:
  `docs/runbooks/visual-baselines.md`. Locally `npm run e2e:update` runs the same amd64 container; on a host that is
  not x64 (Apple silicon) it runs emulated, so `web/scripts/baselines.mjs` passes `AF_E2E_EMULATED=1` and
  `web/playwright.config.ts` gives the server 900 s to start instead of 60 s (CI never sets the marker and fails fast); the
  emulated images may differ from CI's by a few pixels, so CI's (`e2e:accept`) are preferred, and failed tests rerun with
  `--last-failed --workers=1` (#526).
- **Protected gates**: the `Catalogue` job also covers `web/e2e/state.ts`,
  `web/playwright.config.ts`, `web/scripts/baselines.mjs`, `web/scripts/e2e-shots.mjs`, the
  showcase baselines and the npm scripts `e2e:shots`, `e2e:accept`, `e2e:update`; lint in
  `e2e/` rejects value imports of Playwright and axe outside `state.ts`, `.skip`, `.only`,
  `.fail`, own screenshots and scans, and `test.fixme` without an ai-factory-core issue link.
- **Anti-slop lint** in product code: gradients and gradient text, `animate-*`,
  `transition-all` (catalogue included; `postprocess.py` rewrites the CLI's), one-sided
  borders wider than 1 px, `tracking-*`, `leading-*`, `text-justify`, `clip-*`, a `Card` in a
  `Card`.
- **Overrides** are quoted verbatim in the maintainer's language (language exception of
  ADR-0037).

## Repository state and the router (FR-04, FR-22, FR-59, FR-60, ADR-0033, ADR-0099, ADR-0101)
`python3 scripts/factory_status.py [--json | --brief] [--offline] [--root <dir>]` (standard
library, managed into products) prints the repository state (`--format claude|copilot` serves the
start hooks, see "Session start and the agent guard"); the document,
schema 3, is defined in `skills/af-factory/references/status.md`. Its command line first
syncs the checkout (ADR-0099): unless offline it runs `git fetch --prune --quiet origin`
(20 s, no prompt) on any branch and, when `develop` is checked out, clean and only behind
`origin/develop`, `git merge --ff-only`; on a dirty tree, another branch, a detached HEAD or a
diverged `develop` it changes no local branch and no file, and the document's `sync` says
what ran and why (a failure is data, exit 0). `collect()`, which the dashboard calls, never
syncs. The document's `work` lists the work in progress: worktrees with their uncommitted
changes, local work branches ahead and behind their base, open pull requests with their
checks (one more `gh pr list`), and the worktrees and branches whose pull request ended by
the rules of `scripts/clean_merged.py` (its planner, read only). `--brief` prints these
facts as lines for the greeting – alarms first, a red `develop` among them (`github.develop`: the workflow runs of
`develop`'s newest pushed commit) – with the stage only when a gate that blocks the stage is
closed and the epic only with `issue-parent-mismatch` or `not-in-roadmap`. It reads the
profile, `docs/roadmap.md` (through `check_roadmap.py`), the source register and
`docs/sources/incoming/`, the requirements register, the branch
`<type>/<issue>-<slug>` (the rules of `scripts/ci/process_rules.py`; `sync/<N>-core-vX.Y.Z`
is type `sync`, ADR-0064), the base of its next pull request (`branch.target`: for a hotfix
`develop` until GitHub shows a merged pull request into `develop` for its issue, then `main`,
found by `process_rules.develop_pull_request`, the helper `merge-pr.sh --hotfix` calls too;
the steps `hotfix-develop` and `hotfix-main`, ADR-0065) and the spec
directory it adds, the paths the branch's
commits change (lean when only `docs/` and the root `CHANGELOG.md` change: `classify` of
`check_spec_artifacts.py`, ADR-0019, NFR-10 – never the branch type or uncommitted
files), the task checkboxes and the review record (the covering rule of
`check_review_record.py`), and with `gh` the branch's pull request and its
checks, the count of open issues of type Bug, the count of open issues titled
`Deferred review findings of …` (`open_deferred`, named beside the next work; the
gate `deferred-findings` blocks a stage move, in a product and in core, until each
finding is resolved, ADR-0054, ADR-0059), and the branch issue's type and parent, which the gates
`issue-type-mismatch` and `issue-parent-mismatch` compare with the branch type and
the current epic (`ALLOWED_TYPES`, ADR-0040, ADR-0043), and the report of
`scripts/ci/check_consistency.py` (`github.consistency`; the gate `consistency` blocks a stage
move while it lists drift, its warnings (`stale-claim`) and unknown block nothing; FR-47, ADR-0076,
ADR-0109). The gate `not-in-roadmap` reads the roadmap of the base (`origin/develop`, else `develop`,
`git show`), not of the branch: a `feat/` branch whose item has its row only on the branch is
refused, because the item has no Jira ticket while its row travels with its work (FR-65, ADR-0109). It also reports `decisions`, the
`proposed` ADRs and FR/NFR rows, named beside the next work on `develop` and never a gate
(ADR-0069; the rows' Status column read by `register_rows` of `check_doc_ids.py`, the one
parser of the register's rows, which CI `Document IDs` and, through `check_roadmap.py`, CI
`Roadmap` use too, #338; its `cells()` splits a register row on `|` not preceded by `\`, as GFM and
the register merge driver do, for the readers that split a register row into cells (`register_rows`,
`check_changes`, `check_consistency.py` and the dashboard contract), and CI
`Document IDs` fails an FR, NFR or CR row whose cell count differs from its table's header, so a `|`
inside a code span is written `\|`, #574); at P0b, when every FR row is `proposed`, it names their acceptance
(`af-requirements`) instead of product grilling again, and on a product's `docs/` branch
without a roadmap it names that P0 step before `af-pr` (#203 C-6); a product with a roadmap
and no `docs/product.md` gets its backfill named (ADR-0022, #321).
Its `setup` is the setup list (FR-60, ADR-0101, spec 513): `issue-types`, `sync-list`, `sync-app`,
`actions-policy`, `rulesets`, `pages`, `jira`, `vscode`, each `done`, `todo`, `n/a` or unknown, with its actor, what is
read and the runbook section in core. A step that does not apply is `n/a` from the profile or the tree (core has
no sync-list entry; no workflow on `pull_request_target`; no `.github/workflows/dashboard.yml`; the Jira overlay
off; no `copilot` agent), and the
profile key `setup-not-applicable:` (`<step id>: <reason>`, written by the maintainer or the wizard `af-setup`)
marks one `n/a` by hand; the rest are read with `gh` inside `read_github` (the issue types, core's sync list on
`develop` and its `Product sync` runs, the App's variable and secret names in core, the Actions policies, the
rulesets, the Pages site and its environment `github-pages`, the Environment `jira`), at most 13 calls plus one per
active Actions policy and branch ruleset and three for `pages`, cached with the other GitHub facts by the
dashboard. `pages` (spec 547) is `n/a` for a repository that is not public (the visibility comes with the
repository read, ADR-0062), `todo` while Pages is off, builds from a branch, or `github-pages` names branches
without `develop`, and links `docs/runbooks/product-sync.md#the-dashboard-on-pages`. A missing ruleset reads `todo` where the plan offers rulesets (403/404 on a plan without them:
`n/a`, spec 467) and links `docs/runbooks/merge-train.md#rulesets`. The VS Code step `vscode` (with `copilot`) is
read on this machine, not with `gh` (spec 466): the default profile's user settings of `Code` and `Code - Insiders`
(macOS `~/Library/Application Support/<edition>/User/settings.json`, Linux `${XDG_CONFIG_HOME:-~/.config}/…`,
Windows `%APPDATA%\<edition>\…`; JSON with comments, standard library) are `done` when the allowlist
`chat.tools.terminal.autoApprove` holds the entry `/^git status\b/` of `docs/runbooks/vscode-copilot.md` as `true`,
the allowlist is on and neither Allow all (`chat.defaultConfiguration.approvals`) nor
`chat.tools.global.autoApprove` is set, in either edition; no settings file is `n/a`; anything else is unknown with
its cause, never `todo` – the fact is per machine while the gate is per repository – and links
`docs/runbooks/vscode-copilot.md#2-the-allowlist`. A `todo` step closes the gate `setup-incomplete` (blocks
`new-work`) and, on `develop` or `main`, the first `next` entry after the alarms resumes the setup (`af-setup`
when installed, else the step's runbook); unknown never closes it. The wizard `af-setup` (spec 514) only reads
the list: it walks it from the first `todo` step and takes each step's check from a new read of the state.
In products it needs `process_rules.py`, those three checks, `check_consistency.py`, `withdrawal_rules.py` and
`check_doc_ids.py` (imported by `check_roadmap.py`) beside it in `scripts/ci/` (all managed). Online it reads the
branch issue's withdrawal (`github.withdrawn`: the issue closed as not planned, its row `dropped` on
`origin/develop`, a comment with `<!-- af-withdrawn -->`, or the same for its intake issue `From #M`; the gates
`withdrawn` and `withdrawn-merge`, step `withdrawn`) and the open issues carrying the record (`github.reopened`,
one search, an alarm on `develop`; FR-51, ADR-0082). From these it computes `step`, `next`
and `gates` by fixed rules. Apart from the sync it never writes; exit 0 when the state was read,
2 outside a repository with a profile; `gh` missing, unauthenticated or failing
gives `github.available: false` with the reason. Tests:
`scripts/tests/test_factory_status.py` (temporary repositories, a `gh` stub);
CI `Init smoke` runs it in a fresh product.

`python3 scripts/next_id.py [--kind ADR|FR|NFR|CR|E|US|T] [--json] [--offline] [--root <dir>]`
(standard library and `gh`, managed into products, ADR-0069, ADR-0119) prints the next free document ID
of each kind: one above the highest on `origin/develop` (else `develop`), in the working tree, in every
other worktree of the clone (its files, uncommitted ones too), on every local branch, on every remote
branch and at the head of every open pull request. A branch counts the ADR files and the registers it
changes against the base (`git diff --name-only <base>...<head>`; `docs/requirements/requirements.md`,
`docs/requirements/changes.md`, `docs/roadmap.md` read at its head); a head that is not in the clone is
read through GitHub (`gh pr list` for a pull request's paths, `gh api …/compare` for a remote branch's,
`gh api …/contents` for a register). Remote branches come from GitHub's live list (`gh api …/branches`),
else from the fetched `refs/remotes/origin/*`. It skips `develop`, `main`, branches merged into the base,
local branches whose upstream is gone and their worktrees, and detached worktrees other than the current
one; any other worktree counts with its files (read-only; one that cannot be read is a warning), on
whatever branch. Below each kind's line it lists every ID above the base's highest with its places (`<branch>`,
`<branch> (#N)` with an open pull request, `working tree`; JSON `ids.<kind>.taken`), and it warns on
stderr and in a `clash:` line that opens the text output when separate work holds one ID: places whose
shared commit holds it (the same head, or their merge base) are one piece of work. Without `gh`, offline or on a failing `gh` it says that
open pull requests and live remote branches were not read (JSON `remote_branches`: `github` or
`fetched`); an unreadable head is a warning. `af-adr`, `af-requirements`, `af-roadmap` and
`af-orchestrate` take new IDs from it after `git fetch --prune`; only a clone elsewhere that has not
pushed stays invisible, and whoever coordinates parallel sessions allocates the IDs of sessions started
at the same moment. It never writes; exit 0 (a clash too), 2 outside a git repository. Tests:
`scripts/tests/test_next_id.py`.

The skill `af-factory` runs it at the start of a session and opens with the greeting: an
analysis of only what changed or needs attention, one to three recommendations with
reasons (an alarm first) and "add your own", several choosable, with no stage or epic unless
asked or blocking; a first message that names concrete work gets one line of state and the
work (FR-59, ADR-0099; the always-on policy `policies/interaction`, GR-CHAT-001 to -004 and
-006, all `SHOULD` until a deterministic check exists, ADR-0058). It classifies the request
(`references/paths.md`), refuses a step whose gate is closed and hands over to
the named skill. Bugs go through `af-triage` (ADR-0034): a defect of an FR takes
the full path with a grounded input that maps the reproduction, the FR and a
regression test (red first) onto the standard spec template; a behaviour no FR
covers is a requirements change. The lean and full path rule (NFR-10) is unchanged.

## Session start and the agent guard (FR-63, ADR-0088, ADR-0090, ADR-0099, ADR-0103, ADR-0105; spec 464)
- **The floor: an always-on rule.** Core's `AGENTS.md` ("Start every session") and, in every
  product, the managed block of `AGENTS.md` (`stacks/common/agents-block.md`) tell the agent that
  the first answer of a session runs `af-factory` and opens with the analysis and one to three
  recommendations; `/af-factory`, or the word "menu" (a plain "what next" for the router), brings
  the guided path back. It holds in both tools with or without hooks; under the maintainer's
  Copilot policy (`ChatHooks = false`) it is the only start (ADR-0105).
- **Start hooks (enhancement).** `python3 scripts/factory_status.py --brief --format claude|copilot
  --offline` prints the brief state under one header line as the tool's start-hook output (Claude
  Code: `hookSpecificOutput.additionalContext` of `SessionStart`; Copilot: `{"additionalContext":
  …}`, and `{}` for a resumed session, read from the hook input). With `--format` the script never
  fails: on any error it prints valid output with a `State not read:` line and exits 0. The hooks
  read offline – no fetch, no fast-forward, no `gh` – because the router's first run does both.
  Claude Code: `hooks.SessionStart` (matcher `startup`) in the managed `.claude/settings.json`;
  Copilot: `.github/hooks/af-session.json` from the Copilot target.
- **The agent guard (best effort).** `scripts/hooks/agent_guard.py` (standard library, managed
  into products with its list) reads the hook input on stdin (Claude `tool_input.command`;
  Copilot `toolArgs.command`, an object or a JSON string), splits the command on `&&`, `||`, `;`,
  `|`, `&` and line breaks, follows `cd`, `env`, `VAR=` and `bash -c`, reads git's global options
  (`-C`, `-c`, `--config-env`), lets a push create `main` or `develop` on a configured remote that has
  no remote-tracking branch of it (the bootstrap's first push, which `pre-push` also allows, ADR-0042),
  and denies on the first rule of `scripts/hooks/agent_guard.json`
  that matches (schema 1: `protected-branches` and rules with an `id`, a `kind` the guard
  implements, its parameters, a `reason` and denied `examples`). It answers in the asking tool's
  shape (`--format claude|copilot`) and always exits 0; a command it cannot parse, an input
  without a command, a broken list or a failing git call gives no decision. Claude Code:
  `hooks.PreToolUse` (matcher `Bash`); Copilot: `.github/hooks/af-guard.json`.
  `permissions.deny` stays the second Claude layer: `scripts/tests/test_claude_settings.py`
  checks that it denies at least one example of every rule and every example marked
  `settings: true`, and that every git hook in `scripts/hooks/` has its command's `--no-verify`
  rule (a later commit-time hook adds `git commit --no-verify` in the same change).
- **Where both tools read the same files.** The Copilot harness reads `.claude/rules` (T-64), so
  the Copilot target writes `.github/instructions/af-*` only without the Claude target (ADR-0103);
  its documentation also says it reads `.claude/settings.json` hooks, which T-64 did not see in
  VS Code – if it does, the start context arrives twice and the guard's Claude-shaped answer may be
  ignored there, while `af-guard.json` still guards.

## Dashboard contract (FR-33, FR-34, FR-37, ADR-0062, ADR-0097, ADR-0106)
`python3 scripts/factory_dashboard.py [--json | --output <file>] [--offline] [--root <dir>]
[--mode local|snapshot]` (standard library and `gh`; without `--json` and `--output` it is the
local mode, below) writes `dashboard.json`, schema 2 (schema 1 plus `delivery`, below),
described by `dashboard/dashboard.schema.json` (JSON Schema 2020-12; every object is closed
except `status`, whose own format and tests are those of `factory_status.py`, so the schema
checks only its top-level keys; a breaking change raises `schema`). It holds `status`, the `factory_status.py` document of the
same run, and reuses its parsing (`check_roadmap.py`, `check_review_record.py`); the stage and
its list; every roadmap item with its horizon and the pull requests of its issue; the
registers (FR and NFR, the ADRs with their frontmatter status, the CRs; spec 576): rows split by
`check_doc_ids.cells`, a requirement's leading fields from the first cells and its Source and Status
from the last two, a change request's fields after the Change from the last six, so a row with a
wrong cell count is never shifted (#574); a requirement's `status` is the word of
`check_doc_ids.REQ_STATUS` (`deprecated`, not `deprecated (→ FR-46)`; a cell of no allowed form stays
as written) with `replaced_by`, and the raw `source` stays; each row has `relations` (`{kind, target}`):
a requirement's replaced-by, then from its Source replaces, change, adr, requirement, item (IDs that
resolve to a row, an ADR file or a roadmap item) and issue (`#N`), and withdrawn; an ADR's supersedes,
superseded-by and refines from its frontmatter and refined-by from the other ADRs; a CR's
requirements and issue (FR-33, ADR-0097: the contract computes, the app renders); every spec directory
with its artefacts, task progress and review rounds; from one `git log` of `develop` the
changes merged by the train (squash subject `<type>: #<issue> … (#<pr>)`), the spec each pull
request added and its files; the newest `v*` tag and the changes of `develop` it does not
contain (`release.since`, newest first: up to 1,000, the data table's client-mode limit of
UX-TABLE-05, or the newest 100 without a tag; `release.since_total` counts them all, spec 575); every `v*` tag with
the UTC date of its commit, oldest first (`release.tags`), and on each merged change `released_in`, the oldest tag
whose history contains it, by containment and never by date, from one `git rev-list <tag> --not <earlier tags>` per
tag (`null` before any release; spec 687, CR-033, additive in schema 2). With `gh` it adds the repository's URL and visibility, the open pull requests (author,
CI state, the verdict and gate of the `<!-- af-review -->` comment, files, spec directory and
artefacts, lean or full path), the open deferred-findings issues – each with `findings`, its rows per severity
P0–P3 in its body's findings table (the Severity column found by its header; `null` without a finding row; spec 643,
ADR-0115) – and the open bugs; without it
`github.available` is false with the reason (FR-60). It reads the open pull requests (100) and
open issues (200) one record past their limit, and `github.cut` (spec 601) marks a list as cut
only when that record arrives, never when the list just fills its limit. `gh pr list` gives at most
100 files of a pull request: when GitHub's `changedFiles` is larger (or missing and the list is
full), `gh api --paginate repos/{o}/{r}/pulls/{n}/files` reads them all. `cut.files` names the open
pull requests whose files are still incomplete: the read failed, or GitHub counts more than it
lists, up to its 3,000. `github.truncated` is true when any list in `cut` is cut, and
`GitHubNotice` lists one line per cut list under one title. `collisions` pairs open pull requests:
`conflict` (shared files or spec directories other than `merge=union` or `merge=register`
files), `union` (only such files), `same-item` (the same issue). `graph` holds typed nodes (`requirement`, `change`,
`adr`, `item`, `spec`, `issue`, `pull-request`, `file`) and edges `cites` (IDs named in an
ADR, a register row, a CR, a roadmap item, a spec's `spec.md` and `plan.md`, a pull request's
title; only to existing nodes; `vault:ADR-…` is not this repository's; roadmap item IDs only
from the roadmap, the registers and pull request titles, since ADRs and specs also use `E<n>`,
`US-<nn>` and `T-<nn>` for other things), `after`, `issue`,
`pull-request` (spec → the pull request that added it) and `file` (that pull request's files
without `specs/`, union files, the roadmap and ADR files, which are nodes already); horizons
come from the roadmap items (FR, NFR, ADR and CR inherit those of the items citing them; spec,
issue and pull request through the issue). `build()` takes a `GitHubCache` (60 s) so the local
mode reads the repository every few seconds and GitHub at most once a minute. Deterministic
apart from `generated.at` (`SOURCE_DATE_EPOCH`); exit 2 outside a repository with a profile.
Tests: `scripts/tests/test_factory_dashboard.py` (temporary repositories, a `gh` stub, the
schema, and core itself offline). The application (US-21) and the graph tab (US-22) read it.

**Owners** (FR-33, FR-37; spec 620, additive in schema 2). `issues` lists every issue the document knows – the
open issues, the issues of the roadmap rows, of the open pull requests and of the merged changes, and their GitHub
sub-issue parents that the read of all issues knows – each with its `type`, `parent`, `title`, `item` and `epic`
(`{id, issue}`: the roadmap ID or null, and the issue). The item is the roadmap row of the issue (an epic row's
issue is its own item), else the row of its parent (a Bug under US-18 belongs to US-18), else the issue itself;
the epic is the first issue of its parent chain, itself included, of type Epic or an epic row's issue (a loop or
an unknown parent ends the chain). The parents and titles come from the delivery's `gh issue list --state all`
(`parent,title` added; an older `gh` falls back to fewer fields), so no request is added; without GitHub the rows
still give the item and the epic is null. Work and Delivery's merged table show the columns Item and Epic linking
to the GitHub issues, with faceted filters `item` and `epic` in the URL (one value or a list; a known value
without rows keeps its choice, an unknown one is dropped, UX-FILTER-01); the execution card shows them as badges;
Plan's card links "Open pull requests: n" to Work filtered by the item. The live layer looks a pull request's owner
up in the snapshot's `issues` and shows "–, next snapshot" for an issue it does not list (ADR-0084).

**Live states** (FR-33, FR-65, ADR-0117; spec 622, additive in schema 2; CR-031 proposed). `items[].state` is the
computed state of the row by the tracker's rule (`scripts/item_state.py`, the bot's `compute` rule moved out
unchanged): the row's vocabulary plus `in-review` (an open pull request, a draft too, linked by its head
`<type>/<N>-…` or a closing keyword), `in-progress` for a claim (an assignee; never an intake issue's) or a work
branch, `done` or `dropped` by the Done rules, else the row's state; `items[].row_state` is the row's State cell.
Each entry of `issues` has its own `state` (the issue as an item of its own, the Bug rule, default `ready`; null
for an intake issue or without GitHub) and `signals`: `claim` (logins in GitHub's order), `branch` (the first work
branch), `pull_requests` (the open ones linked), `stale_claim` (a `stale-claim` warning of the status document's
consistency report) and `session` (`running` locally when a worktree's git directory holds af-orchestrate's
`af-brief.md` naming the issue and no `af-report.md`; never in a snapshot). `github.pull_requests[].closes` lists
the issues the body closes. The facts come from the reads the document already makes – `assignees,labels` on the
open issues, `state,stateReason,assignees,labels` on all issues, the open pull requests, and the branches from
`git for-each-ref refs/heads refs/remotes/origin` – so the local mode sends the same `gh` calls as before; when the
open list is complete, an issue missing from it is closed. No history is read, so a merged pull request is plain
Done (Ready for Deployment and Done share Plan's column). Offline, a row's issue counts as open unless the row is
`done` or `dropped`, so only a local branch moves it. Overview's epics panel and the Graph's
statuses read `items[].state`, so they show the live state too. Plan (spec 687, CR-033) shows every roadmap item that
is not done and every open Bug and Task without a row, whatever its horizon, in five columns (To do: planned,
needs-clarification, deferred; Defined: ready; In progress; In review; Done), each header a `StatusBadge` with the
column's name in its tone and a count pill; the Done column shows the rows and rowless Bugs and Tasks whose latest
merged pull request falls in a period chosen in its header (since the latest release, the default, by `released_in`;
since a chosen tag; the last 7 or 30 days of `generated.at`; 30 days without a tag), newest first, an issue the live
layer saw closed since the snapshot (`closed_live`, set by `restate`) counting as merged at the document's time; the other columns sort by epic in roadmap order, then row
order. Each card names its epic (the last epic row above it in its horizon block, `epicsOfRows` in
`dashboard/src/domain/dashboard.ts`, which `restate` shares; a rowless issue's owning epic, spec 620) and, while an
`after:` item is not done and the card has not started (To do, Defined), "Waits for" it with its state and a dashed
border. The epic (the roadmap's epics, an epic issue without a row that owns a card, or none), horizon and type filters are
the catalogue's faceted filters, each value with the number of cards it would leave, with a Reset (an empty column under a
filter says so, and no match at all shows `NoResults` with "Clear filters"); they and the period live in the URL. The
deferred-findings Tasks (`github.deferred`, or a closed one by its title prefix) get no card, the open ones a count
linking to the Findings register. Overview's epics panel lists every epic with a grey progress bar (its done items of those not
dropped or deferred), filtered by the epic's state (in progress by default, planned, done, all; in the URL), each
expanding to its items with their states and linking to Plan filtered by it; no page reads the horizon Now to decide
what is current. One
status line per card: a `StatusBadge` with the reason (the worst CI state of its pull requests in review, else a
running session, the claim or the branch), then the branch in monospace or the claimants, led by the catalogue's
Spinner while checks or a session run but never under reduced motion; a tinted warning badge "claim stale" (the
badges tint only the colour budget's exceptions, failing checks among them; ADR-0113); cards `#N` with the
catalogue's `TypeIcon` for open Bugs and Tasks without a row. `dashboard/src/domain/state.ts` ports the rule for the live layer;
`dashboard/src/test/item-state.cases.json` holds the cases the bot, the collector and the port must all pass
(`scripts/tests/test_item_state.py`, `src/domain/state.test.ts`).

**Tracker keys** (FR-33, FR-49; spec 621, ADR-0116, additive in schema 2). `tracker` is null while the profile's
`external-tracker` is not `jira`, and nothing is read; a profile that names Jira but cannot be read gives `available`
false with the profile's error. Otherwise it holds `kind`
`jira`, the profile's `site` and `project`, and `tickets`: the bot's register from the `tickets` of the report of
the newest finished bot run (the selection of `tracker_read.py report`, below), keyed by the dashboard's labels –
`<row ID>` or `#<issue>` for this repository's Refs, other repositories' and malformed keys dropped – each
`{key, state}`; `available` is false with the `reason` when offline, GitHub or the run cannot be read, the artifact
is missing or expired, the report has no `tickets` (`bootstrap`, an error, an older bot) or is of another project,
and `run` names the run read. A reason about the bot's report ends with what brings the keys back (the next
`project` or `full` run, or `jira.project`), one about the profile with "fix .factory/factory.yaml"; `offline` and
GitHub's own reasons stand alone (the GitHub notice on the same page says the latter). The local mode reads it at most every 10 minutes. Work's and Delivery's Item and
Epic cells and the execution card's badges show the key after the ID as a muted link to `<site>/browse/<KEY>`
("Jira ticket <KEY>"); an unavailable map shows one line "Jira keys: <reason>" on Work and Delivery. The page
and the build never call Jira.

**Delivery metrics** (FR-37, ADR-0097; spec 237 `data-model.md`). `delivery.pull_requests` holds one
fact record per merged pull request of `develop` and per open one: the times of the issue's opening, the
first commit, the opening and the merge; the size (`git --numstat` of the squash commit, or GitHub for an
open one); the review – the rounds of `review.md` with distinct P0–P3 (a `carried:` row is a repeat), the
lean `Review:` line of the squash body (`check_review_record.LEAN_REVIEW`) or the `af-review` comment; the
tasks; the failed CI runs before the merge; and the usage – the execution record `specs/<dir>/usage.json`
when `execution_record.problems()` accepts it (versions 1 and 2; step durations from each start to the next
known one, so implement ends where review starts in version 2, the last to the merge; tokens per tool from the attributed `all` totals; unattributed apart), else the
`Usage:` line of the squash body or the open pull request's description (spec 238
`contracts/usage-line.md`), else "no data" with the reason. `delivery.windows` holds `release` (since the
newest `v*` tag), `1`, `7`, `30` and `90` days before `generated.at` (`1` and `7` from CR-030, spec 577; schema 2): merges, releases, the median lead time
(opening → merge), the change failure rate as counts (Bugs opened / `feat` merges, an approximation), the
median time to restore (a Bug's opening → the first `fix` or `hotfix` merge naming it) and the AI review
metrics (first-round pass, rounds, P0 and P1 of the full path), each median and rate with its sample
size. Each window with a start also carries `previous` (spec 643, ADR-0115): the window of the same length right
before it, `(start − seconds, start]`, with the same measures by the same function (no `id`, `release` or `cost`;
`null` without a start); one that starts before the history's first merge – the history does not cover all of it –
has `merges`, `releases` and `review` `null`, never 0 or a partial count. A pull request's rounds (`review.last.round`, summed for the mean) are its review rounds: on the full
path technical rounds (`Kind:`, counted by `check_review_record.counts`, FR-48, ADR-0071) are left out while
`review.rounds` keeps every heading for the card, each round with its `review` number among the review rounds
(null for a technical round), its `kind` (null, `ci`, `base merge`, or `technical` for a `Kind:` line the gate
rejects), the technical round's `reason`, its `scope` and its `escalated` words verbatim (ADR-0037), all read
with the gate's own parser (spec 565, FR-37); the lean line counts every round (ADR-0071); the
`af-review` comment names only the last round's heading, so that fallback may include technical rounds
(#564). GitHub gives one GraphQL query for the newest 300 pull requests into `develop` (opening, merge,
first commit, head branch, size), `gh issue list --state all` and `gh run list` for `failure`,
`timed_out` and `startup_failure` (a run counts when it is a `pull_request` run of the branch before the
merge; GitHub keeps runs 90 days, so older merges have unknown runs), read in parallel and cached 10
minutes (`DELIVERY_TTL`) in the local mode; the snapshot job has `actions: read`. A missing source makes
its measures `null` with the reason in `delivery.sources`; `null` is never 0.

**Agent cost** (FR-37, CR-025, ADR-0106; spec 524 `data-model.md`). The price table
`scripts/model_prices.json` (`schema: "af-model-prices"`, `version: 1`, USD per million tokens; managed into
products beside the script, `stacks/common/stack.yaml`) holds per exact model id the input, output,
cache-read, 5-minute and 1-hour cache-write rates with `as_of` and `source`, and optionally a long-prompt
tier (Claude Haiku 5.5, GPT-6 Luna); fast-mode calls have their own entry `<id>:fast`. Copilot's records name
models with dots (`claude-opus-5.5`, `gpt-6-luna`; spec 495), so each Claude base entry with a minor version has
a dotted twin (`claude-opus-5.5` beside `claude-opus-5-5`, no twin for `:fast`) with the same rates, `as_of` and
`source`: a model still matches only by its exact id (ADR-0106; spec 590). GPT-6 Luna is priced at OpenAI's
Standard list rates (https://developers.openai.com/api/docs/pricing, read 2026-12-11; the page carries no date):
its "30m write" is `cache_write_5m` and its "12h write" `cache_write_1h` (the table's short and long cache
write), and its long-context rates above 272,000 input tokens are the long-prompt tier. `read_prices()` reads it next to
the script and `price_problems()` checks it; a missing or invalid table makes every cost unknown with the
reason and `delivery.prices.available` false; `--prices FILE` reads another table (the tests use
`scripts/tests/fixtures/model_prices.json`, so a rate update changes no test). When the script reads a record it prices each measured tool's
attributed per-model usage (`main` plus `subagent` where the tool tells subagents apart) as `{low, high,
as_of, reason}` in USD, summed in micro-dollars: cache writes without a consistent 5 m / 1 h split range from
all at the 5-minute to all at the 1-hour rate, a long-prompt tier from the base to the long tier; a model
without an entry or with an unknown token count is unknown. Each usage tool also carries its four token
counts; `usage.cost` is the sum of the measured tools, unknown naming the first tool whose cost is unknown;
a `Usage:` line has no cost. Each window's `cost` holds the total and the medians (low and high, ADR-0097's
rule) over its merged pull requests with a known cost, `n` and `without`. Nothing is written into a record,
so a new rate changes the next build only. **Updating the rates**: read the providers' pricing pages
(Claude: https://platform.claude.com/docs/en/about-claude/pricing; OpenAI:
https://developers.openai.com/api/docs/pricing; Copilot bills each model at its API rate, no multipliers), change
the entries with their `as_of` and `source` in a pull request – a Claude rate in both twins – and run
`scripts/tests/test_factory_dashboard.py` and `scripts/tests/test_model_prices.py` (the twins are equal, every
Claude base entry with a minor version has its twin, a Copilot record is priced); products get them with the next
core release.

## Dashboard application and local mode (FR-33, ADR-0062; spec 235)
`dashboard/` is a Vite React application shaped like a product's `web/`: `npm run catalogue`
(run before `dev`, `build`, `test`, `typecheck`, `lint` and the end-to-end scripts) copies the
catalogue of `stacks/react/catalogue/registry.json` into `src/components/ui`, `src/components/blocks`
and `src/styles` (git-ignored; the copied `globals.css` gains an `@source` of the catalogue
directory, since Tailwind skips ignored files), and the template's ESLint rules, `e2e/state.ts`
(axe, visual baselines in the pinned Playwright container) and bundle and licence checks apply
unchanged. Views: Overview (landing; what blocks the work as exceptions – each closed gate with a tone icon and a tinted
badge, destructive except `clarification-due`, which is warning; each failing pull request with a "Failing" badge;
the collisions and the decisions that wait, the proposed ADRs, CRs and requirements linking to their registers
filtered on `proposed`, as warnings – the current stage the only primary badge, spec 643; the epics and their items,
spec 687; the changes since the release in the data table), Plan (every open item by its live state, spec 687), Work in
progress (collisions and the open pull requests), Delivery and the execution card (below),
Registers (FR and NFR, ADR, CR, deferred findings with a severity column – one priority badge per severity present
with its count, "–" without a table – and the ID of a superseded or deprecated row muted and struck, spec 643; the
status as one word, its filter offering the
words present in lifecycle order, and a Relations column whose entries link a requirement, CR or
roadmap item to its graph node, an ADR to its file and an issue to GitHub; the Requirements search
matches the raw Source too; spec 576), Graph (below) and My branch (local only).
The sidebar header names the tool, "AI Factory", with the mode under it ("CI snapshot" or "Local
mode"), never the repository, whose name can be long; every routed page shows under its header one
repository line, `<owner/repo> · <branch> @ <sha> · Generated <date time>` (locally
`Updated <time>`, the last load), the name linked to the repository and wrapped, never truncated, a
part the document lacks left out, while the header bar holds only the language and colour mode
switches; the tab title is `<page> · AI Factory · <repo>` (spec 579). English with a Polish
dictionary (`src/lib/text/`), the choice remembered in the browser; a hash history and relative
assets, so one bundle runs under
a Pages sub-path. The page reads `dashboard.json` beside it, refuses another `schema`, and in
the local mode reloads it every 5 s while the tab is visible (an unchanged document is kept, so
nothing moves). The application's test document `src/test/dashboard.fixture.json` is the
contract script's output on the synthetic repository of `scripts/tests/test_factory_dashboard.py`
(`FixtureTest`, fixed commit dates, requirement IDs FR-90, FR-91 and NFR-90); that test fails on
drift, and `DASHBOARD_FIXTURE_UPDATE=1 python3 -m unittest discover -s scripts/tests -p
'test_factory_dashboard.py'` rewrites it (#249).

The Graph tab (FR-34, ADR-0062; spec 236) draws the contract's `graph` with Cytoscape.js 3.35.0
(MIT), loaded with the tab only, and never lays out the whole graph: the neighbourhood of the
selected node (one step, two on demand) or its trace in layers – requirement or CR → ADR → spec
→ pull request → file, upstream and downstream at once, more than 40 files of one pull request
collapsed into one node. The default node is the current branch's roadmap item locally,
otherwise the current epic; the selection, depth, view, type and horizon filters (files off, nodes
without horizons always pass), the toggle for deprecated, superseded and rejected nodes and the
collapsed files group shown in the details (`files`) live in the URL. The pure rules are
`src/features/graph/graph.ts`; the canvas reads the organisation tokens (achromatic chart tokens,
so the type is a shape and a shade, the status the border's colour, both explained in words by a
type and a status legend sharing `marks.ts` with the canvas), uses deterministic layouts
(concentric, preset columns) without animation, fits each picture with its zoom held between 0.75
and 1.25 (when held, centred on the selected node and panned to show as much as fits), and is a
picture with a text summary: a details panel (links, neighbours by edge kind, every file of a pull
request) and the list of shown nodes with their statuses make it usable with the keyboard and a
screen reader.

Delivery (FR-37, ADR-0097; spec 237) shows the contract's `delivery`: a window switch in the URL
(`window=release|1d|7d|30d|90d`; toggle buttons from 640 px, the catalogue's select below, spec 577), the flow
tiles (merges and releases with their rate per week, shown only for a window longer than 7 days, CR-030; the
median lead time, the change failure rate labelled an approximation, the median time to restore)
and the AI review tiles (first-round pass, mean rounds, P0 and P1 per pull request, the open
deferred findings), each with its sample size or the reason it is unavailable (a reason the alert
on the missing GitHub sources already gives is not repeated in the tile), the agent cost tiles (the
window's total and median cost per merged pull request, each with n and the number of merged pull
requests without a cost; "Unavailable" without a price table; spec 524), and the window's merged
pull requests with their tokens and cost, each review verdict a status badge with its round; the release window
without a tag shows only an alert. Under each comparable tile a line compares the window with its `previous`
(spec 643, ADR-0115): an arrow by the sign of the change, coloured by the measure's declared direction
(`DIRECTIONS` in `src/domain/delivery.ts`: up is better for merges, releases and first-round pass, down for lead
time, change failure, time to restore, mean rounds and P0/P1 per pull request; better success, worse destructive,
no change uncoloured), the change (a share in percentage points), a word and the previous value, or why it cannot
compare; the cost, the deferred findings and the release window's releases have no line. The merges and lead time
tiles carry the catalogue's grey sparkline of the window's days (24-hour periods ending at its end: merges per
day, the median lead time of each day's merges with gaps, a value between two gaps a dot; none for a window without
a merge), hidden from screen readers; Delivery loads lazily, so
recharts stays out of the first chunk. The execution card (`/delivery/execution?pr=<n>` or `?item=<id>`, linked from
Delivery, Work in progress, the Plan board and the graph's details) shows a pull request's
timeline with the durations between, its change (path, size, tasks, failed CI runs, and for an
open pull request the CI state of its latest commit), its review
rounds (spec 565: the line "N review rounds, M technical rounds" and a table of each round's heading
number; its kind, "Review round N" numbered apart from the technical rounds, "Technical – CI" or
"Technical – base merge" with the `Kind:` line's reason, or "Technical" for a `Kind:` line the gate
rejects; its date and verdict; its scope, "narrow" or the record's word and "–" without one; its
escalation verbatim; its commit, linked when the repository URL is known; and P0–P3), its Spec Kit steps – seven with the review step of a version 2 record, six for version 1
(spec 525) – with their source (a session, or "from commits, approximate", "feature hook,
approximate" or "review record, approximate")
and its agent usage per tool with the record's measured head, then a second table of each tool's
cost and tokens by kind (input, cache read, cache write, output, all) and the pull request's total
cost, labelled "an estimate at list prices as of <date>" (the earliest rate date used) with the note
that a subscription plan does not pay per token (spec 524). Amounts are end-aligned tabular figures
in USD for the locale ("< $0.01" below a cent, "low–high" for a range) and sort with unknown last; a
duration below a minute reads "< 1 min"; a missing value says "unknown" or "no data" with the
reason, never 0. The shared rules are `src/domain/delivery.ts`.

`python3 scripts/factory_dashboard.py` without `--json` or `--output` is `factory dashboard`: a
standard-library server on 127.0.0.1 (`--port`, default 8765) serves the built application
(`--app`, default `dashboard/dist`) and builds `dashboard.json` on every request, GitHub through
one 60 s cache (10 minutes for the delivery's reads); without a built application it exits 2 and prints
`npm --prefix dashboard ci && npm --prefix dashboard run build`. It answers only the host names
`127.0.0.1:<port>` and `localhost:<port>` (403 otherwise, so a page elsewhere cannot read the
document through DNS rebinding); a failed build answers 500 and prints why in the terminal.
Products run the same script on the bundle product sync installs from core's Release in `.factory/dashboard/` (US-17, spec 541): `scripts/factory_dashboard.py` is a managed file, and its `--app` defaults to `dashboard/dist` when that is built, else `.factory/dashboard`; without either it exits 2 and names the core build and product sync. A product needs no Node. The tooling copied from `stacks/react/template`
(ESLint configuration, `e2e/state.ts`, the bundle, licence and screenshot scripts; Playwright and
the baselines script differ only in the web server and the container mount) is held equal to
the template by `scripts/tests/test_dashboard_tooling.py`, so the template's rule tests cover
the dashboard: after a change of the template, copy the files again. The same test holds the
Pages rules of the workflow below.

`.github/workflows/dashboard.yml`, the dashboard's own workflow: `Dashboard app` (pull requests
and on demand) runs lint, typecheck, Vitest, the build and the end-to-end tests with axe and the
baselines in the container, and uploads new baselines on a difference
(`docs/runbooks/visual-baselines.md`); `Dashboard snapshot` builds `dashboard.json` with a
read-only token (`--mode snapshot`), checks it with `dashboard/scripts/check-contract.mjs`
against the schema and builds the application with it – on pull request events (opened,
updated, reopened, closed) as an artefact, on a push to `develop` or `main` and on demand from
`develop` for Pages; `Dashboard on Pages` publishes only then and only when the repository is not
private (ADR-0062). No `pull_request_target` or `workflow_run`: a pull request never runs with a
write token.

Products get `stacks/common/managed/dashboard.yml` as their `.github/workflows/dashboard.yml`
(spec 547; core keeps its own file above, which builds from source): the same triggers, check
names and Pages rules without `Dashboard app` and without Node. `Dashboard snapshot` copies the
installed bundle of `.factory/dashboard/` into `$RUNNER_TEMP/site`, writes `dashboard.json` there
(after the copy, so the document is the run's own; no contract check: the bundle and the script
come from one core release, pinned by the lock and checked by `Core sync`) and uploads the site as
`dashboard-snapshot`; its step `Decide the publication` sets `publish` only for a push to or a
dispatch on `develop` of a public repository with the bundle installed and `gh api
repos/<repo>/pages` answering `build_type: workflow` (the job reads it with `pages: read`); every
other case is a notice and the run passes. Only a `github-pages` environment that forbids `develop`
fails `Dashboard on Pages`, whose last step names the setup step `pages`
(`docs/runbooks/product-sync.md#the-dashboard-on-pages`). `scripts/tests/test_dashboard_workflow.py`
reads the workflow and runs its two shell steps with a stub `gh`.

## Live open pull requests on the published dashboard (FR-54, ADR-0084; spec 436)
On a snapshot (`generated.mode` = `snapshot`) whose GitHub part was read and whose repository is
public with a known `owner/name`, the page reads the open pull requests again in the browser from
the GitHub REST API without a token (`dashboard/src/api/live.ts`, `GitHubPublicSource`): the list
(`GET /repos/{o}/{r}/pulls?state=open&per_page=100`; a full page is cut only when one more request,
`per_page=1&page=101`, returns a pull request, spec 601) and, per
head SHA, the check runs (`filter=latest`) and the combined commit statuses, each paged, through
`checksOf` in `src/domain/dashboard.ts`, the mirror of `checks()` in `scripts/factory_status.py`
(`dashboard/parity.rules.test.ts` fails when its constants or the branch rule drift from Python).
The item comes from the branch name (`BRANCH` of `scripts/ci/process_rules.py`) and the
snapshot's items. One read runs when the page opens; later reads only from the "Refresh" button.
Each read also reads the first page of open issues with their assignees
(`GET /repos/{o}/{r}/issues?state=open&per_page=100`, pull requests dropped; a full page is cut; spec 622,
CR-031), and `applyOverlay` recomputes the items' and issues' states with the port of the rule from the live pull
requests (head or `closes`, from the body) and claims and the snapshot's branches and Done facts: an issue the
snapshot shows open but a complete live list lacks is Done until the next snapshot; past a cut page the snapshot's
claims stay. A refresh first reads `GET /rate_limit` (not counted) and sends nothing when the remaining
anonymous limit (60 an hour per address; a 304 counts too) is below its estimate, 2 (the list and the open issues;
plus 1 when the last list filled its page) + 2 × the open pull requests of the last read (or the snapshot)
whose CI is not final; once the list names
the heads it reads their CI only when the limit left covers 2 per head without a final state
(pages beyond the first 100 check runs or statuses are not counted ahead; every page is read). A
head whose checks all finished keeps its state for the page's life. Requests are conditional
(`If-None-Match`). A refresh is atomic: on 403 or 429 from the limit, 404, another status, an
answer the page cannot read, a network error or a fault of the page itself, the panels keep their
previous source and `GitHubNotice` names the cause, what to do and what the list shows.
`DashboardProvider` overlays the result (`applyOverlay`: the snapshot's review, artefacts, files,
specs and path for a known pull request; none for a new one, shown as "–, next snapshot";
collisions only while both pull requests are open; `github.cut` takes the pull request cut from
the live read, keeps the snapshot's issue cut and the `cut.files` numbers still open, spec 601) and gives the provenance of each part
(`document`, `pull-requests`, `issues`) through `useProvenance()`; `PanelSource` labels every panel of every
page with it, writing a time in the locale's short form (the time alone today, the date and time
on another day), and announces each Refresh the user asks for. The live source is the interface
`LiveSource`, so a server-side source (US-18) can replace it. The local mode and private
repositories never ask the API.

The built page carries a Content-Security-Policy `<meta>` (`vite.config.ts`, build only):
`default-src 'self'; connect-src 'self' https://api.github.com; style-src 'self' 'unsafe-inline';
object-src 'none'; base-uri 'self'; form-action 'none'`; Zod runs `jitless`
(`src/lib/strict-csp.ts`, imported first) so it never probes `new Function`. The end-to-end tests
stub `api.github.com` in `e2e/scenario.ts` (a request to any other host is aborted and recorded),
cover the live pages and each failure (`e2e/live.spec.ts`) and load every page in both modes
without a policy violation (`e2e/csp.spec.ts`).

## Session sources for the execution record (FR-38, ADR-0095; spec 468, spec 495)
`scripts/session_sources/` (standard library only, managed into products since US-20) measures a
branch from the agent tools' local session records, through one adapter per tool behind one interface
(`model.py`: `SessionSource`, `register`): `claude_code.py` reads `$CLAUDE_CONFIG_DIR` or `~/.claude`
`/projects/<encoded cwd>/<session>.jsonl` and its `subagents/agent-*.jsonl`; `copilot.py` reads
`$COPILOT_HOME` or `~/.copilot` `/session-state/<session>/events.jsonl` and `workspace.yaml` of the VS Code
Copilot harness, in the format T-73 (#495, spec 495 `contracts/copilot-session-record.md`) verified on a real
session of **Copilot runtime 1.0.122 in VS Code 1.150.0** (the Agents window, Windows 11, 2026-12-11): the
working directory and branch of `session.start` `data.context` (else `workspace.yaml`); a `user.message` of
the lead as the human's prompt; one API call per `session.usage_record` (`data.usage`: `model` verbatim, such as
`claude-opus-5.5`, and `inputTokens`, which include `cacheReadTokens` and `cacheWriteTokens`), each counted once
by its `accounting.usageId` (a forked session repeats its source's calls); the step of a `skill.invoked`
(`data.name`, `trigger` `user-invoked` for a slash command, `agent-invoked` for a skill the model loads); a line
with `agentId` as a subagent's; the totals of `session.shutdown` `data.modelMetrics` only for a session without
per-call usage (closing VS Code appends a `session.shutdown` to every older session); a session without any
activity (an empty chat) is not counted. The records hold no per-event branch, so a branch switch inside one
Copilot session in the main worktree counts for the branch it started on. How T-64 and T-73 read a real record
without moving its text off the machine: `docs/runbooks/copilot-harness-test.md`, "The Copilot session record".
An adapter returns only normalised events of the repository and its worktrees (time, kind, branch, working
directory, model, the usage of one API call, the invoked `speckit-*` step, or `review` for an invoked
`af-code-review`, ADR-0107, one rule for both adapters: `model.step_of`), never a prompt, an answer or a
tool's input or output. A usage block carries the 5-minute / 1-hour split of the cache writes as the additive
fields `cache_write_5m_tokens` and `cache_write_1h_tokens` (spec 524; Claude Code's `usage.cache_creation`,
0/0 without cache writes, `null` when a call lacks it and always for Copilot), and Claude Code counts a
fast-mode call (`usage.speed: "fast"`) under the model `<id>:fast` (ADR-0106). `aggregate.py` attributes them to the branch (the recorded branch, else the
worktree's; a session's work before its first event on the branch is unattributed; a session with no
recorded branch in the main worktree overlapping the branch's life since its fork point from
`origin/develop` or `develop` is unattributed), sums the tokens and requests per model with the subagents' share apart, measures active and
waiting time on the main thread with a 15-minute away threshold, takes the first invocation of each Spec Kit
step, and reports every measure a tool's records lack as `null` with a gap (also a record line without a
readable time, and a record file that cannot be read). A tool is `measured` when a session is attributed to
the branch, `none` when its store has none, `unavailable` without a store. `python3 scripts/session_sources`
prints that branch summary (version 1, spec 468 `data-model.md`) as JSON and writes no file: `--branch`
(default: the current one), `--repo` (a directory of the repository, default `.`), `--tool claude-code|copilot` (repeatable), `--base`, `--away-minutes`,
`--claude-home`, `--copilot-home`, `--now`, and `--repo-map` (a JSON repository description, for fixtures);
exit 0, or 2 on a usage or git error. US-20 builds `specs/<feature>/usage.json` from the summary (below).
Tests: `scripts/tests/test_session_sources.py` on the synthetic fixtures `scripts/tests/fixtures/session_sources/`
(every text a `SENTINEL` placeholder; no output may contain it).

## Execution record (FR-38, FR-64, ADR-0096, ADR-0107; spec 238, spec 525)
`scripts/execution_record.py` (standard library only, managed into products) writes a branch's execution
record from the summary of `scripts/session_sources/` (above) and the branch's commits; `af-pr` runs it after
its review gate with `--base origin/<base>`. `write` writes `specs/<feature>/usage.json` of the one spec
directory the branch adds (exit 2 on `develop`, `main`, a detached head or not exactly one new spec
directory) and prints its `Usage:` line; `line` prints the line only (the lean path); `check FILE` validates a
record (exit 1). Options: `--base` (default `origin/develop`, else `develop`), `--repo`, `--claude-home`,
`--copilot-home`, `--now`, `--away-minutes`. The record (spec 238 `data-model.md`, spec 525
`contracts/execution-record-v2.md`) is `{schema: "af-execution-record", version: 2, feature, branch, base, head,
measured_at, away_minutes, summary_version, tools, steps, gaps}`: `tools` are the summary's tool objects
unchanged; `steps` lists specify, clarify, plan, tasks, analyze, implement and review with `at` and `source`
(spec 525 `data-model.md`) – the earliest invocation a measured tool's sessions show (`source` the tool; review
only when not before implement's start); else, for specify, the earliest feature-hook invocation
(`source: "hook"`); else, for a step its commits show (the first branch commit adding the feature's `spec.md`,
`plan.md` or `tasks.md`, or, for implement, the first commit at or after the tasks commit that changes a path
outside the spec directory), the author date of the commit before it, raised to the latest earlier step's
start and capped at that commit (`source: "commits"`); else, for review, the author date of the commit that
round 1 of `review.md` names (`source: "review.md"`); else `null` with a gap; `gaps` are the summary's, then
the record's. The record's rules – schema, versions 1 (six steps) and 2, validation and the evidence of
invoked steps – are `scripts/ci/record_rules.py` (managed), which `execution_record.py`, CI `Review record`
and the dashboard import. `write` also reads the `## Spec Kit steps` section of the feature's `review.md`
and names on stderr, in the gate's own wording (`record_rules.step_report`), every Spec Kit step the record
does not show as invoked and the section does not override, and every problem of the section's lines, then
the unverified and the overridden steps (below), still exit 0. No totals across tools, no session content, session id or path. The `Usage:`
line (spec 238 `contracts/usage-line.md`): per measured tool `<tool> <models> <n> tokens, <n> requests,
active <h>h<mm>m, waiting <h>h<mm>m, unattributed <h>h<mm>m`, `unknown` for a `null`; with no measured tool
`Usage: unknown (<tool> <status>, …)`; when the command exits 2, `af-pr` writes `Usage: unknown (not
recorded: <message>)` on the lean path, and on the full path stops to fix the cause, since CI `Review record`
fails a full-path pull request without a valid record (FR-64). `af-pr` commits the record alone (`chore: #<issue> record the execution record`), and CI
`Review record` and the state's `covers_head` let such a commit follow the last round. US-19 (#237) reads it
and shows "no data" for a missing record or an unknown `schema` or `version`. The usage blocks gained the
cache-write split additively (spec 524), and a record without the split stays valid.

**Invoked Spec Kit steps** (FR-64, ADR-0107). A Spec Kit step (specify, clarify, plan, tasks, analyze,
implement) is *invoked* when a key of the `steps` of a `measured` tool object names it (its own skill or
command, in any part of a session with events on the branch), *unverified* when not and a measured tool has
`steps: null` (none today: Copilot's records show its invocations since T-73, spec 495, ADR-0108), else *not invoked*; the feature hook and `review` never count. CI `Review
record` requires, for every spec directory a pull request into `develop` adds, a valid `usage.json`, and
fails every step not invoked unless `review.md` has a section `## Spec Kit steps` with
`- <step>: overridden: <the maintainer's words>`; an unverified step is a `::warning` annotation; a
malformed, unknown, empty or duplicate override line, or a second section, fails. `review.yml` copies
`record_rules.py` beside the check. `af-pr` stops at its execution-record step on a step not invoked and not
overridden (redo it through its skill, or the maintainer's override, committed alone) and on a problem of the
section's lines; an overridden step is no stop. Tests:
`scripts/tests/test_execution_record.py` (a temporary repository with synthetic Claude Code records),
`scripts/tests/test_record_rules.py` (US-19's record as the fixture) and the `StepGate` tests of
`scripts/tests/test_check_review_record.py`.

## Shared registers (ADR-0003, ADR-0073, ADR-0120)
`docs/requirements/requirements.md`, `docs/requirements/changes.md`, `docs/adr/README.md`
and `docs/roadmap.md` get rows added or changed by almost every pull request.
`.gitattributes` gives them `merge=register`, the merge driver `scripts/merge_registers.py`
(#360): the text outside the tables, table headers included, is an ordinary three-way merge;
the rows of every table whose first column holds IDs are merged by ID against the merge
base – a row changed on one side takes that side, a row changed on both sides is merged cell
by cell, a row moved to another table (a roadmap item to Done) follows the side that moved it,
and rows new on one side keep that side's order after the other side's new rows. A cell that
is purely a list of distinct IDs joined by `, ` (or empty: `–`) on the base and both sides,
where each side only added IDs, merges as the union – ascending when all three lists are, else
the current side's list and then the other side's new IDs (ADR-0120; two ADRs refining the same
ADR, #680, #685); a removal, a reorder, or a cell with any other text (a link, `→`, prose in a
"Source") stays a conflict. Any other
cell changed differently, a change against a deletion, or a row in the old layout after one
side changed a table's columns is a conflict: markers around that row only and the message
`merge-registers: <file>: conflict on <ID> …`. A new ID added on both sides with different
rows keeps both rows, so the `Document IDs` check reports the collision on the updated head
(NFR-05). A table without IDs, or a file with an ID in two tables, is merged as text.

Only local git honours merge drivers. GitHub's server-side merge ignores them
(mergeability, "Update branch", `gh pr update-branch` all report a conflict –
`specs/004-parallel-doc-appends/research.md`), so the merge train updates pull requests into
`develop` locally: `scripts/update-pr-branch.sh` merges the head into the base tip in a
temporary worktree (the base's rows come first) with the driver passed by `git -c`, and
pushes the result as a fast-forward of the head, never forced. With `--dry-run` it runs the
same merge and stops before the push (stdout `up-to-date <SHA>`, `clean` or `conflict`; exit 0,
or 3 on a conflict), and `scripts/merge-pr.sh --dry-run` prints that prediction for a head behind
its base and exits 3 when the update would stop (spec 693). A conflict, in both modes, ends in
one line that names the register rows the driver cannot merge (each `merge=register` file with
the driver's IDs, or "text outside the tables") apart from the other files, and the way on: a
hand merge in a clone with the driver, then a `base merge` round. A clone enables the driver
once with the setup line of AGENTS.md, so a session that merges `develop` into its branch
gets the train's result; without it git falls back to its text merge and stops on the
conflict. CI `Review record` re-merges merge commits with the same driver, so a merge it
resolved is git's own merge, not a resolution that needs a `base merge` round (ADR-0071); the
check takes the driver from `scripts/merge_registers.py` of the repository it checks, also when
`review.yml` runs it from a copy in the runner's temporary directory (spec 554).
Products get the same merge: `scripts/merge_registers.py` is a managed file and their
`.gitattributes` holds a block that product sync owns (section "Product sync"); the sources
register (`docs/sources/README.md`, one row per version) keeps `merge=union` in that block.

CI runs on pushes to `develop` and `main`, which the train needs to know that the
base is green. The first push to the new repository (2026-11-28) did not trigger
CI: the workflow was registered one second after that push. Later events trigger
it as expected (the `pull_request` runs of PR #2). See
`specs/001-merge-train/research.md` (R6). New product repositories showed a longer gap: no
`push`, `pull_request` or `pull_request_target` run for 2 h 09 min (report-service run2) and
about 8.5 h (formula-maker) after creation, only `workflow_dispatch`; the product's bootstrap
runbook says what to expect and how to check (step 7), and advises against a name renamed away
the same day (step 2, #394).

## Local setup
```bash
git config core.hooksPath scripts/hooks   # once per clone
git config merge.register.driver 'python3 scripts/merge_registers.py %O %A %B %P'   # once per clone (#360)
brew install uv            # or: pipx install uv
python3 scripts/ci/check_doc_ids.py --base origin/develop   # without --base: the Sources of every spec
python3 scripts/ci/check_speckit_drift.py            # needs network
python3 scripts/ci/check_speckit_drift.py --offline  # version, integrity, extension copies
python3 scripts/ci/check_commits.py --title "<pull request title>" --range origin/develop..HEAD --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_breaking.py --title "<pull request title>" --base origin/develop --body-file <description file>
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_review_record.py --base origin/develop --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_consistency.py   # drift against GitHub (FR-47, ADR-0076); not a pull request check
bash scripts/tests/test_merge_pr_body.sh
uv run generator/factory_sync.py            # regenerate .claude/rules, .claude/skills/af-*, .claude/agents/af-*, CLAUDE.md, .github/instructions/af-* (only without claude), .github/skills/af-*, .github/agents/af-*, .github/hooks/af-*, .factory/file-classes.json, .factory/capabilities.json
uv run generator/factory_sync.py --check
uv run generator/factory_sync.py --root . --product <product clone> --check   # product sync (docs/runbooks/product-sync.md)
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list   # MUST coverage (ADR-0058)
python3 scripts/ci/check_sources.py
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
uv run generator/factory_init.py --product smoke "$(mktemp -d)/smoke"   # needs network
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"   # Node 26, network
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
```
