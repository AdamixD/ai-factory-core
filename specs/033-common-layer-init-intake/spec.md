# Feature Specification: Common product layer, `factory init` v0, `af-intake` and the `Sources` check

**Feature Branch**: `feat/33-common-layer-init-intake`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #33, roadmap F1.6 PR 1 of 5: "Common layer `stacks/common/`
(template + `stack.yaml`), always applied to products; `factory init` v0 (FR-01);
skill `af-intake` with evals (Polish and English cases) that archives source
materials in `docs/sources/SRC-NN-<slug>/vN/` with SHA-256, language and status;
CI check `Sources`; ADRs for product file kinds and source materials; new
requirements through `af-requirements`."

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: Where does `factory init` live? → A: A separate script
  `generator/factory_init.py` (PEP 723) that shares the `factory` package and runs
  sync in-process. The `factory_sync.py` command line does not change.
- Q: Where do the product name, `ui` and stacks come from? → A: Arguments are the
  contract (`--product`, `--ui none|web`, repeatable `--stack`, target directory).
  A missing value is asked for only when standard input is a terminal; otherwise
  init fails with a hint, and the agent asks the product owner in the chat. No
  profile file as input in v0: the product's `.factory/factory.yaml` is the record.
- Q: What does init do with the target directory and git? → A: The target must be
  new or empty. Init runs `git init` with `develop` as the initial branch and sets
  `core.hooksPath` to `scripts/hooks`; it makes no commit. The maintainer reviews,
  commits, and creates the GitHub repository with approval.
- Q: Which Spec Kit does init install? → A: Exactly core's pin
  (`.factory/speckit.lock.json`, copied into the product), integration `claude`,
  extension `ai-factory` from core's `speckit/extensions/ai-factory`.
- Q: How does init run sync for a product, which has no `policies/` or `skills/`?
  → A: The generator takes separate roots: sources (policies, skills, stacks) from
  core, profile and output in the product (`factory_sync.py --target <dir>`).
  Products get no `Generated files` check until product sync (F2.3).
- Q: Which managed files outside skills does init copy until F2.3? → A: Those
  listed under `managed:` in `stacks/common/stack.yaml` (core path → product path):
  `check_doc_ids.py`, `check_commits.py`, `check_spec_artifacts.py`, the new
  `check_sources.py`, `merge-pr.sh`, `update-pr-branch.sh`, `hooks/pre-push`, and a
  product workflow kept in `stacks/common/managed/`. `check_speckit_drift.py` is not
  copied until F2.3: it needs the extension source, which a product does not have.
- Q: How is init tested? → A: Unit tests in `generator/tests` with a fixture core
  and a flag that skips the Spec Kit install (offline), plus a core CI job
  `Init smoke`: a full init with network into a temporary directory, then the
  product's own checks.
- Q: What is the size limit, and does the check run in core? → A: 25 MB per file.
  The check runs in core too, where `docs/sources/` is absent and the result is ok.
- Q: What does the `Sources` check verify? → A: (1) every register row has its
  version directory with exactly one `original.*` whose SHA-256 equals the row
  (`content.md` is derived and not hashed); (2) every file under `docs/sources/`
  except `incoming/` and the register belongs to a row; (3) every `SRC-NN@vN` cited
  in `docs/` or `specs/` exists; (4) every file is at most 25 MB; (5) `Supersedes`
  names an existing row. Citing a `superseded` version is allowed (history).
- Q: Register format? → A: One row per version: `ID | Version | Title | File |
  Lang | SHA-256 | Status | Supersedes | Received`; status `current`, `superseded`
  or `withdrawn`; a new version is a new row `vN+1` and the previous row becomes
  `superseded`; citations are `SRC-NN@vN §<section>`; `merge=union`.
- Q: Which converter? → A: PDF, DOCX, XLSX and PPTX through MarkItDown 0.1.9
  pinned exactly (MIT, offline, no cloud options); EML through a skill script on
  the Python standard library (MarkItDown has no EML support); JSON, Postman, CSV
  and Markdown are not converted (no `content.md`); a PDF without a text layer
  gives a warning and a request for a text version, no OCR in v0.
- Q: Images? → A: The original is archived; `content.md` is a description by the
  agent, headed as such, with visible text transcribed verbatim in its own section.
