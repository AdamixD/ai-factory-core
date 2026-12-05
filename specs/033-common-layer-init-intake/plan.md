# Implementation Plan: Common product layer, `factory init` v0, `af-intake` and the `Sources` check

**Branch**: `feat/33-common-layer-init-intake` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/033-common-layer-init-intake/spec.md`

## Summary

Add the common product layer (`stacks/common/`), a `factory init` v0 script that
assembles a product repository from it (and from stacks, tested with a fixture),
`--target` for `factory sync`, the `af-intake` skill with a deterministic archiving
script and evals, and the `Sources` CI check. Record the decisions in ADR-0022
(product file kinds, `docs/` format owned by the writing skill) and ADR-0023
(source materials, language exception); FR-01 → FR-11, new FR-12.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: generator and init: PyYAML 6.0.4, skills-ref 0.1.1 (PEP 723,
`uv run`, as ADR-0020); `check_sources.py` and the `af-intake` scripts: standard
library only; Spec Kit at the pin in `.factory/speckit.lock.json` (through `uvx`);
MarkItDown 0.1.9 (through `uvx`, called by the agent, not by core code)

**Storage**: files in the repository

**Testing**: `unittest` with fixture repositories in temporary directories
(`generator/tests`, `scripts/tests`); CI job `Init smoke` with network; `af-intake`
evals run by a fresh-context sub-agent

**Target Platform**: macOS and Linux (CI `ubuntu-latest`)

**Project Type**: command-line tools and a skill inside core

**Performance Goals**: init with network under 2 minutes (SC-001); `check_sources.py`
under 5 seconds for 100 sources

**Constraints**: init validates everything before it writes; deterministic output;
`check_sources.py` reads files in chunks (25 MB limit)

**Scale/Scope**: up to about 100 sources and versions per product in F1–F3

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; init installs the same process into products |
| II. Specs are history, `docs/` is living state | Pass – `docs/structure.md`, `docs/tech.md`, `AGENTS.md`, register and ADR index in this PR |
| III. Stable identifiers | Pass – FR-01 deprecated → FR-11; `SRC-NN` IDs never reused, duplicates fail `Sources` |
| IV. No fork of Spec Kit | Pass – init installs the pin with the supported `specify init` / `extension add` commands; nothing under `.specify/` is edited |
| V. One source, two agents | Pass – `af-intake` is a neutral skill; scripts are invoked relative to the skill directory |
| VI. Guardrails are checks | Pass – the evidence rules are enforced by `Sources`; the secret stop in `af-intake` is guidance until secret scanning (F1.5 part 2). "Tracked by hashes": the manifest stays F2.3 (ADR-0020) |
| VII. Decisions are recorded | Pass – ADR-0022, ADR-0023 (proposed) |
| VIII. English, attributed, reviewable | Exception, justified – a Polish eval input file in `skills/af-intake/evals/files/` (Complexity Tracking); ADR-0023 records the language exception for source material and its fixtures |

## Design

### Stack package and the common layer

```text
stacks/common/
├── stack.yaml
├── template/                       copied once to the product root (kind: template)
│   ├── AGENTS.md                   hand-written part for products
│   ├── .factory/factory.yaml       tokens {{product}}, {{ui}}, {{stacks}}, {{core-commit}}
│   ├── .gitignore  .gitattributes
│   ├── .github/pull_request_template.md
│   └── docs/{sources,requirements,adr}/README.md|requirements.md   headers only
└── managed/
    └── ci.yml                      product workflow (copied by init until F2.3)
```

```yaml
# stacks/common/stack.yaml
schema: 1
file-classes:
  contract: ["contracts/**"]
managed:                            # core path -> product path; copied by init until F2.3
  - {from: stacks/common/managed/ci.yml, to: .github/workflows/ci.yml}
  - {from: scripts/ci/check_doc_ids.py, to: scripts/ci/check_doc_ids.py}
  - {from: scripts/ci/check_commits.py, to: scripts/ci/check_commits.py}
  - {from: scripts/ci/check_spec_artifacts.py, to: scripts/ci/check_spec_artifacts.py}
  - {from: scripts/ci/check_sources.py, to: scripts/ci/check_sources.py}
  - {from: scripts/merge-pr.sh, to: scripts/merge-pr.sh}
  - {from: scripts/update-pr-branch.sh, to: scripts/update-pr-branch.sh}
  - {from: scripts/hooks/pre-push, to: scripts/hooks/pre-push}
  - {from: .claude/settings.json, to: .claude/settings.json}
