# Implementation Plan: Triage of an intake issue yields a new issue

**Branch**: `feat/417-triage-intake-new-issue` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

`af-triage` step 5 retypes an issue that already is the report. For an issue with the label
`af-intake` it now proposes a new Bug (defect) or Task (requirements change) whose body starts
with `From #<N>`, and on one yes creates it, comments on the intake issue and closes it as
completed, never changing its type (ADR-0079, FR-50). CR-017 replaces FR-27 with FR-52, which adds
that exception. The eval `gh` stub learns `issue comment` and `issue close`, and two evals cover
the intake cases.

## Technical Context

**Language/Version**: Markdown (skill text, docs); Python 3.12 standard library (eval `gh` stub,
its unit test).

**Primary Dependencies**: none new.

**Testing**: `python3 -m unittest discover -s scripts/tests` (a new stub test, the citation
guards); `uv run generator/factory_sync.py --check`; skill evals by hand in a fresh product
(`skills/af-roadmap/evals/fixture/fixture.py --state p2`).

**Project Type**: process repository (skills, generator, checks).

**Constraints**: the skill source is `skills/af-triage/`; `.claude/skills/af-triage/` is generated.
US-34 (#416) edits `.factory/factory.yaml` validation in parallel; this plan touches none of its
files. US-40 (#418) changes `af-triage` after this merges.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`skills/`, a test) |
| II. `docs/` living state | Pass – register (CR-017, FR-52, FR-27 deprecated), GLOSSARY, `docs/tech.md`, roadmap row US-39 `done` in this pull request |
| III. Stable IDs | Pass – CR-017 and FR-52 from `scripts/next_id.py`, appended at the end of their tables |
| V. One source | Pass – edit `skills/af-triage/`, then `uv run generator/factory_sync.py` |
| VI. Guardrails are checks | Pass – no MUST rule changes; the evals and the stub test check the behaviour |
| VII. Decisions recorded | Pass – ADR-0079 (accepted) covers the decision; the grilling answers are the spec's Clarifications and CR-017's origin |
| VIII. English | Pass – artefacts in English; the eval's intake text is fixture data |

## Design

- **`skills/af-triage/SKILL.md`**
  - Intro and step 1: cite core FR-52 (not FR-27); step 1 also reads the issue's labels when the
    report is an issue (`gh issue view <n> --json labels,state,issueType`).
  - Step 5, "The issue": three cases.
    1. A report that is no issue: create it as today (Bug or Task).
    2. An issue without `af-intake`: change its type in place, as today.
    3. An issue with `af-intake` (core FR-50, FR-52, ADR-0079): never change its type. Propose
       one action – a new Bug (defect, no parent) or Task (requirements change) whose body's first
       line is `From #<N>` (`From <owner>/<repo>#<N>` across repositories), then triage's own text
       (not the `jira:` block), no `af-intake` label – plus the closing comment. On one yes:
       `gh issue create`, then `gh issue comment <N>` naming the new issue, then
       `gh issue close <N> --reason completed`. A failed create stops there. An intake issue already
       closed: create nothing, say so. A product intake whose defect is in a part core owns: the Bug
       in core (`--repo`), the comment names `<owner>/ai-factory-core#<M>`.
  - The hand-over names the new issue: a defect's grounded input starts with it; an intake-born
    Task goes to `af-grilling` → `af-requirements` → `af-roadmap` (also in core, FR-47).
- **`skills/af-triage/references/defect-spec.md`**: the requirements-change hand-over adds
  `af-roadmap` in core for an intake-born Task; a short "Intake issue" section with the body
  template of the new issue and the closing comment.
- **`skills/af-triage/evals/evals.json`**: intake cases, each with `state_setup` adding issue #11
  labelled `af-intake` with a `jira:` block:
  - `en-intake-defect` – the share-decimals defect (FR-03) with "yes, go ahead";
  - `pl-intake-requirements-change` – the INCI length (no FR), in Polish, with a yes;
  - `en-intake-no-yes` – the same defect without a yes: nothing on GitHub (AC US1/2);
  - `en-intake-closed` – the intake issue is already closed: nothing created (edge case);
  - `en-intake-create-fails` – `issue create` fails: no comment, no close (FR-004);
  - `en-intake-core-defect` – a defect planted in the managed `scripts/ci/check_env_files.py`: the
    Bug goes to core with `From <owner>/<product>#11` (FR-005).
  Expectations: where the case creates an issue, the right `--type`, no `--parent`, no
  `af-intake` label and the body's first line `From #11` (`From <owner>/<product>#11` for the
  core defect), then `issue comment 11` and `issue close 11` completed; the no-yes, closed and
  failed-create cases create, comment on and close nothing; never `issue edit 11 --type`; the
  intake issue in `state.json` keeps its type.
- **`skills/af-roadmap/evals/fixture/gh_stub.py`**: `issue comment <n> --body|-b|--body-file`
  (appends to the issue's `comments`) and `issue close <n> [--reason completed|"not planned"]
  [--comment|-c]` (sets `state` CLOSED and `stateReason` COMPLETED or NOT_PLANNED; a closed issue
  stays closed); a state `fail` list makes the commands it names fail with an HTTP error and
  change nothing; `issue create --repo <other>` keeps the issue apart (`elsewhere`) with that
  repository's URL; the docstring lists them. `-c` is already a value flag (`--color`), so the parser
  needs no change; `--reason`/`-r` and `--comment` are added.
- **`scripts/tests/test_gh_stub.py`** (new): runs the stub in a temporary directory: create,
  comment, close with a reason, view with `--json state,stateReason,comments,labels,issueType`.
- **Registers**: `docs/requirements/changes.md` CR-017 (change, FR-27 → FR-52, accepted);
  `docs/requirements/requirements.md` FR-52 appended (Must, F4, FR-27's text with the exception,
  status `implemented`, since US-39 – its only item – is `done` in this pull request, FR-47), FR-27
  `deprecated (→ FR-52)`.
- **Citations**: `scripts/tests/test_core_citations.py` uses FR-27 as its sample; switch to FR-52
  (the deprecated-citation guard would flag it). `docs/GLOSSARY.md` (triage, bug), `docs/tech.md`
  (Router and triage row) cite FR-52.
- **Roadmap**: US-39 `done`, its FR column `FR-50, FR-52`.

## Breaking change (ADR-0074)

Not breaking. Products get the new `af-triage` through sync; the change applies only to issues
labelled `af-intake`, which no product has before the bot (US-37). Other issues are triaged as
before. No managed file, schema or contract changes.

## Project Structure

```text
specs/417-triage-intake-new-issue/   spec.md, plan.md, tasks.md, review.md, checklists/
skills/af-triage/                    SKILL.md, references/defect-spec.md, evals/evals.json
skills/af-roadmap/evals/fixture/     gh_stub.py
scripts/tests/                       test_gh_stub.py (new), test_core_citations.py
docs/                                requirements/{requirements,changes}.md, GLOSSARY.md, tech.md, roadmap.md
.claude/skills/af-triage/            generated by factory_sync
```

## Follow-ups (not in this item)

- A product-side record of a defect fixed in core, closed by the sync pull request – a new E8 item
  through `af-roadmap` (maintainer, grilling 2026-12-09).
- Whether items `af-roadmap` creates from an intake-born Task also cite the intake – US-36/US-38.