- Q: Where does an original come from? → A: A path given in the chat is copied;
  without one, the skill asks for the file in `docs/sources/incoming/`
  (git-ignored); it never reconstructs an original from content it has seen.
  `content.md` stays in the original's language (the only language exception in a
  product repository); everything derived is in English.
- Q: Where does a stack go? → A: Each `stack.yaml` declares `directory:`; a stack's
  `template/` lands in that directory, `common/template/` at the root. Two stacks
  with one directory, or one path from two layers, is an error and nothing is
  written. Per-stack sections of `tech.md` and `structure.md` come with the first
  real stack (F1.6 PR 2).
- Q: Does the common layer apply to core? → A: No, only to `kind: product`; core's
  generated files do not change.
- Q: Skill selection per profile? → A: Deferred to F1.6 PR 3; `af-intake` is also
  copied into core's `.claude/skills/`, where it is harmless.
- Q: Product constitution? → A: Spec Kit's template stays in this feature; the
  base constitution comes with the base preset (F1.6 PR 4).
- Q: Requirements? → A: FR-01 changes meaning, so it becomes
  `deprecated (→ FR-11)`; FR-11 is init with the common layer and stacks in
  subdirectories; FR-12 is source-material intake with the `Sources` check as its
  acceptance. ADR-0022 (product file kinds; the writing skill owns the format of
  each `docs/` file) and ADR-0023 (source materials, language exception), proposed.

### Session 2026-11-30 (clarify)

- Q: How is a source ID kept unique when two pull requests add material in
  parallel? → A: Like requirement IDs: the next free number on the current
  `develop`; the `Sources` check rejects a repeated (ID, version) pair and one ID
  with two different slugs, so a duplicate turns red after the merge train updates
  the branch.
- Q: Where do the skill's evals live and how are they run? → A: In
  `skills/af-intake/evals/` (skill-creator format: `evals.json` with `prompt`,
  `files`, `expectations`; small input files). The generator skips `evals/` when it
  copies a skill, so products do not get them. A sub-agent with a fresh context runs
  each eval on a product made by init; `check_sources.py` and the deterministic
  expectations grade it, qualitative expectations are graded by review, and the
  result goes into the pull request description. A unit test checks the file's
  shape and that its inputs exist.
- Q: What does intake do with sensitive data? → A: Personal data in business
  material is archived unredacted (private repository; evidence must be
  byte-identical). A secret (password, token, key) stops intake before anything is
  written, and the agent asks for a version without it: a committed secret cannot
  be removed without rewriting history. Secret scanning in CI is F1.5 part 2.

### Session 2026-11-30 (plan review)

- Q: Is `.claude/settings.json` (agent deny rules) managed in products? → A: Yes,
  added to the `managed:` list; without it the merge-train protection (ADR-0002)
  relies on the pre-push hook alone.
- Q: Does `af-intake` compute IDs, hashes and register rows itself? → A: No, a
  standard-library script in the skill does; the agent decides title, slug,
  language and the secret stop.
- Q: Does the product profile record its origin? → A: Yes, `core-commit` in
  `.factory/factory.yaml` (`unknown` outside git).
- Q: May an ID have several `current` versions? → A: No; the `Sources` check allows
  at most one `current` row per ID.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A maintainer creates a product repository with one command (Priority: P1)

A maintainer (or an agent on their behalf) runs `factory init` with a product name,
`ui` and zero or more stacks. The result is a local repository with the common
layer, each stack in its directory, the generated agent files, Spec Kit at core's
pin with the `ai-factory` extension, and the managed CI scripts, ready for review
and a first commit.

**Why this priority**: every product, starting with the PoC (F1.11), begins here
(FR-01 → FR-11).

**Independent Test**: init into a temporary directory from a fixture core with the
Spec Kit install skipped; compare the tree with the expected paths and contents.

**Acceptance Scenarios**:

1. **Given** a new directory, **When** init runs with `--product demo --ui none`
   and no stack, **Then** the directory holds the common layer at the root,
   `.factory/factory.yaml` with `product: demo`, `kind: product`, `ui: none`,
   `stacks: []`, the managed scripts and product workflow, the generated
   `.claude/` files and `CLAUDE.md`, a git repository on `develop` with
   `core.hooksPath` set, and no commit.
