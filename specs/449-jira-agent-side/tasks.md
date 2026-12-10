# Tasks: Agent side of the Jira overlay (#449)

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests are part of the plan (spec SC-001 to SC-006): each story's tests come with it.

## Phase 1: Setup

- [x] T001 Add the read operation `attachment_content` (`GET /rest/api/3/attachment/content/{id}`) to `OPERATIONS` and a `raw` answer to `_request`, `Jira._send` and `Jira.call` in `scripts/tracker_sync.py`
- [x] T002 Refresh the pinned extract `scripts/tests/fixtures/jira/swagger-v3.extract.json` with `scripts/jira_openapi_pin.py`, and let `scripts/tests/fake_jira.py` serve attachment content and the issue's `comment` field; extend `scripts/tests/test_tracker_sync_contract.py` for the new operation

## Phase 2: Foundational

- [x] T003 Create `scripts/tracker_read.py`: profile through `tracker_sync.read_target`, the client with `JIRA_READ_TOKEN`/`JIRA_READ_USER`, one read-only call helper that refuses any non-`read` operation, the repository name, the cache root (`XDG_CACHE_HOME`), `--json`, the exit codes of the plan
- [x] T004 Add `scripts/tracker_read.py` to `managed:` in `stacks/common/stack.yaml`

## Phase 3: User Story 1 – alarms at the start of a session (P1)

**Independent test**: a fake `gh` with a finished run and a report → `github.tracker` holds the alarms and `next` names them first.

- [x] T005 [US1] Implement `read_report` and the command `report` in `scripts/tracker_read.py` (`gh run list`, `gh run download`, the reasons)
- [x] T006 [US1] Add `github.tracker` and `tracker_step` (alarms first, then warnings) to `scripts/factory_status.py`
- [x] T007 [P] [US1] Tests of `report` in `scripts/tests/test_tracker_read.py` and of `github.tracker` and the order of `next` in `scripts/tests/test_factory_status.py`
- [x] T008 [US1] Router: `skills/af-factory/SKILL.md` step 4 and `skills/af-factory/references/status.md` (the key, the entries)

## Phase 4: User Story 2 – claim and cache (P1)

**Independent test**: against the fake Jira, `fetch 11` writes the four parts into the cache and nothing into the repository.

- [x] T009 [US2] Implement `fetch` and `clean` in `scripts/tracker_read.py` (issue checks, cache of closed intakes removed, `ticket.md`, `comments.md`, attachments up to 25 MB with safe names, `snapshot.json`, swap of a temporary directory)
- [x] T010 [P] [US2] Tests of `fetch` and `clean` in `scripts/tests/test_tracker_read.py` (no write to Jira, no file in the repository, large and unsafe attachment names, a failed fetch keeps the old cache, closed intakes cleaned, no token)
- [x] T011 [US2] `skills/af-intake/SKILL.md`: drop `kind:product`, mark the archive steps as a product's, add "Intake from Jira" (claim first, takeover, fetch, work from the cache, archive from it in a product)
- [x] T012 [P] [US2] Evals in `skills/af-intake/evals/evals.json`: claim before fetch, another assignee refused and taken over on a confirmation, no token

## Phase 5: User Story 3 – compare before the pull request (P1)

**Independent test**: `compare 11` exits 0 unchanged, 1 with the changed part, 2 when not compared.

- [x] T013 [US3] Implement `compare` in `scripts/tracker_read.py`
- [x] T014 [P] [US3] Tests of `compare` in `scripts/tests/test_tracker_read.py` (each of the four parts, no snapshot, Jira down)
- [x] T015 [US3] `skills/af-pr/SKILL.md`: the comparison for an intake branch, the stop, `Jira snapshot: not compared (<reason>)`; evals in `skills/af-pr/evals/evals.json`

## Phase 6: User Story 4 – a Jira key resolves to its work (P2)

**Independent test**: `ref AF-12` prints the row's Ref; a draft is "not registered".

- [x] T016 [US4] Implement `ref` in `scripts/tracker_read.py`
- [x] T017 [P] [US4] Tests of `ref` in `scripts/tests/test_tracker_read.py` (issue and row Refs, another repository, unregistered, 401, no token)
- [x] T018 [US4] Router: a key in `skills/af-factory/SKILL.md` and `references/paths.md`; `references/withdrawal.md` resolves keys with `ref` and the fallback; evals in `skills/af-factory/evals/evals.json`

## Phase 7: User Story 5 – "check Jira" (P2)

**Independent test**: a fake `gh` sees the dispatch on `develop` with `mode=full` and the watch of that run.

- [x] T019 [US5] Implement `check` in `scripts/tracker_read.py` (overlay, workflow file, write access, dispatch, find, watch, report)
- [x] T020 [P] [US5] Tests of `check` in `scripts/tests/test_tracker_read.py`; the router's kind "check Jira" in `skills/af-factory/references/paths.md` and an eval

## Phase 8: User Story 6 – the `**Jira**` line (P2)

**Independent test**: `check_spec_artifacts.py` fails a new spec without the line with the overlay on and passes it with the overlay off.

- [x] T021 [US6] `speckit/presets/ai-factory-base/templates/spec-sources.md` starts Sources with the `**Jira**` line; versions in `preset.yml` and `speckit/bundles/*/bundle.yml`; reinstall the preset into `.specify/presets/` and the bundle record
- [x] T022 [US6] The rule in `scripts/ci/check_spec_artifacts.py` (`sources_problem` with the project, `spec_problems` reads the profile)
- [x] T023 [P] [US6] Tests in `scripts/tests/test_spec_jira_line.py` (the rule through `spec_problems`, the template's placeholder)

## Phase 9: User Story 7 – `From #N` from `af-roadmap` (P3)

- [x] T024 [US7] `skills/af-roadmap/SKILL.md` step 4: `From #N` for a row from an intake issue; an eval in `skills/af-roadmap/evals/evals.json`

## Phase 10: Polish

- [x] T025 Read-only guard test: every `tracker_read.py` command against the fake Jira leaves `fake.writes() == []`, and the module names no write operation (`scripts/tests/test_tracker_read.py`)
- [x] T026 Docs: `docs/tech.md`, `docs/architecture.md`, `docs/structure.md`, `docs/runbooks/jira-overlay.md` (own read token), FR-57 and CR-020 rows checked
- [x] T027 `uv run generator/factory_sync.py` (af-intake now generated in core) and a test that core gets `af-intake` (`scripts/tests/test_af_intake.py`)
- [x] T028 Run the checks of `AGENTS.md` (unit, generator, sync `--check`, must coverage, doc IDs, sources, roadmap, speckit drift, spec artefacts, init smoke of the React template)

## Dependencies

- T001–T004 before every story. US1 to US5 share `tracker_read.py`: one writer at a time, in order T005, T009, T013, T016, T019.
- US6 (T021–T023) and US7 (T024) are independent of `tracker_read.py`.
- T025–T028 last.

## Implementation strategy

MVP: US1 to US3 (alarms, claim and cache, comparison), the ADR-0080 confirmation; then US4, US5, US6, US7.
