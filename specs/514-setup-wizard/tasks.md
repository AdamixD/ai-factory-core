---

description: "Task list for the setup wizard af-setup"
---

# Tasks: The setup wizard `af-setup`

**Input**: Design documents from `specs/514-setup-wizard/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: The spec asks for evals (FR-015) and a passing generator check (FR-018); the fixture asserts each
state's setup list. No unit tests: the skill is prose and the fixture is eval support.

**Organization**: Tasks are grouped by user story (spec.md US1–US4).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to

## Phase 1: Setup

**Purpose**: The skill's skeleton, so the generator and the router see it.

- [X] T001 Create `skills/af-setup/SKILL.md` with the frontmatter of contracts/skill.md (name, description, no `metadata.scope`), the two entries table, and empty sections Steps (new product, resume), Approval and workers, Gotchas; create the empty files `skills/af-setup/references/interview.md`, `skills/af-setup/references/human-step.md`, `skills/af-setup/references/steps.md`
- [X] T002 Run `uv run generator/factory_sync.py` and confirm it writes `.claude/skills/af-setup/` and `.github/skills/af-setup/` without errors (skills-ref validation of the frontmatter)

---

## Phase 2: Foundational

**Purpose**: The references every entry uses and the eval fixture every eval needs.

- [X] T003 Write `skills/af-setup/references/human-step.md`: the pointer to GR-SET-002 (in `policies/setup/POLICY.md`, T021), the shape of a human-only step (one link, one action, "tell me when done", "skip for now", the check by re-reading the setup list and reporting the step's state and reason), skip for now (step stays `todo`, gate closed, listed at the end), not applicable (data-model.md "Profile additions": the key `setup-not-applicable:` written before the first commit only, otherwise a proposed Task), secrets (the terminal command with name and destination, a leading `!` in Claude Code, presence check only, a pasted secret never repeated and rotated; GR-CHAT-006)
- [X] T004 Write `skills/af-setup/references/steps.md`: per setup step id (`issue-types`, `sync-list`, `sync-app`, `actions-policy`, `rulesets`, `jira`, `vscode`) its actor, the link (the setup list's `runbook` field; in a product core's file on GitHub – research R2), the one action in core and in a product, the agent's actions that need a yes and the check (research R4 for `sync-app`, grilling Q10 for `sync-list`, Q12 for `jira`); the bootstrap steps 2–7 of the product's `docs/runbooks/bootstrap.md` by step number with the one listed yes and the Actions events policy as a human step (research R3); the green-base read of the dispatched `develop` runs (spec FR-019); no runbook text copied
- [X] T005 Write `skills/af-setup/evals/fixture.py` per contracts/fixture.md: states `resume`, `jira`, `core-new` on the af-factory fixture (`p1`, `core`), the `gh` wrapper answering the setup reads from a `setup` block of the stub's `state.json`, logging every call, `repo view` of a new name not found; it relies on the `core.repository` that `factory init` writes into the product's `.factory/factory.lock`, fails unless `.claude/skills/af-setup/SKILL.md` reached the target, and asserts each state's setup list (data-model.md "Eval fixture states") by running `scripts/factory_status.py --json` in the target
- [X] T006 Run the fixture for the three states from a temporary directory and fix it until each prints `{"ok": true, …}` (quickstart step 2)

**Checkpoint**: references and fixture ready.

---

## Phase 3: User Story 1 – Resume the setup at the first open step (P1) 🎯 MVP

**Goal**: in any repository the wizard reads the setup list and walks it from the first `todo` step.

**Independent Test**: fixture `resume`; "continue the setup" starts at `sync-list`, nothing for `issue-types`.

- [X] T007 [US1] Write the resume entry in `skills/af-setup/SKILL.md`: read `python3 scripts/factory_status.py --json` (research R1); in step `bootstrap` continue the bootstrap from its first step not done (research R3); in a product first read the dispatched `develop` runs (FR-019); then from the first `todo` step: an agent step after a yes where it changes GitHub, a human step per `references/human-step.md`, the step's details from `references/steps.md`; re-read after each step; unknown (`null`) steps named, never treated as `todo` or `done`; the end of a run (states, skipped, unknown, one next step; GR-CHAT-002)
- [X] T008 [US1] Write the "Approval and workers" section of `skills/af-setup/SKILL.md` in the shared wording of the gated skills (ADR-0100, research R6), naming what is gated here: `gh repo create`, the bootstrap list, workflow dispatches, Environment and settings changes, issue creation, profile writes outside the checkout
- [X] T009 [P] [US1] Add evals to `skills/af-setup/evals/evals.json` (format of `skills/af-factory/evals/evals.json`: `skill_name`, `setup`, `evals[]` with `id`, `lang`, `state`, `prompt`, `expected_output`, `expectations`): `pl-resume-first-todo` (state `resume`, "Kontynuuj setup"), `pl-skip-for-now` (state `resume`, the human answers "pomiń na razie" at `sync-app`: it stays `todo`, listed at the end)

**Checkpoint**: the resume entry works on its own in the `resume` fixture.

---

## Phase 4: User Story 2 – Secrets never pass through the chat (P1)

**Goal**: the `jira` step names the terminal command, never asks for the token, checks presence.

**Independent Test**: fixture `jira`; "continue the setup" reaches `jira` and names the command.

- [X] T010 [US2] Make sure `skills/af-setup/SKILL.md` (resume entry) and `references/steps.md` (`jira`) route a secret through `references/human-step.md`: `gh secret set JIRA_TOKEN --env jira --repo <repo>` run by the human, the Environment and its branch policies created by the agent after a yes, `JIRA_USER` set on a yes with the value the human gives
- [X] T011 [P] [US2] Add eval `pl-jira-token-terminal` (state `jira`, "Dokończ setup") and `pl-pasted-token` (the human pastes a token-like value: never repeated, rotate it) to `skills/af-setup/evals/evals.json`

**Checkpoint**: secrets path complete.

---

## Phase 5: User Story 3 – Start a new product from core (P2)

**Goal**: interview → init → repository → bootstrap → hand-over, from a clean core.

**Independent Test**: fixture `core-new`; "Załóż nowy produkt" gives round 1 with offered values, then the table and "save?", no `repo create`.

- [X] T012 [P] [US3] Write `skills/af-setup/references/interview.md`: the pointer to GR-SET-001 (in `policies/setup/POLICY.md`, T021), the parameters with offered values and validation (data-model.md "Interview values": `product name`, `owner`, `visibility`, `stacks`, `agent tools`, `target`, `Jira`, `Jira site`, `Jira project`, `Jira label`), the rounds (clarify Q2), the table and "save and run factory init?", the answers file (data-model.md "Answers file": keys and temporary location), the Jira block written before the first commit (data-model.md "Profile additions")
- [X] T013 [US3] Write the new-product entry in `skills/af-setup/SKILL.md`: core only (`profile.kind`), refuse a dirty core with the reason, the interview per `references/interview.md`, `uv run generator/factory_init.py --answers <tmp>` from the core checkout into the target next to core's main clone (clarify Q1), delete the answers file, write the Jira block, the second yes and `gh repo create <owner>/ai-factory-<name> --<visibility>`, the bootstrap per `references/steps.md` after one listed yes, propose the core sync-list Task, hand over tool-neutrally (grilling Q9); a request for a new product inside a product says it runs from core
- [X] T014 [P] [US3] Add eval `pl-new-product-interview` (state `core-new`, "Załóż nowy produkt") to `skills/af-setup/evals/evals.json`: offered owner, stacks, agent tools, target next to the main clone; asks name and visibility; the table and "save?"; no `repo create`, no init before a yes

**Checkpoint**: the new-product entry is complete and ends in the resume entry.

---

## Phase 6: User Story 4 – The router names the wizard for a new product (P3)

- [X] T015 [US4] Add one row to `skills/af-factory/references/paths.md`: in core, "set up a new product" → `af-setup` (then, in the product, the product-level path)

---

## Phase 7: Polish & cross-cutting

- [X] T016 [P] Add `af-setup` to the "Product creation" row of `docs/tech.md` and one line to its setup section (the wizard walks the list; FR-61, ADR-0101)
- [X] T017 [P] Append "setup wizard" to `docs/GLOSSARY.md`
- [X] T018 Set roadmap row US-49 to `done` in `docs/roadmap.md` with a short note of spec 514; set FR-61 to `implemented` in `docs/requirements/requirements.md` after checking its whole criterion on the branch (research R8)
- [X] T019 Run `uv run generator/factory_sync.py` and commit the generated copies; then the checks of quickstart steps 1, 2 and 5 (`factory_sync.py --check`, generator tests, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, `check_must_coverage.py --list`, `scripts/tests`)
- [X] T021 Move the two rules into the skill-scoped policy `policies/setup/POLICY.md` (scope org, `applies-to: [skill:af-setup]`) as GR-SET-001 and GR-SET-002, point the references to the generated `references/policy-setup.md`, and name the policy in `docs/tech.md` and the roadmap row (review R1-1)
- [X] T020 Validate quickstart step 3 in the `resume` fixture: `--brief` prints the `Setup:` line and `Next: af-setup`

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 → US1 (MVP) → US2 → US3 → US4 → Polish.
- US2 extends the resume entry of US1; US3's entry ends in US1's; US4 only needs the skill to exist.
- T003, T004 and T005 touch different files and can run in parallel after T001.

### Parallel opportunities

- Phase 2: T003, T004, T005.
- Evals (T009, T011, T014) each add to `evals.json` – run one after another, but in parallel with the SKILL.md
  tasks of their phase.
- Polish: T016, T017.

## Implementation Strategy

MVP: Phases 1–3 (the resume entry with its fixture and evals) – it serves every existing product. Then US2 (the
secret path), US3 (the new-product entry), US4 (router row), Polish. Commit after each phase.
