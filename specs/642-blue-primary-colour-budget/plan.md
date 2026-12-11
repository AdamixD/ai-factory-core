# Implementation Plan: Blue primary and exception-only status tints in the organisation tokens

**Branch**: `feat/642-blue-primary-colour-budget` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/642-blue-primary-colour-budget/spec.md`

## Summary

Five token values change (`primary`, `primary-foreground`, `sidebar-primary`, `sidebar-primary-foreground` in both
modes, light `ring`) in `design/DESIGN.md` and `design/tokens/dark.tokens.json`, and the generated
`stacks/react/catalogue/styles/tokens.css` follows. The catalogue stops using the primary as a text colour (through
`postprocess.py`, since the files are CLI output), `StatusBadge` tints its exception tones, and the data-table block
gains `PriorityBadge` and `TypeIcon`. The token tests gain the primary and tint pairs. The dashboard remaps
`statusTone`, its graph legend and its link colours. A proposed ADR refines ADR-0032; `DESIGN.md`, `docs/tech.md` and
the roadmap row follow. Showcase and dashboard baselines are retaken in the pinned container. Research:
[research.md](research.md); parts: [contracts/catalogue-parts.md](contracts/catalogue-parts.md).

## Technical Context

**Language/Version**: TypeScript 6 / React 19 (catalogue, template, dashboard), Node 26; Python 3.12 (postprocess,
generator tests)

**Primary Dependencies**: shadcn/ui on Base UI (style `base-rhea`), Tailwind CSS 4, `cn` 0.5.2 (class merging),
`lucide-react` 1.84.0, `@google/design.md` 0.4.0 (DESIGN.md lint)

**Storage**: N/A

**Testing**: Vitest (catalogue blocks, `tokens.rules.test.ts`, dashboard unit), Playwright with axe and visual
baselines (template `e2e/catalogue.spec.ts`, dashboard `e2e/`), generator tests (`postprocess.py --check`, registry),
`scripts/tests`

**Target Platform**: browsers of the products' users and the dashboard (light and dark mode)

**Project Type**: design system and component catalogue (library reaching products through init and sync) plus a
web dashboard

**Performance Goals**: N/A (no runtime cost: colour values and classes)

**Constraints**: WCAG 2.1 AA (4.5:1 text, 3:1 non-text and focus) in both modes; tokens only (E1); no company or
brand name; navigation unchanged; no new token

**Scale/Scope**: 5 token values, 4 CLI component files, 1 block file, 1 showcase, 1 template label file, 4 dashboard
files and 2 dictionaries, docs, ~100 template and ~100 dashboard baseline images

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | every step through its skill, on `feat/642-…` from `develop`, issue #642 | pass |
| II `docs/` is the living state | `design/DESIGN.md`, `docs/tech.md`, the ADR index and the roadmap row in the same pull request | pass |
| III Stable identifiers | the ADR number comes from the coordinator (`scripts/next_id.py`); no FR/NFR added | pass |
| IV No fork of Spec Kit | no file under `.specify/` edited except the ignored `feature.json` | pass |
| V One source, two agents | no policy or skill change; `factory_sync --check` stays clean | pass |
| VI Guardrails are checks | the token tests gain the new pairs; axe and baselines gate the look | pass |
| VII Decisions recorded | ADR (proposed) refining ADR-0032; the maintainer's answers in the spec's Clarifications | pass |
| VIII English, attributed | all artefacts in English; Polish only in `lib/text/pl.ts` (data) | pass |
| Catalogue procedure (AGENTS.md) | CLI files changed only via `postprocess.py`; tokens.css regenerated with `npm run tokens` in a product made by init; template smoke run | pass |

## Project Structure

### Documentation (this feature)

```text
specs/642-blue-primary-colour-budget/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/catalogue-parts.md
├── checklists/requirements.md
├── tasks.md
└── review.md
```

### Source Code (repository root)

```text
design/
├── DESIGN.md                         # light primary, primary-foreground, sidebar-primary, ring; prose; E10
└── tokens/dark.tokens.json           # dark primary, primary-foreground, sidebar-primary(-foreground)
docs/
├── adr/ADR-0113-….md, adr/README.md  # proposed, refines ADR-0032 and ADR-0036
├── tech.md                           # token tests and the colour budget
└── roadmap.md                        # T-99 → done
stacks/react/catalogue/
├── postprocess.py                    # text-primary → text-foreground in button, badge, empty, field
├── ui/{button,badge,empty,field}.tsx # its output
├── blocks/data-table/columns.tsx     # StatusBadge tint, PriorityBadge, TypeIcon
├── blocks/data-table/index.ts        # exports
├── blocks/data-table/badges.test.tsx # new unit tests
├── registry.json                     # data-table description and the new test file
└── styles/tokens.css                 # regenerated
stacks/react/template/
├── tokens.rules.test.ts              # primary and tint pairs
├── eslint.config.js (+ eslint.rules.test.ts)  # rule E10: the primary never colours text (review R1-3)
├── src/features/activity/ActivityPage.tsx      # "Assigned" neutral (review R1-2)
├── src/app/CatalogueShowcase.tsx     # tones, priorities, type icons
├── src/features/tasks/labels.ts      # "In review" → info (template, new products only)
└── e2e/__screenshots__/              # retaken
dashboard/
├── src/domain/dashboard.ts (+ test)  # statusTone state map
├── src/lib/view.tsx                  # inline link in the text colour
├── src/features/overview/OverviewPage.tsx  # collisions link in the text colour
├── src/features/branch/BranchPage.tsx      # current-step icon in the text colour
├── src/lib/text/{en,pl}.ts           # graph legend
├── src/features/graph/GraphCanvas.tsx      # selected node in the text colour (review R1-5)
└── e2e/__screenshots__/              # retaken
```

**Structure Decision**: the parts live where the catalogue already keeps status parts (the data-table block); the
dashboard edits stay out of T-95's files (`WorkPage.tsx`, the item/epic column, `scripts/factory_dashboard.py`) and
US-55's `PlanPage.tsx`. `lib/view.tsx` changes one class string, which T-95 may also touch; the coordinator merges
T-99 first.

## Phase 1 design notes

- **Data model**: [data-model.md](data-model.md) – the token values before and after, and the tones.
- **Contracts**: [contracts/catalogue-parts.md](contracts/catalogue-parts.md) – the props and the look of
  `StatusBadge`, `PriorityBadge` and `TypeIcon`, the public interface products use.
- **Quickstart**: [quickstart.md](quickstart.md) – how to see and check the change.

Post-design Constitution Check: unchanged, all pass.

## Complexity Tracking

No violations.