```

`.claude/settings.json` (deny rules for pushes to `main`/`develop`, force push,
`--no-verify`, `gh pr merge`) is added to the grilled list because the merge-train
protection of ADR-0002 is incomplete without it in the agent (approved by the
maintainer at plan review, 2026-11-30, with `archive.py` and `core-commit`). Executable bits of copied scripts are preserved.

A real stack (`stacks/<name>/stack.yaml`) adds `directory:` (one path segment,
not `.` or a name used by the common layer's top level). Its `file-classes` globs
are relative to that directory; the profile prefixes them (`src/**` with
`directory: web` → `web/src/**`). `common` has no `directory` (root) and is a
reserved stack name.

### Profile and sync with separate roots

- `load_profile(source, target)`: profile from `target/.factory/factory.yaml`,
  stack packages from `source/stacks/`; reads `kind`; for `kind: product` adds
  `stacks/common/stack.yaml` globs first; `common` in `stacks:` is an error;
  a stack without `directory` is an error.
- `build(source, target)`, `compare`, `sync` take both roots (target defaults to
  source); targets render into and list `existing()` in the target.
- `factory_sync.py --target <dir>` (default: `--root`).
- `skills.tree()` skips a top-level `evals/` directory of a skill (FR-008).

Core (`kind: core`, `stacks: []`) produces the same files as before plus
`.claude/skills/af-intake/` without `evals/`.

### `factory init` v0 (`generator/factory_init.py`, module `factory/init.py`)

```text
uv run generator/factory_init.py --product <name> --ui none|web [--stack <s>]... [--skip-speckit] <target>
```

1. **Inputs**: missing `--product` / `--ui` → prompt if `sys.stdin.isatty()`, else
   exit 64 with `missing --product (an agent asks the product owner)`. Product
   name: `^[a-z][a-z0-9-]*$`. Core root = the parent of `generator/`.
2. **Validate, write nothing**: target missing or empty directory; each stack is
   known, not `common`, unique, has `directory`; directories unique; build the
   whole file plan in memory (common template → root, stack templates →
   `<directory>/`, managed `to` paths, `.factory/speckit.lock.json`); any path
   produced twice → error naming both layers. Exit 1 on any error.
3. **Spec Kit** (unless `--skip-speckit`): in the target, `specify init --here
   --integration claude --script sh --non-interactive --ignore-agent-tools`, then
   `specify extension add --dev <core>/speckit/extensions/ai-factory`, both from
   `git+<lock source>@<lock commit>` (verified 2026-11-30: writes only `.specify/`
   and `.claude/skills/speckit-*`, no absolute paths, works in an empty directory).
4. **Write** the plan; render tokens in `.factory/factory.yaml` (`stacks` as a
   flow list, `core-commit` = `git rev-parse HEAD` of core or `unknown`).
5. **Sync**: `sync(source=core, target)`.
6. **Git**: `git init -b develop`, `git config core.hooksPath scripts/hooks`; no
   commit. Print next steps (review, first commit, `main`, GitHub repo with
   approval).

A failure after step 2 (network, Spec Kit) leaves a partial directory and says to
remove it; validation failures leave nothing.

### `Sources` check (`scripts/ci/check_sources.py`, standard library)

Register `docs/sources/README.md`, one row per version:

```markdown
| ID | Version | Title | File | Lang | SHA-256 | Status | Supersedes | Received |
|---|---|---|---|---|---|---|---|---|
| SRC-01 | v1 | Formula sheet | SRC-01-formula-sheet/v1/original.docx | pl | 3f2a… | superseded | – | 2026-12-01 |
| SRC-01 | v2 | Formula sheet | SRC-01-formula-sheet/v2/original.docx | pl | 9b0c… | current | SRC-01@v1 | 2026-12-03 |
```

Errors (each names the row or path):
1. row format: ID `SRC-\d{2,}`, version `v\d+`, file `SRC-NN-<slug>/vN/original.<ext>`
   matching ID and version, lang `pl|en|mixed`, 64 hex digits, status
   `current|superseded|withdrawn`, `Supersedes` `–` or `SRC-NN@vN`, date
   `YYYY-MM-DD`; repeated (ID, version); one ID with two slugs; more than one
   `current` row per ID;
2. the version directory holds exactly one `original.*` (the row's file) and its
   SHA-256 equals the row;
3. every file under `docs/sources/` other than `README.md`, `incoming/**`, a row's
   original and its sibling `content.md` is unregistered;
4. every `SRC-NN@vN` in `*.md` under `docs/` (except `docs/sources/SRC-*/`) and
   `specs/` resolves to a row;
5. every file under `docs/sources/` except `incoming/` is at most 25 MB
   (`--max-bytes` for tests);
6. `Supersedes` resolves to a row of the same ID.

No `docs/sources/` → `[ok] Sources: none`. Exit 0 ok, 1 errors.

### Skill `af-intake`

```text
skills/af-intake/
├── SKILL.md                 steps, input rules, converter commands, secret stop, done-when
├── references/register.md   register columns, statuses, citation form, language exception
├── scripts/archive.py       deterministic part (standard library)
├── scripts/eml_to_md.py     EML → Markdown (headers, text parts, attachment list)
├── LICENSE.txt?             only if adapted text is used (not planned)
└── evals/                   not copied by the generator
    ├── evals.json
    └── files/               small PL DOCX, EN Postman collection, PL DOCX v2
