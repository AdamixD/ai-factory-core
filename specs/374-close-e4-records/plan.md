# Implementation Plan: Close E4's records before the v0.3.0 release

**Branch**: `chore/374-close-e4-records` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Bring the roadmap, the ADRs and the registers in step with the merged E4 work and the
maintainer's decisions of 2026-12-08, and resolve the four deferred review findings that close the
`deferred-findings` gate, so the release T-40 starts from a clean router.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`skills/`, `stacks/` and `.claude/` change) |
| III. Stable IDs | Pass – T-40 to T-43 reserved by the coordinator; no new FR, CR or ADR ID |
| VIII. English | Pass (the maintainer's Polish answers quoted as data) |

## Design

1. **Roadmap** (`docs/roadmap.md`): `done` and "merged in #N" for T-36 (#353), US-32 (#357),
   T-29 (#363), T-30 (#367), US-26 (#371), T-37 (#362), T-25 (#356), T-39 (#364), US-27 (#368);
   rows T-43 and T-40 after T-39, T-41 after US-33 in E7, T-42 after US-10 in Later; E4's and
   E7's Notes record the order of T-43 and T-40 and the R4-4 decision.
2. **Decisions** (`af-adr`, `af-requirements` step 6): ADR-0073, ADR-0074, ADR-0075 `accepted`
   with a "More Information" line; CR-013 `accepted`; `implemented` with this evidence on
   `develop`:

   | Row | Spec | Merged |
   |---|---|---|
   | NFR-12 | `specs/332-breaking-change/` | #365 |
   | FR-15 | `specs/041-stage-skills-p0-p3/`, `046-stage-eval-follow-ups`, `140-invariant-vectors` | #42, #50, #141 |
   | FR-17 | `specs/045-base-preset-react-bundle/` | #47 |
   | FR-18 | `specs/046-stage-eval-follow-ups/`, `110-data-model-standard` | #50, #112 |
   | FR-22 | `specs/065-router-status-triage/`, `200-dashboard-contract` | #68, #241 |
   | FR-27 | `specs/106-work-item-types/`, `170-defects-p1-narrow-rounds` | #107, #175 |
   | FR-28 | `specs/110-data-model-standard/`, `111-data-axis-eval`, `140-invariant-vectors` | #112, #122, #141 |
   | FR-41 | `specs/194-add-stack/` | #272 |
   | FR-42 | `specs/312-data-model-package/`, `336-fastapi-data-model`, `337-er-diagrams` | #348, #357, #350 |

3. **#371 R3-1** (managed `fastapi`): `free_port(host)` moves into `scripts/http_probe.py`, the one
   network helper that `tests/test_serve.py`, `tests/test_readiness.py` and
   `scripts/image_smoke.py` already share or sit beside; `HINT` and the throwaway database move
   into a new managed `tests/databases.py` (`throwaway_database()`, a context manager), and the two
   `empty_database` fixtures become two lines each. A fixture imported into a test module would be
   shadowed by the test's parameter (ruff F811), and the template's `conftest.py` belongs to the
   product, so each test module keeps its own short fixture. `stack.yaml` lists the new file.
4. **#371 R3-2**: `scripts/system_packages.py install [FILE]` validates the list and runs
   `sudo apt-get update -q` and `sudo apt-get install -y --no-install-recommends <names>`, nothing
   for an empty list; the three jobs of `managed/fastapi.yml` run it in one line. Tests use an
   injected runner. The image keeps `names` (it installs as root, without `sudo`).
5. **#332 R4-4**: `skills/af-roadmap/SKILL.md` ("In core", "One epic per stage") and
   `references/roadmap-format.md` (after core's stage table): an area epic the maintainer schedules
   before the next stage's epic stands first in Next with its known items and becomes Now's epic at
   the stage move; the stage table and its evidence do not change. `factory_sync` regenerates the
   copies in `.claude/skills/af-roadmap/`. CI `Roadmap` checks no horizon rule, so no check changes.
6. **#368 R4-1** (correction of spec 304, immutable on the base, NFR-10): `plan.md` §4 of spec 304
   says that `scripts/ci/check_upstreams.py` is unchanged. It changed in #368: it picks the
   GR-AUTH-007 and GR-AUTH-008 hints from the validator's output for an OIDC upstream without
   `in-idp: true` or `audience`, or with `secrets`. This line is the record.
7. **GitHub** (no file): issues T-43 (#374) and T-40 (#375) under E4; #295 titled with T-42;
   Bugs #315 and #309 closed with the evidence of #348 and #357; #201 closed as split; E4 #277's
   description and title brought to its scope; E3 #183 closed. #332 and #372 close with this pull
   request.
8. **Checks**: `check_doc_ids.py`, `check_roadmap.py`, `factory_sync --check`, the script and
   generator tests, the `react` and `fastapi` smokes, the `fastapi` golden run, the dashboard.
