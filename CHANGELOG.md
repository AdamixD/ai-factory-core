# Changelog

All notable changes to ai-factory-core are documented in this file. Each section is
written by `scripts/release.py prepare` from the Conventional Commits since the last
release (git-cliff, `cliff.toml`) and reviewed in the release-prep pull request
(FR-32, ADR-0060).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html):
before 1.0.0 a feature or a breaking change raises the minor version and anything else
the patch version.

## [0.3.5] - 2026-12-10

A patch from `main` after a hotfix (ADR-0085): it carries only the fix below, not the
features and breaking changes already on `develop` since `v0.3.4`.

For products:

- Gate 3 of a `fastapi` product no longer generates strings with NUL characters (`\x00`):
  core refuses them with 422 `text_invalid`, so gate 3 failed in about one run in four.
- On an operation that declares `x-invariants` on the operation object (a rule over stored
  state), a 409 to positive data must carry an `errorCode` of those invariants' vector files
  as the problem's `code`, as `v0.3.4` did for the 422; every other 409 is accepted as
  before. Gate 3 is stricter only there: a product with a built operation that declares
  operation-level `x-invariants` and answers a 409 with another `code` fails gate 3 until it
  uses the vector's `errorCode`. No product uses that placement on a built operation yet, so
  the sync needs no change in the product (#447, #441).
- The `react` vector runner skips a vector whose invariant only `x-planned` operations reach,
  as the backend runner has done since `v0.3.3`. Its files are template files: a product made
  earlier copies them from this release's template. `tests/vectors/README.md` has a neutral
  example and names both refusals (422 for a rule on the request, 409 for a rule over stored
  state).

### Fixed

- Bind state-rule 409s to vectors and send no NUL in gate 3 (#447, #451)

## [0.3.4] - 2026-12-09

For products:

- A `fastapi` product whose built operation declares `x-invariants` on its request body fails
  gate 3 with `ST202 Schema-valid request rejected` when it refuses an invariant-breaking body
  with 422 and the vector's `errorCode`, as the canon says, until it syncs `v0.3.4`. From then on
  gate 3 accepts such a 422 only when every `errors[].code` is an `errorCode` of the invariant's
  vector file; any other 422 still fails. The sync needs no change in the product; a product never
  weakens ST202 in its own configuration (#403).

### Fixed

- Accept an invariant's refusal in gate 3 (#403, #405)

## [0.3.3] - 2026-12-09

For products:

- A `fastapi` product at P3 whose canon is fully planned, with or without a UI, has a red
  `API database` check until it syncs `v0.3.3`; the sync needs no change in the product (#396).
- The merge train takes an exempt sync pull request onto a `develop` that a managed file made
  red (ADR-0077); a product whose `develop` is red that way takes this sync once with the sync
  branch's own train (`docs/runbooks/product-sync.md`, section 4) (#393).
- A `fastapi` product made by `factory init` from `v0.3.3` lets the vector of a planned
  operation wait for its registry entry until the operation is built; an older product takes
  `api/tests/vectors.py` and `api/tests/test_invariants.py` from the `v0.3.3` template, which sync
  never writes (#395).
- The bootstrap runbook of a new product says that event-triggered workflows may start hours
  after the repository is created; products already bootstrapped need nothing (#394).

### Fixed

- Run the canon test through the gates only (#396, #399)
- Let the merge train take the sync that fixes a red develop (#393, #400)
- Expect delayed workflows in the bootstrap runbook (#394, #402)
- Let a vector wait for its planned operation (#395, #401)

## [0.3.2] - 2026-12-09

A product whose merged specs cite in `## Sources` an ID it does not have, such as a core ADR,
has a red `Document IDs` check on every pull request until it syncs `v0.3.2`; the sync needs no
change in the product.

### Fixed

- Judge the Sources IDs of new or changed specs only, accept the core suffix (#388, #389)

## [0.3.1] - 2026-12-09

A product made by `factory init` on `v0.3.0` with the `fastapi` stack has a red `API image`
check until it syncs `v0.3.1`; the sync needs no change in the product.

### Fixed

- Run the image smoke on a fresh PostgreSQL volume (#382, #384)

## [0.3.0] - 2026-12-08

This release has four breaking changes for products (ADR-0074), each marked **Breaking:**
under Changed. A product must answer some of them in the same merge as the sync. It does that
work on the full path in its sync pull request (`docs/runbooks/product-sync.md` §4).

- **Data model convention (#312, ADR-0068).** The generated DDL changes: identity keys, public
  identifiers, audit columns, and new constraint and index names. The sync pull request carries
  the model change with a migration. A model still in the earlier format first gets the line
  `Format: legacy – migrating in #<issue>` in a documentation-only pull request
  (`product-sync.md`, "A data model the package script rejects").
- **Breaking-change check (#332, ADR-0074).** CI `Commit messages` runs `check_breaking.py`.
  After the sync, a product pull request into `develop` needs `!` in its title or a line
  `Not breaking: <reason>` when its generated `schema.sql` does any of these: drops a table or a
  column, changes a column's type, makes an existing column NOT NULL, or adds a NOT NULL column
  without a default to an existing table. Nothing changes at the sync itself.
- **Service-to-service authentication, stack `fastapi` (#304, ADR-0045, ADR-0049).** Sync takes
  over `api/app/core/upstream.py` and adds the OIDC client. The sync pull request needs four
  changes (`product-sync.md`, "Stack `fastapi`, first sync to v0.3.0 or later"):
  - `authlib==1.9.11` and its import-linter ignore;
  - the `OIDC_CLIENT_*` variables;
  - `contracts/idp.yaml` when the API requires roles;
  - an OIDC upstream with an `audience` and no `secrets`.
- **Deploy-ready service, stack `fastapi` (#278, ADR-0075).** The new job `API image` and its
  image smoke can fail a product that was green. The sync pull request needs six changes
  (`product-sync.md`, "the deploy-ready service"):
  - `api/system-packages.txt`, listing the system libraries the product loads;
  - the `/ready` router in `api/app/main.py`;
  - a product's own `api/Dockerfile`, which sync reports as a conflict to resolve;
  - the commented server variables in `api/.env.example`, for operators;
  - the body-limit fix of #370, copied from the template;
  - `API image` among the required checks.

A `fastapi` product made from v0.2.x also answers three more changes in its first sync pull
request (`product-sync.md`, the same section):
- the OIDC resource server (#303): `joserfc`, the `OIDC_*` variables, `auth.configure(app)`, and
  a role on every `/v1` operation;
- the oauth2 security scheme of the contract gates (#328) in the canon;
- the product's own `api/licence-exceptions.toml` for the managed licence check (#330).

### Added

- OIDC resource server in the `fastapi` stack (#303, #310)
- Router across sessions: pending decisions, next free IDs and the product description (#335, #340)
- Review rules: scope creep by kind, reviewed base-merge resolutions and technical rounds (#345, #349)
- ER diagrams of the data model package (#337, #350)
- `fastapi` stack and golden slice in the data model convention (#336, #357)
- ADR and FR checks: refines, supersede symmetry, requirement statuses and Sources IDs (#354, #358)
- `fastapi` contract gates from the first pilots (#328, #363)
- Shared registers and the roadmap merged by row ID (#360, #364)

### Changed

- **Breaking:** One data model convention, the model package and GR-DATA (#312, #348)
- **Breaking:** One definition of a breaking change and a check that it carries `!` (#332, #365)
- **Breaking:** Service-to-service authentication: OIDC client credentials, delegation and introspection (#304, #368)
- **Breaking:** Deploy-ready service: image, production server, migration step, readiness probe (#278, #371)

### Fixed

- `fastapi` problem responses for a malformed and an oversize body (#329, #367)

## [0.2.1] - 2026-12-07

### Fixed

- Release train never updates develop; sync token can push workflows (#290, #292)
- Allow the file digests of the sync manifest in the secret scan (#296, #297)

## [0.2.0] - 2026-12-07

### Added

- Release versioning with git-cliff, CHANGELOG.md, the annotated tag and the GitHub Release (#198, #230)
- Stacks as building blocks in the generator (ADR-0047) (#193, #233)
- Dashboard contract dashboard.json with its schema, collisions and knowledge graph (#200, #241)
- Review cites guardrail rules and weighs them by level (#185, #243)
- Stack package fastapi (#195, #244)
- Dashboard application on the catalogue, factory dashboard and the Pages snapshot (#235, #247)
- Filter guardrail rules by their scope note in the generator (#186, #258)
- Generated policies index .factory/policies.md in products (#187, #261)
- Add pytest invariant vectors, Percent3 and the ui-api glue (#196, #262)
- Reject unknown GR- IDs in review Cites (#188, #263)
- Dashboard graph tab with neighbourhood, filters, search, details and trace (#236, #260)
- Make an item ready only with its context in the repository (#205, #267)
- Product sync pull requests from core tags (#199, #269)
- Open product sync pull requests on a core release (#266, #271)
- Add a stack to an existing product (#194, #272)
- Short mode of the data table with a capped selection (#151, #274)
- One module of process rules, hotfix through the merge train (#203, #276)
- Bootstrap runbook names the repository visibility (#127, #280)

### Fixed

- One short review comment on a release pull request into main (#217, #232)
- List files with NUL split and survive a missing git binary (#245, #253)
- Golden mutations also run the cheap checks (#248, #256)
- Neutral example in the catalogue showcase popover (#147, #270)
- Count only the newest run of each check in the merge train (#227, #283)

## [0.1.0] - 2026-12-05

### Added

- Add knowledge skills af-grilling, af-requirements, af-adr, af-handoff (F1.4) (#27, #28)
- Common product layer, factory init v0, af-intake and Sources check (#33, #34)
- Add react stack package, per-stack docs sections and template smoke (#37, #38)
- Add stage skills P0-P3, skill selection per profile and the contract canon check (#41, #42)
- Add base preset with the product constitution and the react bundle (#45, #47)
- Change request register, stateless data model and eval fixture follow-ups (#46, #50)
- Generate Claude agents from tool-neutral agent sources (#52, #54)
- Add af-pr, af-code-review and the af-reviewer agent (#57, #60)
- Add the design system foundation: UI catalogue, organisation tokens and checks (#62, #64)
- Add the af-factory router, factory status and af-triage (#65, #68)
- Add the design system catalogue v1 and the UX standard (#63, #69)
- Add UI review and quality gates (#61, #71)
- Enforce the review record and post a review comment (#91, #98)
- Work item types – epic, user story, bug and task (#106, #107)
- Data model standard with generated DDL and the change mode (#110, #112)
- Add invariant vectors from the prototype to the backend (#140, #141)
- Let a product set the fixed time of its e2e tests (#146, #148)
- Hold deferred review findings at the product's stage gate (#133, #150)
- Add the Secrets check for GR-SEC-001 and GR-SEC-002 (#168, #172)
- Grade user-visible defects at least P1 and narrow review rounds after the third (#170, #175)
- Core roadmap in the repository with core's stages (#184, #191)
- Deferred-findings gate at core's stage moves (#212, #214)

### Fixed

- Keep the shape of loading states and tighten the visual gate (#70, #75)
- PoC-readiness fixes before the formula-maker pilot (#96, #97)
- Render summary without screenshots, Polish block, whole footer (#76, #123)
- Run the react template's end-to-end tests on their own server and port (#142, #143)

[0.3.5]: https://github.com/AdamixD/ai-factory-core/compare/v0.3.4...v0.3.5
[0.3.4]: https://github.com/AdamixD/ai-factory-core/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/AdamixD/ai-factory-core/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/AdamixD/ai-factory-core/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/AdamixD/ai-factory-core/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/AdamixD/ai-factory-core/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/AdamixD/ai-factory-core/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/AdamixD/ai-factory-core/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/AdamixD/ai-factory-core/releases/tag/v0.1.0
