# Tasks: A patch release from main after a hotfix

**Input**: Design documents from `specs/448-patch-release-after-hotfix/` (spec.md, plan.md)
**Tests**: requested (spec SC-002, SC-004; ADR-0085 Confirmation) – each story's tests come first.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Give the fake `gh` pull requests by number (`FAKE_GH_PRS`, a JSON object; `FAKE_GH_PR` keeps working) in `scripts/tests/test_release.py`

## Phase 2: Foundational

- [X] T002 Add `HOTFIX_SUBJECT`, `FIX_SUBJECT`, the `Hotfix` record and `hotfix_commits(remote, tag, repo)` (plan R2: one parent, subject, `gh pr view` merged, base `main`, head `hotfix/<N>-…`, merge commit; refusals name the commit; `fix!:` refuses) in `scripts/release.py`
- [X] T003 Add `--hotfix` to the `prepare` and `publish` parsers and name the mode in the module docstring in `scripts/release.py`

## Phase 3: User Story 1 – Release a hotfix as a patch (P1)

**Goal**: `prepare --hotfix` writes the next patch's section on `develop`'s release-prep branch; `publish --hotfix` tags the tip of `main`.
**Independent test**: `v0.1.0` on `main`, `feat!` on `develop`, one or two hotfix squashes on `main` → `[0.1.1]` on `chore/<R>-release-v0.1.1`, then `v0.1.1` on `main`'s tip with the notes, release issue closed, epic open.

- [X] T004 [US1] Tests `HotfixPrepare`: the next patch while `develop` holds `feat!`, the branch from `develop`, the section from `main`'s hotfixes only, the release row `done` and the epic row unchanged, two hotfixes in one patch, in `scripts/tests/test_release.py`
- [X] T005 [US1] Tests `HotfixPublish`: the tag on `main`'s tip with `develop`'s section as message and notes, the Release published, the release issue closed and no epic, in `scripts/tests/test_release.py`
- [X] T006 [US1] Implement the `--hotfix` branch of `prepare` (version `next_patch`, range `<tag>..<remote>/main`, gate without the epic rule) in `scripts/release.py`
- [X] T007 [US1] Implement the `--hotfix` branch of `publish` (target the tip of `<remote>/main`, notes from `<remote>/develop`, `close_issues` reading the release issue at `<remote>/develop`) in `scripts/release.py`

## Phase 4: User Story 2 – Refuse what is not a hotfix release (P1)

**Goal**: every case of spec US2 exits 1 and leaves no branch, tag or Release.
**Independent test**: each refusal below in the throwaway repository.

- [X] T008 [US2] Tests: no commit since the tag; a merge commit, another subject, a pull request from another head, not merged or unreadable; a `fix!:` hotfix; `prepare --hotfix --version`; `publish --hotfix` with another version, without the section, with a hotfix missing from the section – each exit 1 with nothing created, in `scripts/tests/test_release.py`
- [X] T009 [US2] Implement the version check and the "every hotfix's `#<PR>` in the section" check of `publish --hotfix`, and the `--version` refusal of `prepare --hotfix`, in `scripts/release.py`

## Phase 5: User Story 3 – The next release does not repeat a released hotfix (P2)

**Goal**: the usual `prepare` leaves out `develop`'s `fix: #N` of a released hotfix and logs it.
**Independent test**: after `v0.1.1` tags a hotfix of #N, the usual `prepare` writes `[0.2.0]` without `develop`'s `fix: #N` and logs it; another fix stays.

- [X] T010 [US3] Tests `LeavesOutReleasedFixes` in `scripts/tests/test_release.py`
- [X] T011 [US3] Implement `released_fixes(remote, tag)` and pass `--skip-commit` to both git-cliff calls of the usual `prepare`, logging each, in `scripts/release.py`

## Phase 6: Polish & Cross-Cutting

- [X] T012 [P] Runbook section "Patch release after a hotfix" (from a `develop` checkout; the release Task; prepare, prep pull request, publish; `main`'s `CHANGELOG.md` catches up) and the left-out fixes in "Prepare" in `docs/runbooks/release.md`
- [X] T013 [P] "Release versioning": the hotfix rows and the left-out fixes in `docs/tech.md`
- [X] T014 [P] After a `--hotfix` merge, name the patch release (runbook) in `skills/af-merge/SKILL.md`; regenerate with `uv run generator/factory_sync.py`
- [X] T015 FR-56 `implemented` (spec 448) in `docs/requirements/requirements.md`; T-61 `done` in `docs/roadmap.md`
- [X] T016 Run the checks of AGENTS.md that the change touches: `test_release.py`, all `scripts/tests`, `factory_sync.py --check`, `check_doc_ids.py`, `check_sources.py`, `check_roadmap.py`, `check_spec_artifacts.py`, `check_commits.py`
- [X] T017 [US3] Review round 1 (R1-1 to R1-8): only the twin of each hotfix released since the last release merge, no `fix!:`, the left-out commits in the commit message, the shared helpers, the docs, in `scripts/release.py`, `scripts/tests/test_release.py`, `docs/`

## Dependencies

- T001 → the test tasks; T002–T003 → every story.
- US1 (T004–T007) before US2 (T008–T009): the refusals extend the same branches.
- US3 (T010–T011) depends only on Phase 2's patterns; it can follow US1 in parallel.
- Phase 6 after the stories; T012–T014 in parallel.

## Implementation Strategy

MVP: Phases 1–4 (the patch can be released and refuses safely); US3 before the pull request,
because `v0.4.0` follows `v0.3.5`.
