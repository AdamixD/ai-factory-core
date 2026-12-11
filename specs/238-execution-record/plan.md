# Implementation Plan: The execution record at af-pr

**Branch**: `feat/238-execution-record` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library script `scripts/execution_record.py` measures the branch through the measurement source of
T-68 (`scripts/session_sources/`, ADR-0095), adds the Spec Kit step timeline with a fallback to the branch's
commits, and writes the execution record `specs/<feature>/usage.json` (`write`) or prints its one-line form
(`line`, the lean path). `af-pr` runs it after the review gate and commits the record alone; CI `Review
record` and the state's `covers_head` treat that commit like a `review.md` commit. The scripts become
managed files of every product. ADR-0096 records the decision.

## Technical Context

**Language/Version**: Python 3.11+ (`python3`), standard library only, like `scripts/session_sources/`.

**Primary Dependencies**: `scripts/session_sources/` (`measure`, `adapters`, `repo.from_git`),
`scripts/ci/process_rules.py` (the spec directory the branch adds, as CI `Spec artefacts` and `Review record`
find it); `git`.

**Storage**: writes `specs/<feature>/usage.json`; reads the agent tools' record stores through the adapters.

**Testing**: `unittest` in `scripts/tests/test_execution_record.py` on a temporary git repository and the
synthetic session fixtures of spec 468 (`scripts/tests/fixtures/session_sources/`) or records written by the
test; `scripts/tests/test_check_review_record.py` for the record commit.

**Target Platform**: macOS, Linux, Windows (Git Bash), as the other managed scripts.

**Project Type**: a command-line tool run by `af-pr` in core and in products.

**Performance Goals**: as T-68's measurement (under a minute); the commit fallback reads one `git log`.

**Constraints**: the record holds no session content, session id or path outside the repository (spec
FR-010); unknown is `null`, never `0`; the script never stops a pull request because nothing was measured.

**Scale/Scope**: one script of about 250 lines, small changes to two checks, `af-pr`, the manifest and docs.

## Constitution Check

- I (spec-driven): full path, spec 238 with `spec.md`, `plan.md`, `tasks.md`; grilling round 1 answered
  2026-12-10; clarify found nothing the grilling left open.
- II (`docs/` living state): `docs/tech.md` (a section on the execution record, the review-record rule),
  `docs/structure.md` (the script, session sources managed), `docs/roadmap.md` (US-20 `done`, After without
  T-21), ADR-0096 and its index row; `docs/GLOSSARY.md` if it names the record.
- III (IDs): ADR-0096 reserved by the coordinator; no new FR (FR-38 covers the behaviour).
- IV (no fork of Spec Kit): no Spec Kit file touched.
- V (one source, two agents): `af-pr` is edited in `skills/af-pr/`, then `factory_sync.py` regenerates.
- VI (guardrails): no new `GR-` rule; GR-SEC-004 honoured (no secret, no content).
- VII (decisions recorded): ADR-0096 `proposed`.
- VIII (English, attributed): yes; fixtures synthetic.

No violations. Re-checked after the design: unchanged.

## Design

| File | Change |
|---|---|
| `docs/adr/ADR-0096-…md`, `docs/adr/README.md` | the decision (format, path, timing, commit, fallback, products) and its index row |
| `scripts/execution_record.py` | `write`, `line`, `check`; builds the record of [data-model.md](data-model.md) from `measure(...)`, the commit fallback and the envelope; the line of [contracts/usage-line.md](contracts/usage-line.md) |
| `scripts/ci/check_review_record.py` | `commits_after` and `fix_problem` treat `usage.json` of the record's spec directory like `review.md` (research R2) |
| `scripts/factory_status.py` | nothing: `read_review` calls `commits_after`, which now knows both files |
| `skills/af-pr/SKILL.md` (+ generated copy) | step 5b "Execution record" after the review gate; the `Usage:` line in step 4; gotcha on the record commit |
| `stacks/common/stack.yaml` | `managed:` gets `scripts/execution_record.py` and the 8 files of `scripts/session_sources/` |
| `.github/workflows/ci.yml` | Init smoke: the product runs `python3 scripts/execution_record.py --help` |
| `.github/pull_request_template.md` | "How it was checked" names the `Usage:` line |
| `scripts/tests/test_execution_record.py`, `scripts/tests/test_check_review_record.py` | spec scenarios, SC-001 to SC-004 |
| `docs/tech.md`, `docs/structure.md`, `docs/roadmap.md` | as above |

## Validation

| Scenario | Check | Result |
|---|---|---|
| US1/1–3, SC-001, SC-002 | `test_execution_record.py` `Write` (fixture branch, no store), `Steps` | pass (2026-12-10) |
| US1/4, SC-003 | `test_check_review_record.py`, `test_factory_status.py` (record-only commit after a round; one that also changes code) | pass |
| US1/5 | `test_execution_record.py` `Refusals` (`develop`, `main`, detached, no or two spec directories, bad options, unknown summary version) | pass |
| US2/1–3 | `test_execution_record.py` `Line` | pass |
| US3/1, SC-005 | `factory_init.py --product smoke` and the CI block "The product passes its own checks" run locally; the product runs `execution_record.py --help` | pass |
| SC-004 | `test_execution_record.py` (no `SENTINEL`, session id or temporary path in the record or the line) | pass |
| Quickstart 2–4 | `execution_record.py line` / `write` / `check` on this branch: Claude Code `measured`, Copilot `unavailable`, tasks and implement from the commits; `write` on `develop` exits 2 | pass |
| Local checks | script tests 1351 (27 skipped; the one failure, a path-read lint of `execution_record.py`, fixed and re-run), generator tests 380, `check_doc_ids`, `check_speckit_drift --offline`, `factory_sync --check`, `check_must_coverage --list`, `check_sources`, `check_env_files`, `check_commits`, `check_breaking`, `check_spec_artifacts`, `check_roadmap` | pass |

## Project Structure

### Documentation (this feature)

`specs/238-execution-record/`: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/usage-line.md`, `quickstart.md`, `tasks.md`, `review.md`, `usage.json` (written at `af-pr`),
`checklists/requirements.md`.

### Source Code

```text
scripts/
├── execution_record.py          new: write | line | check
├── session_sources/             T-68, now managed
└── ci/check_review_record.py    usage.json beside review.md
scripts/tests/
├── test_execution_record.py     new
└── test_check_review_record.py  record commit cases
```

## Complexity Tracking

None.
