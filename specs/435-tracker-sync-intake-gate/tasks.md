# Tasks: `tracker-sync` intake gate

**Input**: [spec.md](spec.md), [plan.md](plan.md)

Tests are requested (spec SC-001 to SC-006, plan "Tests"): each story's tests come first and fail
before its implementation.

## Phase 1: Setup

- [ ] T001 `scripts/tracker_sync.py` `OPERATIONS` + `scripts/tests/fixtures/jira/swagger-v3.extract.json`: `link_issues`, `delete_remote_link`, `delete_issue_property`, `user_property_keys`, the extract rebuilt by `scripts/jira_openapi_pin.py --from` the upstream file (same sha256) (spec FR-013)
- [ ] T002 [P] `scripts/tests/fake_github.py`: `body`, `labels`, `assignees` in the listing; issue creation and edits, comments, labels; interruptions of writes (spec FR-013)

## Phase 2: Foundational

- [ ] T003 `scripts/tests/fake_jira.py`: JQL with several `labels` terms and `status`; people's tickets with description, attachments and issue links; the four new operations; the account's property keys; every answer still validated (spec FR-013)
- [ ] T004 `scripts/tests/test_tracker_sync_contract.py`: each new operation once against the fake without violation; red before T003 serves them (spec FR-013, SC-006)
- [ ] T005 `scripts/tracker_sync.py`: `TECHNICAL_LABELS` renamed, the reserved-name rule out of `label_error`; the `GitHub` client's writes with dry-run planning; `generator/factory/profile.py` and `generator/tests/test_profile_tracker.py`, `generator/tests/test_tracker_sync_profile.py`, `scripts/tests/test_tracker_sync.py` follow (spec FR-011, FR-012)

## Phase 3: User Story 1 – a Jira intake becomes one intake issue (P1)

Independent test: a labelled ticket in "Ready for AI Intake Review" gives one issue with the converted text; an interruption at each write in turn, then a run, gives no second issue.

- [ ] T006 [US1] `scripts/tests/test_tracker_sync_intake.py`: the ADF conversion (every node kind, nesting, tables, mentions, `#N`, unknown nodes, media), the cut at the size limit, an intake end to end (title, note, markers, label `intake`, no assignee or type, registration, remote link, Jira label, AI Intake Review), interruption at each Jira and GitHub write, adoption by marker, the label created when missing and the alarm when dropped, dry-run; red before T007 (spec FR-001 to FR-005, FR-012, SC-001, SC-002)
- [ ] T007 [US1] `scripts/tracker_sync.py`: `adf_markdown`, `intake_body`, `replace_block`, the intake `Desired` in `compute`, `Projection._intake` (search, classify, in progress, adopt or create, register, `_examine`), `_create`, `_examine` and `_reconcile` for intake Refs (spec FR-001 to FR-005)

## Phase 4: User Story 2 – the intake issue follows its ticket (P1)

Independent test: changes before a claim reach the block; after a claim, one comment per change; the closed issue sets Done with its resolution.

- [ ] T008 [US2] `scripts/tests/test_tracker_sync_intake.py`: the block and the title follow an unclaimed ticket and the text outside the markers stays; a claimed ticket gives one comment per change and none without; markers removed → alarm; Done, Won't Do, Duplicate after the issue closes; a manual move corrected; a ticket changed after its issue closed → no write; an intake issue that GitHub no longer returns → reported, no new issue; red before T009 (spec FR-005, FR-006, SC-003)
- [ ] T009 [US2] `scripts/tracker_sync.py`: `Projection._follow` (search of registered intakes, compare, edit or comment, fingerprints in the register entry) (spec FR-006)

## Phase 5: User Story 3 – "not this product" (P2)

Independent test: an intake issue labelled `wrong-product` releases its ticket to Refining; another repository's bot then takes it.

- [ ] T010 [US3] `scripts/tests/test_tracker_sync_intake.py`: release from a closed and from an open issue, interrupted at each write then finished, one comment; a second repository takes the ticket and removes `wrong-product`; red before T011 (spec FR-008, SC-004)
- [ ] T011 [US3] `scripts/tracker_sync.py`: `Projection._release` and the release list of `compute` (spec FR-008)
- [ ] T012 [P] [US3] `skills/af-intake/SKILL.md` section "Not this product" and `skills/af-factory/references/paths.md` route; an eval case in `skills/af-intake/evals/evals.json` (refusal when handed over, the commands on a yes); regenerate with `uv run generator/factory_sync.py` (spec FR-009)

## Phase 6: User Story 4 – tickets nobody can take (P2)

Independent test: none, several and an unknown label warn without a write; another known repository's label and `outside-repo` are silent.

- [ ] T013 [US4] `scripts/tests/test_tracker_sync_intake.py`: the warnings with two registers on the account; red before T014 (spec FR-007, SC-005)
- [ ] T014 [US4] `scripts/tracker_sync.py`: the known labels from the account's property keys, the classification and the warnings (spec FR-007)

## Phase 7: User Story 5 – work linked to its intake ticket (P3)

Independent test: a Bug issue and a row's issue starting with `From #N` give one "relates to" link each.

- [ ] T015 [US5] `scripts/tests/test_tracker_sync_intake.py`: the link from a Bug and from a row's issue, once over two runs; `From #N` of a non-intake issue → nothing; red before T016 (spec FR-010)
- [ ] T016 [US5] `scripts/tracker_sync.py`: `intake` on `Desired`, `_differs`, `linkIssues` after reading `issuelinks` (spec FR-010)

## Phase 8: Polish & cross-cutting

- [ ] T017 Rename the GitHub label `af-intake` → `intake` in `scripts/withdraw.py`, `scripts/factory_status.py`, `skills/af-triage/`, `skills/af-factory/references/`, `skills/af-roadmap/references/roadmap-format.md`, `skills/af-intake/SKILL.md`, the evals and their `gh` stub, `stacks/common/template/`, `AGENTS.md`, and their tests; a test that no script, skill or template names the label `af-intake`; regenerate (spec FR-011)
- [ ] T018 [P] `stacks/common/managed/tracker-sync.yml` `issues: write` and the header comment; `scripts/tests/test_tracker_sync_workflow.py` (spec FR-013)
- [ ] T019 [P] Docs: `docs/tech.md`, `docs/architecture.md`, `docs/runbooks/jira-overlay.md`, `docs/GLOSSARY.md`, `docs/structure.md`; `docs/roadmap.md` US-37 `done` (plan "Docs")
- [ ] T020 Checks of `AGENTS.md` "Checks", the init and React template smoke; `af-code-review`

## Dependencies

T001 → T003 → T004; T002, T005 before T006. US1 (T006–T007) before US2, US3, US4 and US5, which
are independent of each other. T017 after T012 (both edit `skills/af-intake/SKILL.md`). T020 last.

## Parallel examples

- T002 with T001.
- T012 (skills) with T010–T011 (bot); T018 and T019 with any story after US1.

## Implementation strategy

MVP is US1 + US2 (P1): intake issues that follow their tickets. US3 and US4 make shared projects
safe; US5 adds the link. The rename (T017) lands in the same pull request, since the bot writes the
new label from its first issue.
