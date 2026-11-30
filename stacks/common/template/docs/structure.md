# Structure

> Created by `factory init` from ai-factory-core; owned by this product from now
> on. Each stack lives in its own directory and adds a `## Stack <name>` section
> below (ai-factory-core ADR-0024).

```text
<product>/
├── AGENTS.md            instructions for agents (CLAUDE.md = @AGENTS.md, generated)
├── docs/                living state: product, tech, structure, requirements, ADRs, sources
│   ├── sources/         source materials as versioned evidence (only through af-intake)
│   ├── requirements/    requirements register (FR/NFR)
│   └── adr/             decisions of this product
├── contracts/           openapi.yaml – the only canon of the API (from the data-model step)
├── specs/               feature history, one directory per feature (never changed after merge)
├── .specify/            Spec Kit, installed at the pin (never edited by hand)
├── .factory/            profile (factory.yaml), Spec Kit pin, design/DESIGN.md of the
│                        organisation (managed, UI products)
├── .claude/             generated rules and skills, settings (managed)
├── .github/             workflows (managed), pull request template
├── scripts/             CI checks, merge train, hooks (managed)
└── <stack directory>/   one per stack (for example web/), described below
```

## Rules
- Shared files stay at the root: `docs/`, `contracts/`, `specs/`. A stack never
  writes outside its directory except its managed workflow.
- `specs/<feature>/contracts/` is the feature's draft of an API change; the same
  pull request updates `contracts/openapi.yaml`, which stays the only canon.
- Managed files (`.github/workflows/`, `scripts/`, `.claude/settings.json`,
  `.factory/design/`) change only in ai-factory-core.
- Binaries live in plain git; source materials are limited to 25 MB per file
  (CI `Sources`); no Git LFS.
