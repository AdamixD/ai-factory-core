# Tech

> Created by `factory init` from ai-factory-core; owned by this product from now
> on. Each stack adds a `## Stack <name>` section below; record tool decisions in
> ADRs (`docs/adr/`) and keep this file current in the same pull request.

## Process and checks
| Area | Choice | Notes |
|---|---|---|
| Process | github/spec-kit at the pin in `.factory/speckit.lock.json` with the core extension `ai-factory` | specify → clarify → plan → tasks → analyze → implement |
| Agent files | generated from ai-factory-core (`CLAUDE.md`, `.claude/rules/af-*`, `.claude/skills/af-*`, `.claude/agents/af-*`, `.factory/file-classes.json`) | never edited by hand |
| CI | GitHub Actions: `.github/workflows/ci.yml` (process checks), `.github/workflows/review.yml` (review record and comment) and one workflow per stack, all managed by core | Document IDs, Base is current, Commit messages, Spec artefacts, Review record, Review summary, Sources |
| Merge path | merge train `scripts/merge-pr.sh` (skill `af-merge`) | never the merge button |
| Source materials | `docs/sources/`, skill `af-intake`, CI `Sources` | originals keep their language |
| Contract | `contracts/openapi.yaml`, the only canon of the API | created at the data-model step |

## Checks
```bash
python3 scripts/ci/check_doc_ids.py
python3 scripts/ci/check_sources.py
python3 scripts/ci/check_commits.py --title "<pull request title>" --range origin/develop..HEAD
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
```
