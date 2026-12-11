# Tech

> Created by `factory init` from ai-factory-core; owned by this product from now
> on. Each stack adds a `## Stack <name>` section below; record tool decisions in
> ADRs (`docs/adr/`) and keep this file current in the same pull request.

## Process and checks
| Area | Choice | Notes |
|---|---|---|
| Process | github/spec-kit at the pin in `.factory/speckit.lock.json` with the core extension `ai-factory` | specify → clarify → plan → tasks → analyze → implement |
| Agent files | generated from ai-factory-core for the tools `agents:` in `.factory/factory.yaml` lists: Claude Code (`CLAUDE.md`, `.claude/rules/af-*`, `.claude/skills/af-*`, `.claude/agents/af-*`), GitHub Copilot in VS Code (`.github/skills/af-*`, `.github/agents/af-*`, `.github/hooks/af-*`, and `.github/instructions/af-*` only without Claude Code); `.factory/file-classes.json`; Spec Kit's `.claude/skills/speckit-*` and `.github/skills/speckit-*` | never edited by hand; Copilot's approvals live in each human's VS Code user settings (ai-factory-core `docs/runbooks/vscode-copilot.md`) |
| CI | GitHub Actions: `.github/workflows/ci.yml` (process checks), `.github/workflows/review.yml` (review record and comment; an edit of the description that leaves its review lines unchanged is not checked again, ai-factory-core ADR-0061 rule 6) and one workflow per stack, all managed by core | Document IDs, Secrets, Base is current, Commit messages (with the branch name), Through a pull request (pushes to `develop` and `main`), Spec artefacts, Review record, Review summary, Sources, Roadmap, Contract, Data model; a check that guarantees a `MUST` guardrail is named with its ID (ai-factory-core ADR-0058) |
| Merge path | merge train `scripts/merge-pr.sh` (skill `af-merge`) | never the merge button |
| Source materials | `docs/sources/`, skill `af-intake`, CI `Sources` | originals keep their language |
| Contract | `contracts/openapi.yaml`, the only canon of the API | created at the data-model step |
| Invariant vectors | `tests/vectors/<invariant>.json` in the format of `.factory/schemas/invariant-vectors.schema.json` (managed); `scripts/ci/check_vectors.py` in CI `Contract` | written with each business rule in the prototype, mapped to the contract at P3, passed by the backend (core FR-29) |
| Data model | `docs/domain-model.md` (conceptual), `docs/data-model.md` (logical), `docs/generated/schema.sql` (PostgreSQL DDL from `scripts/data_model_ddl.py`) and `docs/generated/data-model/` (the erwin export package and `model.json` from `scripts/data_model_package.py`), both CI `Data model`; organisation values in the `data-model:` block of `.factory/factory.yaml` | the logical model is the source of truth at every stage (core ADR-0038, core ADR-0039) |

## Checks
```bash
python3 scripts/ci/check_doc_ids.py --base origin/develop   # without --base: the Sources of every spec
python3 scripts/ci/check_sources.py
python3 scripts/ci/check_env_files.py
python3 scripts/ci/check_commits.py --title "<pull request title>" --range origin/develop..HEAD --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_breaking.py --title "<pull request title>" --base origin/develop --body-file <description file>   # a breaking change carries ! (core ADR-0074)
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_vectors.py
```
