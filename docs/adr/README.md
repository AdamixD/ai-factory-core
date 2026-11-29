# Architecture Decision Records

Format: MADR 4.0, one file per decision, `ADR-NNNN-kebab-title.md`.

- Frontmatter: `status`, `date`, `decision-date`, `deciders`, `supersedes`, `superseded-by`.
- A new ADR is `proposed`; only the owner changes its status.
- Numbers are the next free number and are never reused. Decisions are not rewritten – a new ADR supersedes the old one.
- CI (`scripts/ci/check_doc_ids.py`) checks that numbers are unique and that this index lists every ADR with its current status.

## Index

| ADR | Title | Status |
|---|---|---|
| [ADR-0001](ADR-0001-baseline-decisions-from-vault.md) | Baseline decisions from the design vault | accepted |
| [ADR-0002](ADR-0002-branch-protection-by-convention-and-merge-train.md) | Branch protection by convention and a merge train | accepted |
| [ADR-0003](ADR-0003-union-merge-for-shared-registers.md) | Union merge for shared registers and a local branch update in the merge train | accepted |
| [ADR-0004](ADR-0004-issue-numbered-branches-via-core-extension.md) | Issue-numbered work branches and spec directories through a core Spec Kit extension | accepted |
