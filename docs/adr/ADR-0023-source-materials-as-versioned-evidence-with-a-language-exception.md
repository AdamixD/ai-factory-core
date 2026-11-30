---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0023 Source materials as versioned evidence in the repository, with a language exception

## Context and Problem Statement
Products start from material handed over by a product owner or a customer:
documents, spreadsheets, e-mails, API collections, images, in Polish, English or
both. Requirements (FR-06), the prototype and its acceptance must cite this
material, and a later version of a document must not silently change what an
earlier decision was based on. Product repositories are in English (constitution
VIII), but a translation of a source is no longer evidence.

Agents receive material in different ways. Claude Code gets a path for a dragged
file; GitHub Copilot Chat gets the content as context without the bytes
(unverified, roadmap F1.11).

Where and in what form does a product keep its sources, how are versions and
citations recorded, and in which language?

## Decision Drivers
- Evidence must be byte-identical to what was received and checkable.
- Citations must resolve and survive new versions.
- Agents must read the content cheaply, without re-parsing binaries each session.
- No services outside the repository and the developer's machine.
- English everywhere except where translation destroys evidence.

## Considered Options
1. Originals in git under `docs/sources/`, one directory per version with a
   converted `content.md`, a register with SHA-256, no translations, no Git LFS
2. The same with Git LFS for binaries
3. Only converted Markdown in the repository, originals in a shared drive
4. Translate every source to English on intake

## Decision Outcome
Chosen option: "1", because it keeps the evidence, its hash and its readable form
in one reviewed place without new infrastructure.

- **Layout**: `docs/sources/SRC-NN-<slug>/vN/original.<ext>` plus `content.md` for
  converted types. Register `docs/sources/README.md`, one row per version: `ID |
  Version | Title | File | Lang | SHA-256 | Status | Supersedes | Received`;
  status `current` (at most one per ID), `superseded`, `withdrawn`; `merge=union`.
  IDs are the next free number on `develop` and never reused.
- **Citation**: `SRC-NN@vN §<section>`. Citing a superseded version stays valid; it
  records what an earlier decision was based on. Acceptance records (for example
  `docs/ux/acceptance/prototype-vN.md`, F1.6 PR 3) name the versions they accepted.
- **Intake** only through the `af-intake` skill: a path from the chat is copied; with
  no path, the owner drops the file into `docs/sources/incoming/` (git-ignored); an
  original is never reconstructed from content. A deterministic script assigns IDs,
  copies bytes, hashes and writes the row.
- **Conversion**: PDF, DOCX, XLSX, PPTX with MarkItDown 0.1.9 (MIT, offline without
  its cloud options; vault review 2026-11-30), EML with a standard-library script;
  images get a labelled agent description; JSON, Postman, CSV and Markdown are not
  converted. No OCR in v0.
- **Language exception**: originals and `content.md` keep the original's language.
  Everything derived (requirements, glossary, specs, code) is in English and cites
  the source. The product `AGENTS.md` states the exception so agents do not
  "fix" it. In core, eval inputs of `af-intake` and test fixtures that stand for
  source material fall under the same exception.
- **Secrets** stop intake before anything is written; personal data in business
  material is kept unredacted (private repositories).
- **CI `Sources`** (`scripts/ci/check_sources.py`, in core and products): row format,
  unique (ID, version), one slug and at most one `current` per ID, exactly one
  original per version with a matching SHA-256, no unregistered files, every cited
  `SRC-NN@vN` exists, `Supersedes` resolves, files at most 25 MB.

### Consequences
- Good: every requirement can be traced to the exact bytes it came from.
- Good: a new version never rewrites history; affected requirements are found by
  their citations.
- Good: no LFS quota or second storage; the repository is self-contained.
- Bad: binaries grow the repository; the 25 MB limit bounds each file, not the total.
- Bad: scanned PDFs get no text until OCR is added.
- Bad: MarkItDown's transitive dependencies are not locked; a pin change is a pull
  request with a security advisory check.
- Bad: Polish text in a product repository and in core test fixtures is an
  exception reviewers must know.

### Confirmation
- CI `Sources` and its tests (`scripts/tests/test_check_sources.py`).
- `af-intake` evals (Polish and English cases, a new version, no path, a secret)
  run on a product made by init; results in the pull request that changes the skill.
- Pilot F1.11: the product owner's mixed-language material goes through intake.

## Pros and Cons of the Options

### 1. Git, per-version directories, register with hashes
- Good: one place, reviewable in pull requests, checkable in CI.
- Bad: repository growth; binary diffs are not readable (`content.md` is).

### 2. Git LFS
- Good: smaller clones.
- Bad: LFS quota on GitHub Free, extra setup in CI and for agents; pointer files
  break hashing of what is in git.

### 3. Markdown only, originals elsewhere
- Good: small repository.
- Bad: the evidence leaves the repository; hashes point to files nobody can check
  in CI.

### 4. Translate on intake
- Good: everything in English.
- Bad: a translation is not evidence; costly in tokens; translations drift from
  the originals.

## More Information
- Related: FR-12, FR-06; ADR-0022; constitution III, VIII; roadmap F1.6, F1.11, F1.14.
- Converter review: vault "Konwerter dokumentów do Markdown dla af-intake 2026-11-30".
