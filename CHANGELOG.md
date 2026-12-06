# Changelog

All notable changes to ai-factory-core are documented in this file. Each section is
written by `scripts/release.py prepare` from the Conventional Commits since the last
release (git-cliff, `cliff.toml`) and reviewed in the release-prep pull request
(FR-32, ADR-0060).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html):
before 1.0.0 a feature or a breaking change raises the minor version and anything else
the patch version.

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

[0.1.0]: https://github.com/AdamixD/ai-factory-core/releases/tag/v0.1.0
