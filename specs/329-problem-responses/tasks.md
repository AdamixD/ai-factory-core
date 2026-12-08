# Tasks: `fastapi` problem responses from the first pilots (T-30)

**Input**: [spec.md](spec.md), [plan.md](plan.md)
**Tests**: required by the spec (FR-005, SC-001, SC-002): the rule tests are written before the code
and fail on the current template.

## Phase 1: User Story 1 – an oversize body is a problem document (P1)

- [ ] T001 [US1] Tests in `stacks/fastapi/template/tests/rules/test_error_rules.py`: declared oversize at the application limit, streamed oversize, declared oversize at an operation's own lower limit (each 413, `application/problem+json`, title "Content Too Large"); a body within the limit is handled; `MAX_BODY_SIZE` sets the limit; `FastAPI(...)` itself has no `max_body_size`
- [ ] T002 [US1] `stacks/fastapi/template/app/core/settings.py`: `max_body_size: int = 10485760`; `.env.example`: a commented `MAX_BODY_SIZE` line
- [ ] T003 [US1] `stacks/fastapi/template/app/core/problems.py`: `BodyLimit` (plan 1, 2)
- [ ] T004 [US1] `stacks/fastapi/template/app/main.py`: install `BodyLimit` with `Settings.max_body_size` (plan 3)

## Phase 2: User Story 2 – one malformed-body status (P1)

- [ ] T005 [US2] Tests: both malformed bodies answer `MALFORMED_BODY_STATUS` with pointer `""` and code `json_invalid`; the same with the constant patched to 400; a well-formed invalid body stays 422
- [ ] T006 [US2] `problems.py`: `MALFORMED_BODY_STATUS` and the shared malformed-body answer in `_validation_error` and `_http_error` (plan 5)

## Phase 3: Skills and docs

- [ ] T007 `skills/af-derive-model/references/contract-rules.md` row Errors and `SKILL.md` step 6; `skills/af-fastapi/SKILL.md` error lines and the body-limit bullet; `stacks/fastapi/sections/tech.md` row Errors (plan 7)
- [ ] T008 `docs/roadmap.md`: T-30 `in-progress`
- [ ] T009 `uv run generator/factory_sync.py` and `--check`

## Phase 4: Polish

- [ ] T010 Run every check of AGENTS.md "Checks": script and generator tests, sync check, must coverage, doc IDs, sources, env files, commit and spec-artefact checks, every `scripts/tests/*.sh`, the `fastapi` template smoke and the golden slice
- [ ] T011 Self-review (`af-code-review` axes spec, standards, contract) and `review.md`; PR body for the coordinator

## Dependencies

T001 before T002–T004; T005 before T006; T003 and T006 touch the same file (sequential). T007–T009
after Phase 2. T010 after all; T011 last.
