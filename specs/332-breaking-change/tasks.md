# Tasks: One definition of a breaking change, and a check that it carries `!`

**Input**: [spec.md](spec.md), [plan.md](plan.md)
**Tests**: required by the spec (SC-001): `scripts/tests/test_check_breaking.py`.

## Phase 1: Setup

- [x] T001 Branch `feat/332-breaking-change` from `develop` with the core extension script

## Phase 2: User Story 1 and 2 – the check (P1)

- [x] T002 [US1] [US2] Tests in `scripts/tests/test_check_breaking.py`: no signal; S1 fixture and golden; W5; new fixture; S2 managed path removed and renamed, added passes; S2 policy domain; S3 skill and agent; S4; W1–W4; W1 a managed check; a policy without a new MUST; `!` passes; the `Not breaking:` line, empty and indented; merge base; unknown base; product P1 each case, the expand case and a first schema; P2, P3; no core signal in a product; missing profile; the DDL parser on the service-order fixture
- [x] T003 [US1] [US2] `scripts/ci/check_breaking.py` (plan 1–4)
- [x] T004 [US1] [US2] CI steps in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`; the managed entry in `stacks/common/stack.yaml` (plan 5, 6)

## Phase 3: User Story 3 – one definition (P2)

- [x] T005 [US3] ADR-0074 (`proposed`), its index row and the "Refined by" cells of ADR-0060, ADR-0064, ADR-0068
- [x] T006 [US3] NFR-12 and CR-013 (`proposed`); CR-009's impact lists `product-sync.md` §4
- [x] T007 [US3] GR-GIT-008, GR-GIT-009 in `policies/git/POLICY.md` (0.3.0); `af-pr` steps 3 and 6; `uv run generator/factory_sync.py`
- [x] T008 [US3] PR templates (core, product template), `docs/tech.md`, `docs/structure.md`, `AGENTS.md`

## Phase 4: User Story 4 – runbook, version, roadmap (P3)

- [x] T009 [US4] `docs/runbooks/product-sync.md` §4 (R4-3)
- [x] T010 [US4] `cliff.toml` comment (R4-2)
- [x] T011 [US4] `docs/roadmap.md` notes separators (R3-6)

## Phase 5: Polish

- [ ] T012 Run the check on the last merges of `develop` (SC-002)
- [ ] T013 Run every check of AGENTS.md "Checks" and every `scripts/tests/*.sh` under `LC_ALL=C` (SC-003), the init smoke included
- [ ] T014 Review with `af-code-review` and record the round in `review.md`

## Dependencies

T002 before T003; T003 before T004 and T012; T005–T008 before T013; T013 before T014.
