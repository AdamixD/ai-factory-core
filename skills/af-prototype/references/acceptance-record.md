# Acceptance record format (`docs/ux/acceptance/prototype-vN.md`)

```markdown
# Prototype v1 – acceptance

- Date: 2026-12-10
- Commit shown: 4f2c9e1d0a7b3c5e8f9a1b2c3d4e5f6a7b8c9d0e (develop), tag `prototype-v1`
- Product owner: Anna Nowak (R&D)
- Shown by: maintainer and agent

## Sources
| Source | Title | Used by |
|---|---|---|
| SRC-01@v2 | Brief produktu | FR-01, FR-02 |
| SRC-03@v1 | Surowce i limity | FR-03 |

## Stories
| ID | Story | FR | Outcome | Notes |
|---|---|---|---|---|
| US-01 | Walking skeleton | FR-01 | accepted | – |
| US-02 | Edit phases and percentages | FR-02, FR-03 | changes | percentages with 3 decimal places, not 2 |

## Decisions
- The water phase is always shown first (product owner).

## Changes requested
- CR-001: variants A/B of a formula instead of linear versions (FR-06).
```

| Part | Rule |
|---|---|
| Commit shown | the full SHA of `origin/develop` that ran during the walkthrough; the tag points at it |
| Sources | every source cited (through the register's Source column) by an FR of a shown story, as `SRC-NN@vN` of the version current on the date; CI `Sources` checks that each exists |
| Stories | every story shown; outcome `accepted`, `changes` or `rejected`; Notes say what changes or why rejected |
| Decisions | what the product owner decided that is not a requirement change |
| Changes requested | one line per change request, starting with its `CR-NNN` from `docs/requirements/changes.md` (recorded through `af-requirements`, status `proposed`), then the change and the FR; `- None.` when there is none. A story that misses an existing FR (precision below what `FR-03` of the example requires) is a fix for the prototype, listed in the story's Notes, not a change request |

A record is never edited after its pull request merges: a later walkthrough is a
new version with its own record.
