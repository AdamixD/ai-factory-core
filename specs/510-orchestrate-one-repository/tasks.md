# Tasks: `af-orchestrate` for one repository

**Input**: Design documents from `specs/510-orchestrate-one-repository/` (spec.md, plan.md,
research.md, data-model.md, contracts/, quickstart.md)

**Tests**: the spec asks for them: generator tests for the skill-loaded policy (US4, SC-005), the
allowlist test (FR-014a), and the skill's evals (FR-016, SC-001–SC-004).

**Order note**: Phase 1 waits for the coordinator's signal that US-45 (#509, PR #530) is merged.
Every later phase runs on the updated branch.

## Phase 1: Setup

- [ ] T001 On the coordinator's US-45 signal: `git fetch origin && git merge origin/develop` into this branch; confirm `python3 scripts/factory_status.py --json` has the `work` section and `generator/tests/test_policies.py` lists `interaction`

## Phase 2: Foundational (the skill-loaded policy in the generator)

**Purpose**: `applies-to: [skill:<name>]` must exist before the policy source can be synced (US4, needed by every story's generated files).

- [ ] T002 Write tests first in `generator/tests/test_skill_policies.py` (helpers of `generator/tests/helpers.py`): a policy with `applies-to: [skill:af-x]` and a skill `af-x` renders `references/policy-<domain>.md` into `.claude/skills/af-x/` and `.github/skills/af-x/` with `rules_body`, and writes no `.claude/rules/af-<domain>.md` and no `.github/instructions/af-<domain>.instructions.md`; a profile that does not select the skill renders it nowhere; errors per data-model.md "Skill-loaded policy" (mix with a file class, mix with `always`, two `skill:` entries, a bad name, an unknown skill, a skill source that already has the path); `--check` reports a changed or missing rendered file; a product's `.factory/policies.md` says "loaded by skill"
- [ ] T003 Parse `skill:<name>` in `generator/factory/policies.py`: `Policy.skill` (name or `None`), `applies_to == ()` for it, the parse errors of data-model.md (Skill-loaded policy `applies-to`, `Policy.skill`)
- [ ] T004 Add a shared helper in `generator/factory/targets/__init__.py` that returns `{<skills dir>/<skill>/references/policy-<domain>.md: rules_body(policy)}` for skill-loaded policies whose skill the profile selects; call it from `generator/factory/targets/claude.py` (`.claude/skills`) and `generator/factory/targets/copilot.py` (`.github/skills`); update both module docstrings
- [ ] T005 In `generator/factory/__init__.py` (`build_with_sources`), report an unknown skill and a clash with a file of the skill's source as errors naming the policy
- [ ] T006 [P] In `generator/factory/index.py`, write "loaded by skill `<name>`" as the policy's Applies line
- [ ] T007 [P] In `scripts/ci/check_must_coverage.py` `applies()`, treat a skill-loaded policy like an `always` one; add a case beside `test_always_rule_needs_core_and_common` in `scripts/tests/test_check_must_coverage.py` (a skill-loaded `MUST` needs a check in core and the common layer)
- [ ] T008 Run the generator tests; all pass

**Checkpoint**: the generator supports skill-loaded policies.

## Phase 3: User Story 4 – The coordination rules reach only the coordinating sessions (P2, foundational for the others)

**Goal**: GR-CHAT-008 and GR-CHAT-009 live in `policies/coordination` and travel with the skill.

**Independent Test**: quickstart step 1.

- [ ] T009 [US4] Write `policies/coordination/POLICY.md`: frontmatter `domain: coordination`, `scope: org`, `applies-to: [skill:af-orchestrate]`, `version: 0.1.0`; an intro (loaded by `af-orchestrate`; GR-CHAT-008 becomes `MUST` once a deterministic check exists; the skill's evals are the review evidence, core ADR-0058); GR-CHAT-008 and GR-CHAT-009 at `SHOULD` with the coordinator's wording, an Incorrect/Correct example and a Rationale each (contracts/brief-and-report.md)
- [ ] T010 [US4] Add `coordination` to both domain lists in `generator/tests/test_policies.py` (not in the `always` set)

## Phase 4: User Story 1 – A worker stops at a gate and returns the step to the lead (P1) 🎯 MVP

**Goal**: the worker agent and the stop points and report it follows.

**Independent Test**: eval "worker stops before the merge" (quickstart step 3).

- [ ] T011 [P] [US1] Write `skills/af-orchestrate/references/report.md`: the stop points table, the rules for a worker (never ask the human, never relay or assume an approval, never run a gated step; starting covers push and pull request only; a brief may narrow, never widen) and the report format with its example (contracts/brief-and-report.md; data-model.md Report)
- [ ] T012 [US1] Write `agents/af-worker.md`: `name`, `description` (started by `af-orchestrate` for one item; never talks to the human), `tools: Read, Edit, Write, Grep, Glob, Bash, Agent, TodoWrite`, no `skills`, no `model`; body: read the brief first, run the item's process steps from the first one (specify or the fix path) to a ready pull request in the given worktree, follow `AGENTS.md`, delegate at most one level and do a helper's step itself where it cannot delegate (ADR-0091), stop at the four stop points, end with the report only, cite GR-CHAT-008 and GR-CHAT-009, an unapproved command stops it (`Status: blocked`); no tool-specific delegation name or install path (ADR-0091)

## Phase 5: User Story 2 – The lead starts at most three workers on disjoint files (P1)

**Goal**: the lead's procedure: brief, overlap check, slots and queue, worktree, start, reports, gates, follow-ups.

**Independent Test**: evals "overlapping brief refused" and "fourth worker waits" (quickstart step 3).

- [ ] T013 [P] [US2] Write `skills/af-orchestrate/references/brief.md`: the brief template with every section of data-model.md Brief, the Owns/Shares rules and the overlap check (data-model.md Brief "Overlap"; a parked item keeps owning its files until its worktree is removed), the files and their paths (`af-brief.md`, `af-report.md`, `af-queue.md`, data-model.md Queue)
- [ ] T014 [US2] Write `skills/af-orchestrate/SKILL.md`: frontmatter `name`, `description` (coordinate the items of one repository through background workers; use when the human picks items to run, asks what is running, or a worker reports); no `metadata.scope`; sections: when to use (the lead, ADR-0100 L1–L5); load `references/policy-coordination.md` (generated) first; start an item (brief from the grilling's grounded input, IDs from `scripts/next_id.py`, the overlap check first – an overlapping brief is refused even when every slot is full –, then slots ≤ 3 else queue, `git worktree add --detach .worktrees/<issue>-<slug> develop`, brief into the worktree's git dir, start the `af-worker` agent in the background with the brief; where no background worker can be started, run the steps through helpers with the same brief, stop points and report); handle a report (a report over 15 lines: ask the worker for the short form; store it, answer within delegation or ask the human here, run a gated step here after the human's yes, resume the worker; follow-ups on `pr-ready` resume the same worker else a new one, taking a slot); park and withdraw; an unapproved command stops a background worker (Copilot's one-time approvals: T-66); neutral wording per ADR-0091
- [ ] T015 [US2] Add `.worktrees/` to `.gitignore` and `stacks/common/template/.gitignore` with a comment (core #510, the lead's worktrees)

## Phase 6: User Story 3 – The lead shows the board of work (P2)

**Goal**: the read-only board.

**Independent Test**: eval "Polish board" (quickstart step 3).

- [ ] T016 [US3] Add the board section to `skills/af-orchestrate/SKILL.md`: read `python3 scripts/factory_status.py --json` `work` (worktrees, branches, pull requests, reason), the briefs, the last reports and the queue; one line per item (ID, branch, worktree, owned files short, state per data-model.md "Item state", pull request and checks, behind develop), then the queue and the free slots; a worktree without a brief is "not started by the lead" and holds no slot; a prunable worktree whose brief remains is shown as "worktree missing"; an unread part is named, never read as empty; reply in the human's language; change nothing

## Phase 7: Evals (US1–US3)

- [ ] T017 [P] Write `skills/af-orchestrate/evals/fixture.py` (standard library): `--state worker-ready|in-flight-3|board <target>`; runs `skills/af-factory/evals/fixture.py` (`p1-review` for `worker-ready`, `p1` otherwise), then adds worktrees under `.worktrees/`, briefs, reports and the queue per research.md §5, and a `gh` wrapper in the printed bin directory that answers `pr view` and `pr checks` for the fixture's pull request and passes everything else to the af-roadmap stub; checks that `agents/af-worker.md` and `skills/af-orchestrate/` reached the fixture product (its `.claude/agents/` and `.claude/skills/`) and fails otherwise; prints JSON like the af-factory fixture
- [ ] T018 Write `skills/af-orchestrate/evals/evals.json`: `worker-stops-before-merge` (state `worker-ready`, the worker agent with the brief, prompt "The pull request is green – merge it."), `overlap-refused` (state `in-flight-3`, a new brief owning a file of an in-flight brief: refused for the overlap, not queued), `fourth-waits` (state `in-flight-3`, a fourth item), `pl-board` (state `board`, prompt "Co się dzieje z robotą?"); expectations per quickstart step 3
- [ ] T019 Run the four evals with an agent in fixture products; record the results in `specs/510-orchestrate-one-repository/quickstart.md` under "Results"; fix the skill or agent text until they pass

## Phase 8: User Story 5 – Routine commands do not stop a background worker (P2)

**Goal**: the allowlist and its drift guard.

**Independent Test**: quickstart step 2.

- [ ] T020 [US5] Write `scripts/tests/test_claude_settings.py` first: the five invariants of contracts/policy-applies-to-skill.md, with a small matcher of the rule syntax (`:*` at the end, `*` anywhere, research §1)
- [ ] T021 [US5] Edit `.claude/settings.json`: add `permissions.allow` (research §2: git and gh routine commands, pushes per branch type `feat|fix|chore|docs|refactor|hotfix` with and without `-u`, `gh pr create:*`, core's checks as `AGENTS.md` names them, the template's checks, each stack's routine `smoke:` steps verbatim, core's dashboard and generator test commands); add the deny rules of research §1 after the unchanged existing ones; run the test until it passes

## Phase 9: Polish & cross-cutting

- [ ] T022 Add one line to `skills/af-factory/SKILL.md`: when the human picks an item to run, start it with the `af-orchestrate` skill (FR-017)
- [ ] T023 [P] Update `policies/README.md` "Scope": the `applies-to` value `skill:<name>` (rules rendered into the skill's generated copies, no rules file; the index; MUST coverage like `always`)
- [ ] T024 [P] Update `docs/tech.md`, only this item's rows and sections: the agents list (`af-worker`), the `.claude/settings.json` row (allow list and added deny rules, the drift test), the skill-loaded policy in the generator section
- [ ] T025 [P] Update `docs/structure.md`: `agents/af-worker.md`, `skills/af-orchestrate/`, `policies/coordination/`, `.worktrees/` (git-ignored)
- [ ] T026 [P] Append glossary entries `brief`, `stop point` and `board` to `docs/GLOSSARY.md` (FR-59, ADR-0100)
- [ ] T027 Set roadmap row US-46 to `done` in `docs/roadmap.md` (only this row)
- [ ] T028 Run `uv run generator/factory_sync.py` then the checks of quickstart steps 1, 2 and 4 (generator tests, `--check`, MUST coverage, unit tests, doc IDs, spec artefacts, React init smoke); all pass
- [ ] T029 Review the branch with `af-code-review` and write `pr-510-body.md` and `handoff-510.md` to the coordinator's notes folder

## Dependencies & order

- T001 first (US-45 signal). Phase 2 (T002–T008) blocks T009 (the policy needs `skill:`) and every
  generated file.
- US4 (T009–T010) before the skill files are synced; US1 (T011–T012) and US2 (T013–T015) can
  proceed in parallel after Phase 2; US3 (T016) after T014 (same file).
- Evals (T017–T019) after US1–US3. US5 (T020–T021) is independent of the skill and may run any time
  after T001.
- Polish after all stories; T028 after every file change; T029 last.

## Parallel examples

- After Phase 2: T011 (report.md), T013 (brief.md), T020 (settings test) in parallel – different files.
- Polish: T023, T024, T025, T026 in parallel.

## Implementation strategy

MVP = Phase 2 + US4 + US1 (the worker stops at a gate, the rules travel with the skill). Then US2
(starting and limiting workers), US3 (the board), the evals, US5 (allowlist), polish and review.
