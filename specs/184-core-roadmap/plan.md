# Implementation Plan: Core roadmap in the repository with core's stages

**Branch**: `feat/184-core-roadmap` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

Core's `docs/roadmap.md` moves to the `af-roadmap` format with core's stages `KM2 … KM5`,
one epic per stage and the open core items of the design vault. `check_roadmap.py` gets a
stage list per repository kind and checks core; `factory_status.py` reads core's roadmap and
applies the roadmap gates to core; `af-roadmap` becomes a skill of every repository and
describes core; `af-factory` routes core by the roadmap. FR-26 is extended through a change
request (CR-005 → FR-31). Script tests and two evals prove it.

## Technical Context

- `scripts/ci/check_roadmap.py`: `STAGES` keyed by `ui` (`web`, `none`); `profile_ui()`;
  `check()` returns `None` for `kind: core`; `DECIDE_AT` matches only `P<n>[a-z]`.
- `scripts/factory_status.py` imports `check_roadmap` as `roadmap_rules`; `read_roadmap()`
  returns early for core; `compute_gates()` and `issue_gates()` test `kind == "product"` for
  `not-in-roadmap` and `issue-parent-mismatch`; `start_work()` sends core to `af-grilling`
  for an open issue; `deferred_step()` and the `deferred-findings` gate distinguish core
  (ADR-0054, kept).
- `skills/af-roadmap/SKILL.md` has `metadata.scope: "kind:product"`, so core holds no
  generated copy (`.claude/skills/af-roadmap` absent); a skill without a scope reaches every
  repository (`generator/factory/scope.py`, ADR-0026).
- `skills/af-factory/references/paths.md` ends with "Core has no product stages, no source
  materials and no roadmap gate"; `references/status.md` documents the gates and
  `stage.current` as `P0a … P5`.
- Evals: `skills/af-factory/evals/fixture.py` state `core` clones core at the current commit
  with a `gh` stub of three made-up issues (`CORE_ISSUES`); the `af-roadmap` fixture builds
  only products. The stub (`gh_stub.py`) answers `issue list/view/create/edit` and
  `pr list` from `state.json`.
- Tests: `scripts/tests/test_check_roadmap.py` (`test_absent_roadmap_and_core_pass`),
  `scripts/tests/test_factory_status.py` (`test_parent_gate_does_not_run_in_core`,
  `test_core_feature_has_no_roadmap_gate`, `test_core_on_develop`,
  `test_core_names_deferred_findings_without_a_gate`).
- Core's CI has no `Roadmap` job; the product's managed `ci.yml` has one.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – the roadmap, the register (CR-005, FR-31), `docs/tech.md`, `docs/structure.md`, `docs/product.md`, GLOSSARY and `AGENTS.md` in this pull request |
| III. Stable IDs | Pass – CR-005 and FR-31 are the next free IDs on `develop`; roadmap IDs are new |
| VI. Guardrails are checks | Pass – the roadmap rules are CI checks with tests |
| VIII. English | Pass – the vault trace is an ID; the `pl-` prompts of existing evals are unchanged |

## Design

