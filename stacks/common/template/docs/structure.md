# Structure

> Created by `factory init` from ai-factory-core; owned by this product from now
> on. Each stack lives in its own directory and adds a `## Stack <name>` section
> below (ai-factory-core ADR-0024).

```text
<product>/
├── AGENTS.md            instructions for agents (CLAUDE.md = @AGENTS.md, generated)
├── docs/                living state: product, tech, structure, requirements, ADRs, sources
│   ├── sources/         source materials as versioned evidence (only through af-intake)
│   ├── requirements/    requirements register (FR/NFR); changes.md – change requests CR-NNN
│   ├── adr/             decisions of this product
│   ├── GLOSSARY.md      terms and their source terms; domain-model.md – conceptual model (af-grilling)
│   ├── roadmap.md       stage, gate and plan (only through af-roadmap; CI Roadmap)
│   ├── ux/acceptance/   prototype acceptance records prototype-vN.md (af-prototype)
│   ├── data-model.md    logical relational model (af-derive-model)
│   └── generated/       schema.sql – PostgreSQL DDL, data-model/ – the erwin export package and model.json,
│                        both generated from data-model.md (never edited; CI Data model)
├── contracts/           openapi.yaml – the only canon of the API (from the data-model step)
├── tests/vectors/       invariant vectors <invariant>.json, shared by every stack (README.md;
│                        CI Contract)
├── specs/               feature history, one directory per feature (never changed after merge)
├── .specify/            Spec Kit at the pin with core's extension, presets and bundles
│                        (never edited by hand), except memory/constitution.md: the
│                        product's constitution (amend with /speckit-constitution)
├── .factory/            profile (factory.yaml), Spec Kit pin, schemas/ (the invariant
│                        vector format, managed); in UI products the
│                        organisation tokens design/DESIGN.md and design/tokens/ and the
│                        UI catalogue lock ui.lock.json (managed by ai-factory-core)
├── .claude/             Claude Code: generated rules, skills and agents, settings (managed)
├── .github/             workflows (managed), pull request template, issue forms
│                        (User Story, Bug, Task; core ADR-0040); GitHub Copilot: generated
│                        skills/af-*, agents/af-*, hooks/af-* (and instructions/af-* only
│                        without Claude Code)
├── .vscode/settings.json  SPECKIT_PYTHON_EXECUTABLE for the human's VS Code terminal
├── scripts/             CI checks, merge train, hooks (managed)
└── <stack directory>/   one per stack (for example web/), described below
```

## Rules
- Shared files stay at the root: `docs/`, `contracts/`, `tests/vectors/`, `specs/`. A stack never
  writes outside its directory except its managed workflow.
- `specs/<feature>/contracts/` is the feature's draft of an API change; the same
  pull request updates `contracts/openapi.yaml`, which stays the only canon
  (OpenAPI 3.1, `info.version` 0.x until the backend is accepted, no remote
  `$ref`). CI `Contract` enforces it and validates the canon.
- Files in `docs/` that a skill writes (roadmap, glossary, domain and data model,
  acceptance records) are created by that skill in its format; they have no
  template. `docs/generated/` holds only generated files: change their source and
  regenerate them.
- Managed files (`.github/workflows/`, `scripts/`, `.claude/settings.json`,
  `.factory/design/`, `.factory/schemas/`) change only in ai-factory-core. Generated agent
  files – Claude Code's `CLAUDE.md`, `.claude/rules/af-*`, `.claude/skills/af-*`,
  `.claude/agents/af-*` and GitHub Copilot's `.github/skills/af-*`, `.github/agents/af-*`,
  `.github/hooks/af-*`, `.github/instructions/af-*` – are never edited by hand: product sync
  rewrites them from core.
- Binaries live in plain git; source materials are limited to 25 MB per file
  (CI `Sources`); no Git LFS.
