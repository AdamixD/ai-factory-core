# Implementation Plan: Mirror the issue body into the Jira ticket description

**Branch**: `feat/523-jira-description` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/523-jira-description/spec.md`

## Summary

`tracker-sync` gives every ticket it registers a description built from its issue's body (or the row's Item and
Notes): a standard-library GitHub Markdown → Atlassian document converter in `scripts/tracker_sync.py`, a footer,
and the creating call. The register entry gains two fingerprints – `d` of the document the bot computed, `j` of the
description Jira returned after the bot's write – so every run (its search now reads `description`) rewrites only on
a change of the source and recognises a person's edit as `j` no longer matching. A person's text becomes a comment and
the description is restored, with the state fuse's model (restore times in the ticket property, the third restore
within 7 days becomes an alarm; a changed source is always written). A body over 30,000 characters is never cut: the
ticket keeps its description, the report warns and `check_consistency.py` lists the issue (drift `long-body`).
ADR-0102 (proposed) reverses spec 429 FR-009; FR-62 (change request CR-023) records the requirement.

## Technical Context

**Language/Version**: Python 3 standard library only (`scripts/tracker_sync.py` and `scripts/ci/check_consistency.py`
are managed files, `stacks/common/stack.yaml`; products get them with the next release).

**Primary Dependencies**: none new. Jira operations already in `OPERATIONS` and the pinned OpenAPI extract:
`create_issue`, `edit_issue` (`fields.description`), `get_issue`, `search_jql` (`fields` gains `description`),
`add_comment`, `set_issue_property`.

**Storage**: the register (user properties of the platform account, ADR-0079) and the ticket property `ai-factory`.

**Testing**: `unittest` against the fake Jira (requests and answers checked against the pinned extract) and the fake
GitHub; a structural ADF validator in the tests for every document the bot sends.

**Target Platform**: the `tracker-sync` workflow (GitHub Actions, `ubuntu-latest`).

**Project Type**: a CLI bot and a CI check.

**Performance Goals**: a run with no body change writes no description (SC-002); one extra `get_issue` per written
description (the read-back for `j`).

**Constraints**: the converter never fails a run; every document is valid ADF (Jira refuses invalid ones with 400:
`code` combines only with `link`, no empty text node, `listItem` starts with a paragraph or a code block, a task item
holds inline content, task lists and items carry a `localId`); a register part stays under 30,000 bytes (two
fingerprints of 8 characters per entry).

**Scale/Scope**: core's project `AF`: about 200 registered tickets; bodies up to 30,000 characters.

## Constitution Check

- I. Full Spec Kit path: spec, clarify, plan, tasks, analyze, implement – yes.
- II. `docs/` in the same pull request: `docs/tech.md` "Bot `tracker-sync`", `docs/runbooks/jira-overlay.md`, the
  FR-62 and CR-023, ADR-0102 and its index row, the roadmap row US-50 – yes.
- III. Stable identifiers: FR-62 and CR-023 from `scripts/next_id.py`, confirmed by the coordinator; ADR-0102 is
  reserved; spec 429 stays as it is (history), ADR-0102 states the reversal of its FR-009.
- V. One source, two agents: `skills/af-roadmap/` and `skills/af-triage/` are edited at the source, then
  `uv run generator/factory_sync.py`.
- VI. No `MUST` guardrail added or changed.
- VII. ADR-0102 starts `proposed`.
- VIII. English artefacts; commits with `#523` and `Co-Authored-By`.
- GR-SEC-001/004: no token handled; tests use the fakes only. Only the bot writes to Jira (FR-49).

Result: pass, before and after the design.

## Design

