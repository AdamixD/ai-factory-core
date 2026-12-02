# Implementation Plan: PoC-readiness fixes before the formula-maker pilot

**Branch**: `fix/96-poc-readiness-fixes` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

Nine small fixes in the files a product receives (skills, managed scripts, the hook, templates,
presets) and in core's ADRs. Code changes come with tests; text changes with a check or a test
(`test_poc_readiness_texts.py`). No new FR. The two decisions that change accepted rules (no
`sync/` exemption; the bootstrap push) are recorded in ADR-0042 (`proposed`, after review round
1), which ADR-0002, ADR-0019 and ADR-0031 link to; ADR-0006 and ADR-0001 get notes that only
point at later accepted decisions, as ADR-0006 already has.

## Technical Context

Python 3 standard library (checks, router, `archive.py`), Bash (hook, branch script), Markdown
(skills, templates, ADRs), Spec Kit presets and extension reinstalled at the pin
(`docs/tech.md`). Tests: `scripts/tests/` (unittest and `.sh`), generator tests, init and
template smoke in CI.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-Driven | Pass – full path |
| II. Specs are history | Pass – no existing spec directory changes |
| III. Stable identifiers | Pass – no new IDs; citations gain a qualifier |
| IV. No fork of Spec Kit | Pass – presets and the extension are reinstalled from source, nothing installed is edited by hand |
| V. One source, two agents | Pass – `skills/` and `agents/` edited, `.claude/` regenerated |
| VI. Guardrails are checks | Pass – the citation rule gets a test in CI |
| VII. Decisions are recorded | Pass – ADR-0042 (`proposed`) records the changed rules; notes in ADR-0006 / 0001 only point at later ADRs |
| VIII. English | Pass |

## Design

1. **C-1 `archive.py`** (`skills/af-intake/scripts/`). Before writing, refuse when the SHA-256
   equals the hash column of any register row (`"error": "… already archived as SRC-NN@vN"`).
   After the register is written, `unlink()` the source when it lies under
   `docs/sources/incoming/`; JSON gets `"removed": "<path>"` or `null`. `SKILL.md` step 4 says
   both; `references/register.md` mentions the drop folder is emptied. Tests in
   `scripts/tests/test_af_intake.py`.
2. **B-1 shared rule** (`scripts/ci/check_spec_artifacts.py`). New
   `spec_problems(new_dirs, read)` returns "more than one new spec directory", "missing
   <artefact>" and the Sources problem; `read(path)` returns the text or `None`. `check()` uses it
   with `git show <head>:<path>`. The router (`read_feature`) takes the committed new directories
   (`context.new_dirs`) plus the directories under `specs/` in the working tree that are not on
   the merge base, picks the first in sorted order as the feature (any name), and appends
   `spec_problems(…, working-tree read)` to `context.problems`, which feeds gate
   `spec-artefacts`. Tests in `scripts/tests/test_factory_status.py`: the two scenarios of the
   review (name ≠ issue; spec without Sources) and two new directories.
3. **B-5 `af-pr`** step 5: coverage = `feature.review.covers_head` of
   `python3 scripts/factory_status.py --json --offline`; the rule itself stays only in
   `skills/af-factory/references/status.md`.
4. **C-3 / E-2 bootstrap.**
   - Runbook `stacks/common/template/docs/runbooks/bootstrap.md` (copied once by init), run
     by the maintainer: an empty private GitHub repository as `origin`, a bootstrap issue, the
     first commit `chore: #<n> …` on `develop` (GR-GIT-001), `git branch main`,
     `git push -u origin develop main` (the hook allows creation, ADR-0042), default branch
     `develop`, close the issue, then check that CI on `develop` is green (the merge train
     needs a green base), then the router.
   - `scripts/hooks/pre-push`: a push whose remote SHA is all zeros and local SHA is not
     (creation) passes for `develop` / `main`; update and deletion are refused as before. Tests
     in `scripts/tests/test_pre_push.sh`.
   - Router: profile `product` and (no HEAD commit, or no remote `origin`) → step `bootstrap`,
     `next` = `docs/runbooks/bootstrap.md`; checked before `no-feature`. Core is never in
     bootstrap. Test in `test_factory_status.py`.
   - `factory_init.py` final message and the template's `AGENTS.md` name the runbook;
     `status.md` lists step `bootstrap`.
5. **E-1 `sync/`.** Remove the head-prefix skip from `check_spec_artifacts.py`,
   `check_review_record.py` and `check_catalogue_changes.py` (constants, docstrings, help);
   tests that expected the skip now expect the check to run. Remove `sync` from `TYPES` in
   `create-feature-branch.sh` and from the extension command; bump the extension version and
   reinstall it. `docs/tech.md` and the react sections describe it; ADR-0042 records it and
   ADR-0019 and ADR-0031 link to it; F2.3 brings a skip back only for a diff limited to managed
   files. The router keeps step `sync` for F2.3 branches.
6. **D-1 citations.** In `skills/**` (except `evals/`) and `agents/*.md`: prose citations of
   core IDs get `core ` (`core FR-21`, `core ADR-0034`, `core NFR-08`, `core spec 061`,
   `core spec 057 FR-003`); constitution principles are cited by name ("the constitution's
   language rule"). Product examples stay inside code spans or fenced blocks (they already are,
   or are moved into them). New test `scripts/tests/test_core_citations.py` scans those files,
   strips fenced blocks and code spans, and fails on `FR-\d{2,3}`, `NFR-\d{2}`, `ADR-\d{4}`,
   `spec \d{3}` not preceded by `core ` (or `core spec NNN `), and on `constitution [IVX]+`.
   Regenerate `.claude/` with `uv run generator/factory_sync.py`.
7. **D-2 vault numbers.** `ADR-0014` → `ADR-0011` for `ui` (template profile, core profile,
   `factory_init.py --ui` help), `ADR-0018` → `ADR-0014` for `install-source`, `ADR-0006` →
   `ADR-0007` in `check_doc_ids.py` and its test docstring; product-facing copies cite
   `ai-factory-core ADR-0011`. One `grep` of `ADR-00(0[5-9]|1[0-9]|2[0-3])` in code and templates
   for other vault numbers.
8. **D-5 ADR notes.** ADR-0006: ADR-0034 accepted 2026-12-01 replaces the `fix/` consequence;
   commitlint → ADR-0018; semantic-release deferred (`docs/roadmap.md`). ADR-0001: section
   "Later decisions" mapping the superseded table rows to ADR-0002 (rulesets, merge queue),
   ADR-0018 (commitlint, attribution), ADR-0020 (manifest), ADR-0015 → ADR-0037 (UI skills).
9. **C-4 contract from P3.** `plan-react.md`: "Stages P1–P2: mocks are not a contract; no
   `specs/<feature>/contracts/` and no change to `contracts/openapi.yaml`; the contract starts at
   P3 (`af-derive-model`)". `af-prototype` `references/build.md` rule. Product constitution
   template VI: the canon exists from P3; earlier stages have mocks only; version 1.0.0 → 1.1.0
   (MINOR: new stage rule). Bump base and react presets and both bundles; reinstall at the pin.

## Order and conflicts

`check_review_record.py`, `af-pr` and `af-code-review` are also changed by #91 (ADR-0041): keep
the edits there minimal (the skip, the coverage paragraph, citation prefixes) so the later of the
two pull requests resolves a few lines.