2. **Given** a fixture stack with `directory: web`, **When** init runs with that
   stack, **Then** its `template/` is under `web/` and its file-class globs reach
   the generated rules.
3. **Given** a non-empty target, an unknown stack, two stacks with the same
   directory, or one path from two layers, **When** init runs, **Then** it fails,
   names the cause and writes nothing.
4. **Given** standard input that is not a terminal and no `--product`, **When**
   init runs, **Then** it fails with a hint naming the missing argument.
5. **Given** network access, **When** the `Init smoke` CI job runs a full init,
   **Then** Spec Kit at core's pin and the extension are installed and the
   product's `Document IDs`, `Sources` and `Spec artefacts` checks pass in it.

### User Story 2 - A product owner's material becomes versioned evidence (Priority: P1)

In a product repository, the product owner hands over a document in the chat
(Polish, English or mixed). The agent, with `af-intake`, archives the original
byte for byte, writes a readable `content.md` in the original's language, and adds
a register row with hash, language and status. A new version of the same document
becomes the next version and supersedes the previous one.

**Why this priority**: requirements, the prototype and its acceptance cite these
sources (F1.11 P0); without the bytes and a hash there is no evidence.

**Independent Test**: the skill's evals (one Polish, one English case, one new
version) checked against their expectations.

**Acceptance Scenarios**:

1. **Given** a path to a Polish DOCX in the chat, **When** the agent runs
   `af-intake`, **Then** `docs/sources/SRC-01-<slug>/v1/original.docx` equals the
   file, `content.md` is Polish Markdown from the pinned converter, and the register
   has a `current` row with `Lang` `pl` and the file's SHA-256.
2. **Given** an English Postman collection, **When** intake runs, **Then** the
   original is archived without `content.md` and the row has `Lang` `en`.
3. **Given** a new version of SRC-01, **When** intake runs, **Then** a `v2` row
   with `Supersedes` `SRC-01@v1` is added and the `v1` row becomes `superseded`.
4. **Given** only the content of a file in the chat and no path, **When** intake
   runs, **Then** the agent asks for the file in `docs/sources/incoming/` and
   writes no original.
5. **Given** a file that contains an API key, **When** intake runs, **Then**
   nothing is written and the agent asks for a version without the secret.

### User Story 3 - CI keeps the evidence intact (Priority: P1)

The `Sources` check fails a pull request whose sources do not match their register,
whose citations do not resolve, or whose files are too large.

**Why this priority**: a hash that nobody checks is not evidence.

**Independent Test**: the check on fixture repositories with each defect.

**Acceptance Scenarios**:

1. **Given** a valid register and sources, **When** the check runs, **Then** it
   passes; **given** no `docs/sources/` (core), **Then** it passes.
2. **Given** an edited original, a missing or second `original.*`, an unregistered
   file, a repeated (ID, version) row, one ID with two slugs, a citation `SRC-07@v2` with no row, a file over 25 MB, or a `Supersedes`
   to a missing row, **When** the check runs, **Then** it fails and names each
   defect.

### Edge Cases

- `docs/sources/incoming/` holds files → ignored by the check (git-ignored anyway).
- A cited `superseded` version → allowed.
- `--stack common` → refused: the common layer is never listed.
- Init twice into the same directory → the second run fails (not empty).
- A PDF without a text layer → intake archives the original, warns, writes no
  invented content.
- An image → `content.md` is a labelled description, never presented as the source.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST contain `stacks/common/template/` with the header-only
  registers `docs/sources/README.md`, `docs/requirements/requirements.md`,
  `docs/adr/README.md`, `.factory/factory.yaml`, the product `AGENTS.md`
  (hand-written part stating the language exception for `docs/sources/**` and that
  every session starts with `af-factory`), `.gitignore` (`docs/sources/incoming/`),
  `.gitattributes` (`merge=union` for the three registers) and
  `.github/pull_request_template.md`.
- **FR-002**: `stacks/common/stack.yaml` MUST declare `file-classes` and the
  `managed:` list (core path → product path); `stacks/common/managed/` MUST hold the
  product CI workflow. The common layer MUST NOT be listed in `stacks:` and MUST be
  applied by the generator only for `kind: product`.
