# Structure – ai-factory-core

Status legend: **now** exists; **planned (Fx.y)** arrives with that roadmap task.

```text
ai-factory-core/
├── AGENTS.md  CLAUDE.md     entry instructions for agents (now: hand-written; generated from F1.5)
├── .specify/                Spec Kit, installed from the pinned commit (never edited by hand)
│   └── memory/constitution.md   owned by core (excluded from the drift test)
├── .claude/skills/          Spec Kit skills for Claude Code (installed)
├── .github/
│   ├── workflows/ci.yml     CI: document IDs, Spec Kit drift
│   └── skills/              Copilot skills (planned F1.2)
├── .factory/
│   ├── factory.yaml         profile of this repository
│   ├── speckit.lock.json    Spec Kit pin
│   └── manifest.json        hashes of managed files (planned F1.5)
├── docs/                    living state (product, tech, structure, architecture,
│   ├── requirements/        domain model, glossary, roadmap, requirements, ADR)
│   ├── adr/
│   └── runbooks/
├── specs/                   immutable feature history (one folder per feature)
├── scripts/ci/              CI checks
├── skills/  agents/         source of skills and agents (planned F1.4)
├── speckit/                 source of presets, the extension and bundles (planned F1.6)
├── stacks/                  stack packages (planned F2.1)
├── generator/               `factory sync` (planned F1.5)
├── dashboard/               status dashboard (planned F2.4)
└── <rules>/                 rules and contracts; name and format decided in F0.6
```

## Ownership of files
| Path | Written by | Edit by hand? |
|---|---|---|
| `.specify/` except `memory/constitution.md`, `.claude/skills/speckit-*` | Spec Kit install | no – the drift test fails |
| `.specify/memory/constitution.md` | core maintainers | yes, through a pull request |
| `AGENTS.md`, `CLAUDE.md` | hand-written now, generator later | until F1.5 |
| `docs/`, `scripts/`, `.factory/`, `.github/workflows/` | core maintainers | yes |
| `specs/<feature>/` | the Spec Kit process | only while the feature is open |

## Branches
`develop` (default, integration) and `main` (production). See the constitution,
section "Branching and Delivery".