1. **`check_roadmap.py`**:
   - `STAGES` gains the key `core`: `("KM2", "KM3", "KM3b", "KM4", "KM5")`;
     `stage_list(root) -> (key, stages)` returns the core list for `kind: core`, else the
     list of `ui` (replaces `profile_ui()` at its call sites; `profile_ui()` stays for
     `factory_status`'s profile);
   - `DECIDE_AT = decide-at:\s*([A-Za-z0-9]+)` – membership in the list is checked as before,
     so a product stage in core and a core stage in a product both fail;
   - `check()` no longer skips core; the Stages message names the kind for core
     (`Stages must be KM2, … for kind: core`);
   - the docstring describes core.
2. **`factory_status.py`**:
   - `read_roadmap()` drops the core early return and takes the list from
     `roadmap_rules.stage_list(Path("."))`; the reason for an invalid Current names the kind;
   - `not-in-roadmap` and `issue-parent-mismatch` run for both kinds;
   - `start_work()` for core: no sources and no requirement gates; no roadmap → `af-roadmap`;
     errors → `af-roadmap`; due items → `af-grilling` + `af-roadmap`; a ready item →
     `af-grilling` for it; else `af-roadmap` (refresh or pass the gate); `beside_next()` as
     before. The P2 acceptance branch stays product-only by its stage name;
   - deferred findings: unchanged (ADR-0054; T-02 decides).
3. **`af-roadmap`**: drop `metadata.scope` (all repositories); a short "In core" section:
   `kind: core` decides the stages, no sources or product evidence, the gate is the release
   tag (`git tag -l vX.Y.Z` on `main`, annotated, ADR-0021) or the maintainer's record for
   KM4 → KM5, one epic per stage, items in Next/Later allowed, the vault trace in Notes, and
   the change request flow as in a product. `references/roadmap-format.md`: the core stage
   table, Next/Later items, the Notes trace, `decide-at:` with the repository's stages.
4. **`af-factory`**: the feature row of `paths.md` names a ready roadmap item for both kinds;
   the core paragraph keeps only "no product stages P0a–P5 and no source materials"; SKILL
   step 4 replaces "core on develop: list the open issues" by the roadmap's next item (open
   issues that no item names go to `af-roadmap`); `references/status.md`: `stage.current`
   includes core's stages, `not-in-roadmap` and `issue-parent-mismatch` for both kinds, the
   `no-feature` entry for core.
5. **Core's roadmap** (`docs/roadmap.md`): Stage KM2 (gate: KM3 – annotated tag `v0.1.0` on
   `main`); Now: E2 (#182) in-progress, US-01 (#184) in-progress, T-02 (#190) planned after
   US-01, T-01 release planned after US-01, T-02; Next: E3 (#183) with the KM3 items and
   their issues; Later: E4 (KM3b), E5 (KM5), E6 Copilot target `deferred`; Done: E1 (the F1
   bootstrap) citing the finished FRs. Every FR not deprecated is cited. Notes trace
   `vault: F<n>.<m>`.
6. **Requirements**: CR-005 (`change`, FR-26 → FR-31, origin ADR-0044, impact: the files of
   this feature, issue #184, `proposed`); FR-31 appended, `proposed`, Source
   `CR-005; replaces FR-26; issue #184; ADR-0044`. FR-26 stays `accepted` until the maintainer
   accepts CR-005 (`af-requirements` step 6); its citations outside `docs/` and `specs/` move
   in that pull request.
7. **CI**: a `Roadmap` job in core's `.github/workflows/ci.yml`
   (`python3 scripts/ci/check_roadmap.py`). The init smoke assertion of a product without a
   roadmap stays.
8. **Docs**: `AGENTS.md` (the epic rule: in core the roadmap's stage epic; the plan in
   `docs/roadmap.md`), `docs/tech.md` (`af-roadmap` and `check_roadmap.py` for both kinds),
   `docs/structure.md` (skill lists), `docs/product.md` (the plan line), GLOSSARY (stage,
   epic in core).
9. **Evals**:
   - `af-roadmap` fixture: state `core` – a clone of core at the current commit on `develop`
     with a `gh` stub that holds the roadmap's issues (#182, #184, #190, #183 typed and
     parented) and the merged pull request of `feat/184-core-roadmap`; eval
     `en-core-refresh` ("US-01 is merged. Refresh core's roadmap.").
   - `af-factory` fixture: state `core` reuses the `af-roadmap` core builder; eval
     `en-core-develop` expects stage KM2, the epic E2, no ready item, and `af-roadmap` as the
     next step (US-01's pull request is merged).
10. **Order**: tests first (red), scripts, skills, roadmap and register, docs, sync, checks,
    evals.

## Risks

- `factory_status`'s CI assertion in the init smoke reads a product; unaffected.
- The core clone in the evals carries this branch's roadmap; once merged, US-01's row says
  `in-progress` until the next refresh – the eval relies on that (refresh after merge).
- A parallel pull request taking CR-005 or FR-31: renumber (NFR-05).