| File | Change |
|---|---|
| `scripts/tracker_sync.py` | `markdown_adf(text, repository, server, failed)`: the converter (`failed` hears why a body fell back to plain text; the run warns) (blocks: ATX and setext headings, fenced code, quotes, nested bullet, ordered and task lists, GFM tables, rules, paragraphs with hard breaks; inline: escapes, code spans, links, images as links, autolinks and bare URLs, `**`/`__`, `*`/`_`, `~~`, `#N` and `owner/repo#N`, `<br>`; HTML comments dropped outside code). `Row` gains `notes`. `Desired` gains `body` (Markdown, or None for an intake). `compute` fills it: the issue body, else Item and Notes. `description(item)` → the document with the footer, or the over-limit note. `TICKET_FIELDS` gains `description`. `_create` sends the full description and records `d`, `j`. `_differs` takes the found ticket: `d` changed or `j` no longer matches. `_examine` → `_describe`: backfill, person's edit (comment, restore, fuse in `prop["restores"]`), write, read back, record. `BODY_MAX = 30000`; the warning. The module docstring. |
| `scripts/tests/fake_jira.py` | `editIssue` stores `description`; stored descriptions are normalised as Jira does (a `localId` added to every paragraph); `person_edit(key, doc)` |
| `scripts/tests/test_tracker_sync_description.py` | new: the converter (each construct, `#N`, code, HTML comments, empty, never fails, ADF validity), creation, backfill (bot sentence, empty, a person's text), no rewrite without change, a body edit, a person's edit and its comment, the fuse and a changed source after the fuse, over the limit (existing, new), Item and Notes, Bug, intake untouched, dry-run |
| `scripts/tests/test_tracker_sync_projection.py` | adjust expectations that count writes or read the old sentence |
| `scripts/ci/check_consistency.py` | drift `long-body`: the issue of a roadmap row or a Bug issue (not `intake`) whose body has more than 30,000 characters; `ISSUES_JQ` gains the body's length and the labels |
| `scripts/tests/test_check_consistency.py` | the drift |
| `skills/af-roadmap/SKILL.md`, `skills/af-triage/SKILL.md` | one line each: an issue body stays within 30,000 characters (the Jira description, ADR-0102); paraphrase and cite instead of pasting; then `factory_sync.py` |
| `.github/ISSUE_TEMPLATE/{task,user-story,bug}.yml`, `stacks/common/template/.github/ISSUE_TEMPLATE/{task,user-story,bug}.yml` | the form's description names the title's 80 characters and the body's 30,000 |
| `docs/adr/ADR-0102-…md`, `docs/adr/README.md` | the decision (proposed): the bot owns the description; a person's edit becomes a comment; reverses spec 429 FR-009 |
| `docs/requirements/requirements.md`, `docs/requirements/changes.md` | FR-62 and its change request CR-023 (a new FR after core's baseline) |
| `docs/tech.md` | "Bot `tracker-sync`": the description, `d`/`j`, the comment, the fuse, the limit, the converter |
| `docs/runbooks/jira-overlay.md` | what a person sees and does: the footer, the comment, the fuse alarm, the warning and its fix |
| `docs/roadmap.md` | row US-50: FR-62, `done` |

Not touched: `scripts/factory_status.py` (US-48; the router already shows the report's warnings and alarms and the
consistency drift), `.github/workflows/tracker-sync.yml` and its managed source (no new trigger), `tracker_read.py`
(the agent side reads descriptions as before), specs 424 and 429 (records).

## Validation

| Scenario | Check | Result |
|---|---|---|
| FR-002 (converter) | `test_tracker_sync_description.py` `Converter` (23 tests, ADF validator, pathological bodies) | red at `eec62685` (no `markdown_adf`), pass; a 30,000-character body that defeats the searches converts in under 0.2 s after `361808c1` (34 s before) |
| US1/1–5, SC-001, SC-002, FR-012 | `Mirror` | red at `eec62685`, pass |
| US2/1–5, SC-003 | `PersonEdit` | red, then pass |
| US3/1–2, SC-004 | `Limit` | red, then pass |
| US3/3, FR-013 | `test_check_consistency.py` (`long-body`, gh's body length and `intake` label) | red, then pass; `gh api … --jq ISSUES_JQ` on core answers the two new fields; core has no body over the limit |
| FR-002 (a body that cannot be converted) | `ConverterFailure` | pass (after review round 2) |
| US3/4, FR-014 | `Mirrors` in `test_tracker_sync_description.py` (the six forms name both limits; `af-roadmap` and `af-triage` state the limit and paraphrase); `test_issue_forms.py`; the forms parse as YAML | pass (after review round 1) |
| Reversed spec 429 FR-009 | `test_tracker_sync_projection.py` `test_summary_and_description_follow_the_repository` | pass |
| Whole repository (2026-12-10) | `python3 -m unittest discover -s scripts/tests` 1455 tests (27 skipped); generator tests 451; `factory_sync.py --check`; `check_must_coverage.py --list`; `check_speckit_drift.py --offline`; `check_doc_ids.py --base origin/develop`; `check_sources.py`; `check_env_files.py`; `check_spec_artifacts.py`; `check_commits.py`; `check_roadmap.py`; `check_breaking.py` (no failing signal; W1 on `check_consistency.py`: products do not run it in CI); react init and template smoke (78 passed); `test_pre_push.sh`, `test_check_commits.sh`, `test_check_spec_artifacts.sh` | pass |

## Project Structure

### Documentation (this feature)

```text
specs/523-jira-description/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/requirements.md
└── tasks.md            # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/tracker_sync.py
scripts/ci/check_consistency.py
scripts/tests/fake_jira.py
scripts/tests/test_tracker_sync_description.py   # new
scripts/tests/test_tracker_sync_projection.py
scripts/tests/test_check_consistency.py
skills/af-roadmap/SKILL.md
skills/af-triage/SKILL.md
.github/ISSUE_TEMPLATE/
stacks/common/template/.github/ISSUE_TEMPLATE/
docs/
```

**Structure Decision**: the converter stays in `scripts/tracker_sync.py` (one managed file, as `adf_markdown`, its
reverse); no new module to add to `stacks/common/stack.yaml`.

## Breaking-change self-assessment (ADR-0074)

Products need no action: the first run (of any mode) after a product syncs this release rewrites its tickets'
descriptions and keeps any text that is not the bot's own as a comment; templates and skills only gain the limit's text.
The coordinator confirmed: not breaking (`Not breaking: products need no action; …` in the description).

## Complexity Tracking

None.