```

`archive.py` (run from the product root):

```text
python3 <skill>/scripts/archive.py --file <path> --title <title> --lang pl|en|mixed
                                   [--slug <slug>] [--new-version-of SRC-NN] [--received YYYY-MM-DD]
```

It refuses a path inside `docs/sources/` other than `incoming/`, picks the next free
`SRC-NN` (or the next `vN` of the given ID, marking the previous `current` row
`superseded`), copies the file to `…/vN/original.<ext>` byte for byte, computes
SHA-256, appends the row and prints the version directory as JSON. Conversion is a
separate step in the skill:

| Input | `content.md` |
|---|---|
| PDF, DOCX, XLSX, PPTX | `uvx --from 'markitdown[pdf,docx,xlsx,pptx]==0.1.9' markitdown original.<ext> -o content.md` (no `-d`, `--use-cu`, `-p`); empty text from a PDF → warning, keep the original, ask for a text version |
| EML | `python3 <skill>/scripts/eml_to_md.py original.eml > content.md` |
| image | agent description headed `> Description by the agent, not a transcription.` with a `## Visible text` section |
| JSON, Postman, CSV, Markdown, plain text | none |

The agent decides title, slug and language and checks for secrets before step 1;
a secret stops intake with nothing written.

### Product workflow (`stacks/common/managed/ci.yml`)

Jobs copied from core's `ci.yml` with the same pinned actions: `Document IDs`,
`Base is current`, `Commit messages`, `Spec artefacts`, `Sources`. No Spec Kit drift
and no `Generated files` until F2.3 (ADR-0020, ADR-0021).

### Core CI

- Job `Sources`: `python3 scripts/ci/check_sources.py` and
  `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (check and
  `af-intake` script tests).
- Job `Init smoke`: setup uv (pinned), `uv run generator/factory_init.py --product
  smoke --ui none "$RUNNER_TEMP/smoke"`; in the product: first commit on `develop`,
  a branch `feat/1-smoke`, then `check_doc_ids.py`, `check_sources.py`,
  `check_spec_artifacts.py --base develop --head-branch feat/1-smoke`.
- `Generated files` keeps running the generator tests (new init and profile tests).

## Research

- **Spec Kit in an empty directory** (2026-11-30, pin `6ba8bee`): `specify init`
  writes `.specify/` and `.claude/skills/speckit-*` only, no git, no root files;
  `--here` works in an existing empty directory; `extension add --dev <core path>`
  writes no absolute paths. So Spec Kit runs before the layers are written, and the
  layers cannot collide with it.
- **Converter**: vault review "Konwerter dokumentów do Markdown dla af-intake
  2026-11-30" – MarkItDown 0.1.9 (MIT, PyPI 2026-10-21), offline by default; EML
  unsupported (`UnsupportedFormatException`); no OCR; first `uvx` run about 10 s.
  Docling (MIT, heavy, several GHSA in 2026-10) and pymupdf4llm (AGPL) rejected for v0.
- **Evals format**: skill-creator `evals.json` (`skill_name`, `evals[]` with `id`,
  `prompt`, `expected_output`, `files`, `expectations`).
- **skills-ref** accepts extra directories (`scripts/`, `references/`, `evals/`) –
  to be confirmed by the generator test on `af-intake`.

## Project Structure

### Documentation (this feature)

```text
specs/033-common-layer-init-intake/
├── spec.md  plan.md  tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
stacks/common/                         (new, above)
generator/factory_init.py              (new)
generator/factory/init.py              (new)
generator/factory/{__init__,profile,skills}.py, generator/factory_sync.py   (roots, kind, evals)
generator/tests/test_init.py, test_sync.py, helpers.py                      (new / extended)
scripts/ci/check_sources.py            (new)
scripts/tests/test_check_sources.py, scripts/tests/test_af_intake.py        (new)
skills/af-intake/                      (new)
.claude/skills/af-intake/              (generated)
.github/workflows/ci.yml               (jobs Sources, Init smoke)
docs/adr/ADR-0022-*.md, ADR-0023-*.md, docs/adr/README.md
docs/requirements/requirements.md, docs/structure.md, docs/tech.md, AGENTS.md
```

**Structure Decision**: init reuses the generator package (one profile and stack
loader); checks and skill scripts stay standard-library so products run them with
plain `python3`.

## Complexity Tracking

| Item | Why needed | Simpler alternative rejected because |
|---|---|---|
| Polish eval input in core (constitution VIII) | the skill must be tested on the language it will meet (spec US2) | an English-only eval would not test the language exception; ADR-0023 records it |
| Separate source and target roots in the generator | a product has no `policies/` or `skills/` | copying sources into products duplicates them and blurs ownership (ADR-0020) |
| `archive.py` script in the skill | IDs, hashes and register rows must be exact | an agent computing them by hand is error-prone and untestable |
| `managed:` list copied by init | products need CI checks and the merge train before F2.3 | waiting for F2.3 blocks the PoC (F1.11) |
