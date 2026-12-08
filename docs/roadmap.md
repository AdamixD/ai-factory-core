# Roadmap – ai-factory-core

Core's plan and the record of its stage (FR-31, ADR-0044), in the format of `af-roadmap`
(`skills/af-roadmap/references/roadmap-format.md`), its only writer; CI `Roadmap` checks it.
Core's stages are its milestones; each stage has one epic, the parent of its items' issues.
This file, the issues and `python3 scripts/factory_status.py --json` are the source of truth;
`vault: F<n>.<m>` in Notes only traces an item to the maintainer's design vault.

## Stage
- Current: KM3b
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: KM4 – annotated tag `v0.3.0` on `main`, released through the merge train (`af-merge --release`, ADR-0021)
- Done when: every Now item is done and the tag `v0.3.0` exists on `main`

## Now
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E4 | Core v0.3.0 frozen for the closing pilot: lessons of the first pilot products fixed or deferred, then the release | – | E3 | in-progress | #277 | vault: KM3b, F3.11, F3.12; the service release (maintainer 2026-12-07), in this order: US-15 (15a), US-26, US-24, US-23, US-27 (15b) / US-28 (15c), T-21, then US-19 / US-20; T-27 and US-29 (the data model package) beside them, US-30 after US-29 and not holding the release (maintainer's proxy 2026-12-08) |
| T-22 | Process fixes, Part 2: router across sessions – C-6 on `docs/` branches, ID allocation on parallel branches, ADR `proposed` visibility, C-7 `docs/product.md` (#203 Part 2) | – | T-11 | planned | – | split from T-11 2026-12-07; carried from E3 at the v0.2.0 release 2026-12-07 |
| T-23 | Process fixes, Part 3: review rules – A-8 scope-creep severity, base merge with conflict resolution, technical rounds (#203 Part 3) | – | T-11 | planned | – | split from T-11 2026-12-07; R8-1 (cancelled-run match in `scripts/merge-pr.sh`) closed by #227 (#282 R2-1); carried from E3 at the v0.2.0 release 2026-12-07 |
| T-24 | Process fixes, Part 4: ADR and FR hygiene – D-6 "Refined by", D-7 `check_doc_ids.py`, D-8 FR statuses, D-9 rest in `docs/product.md` (#203 Part 4) | – | T-11 | planned | – | split from T-11 2026-12-07; carried from E3 at the v0.2.0 release 2026-12-07 |
| T-25 | Process fixes, Part 5: robustness – E-3 one `core.quotepath=off` helper, E-4 `generator/factory/init.py` from a dirty tree (#203 Part 5) | – | T-11 | planned | – | split from T-11 2026-12-07; carried from E3 at the v0.2.0 release 2026-12-07 |
| US-15 | OIDC resource server (US-15a): JWT validation, IdP profiles, roles `<Object>.<Role>` and `authorize()`, a local dev issuer in the `fastapi` stack (ADR-0045) | – | US-04 | done | #303 | vault: F2.7; feature grilling 2026-12-07 split umbrella #201 into 15a (this row), 15b → US-27 and 15c → US-28; 15a first in v0.3.0 |
| US-27 | Service-to-service authentication (US-15b): OIDC client credentials and delegated calls in the upstream factory, optional introspection, the IdP manifest and the compatibility matrix runbook (ADR-0045, ADR-0049) | – | US-15, US-23 | planned | #304 | split from US-15 (umbrella #201) at feature grilling 2026-12-07; the report-service pilot consumes client credentials |
| US-28 | User sign-in on `react` through a backend for frontend (US-15c): session endpoints and store, CSRF, the session contract with personas on mocks (ADR-0045) | – | US-15, US-23 | planned | #305 | split from US-15 (umbrella #201) at feature grilling 2026-12-07; the session store needs its ADR before it merges |
| US-26 | Deploy-ready `fastapi` service: container image, production server, migrations as a separate step, readiness probe with the database, image build in CI and a deployment workflow to Azure delivered by core; the Azure target service (Container Apps vs App Service) is decided by an ADR after research | – | US-04 | planned | #278 | maintainer 2026-12-07; starts after US-15a (a part of US-15, so not in After); open: the target service, registry and secrets, and the ADR on the hosting non-goal of `docs/product.md` |
| US-19 | Delivery metrics on the dashboard: the execution card of an item or pull request, DORA-like aggregates with sample sizes and the AI review metrics (CR-007) | FR-37 | US-21, T-21 | planned | #237 | feature grilling of #200 2026-12-06; the execution card reads the record of US-20, whose ADR is not written yet, so the item stays planned until it is; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-06); maintainer 2026-12-07: after the service items of v0.3.0 |
| US-20 | Execution record at `af-pr`: agent tokens, active time and the Spec Kit step timeline measured from the agent's session records into `specs/<feature>/usage.json` (CR-007) | FR-38 | T-21 | planned | #238 | feature grilling of #200 2026-12-06; records its ADR (record format, measurement source, where and when it is written) before it is implemented; a Copilot adapter is its own item when E6 returns; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-06); maintainer 2026-12-07: after the service items of v0.3.0 |
| US-23 | Web client generated from the API canon into the `ui` package with its validation schemas: the generator chosen by an ADR, CI fails when the client does not match the canon, MSW mocks validate against the generated schemas, the switch of a product created as `[react]` at P4 (ADR-0016, ADR-0051) | FR-29 | US-05, US-24 | planned | – | split from US-05 2026-12-06; open: the generator (orval v8 with Zod 4 vs @hey-api/openapi-ts), a shared CI job for `[ui, api]` products; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-06); maintainer 2026-12-07: after US-24 in v0.3.0 |
| US-17 | Dashboard in products: the bundle as a release asset in the asset list of US-12's release script, fetched by the sync pull request with its SHA-256 in `factory.lock` (ADR-0060, ADR-0062) | FR-33, FR-34 | US-13, US-22 | planned | – | – |
| US-18 | Aggregated AI Factory view of the dashboard: the stage of core and of each product, core's version in each `factory.lock`, pending sync pull requests and closed gates, before the closing pilot (ADR-0062) | FR-33 | US-17 | planned | – | – |
| US-24 | 502 and 504 problems for operations served from an upstream: the `af-derive-model` rule, the mapping in the `fastapi` template and `af-fastapi`, an upstream operation in the golden slice (ADR-0063) | – | US-05, US-26 | planned | #246 | waits for ADR-0063 to be accepted; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-06); maintainer 2026-12-07: after US-26 in v0.3.0 |
| T-21 | ADR-0050 spike on formula-maker's contract: the size of gate 1 post-processing and the allowlist entries; a new ADR if the revisit trigger fires | – | US-05, US-23 | planned | – | split from US-05 2026-12-06; waits for formula-maker's canon to follow ADR-0051 (`Percent` is `type: number`) and carry `x-invariants`; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-06); maintainer 2026-12-07: after US-23 and US-27 / US-28 (US-15b / US-15c) in v0.3.0 |
| T-05 | Visual baselines current before a review round with the `ui` axis (ADR-0053) | FR-24 | – | planned | #144 | vault: F2.10; moved out of v0.2.0 to E4 / v0.3.0 (maintainer 2026-12-07): needed when the pilots review UI |
| T-27 | Decide the erwin-compatible data model package: ADR-0068, FR-42 and CR-009, the roadmap rows US-29 and US-30 | FR-42 | – | in-progress | #313 | grilling with the maintainer's proxy 2026-12-08 (12 decisions) |
| US-29 | Erwin-compatible data model package: the format extension (kinds, domains, validation rules, AK and inversion-entry indexes, subtypes, audit columns), profiles `standard` and `enterprise` with organisation values as configuration, `model.json` and the 11 CSV files of the erwin Web Portal export, the convention lint, the policy GR-DATA, CI `Data model` and the sync step (ADR-0068) | FR-42 | T-27 | planned | #312 | waits for ADR-0068, FR-42 and CR-009 to be accepted; runs beside the service items (no shared files); product migrations are follow-up issues in formula-maker and report-service, blocked until report-service US-01 merges; both products stay on `standard` |
| US-30 | Logical and physical ER diagrams of the data model package: SVG in Information Engineering notation, automatic layout with an optional manual placement, a geometry lint and the visual check in `af-derive-model`'s handoff checklist (ADR-0068) | FR-42 | US-29 | planned | – | split from US-29 at the grilling of 2026-12-08; v0.3.0 does not wait for it: if it is not merged when the release is prepared, it moves to the next version |

## Next
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E5 | Core v1.0.0: fixes from the pilot, routing evals, onboarding, application patterns | – | E4 | planned | – | vault: KM5, F4.1 |

## Later
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E6 | GitHub Copilot target in `factory sync` | FR-03 | – | planned | – | returned from `deferred` 2026-12-07: the maintainer has Copilot access (#293); open: which Claude artefacts Copilot reads as they are and which need a generated target, answered by the portability smoke test in Copilot (checks S1–S7 in the vault's F2.5); the result sets the scope of the generated target, an ADR if it changes ADR-0008; vault: F2.5 |
| US-10 | Rest of the UI skill set on stack `react`, motion included | FR-20, FR-23 | – | deferred | #197 | vault: F2.2; moved out of v0.2.0 to Later (maintainer 2026-12-07); returns after the closing pilot |

## Done
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E1 | Core MVP: the process bootstrapped and building itself (Spec Kit pin, constitution, merge train, skills, generator, base preset, stack `react`, review, router) | FR-02, FR-03, FR-04, FR-05, FR-06, FR-10, FR-12, FR-15, FR-17, FR-18, FR-20, FR-22, FR-23, FR-24, FR-27, FR-28, FR-29, FR-30, FR-31, FR-35, FR-36 | – | done | – | vault: F1.1–F1.12, F1.14–F1.19, F1.22–F1.24 |
| E2 | Core v0.1.0: core runs its own process | FR-31 | E1 | done | #182 | vault: KM2 |
| US-01 | Core roadmap in the repository with core's stages (ADR-0044) | FR-31 | – | done | #184 | vault: F1.21 |
| T-02 | Decide the deferred-findings gate at core's stage moves (ADR amending ADR-0054) | – | US-01 | done | #190 | ADR-0059 |
| T-01 | Release `v0.1.0`: `develop` into `main` through the merge train and an annotated tag | – | US-01, T-02, T-16 | done | #192 | vault: F1.13 |
| T-13 | Refresh core's roadmap after US-01: issues of the migrated items and US-16 | – | US-01 | done | #206 | – |
| T-14 | Accept CR-005 and FR-31, deprecate FR-26 | FR-31 | US-01 | done | #208 | – |
| T-15 | Accept ADR-0059 | – | T-02 | done | #211 | – |
| T-16 | Deferred-findings gate at core's stage moves: router, `af-roadmap`, `af-factory`, evals (ADR-0059) | – | T-15 | done | #212 | – |
| E3 | Core v0.2.0: stacks as building blocks, products receive core by sync pull request | FR-02, FR-03, FR-07, FR-20, FR-23, FR-24, FR-29, FR-30, FR-31, FR-32, FR-33, FR-34, FR-35, FR-36, FR-39, FR-40, FR-41 | E2 | done | #183 | vault: KM3 |
| US-02 | Stacks as building blocks in the generator: the profile derived from `stacks:`, `provides:`, the common glue (ADR-0047) | FR-35, FR-36 | – | done | #193 | vault: F2.9 |
| US-03 | Add a stack to an existing product (`factory_stack.py add`): `stacks:`, its directory, workflow and common glue, `factory.lock` | FR-35, FR-41 | US-02, US-04 | done | #194 | vault: F2.12 |
| T-04 | MUST coverage evidence per stack and the amendment of constitution principle VI (ADR-0058) | – | – | done | #167 | vault: F2.1a; logging scoped to `provides:api`, checks for GR-GIT-003 and GR-GIT-004 (maintainer 2026-12-06) |
| US-04 | Stack package `fastapi` without domain: template, sections, managed workflow, data layer, contract gates (ADR-0048, ADR-0050, ADR-0055) | FR-02, FR-39, FR-40 | US-02, T-04 | done | #195 | vault: F2.1a |
| US-05 | Stack `fastapi` after P3: invariant vectors in pytest, the decimal type `Percent3`, common glue for `[ui, api]` products (dev proxy, API base URL, root `compose`) | FR-29 | US-04 | done | #196 | vault: F2.1b; split at feature grilling 2026-12-06: the generated web client → US-23, the ADR-0050 spike → T-21, #246 → ADR-0063 and US-24 |
| US-06 | Review cites and weighs `GR-` guardrail rules (ADR-0058) | FR-30 | – | done | #185 | vault: F1.21 |
| US-08 | Per-rule scope of guardrail rules in the generator (ADR-0058) | FR-03 | – | done | #186 | vault: F1.21 |
| US-09 | Generated policies index `.factory/policies.md` in products (ADR-0058) | FR-03 | US-08 | done | #187 | vault: F1.21 |
| US-07 | CI `Review record` rejects unknown `GR-` IDs in Cites (ADR-0058) | FR-30 | US-09 | done | #188 | vault: F1.21 |
| T-03 | `policies/README.md`: guardrails explained for people and agents (ADR-0058) | – | – | done | #189 | vault: F1.21 |
| US-16 | `af-roadmap` makes an item ready only when its context is in the repository | FR-31 | – | done | #205 | – |
| T-06 | Neutral example in the catalogue showcase popover | FR-20 | – | done | #147 | – |
| US-11 | Data table: short-table selection with a maximum number of rows | FR-20 | – | done | #151 | – |
| T-17 | Decide release versioning: ADR-0060 and CR-006 (FR-32, NFR-08 → NFR-10) | FR-32 | – | done | #218 | grilling of #198 2026-12-05 |
| US-12 | Release versioning: the version from the commits (git-cliff), `CHANGELOG.md` from a release-prep pull request, the annotated tag with the notes and the GitHub Release with a list of assets, empty until US-17; the root `CHANGELOG.md` on the lean path, NFR-08 deprecated (→ NFR-10) (ADR-0060) | FR-32 | T-17, T-19 | done | #198 | vault: F2.6 |
| US-13 | Product-mode `factory sync` from a core tag: managed files, catalogue, generated files, Spec Kit layers, the manifest and `factory.lock`, local edits as conflicts, the sync pull request on `sync/<N>-core-vX.Y.Z`, the product CI check by regeneration and the `sync/` exemption (ADR-0021, ADR-0064); a sync to a tag whose Release is still a draft stops and names the unpublished Release (ADR-0060) | FR-07 | US-12 | done | #199 | vault: F2.3; split at feature grilling 2026-12-06: the core workflow with the GitHub App → US-25 |
| US-25 | Core workflow on a release tag opens the sync pull request in every registered product with a GitHub App installation token; the product list and the App runbook (ADR-0021) | FR-07 | US-13 | done | #266 | split from US-13 2026-12-06; the owner registers the App |
| US-14 | Dashboard contract `dashboard.json`: a standard-library script with a versioned schema and its test, GitHub reported as unavailable instead of failing, the graph's typed nodes and edges from cited IDs (ADR-0062) | FR-33, FR-34 | T-07 | done | #200 | scope settled in the grilling of 2026-12-06; split into US-14, US-21 and US-22 in the feature grilling of 2026-12-06; vault: F2.4 |
| US-21 | Dashboard application on core's design system: overview, plan, work in progress with collisions, registers and my branch; the live local mode `factory dashboard` and the CI snapshot on Pages (ADR-0062) | FR-33 | US-14 | done | #235 | feature grilling of #200 2026-12-06 |
| US-22 | Dashboard graph tab: the neighbourhood of a node, filters by type, horizon and status, search, details and the trace view FR → ADR → spec → pull request → files (ADR-0062) | FR-34 | US-21 | done | #236 | feature grilling of #200 2026-12-06 |
| T-07 | Decide CI hosting and cost for private repositories: ADR-0061, ADR-0062 and FR-33, FR-34 replacing FR-08, FR-09 | – | – | done | #135 | grilling of #135 and #200 2026-12-06; vault: F2.8 |
| T-18 | Accept ADR-0061, ADR-0062 and FR-33, FR-34 | FR-33, FR-34 | T-07 | done | #221 | – |
| T-19 | Amend ADR-0060 (release assets, the root `CHANGELOG.md` in ADR-0061 rule 1) and accept it with CR-006 | FR-32 | – | done | #223 | after ADR-0061 and ADR-0062 were accepted |
| T-20 | Record the dashboard split and the delivery metrics: US-19 to US-22, FR-37, FR-38 and CR-007 | – | – | done | #234 | feature grilling of #200 2026-12-06 |
| T-08 | Implement the CI hosting decision: the skip rules and slimmer CI in core and in the managed product workflows (ADR-0061; rule 1 also lists the root `CHANGELOG.md`, ADR-0060); the runner only when a repository turns private | – | T-07 | done | #202 | vault: F2.13 |
| T-09 | Skip the end-to-end work of the `react` Web job for documentation-only changes (ADR-0061 rule 3) | – | – | done | #164 | vault: F2.13 |
| T-10 | Bootstrap runbook: repository visibility per ADR-0046 | – | – | done | #127 | – |
| T-11 | Process fixes, Part 1: one module of process rules `scripts/ci/process_rules.py`, issue type vs branch type in CI, `hotfix/` in the merge train, the sync branch name; the review comment of a pull request into `main` (#231) | – | – | done | #203 | vault: F1.20; split at feature grilling 2026-12-07: Parts 2–5 → T-22 to T-25 |
| T-26 | Record the scope decisions of 2026-12-07 in the roadmap: T-05 and US-10 out of v0.2.0, the order and US-26 of v0.3.0 | – | – | done | #279 | maintainer 2026-12-07, strategy "service before UI cosmetics" |
| T-12 | Release `v0.2.0` | – | US-02, US-03, T-04, US-04, US-05, US-06, US-07, US-08, US-09, T-03, US-12, US-13, US-25, US-14, US-16, US-21, US-22, T-07, T-08, T-11, T-06, US-11, T-10, T-18, T-26 | done | #204 | vault: F2.11 |
