# Tasks: Invariant vectors from the prototype (P1) to the backend (P4)

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 [US3] `stacks/common/managed/invariant-vectors.schema.json` (FR-001)
- [x] T002 [US3] `scripts/ci/check_vectors.py` and `scripts/tests/test_check_vectors.py` (FR-003)
- [x] T003 [US3] `stacks/common/stack.yaml` (managed schema and check), `stacks/common/template/tests/vectors/README.md`, `stacks/common/managed/ci.yml` step in `Contract` (FR-002, FR-004, FR-012)
- [x] T004 [US2] `stacks/react/template/src/domain/invariants.ts`, `src/test/vectors.ts`, `src/domain/invariants.test.ts`, `src/test/vectors.test.ts`; `ajv` in `package.json` and `package-lock.json` (FR-005, FR-006, FR-012)
- [x] T005 [US2] `stacks/react/sections/structure.md`, `stacks/react/sections/tech.md` (FR-011)
- [x] T006 [US1] `af-prototype` `SKILL.md` and `references/build.md` (FR-007)
- [x] T007 [US4] `af-derive-model` `SKILL.md` (derive, change) and `references/contract-rules.md` (FR-008, FR-009)
- [x] T008 [US1, US4] Fixture docstring (`skills/af-roadmap/evals/fixture/fixture.py`); evals: `af-prototype` `en-build-story`, new `pl-rule-without-vector`; `af-derive-model` `en-derive-ui` extended as the P3 case (FR-010)
- [x] T009 [US3] Core `ci.yml` Init smoke: schema, README, check, `Contract` step, run of the check (FR-004)
- [x] T010 `docs/tech.md`, `docs/structure.md`, the common template's `docs/structure.md`, `docs/tech.md`, `AGENTS.md`, GLOSSARY (FR-011)
- [x] T011 `uv run generator/factory_sync.py --check`; template smoke locally (`factory_init` + `stack_smoke.py --stack react`) (SC-002, SC-003)
- [x] T012 Run the new and changed evals; results in `evals-results.md` (FR-010, SC-001, SC-004)
- [ ] T013 Every check in `AGENTS.md`; SC-005 grep; review with `af-code-review`; `af-pr`

## Dependencies

T001 → T002 → T003 → T009; T001 → T004 → T005; T006 and T007 after T004 (they name its files);
T008 after T006 and T007; T011 after T001–T010; T012 after T011; T013 last.
