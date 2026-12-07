# Changelog

All notable changes to ai-factory-core are documented in this file. Each section is
written by `scripts/release.py prepare` from the Conventional Commits since the last
release (git-cliff, `cliff.toml`) and reviewed in the release-prep pull request
(FR-32, ADR-0060).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html):
before 1.0.0 a feature or a breaking change raises the minor version and anything else
the patch version.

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

[0.2.1]: https://github.com/AdamixD/ai-factory-core/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/AdamixD/ai-factory-core/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/AdamixD/ai-factory-core/releases/tag/v0.1.0