- **FR-003**: Every stack's `stack.yaml` MUST declare `directory:`; init MUST copy
  the common template to the root and each stack's template to its directory, and
  MUST fail without writing on any path collision, duplicate directory, unknown or
  reserved stack name, or a non-empty target.
- **FR-004**: `generator/factory_init.py` MUST take `--product`, `--ui`, `--stack`
  (repeatable) and the target; it MUST ask for missing values only on a terminal
  and otherwise fail with a hint.
- **FR-005**: Init MUST write `.factory/factory.yaml` and a copy of core's Spec Kit
  lock, run `git init` on `develop` with `core.hooksPath` = `scripts/hooks` and no
  commit, run sync with core sources and the product as target, install Spec Kit at
  the pin with integration `claude` and the `ai-factory` extension (skippable for
  tests), and copy the `managed:` files.
- **FR-006**: `factory_sync.py` MUST accept `--target <dir>` (default: the source
  root); with it, policies, skills and stacks are read from the source root and the
  profile is read and output written in the target.
- **FR-007**: Skill `af-intake` MUST archive originals as
  `docs/sources/SRC-NN-<slug>/vN/original.<ext>` (copy from a path, else ask for
  `incoming/`, never reconstruct), write `content.md` in the original's language
  with the pinned converter for PDF, DOCX, XLSX and PPTX, with its own standard-
  library script for EML, as a labelled description for images, and none for
  structured files, and maintain the register row (ID, version, title, file, lang,
  SHA-256, status, supersedes, received).
- **FR-008**: `af-intake` MUST ship `evals/evals.json` with at least a Polish
  case, an English case and a new-version case; the generator MUST NOT copy a
  skill's `evals/` directory; a unit test MUST check the evals file's shape and
  inputs.
- **FR-009**: `af-intake` MUST stop before writing anything when it detects a
  secret in the material and ask for a version without it; personal data is not
  redacted.
- **FR-010**: `scripts/ci/check_sources.py` MUST implement the five rules of the
  clarifications, reject repeated (ID, version) rows and one ID with two slugs,
  with a 25 MB limit, pass when `docs/sources/` is absent, and run as
  CI job `Sources` in core and in the product workflow; its tests run in core CI.
- **FR-011**: Core CI MUST run job `Init smoke` (full init with network, then the
  product's `check_doc_ids.py`, `check_sources.py` and `check_spec_artifacts.py`).
- **FR-012**: The register MUST mark FR-01 `deprecated (→ FR-11)` and add FR-11 and
  FR-12; ADR-0022 and ADR-0023 MUST be added as `proposed` with index rows;
  `docs/structure.md`, `docs/tech.md` and `AGENTS.md` (Checks) MUST describe the
  common layer, init, `af-intake` and the new checks.

### Key Entities

- **Layer**: a directory of files copied once into a product (common at the root, a
  stack in its `directory`).
- **Stack package**: `stacks/<name>/` with `stack.yaml` (`schema`, `directory`,
  `file-classes`; common also `managed`) and `template/`.
- **Product file kind**: template (copied once), managed (rewritten by core),
  authored (written by a skill in its format).
- **Source**: `SRC-NN`, a document from outside the team; each **version** `vN` has
  one original, an optional `content.md`, and one register row.

## Success Criteria *(mandatory)*

- **SC-001**: An init without stacks produces a product in which the three product
  checks pass, in under 2 minutes with network (CI job `Init smoke`).
- **SC-002**: Generator and check tests cover every acceptance scenario of US1 and
  US3 and pass; core's generated files are unchanged apart from the new
  `.claude/skills/af-intake/`.
- **SC-003**: Each `af-intake` eval names its expected files, register row and
  language; a fresh-context run of each meets them, with `check_sources.py`
  passing on the result (recorded in the pull request).
- **SC-004**: All checks listed in `AGENTS.md` pass on the branch.

## Assumptions

- Products are created on the maintainer's machine with network for the first
  run (Spec Kit and uv caches); GitHub repository creation stays manual (F1.11).
- The `af-factory` router named in the product `AGENTS.md` arrives with F1.4 PR 4,
  before F1.11 starts.
- MarkItDown runs through `uvx`; its transitive dependencies are not locked in v0
  (research note 2026-11-30); a pin change is a pull request.
- Attachment bytes in GitHub Copilot Chat are unverified (F1.11 TODO); the
  `incoming/` path covers it.
