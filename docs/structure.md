# Structure – ai-factory-core

Status legend: **now** exists; **planned (Fx.y)** arrives with that roadmap task.

```text
ai-factory-core/
├── AGENTS.md  CLAUDE.md     entry instructions for agents (now: hand-written; generated from F1.5)
├── .specify/                Spec Kit, installed from the pinned commit (never edited by hand)
│   ├── memory/constitution.md   owned by core (excluded from the drift test)
│   ├── extensions/, extensions.yml  installed core extensions (`ai-factory`, ADR-0004)
│   └── feature.json         active-feature pointer, machine-local (git-ignored)
├── .claude/
│   ├── settings.json        agent deny rules (pushes to main/develop, force push)
│   └── skills/              Spec Kit skills (installed, incl. speckit-ai-factory-*)
│                            + af-* copies from skills/ (until F1.5)
├── .github/
│   ├── workflows/ci.yml     CI: document IDs, Spec Kit drift, base is current,
│   │                        commit messages, spec artefacts, skill copies, shell scripts
│   ├── pull_request_template.md  record sections of a lean change (ADR-0019)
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
├── .gitattributes           merge=union for the requirements register and ADR index (ADR-0003)
├── scripts/
│   ├── merge-pr.sh          merge train – the only merge path (ADR-0002)
│   ├── update-pr-branch.sh  local branch update used by the train (ADR-0003)
│   ├── hooks/pre-push       rejects pushes to main/develop (`git config core.hooksPath scripts/hooks`)
│   ├── tests/               tests of scripts, hooks and the local update
│   └── ci/                  CI checks
├── skills/                  source of skills (now: af-merge, af-grilling, af-requirements,
│                            af-adr, af-handoff; more in F1.4)
├── agents/                  source of agents (planned F1.4)
├── speckit/                 source of presets, the extension and bundles
│   └── extensions/ai-factory/   now: branch step (ADR-0004); presets and bundles F1.6
├── stacks/                  stack packages (planned F2.1)
├── generator/               `factory sync` (planned F1.5)
├── dashboard/               status dashboard (planned F2.4)
└── <rules>/                 rules and contracts; name and format decided in F0.6
```

## Ownership of files
| Path | Written by | Edit by hand? |
|---|---|---|
| `.specify/` except `memory/constitution.md`, `.claude/skills/speckit-*` | Spec Kit install (and `specify extension add` for core extensions) | no – the drift test fails |
| `speckit/extensions/<id>/` | core maintainers | yes – then reinstall (`docs/tech.md`) |
| `skills/<name>/` | core maintainers | yes – the source of the skill |
| `.claude/skills/af-*` | copied from `skills/` (generator from F1.5) | no – CI `Skill copies` fails |
| `.specify/memory/constitution.md` | core maintainers | yes, through a pull request |
| `AGENTS.md`, `CLAUDE.md` | hand-written now, generator later | until F1.5 |
| `docs/`, `scripts/`, `.factory/`, `.github/workflows/` | core maintainers | yes |
| `specs/<feature>/` | the Spec Kit process | only while the feature is open |

## Branches
`develop` (default, integration) and `main` (production). See the constitution,
section "Branching and Delivery". Both are protected by convention and merged
only through `scripts/merge-pr.sh` (ADR-0002, details in `docs/tech.md`).

A feature starts with `/speckit-specify` for an existing GitHub issue: its mandatory
`before_specify` hook (`/speckit-ai-factory-feature`, ADR-0004) creates the branch
`<type>/<issue>-<slug>` from `develop` (`hotfix` from `main`; the issue number is not
padded) and names the spec directory `specs/<issue, 3 digits>-<slug>`. Spec Kit's own
`git` extension is not installed. Without an agent, run the script directly:
`.specify/extensions/ai-factory/scripts/bash/create-feature-branch.sh --type chore --issue 12 --short-name branch-template`.
