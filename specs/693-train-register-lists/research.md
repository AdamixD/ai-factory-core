# Research: The merge train stops less on register conflicts

## R1 – What actually stopped the train on 2026-12-12

- **Decision**: treat the "Refined by" cell clash, the missing prediction and the skill wording as the causes. The
  planned row (driver merge and push, no round for a driver-resolved merge) is not a cause: it already holds.
- **Rationale**: every base merge on the branches of #655–#697 was re-merged with `git merge-tree --write-tree`
  three ways: with the driver, with a plain text merge for `merge=register` files, and compared with CI
  `Review record`.
  - The train's `f04f2683`, `36c496f9`, `5fc45e24` and `eb322748` conflicted as text only in a register. Each was
    clean with the driver and passed `Review record` without a round.
  - The hand merges `2c928491` and `74347617` were also clean with the driver.
  - The merges that needed rounds had real conflicts outside the registers: `adc83e30`, `649492e5` and `d2090768`.
  - Two merges (`9c946632`, `25be45e4`) also hit the driver's one unresolved register case. Both sides added an
    ID to the same ADR's "Refined by".
- **Alternatives considered**:
  - Changing the round rule so that a hand-resolved register conflict needs no round. Rejected: a hand
    resolution is content no reviewer saw (ADR-0071). The narrow rule ("only what the driver resolves") already
    holds.
  - Teaching the train to resolve every register row clash. Rejected: a removal or a different value is a
    decision.

## R2 – Which cells take the union

- **Decision**: a cell takes the union when, on all three sides, its trimmed text is either empty (`–`, `-` or
  nothing) or IDs matching the driver's `ID_RE` joined by exactly `", "`, all distinct. Each side's list with its
  new IDs removed must equal the base's list in order. Any other text (links, `→`, `;`, prose, issue numbers)
  stays a conflict. The coordinator's answer (Q2) adds a test for a mixed "Source" cell.
- **Rationale**: "purely a list" is checkable without knowing the column. Every column in the four registers that
  holds only ID lists ("Refined by", "Source", the roadmap's "FR" and "After") means a set of independent
  references.
- **Alternatives considered**: a list of column names (rejected, because products may add columns and a name
  says nothing about the content); accepting `#N` issue references (rejected, out of the observed need and
  outside `ID_RE`).

## R3 – Order of the union

- **Decision**: when base, ours and theirs are each in ascending ID order, the result is sorted ascending. The
  sort key is the prefix, then the number, then the suffix letter, so `ADR-0116 < ADR-0117` and `T-9 < T-10`.
  Otherwise the result is ours followed by theirs' new IDs in their order.
- **Rationale**: the registers keep "Refined by" ascending (`ADR-0084, ADR-0097, ADR-0116, ADR-0117` in the
  hand-resolved `9c946632`). The fallback keeps the base order and is deterministic per side, like the driver's
  row order (the base side first).
- **Alternatives considered**: always sorting (rejected, because it would reorder a list kept in another order on
  purpose); ours then theirs always (rejected, because it gives `…, ADR-0117, ADR-0116` in the observed case).

## R4 – How the prediction runs

- **Decision**: `update-pr-branch.sh --dry-run` runs exactly the update's path: fetch into its temporary refs,
  the up-to-date check, the merge in a temporary detached worktree at the base tip with the driver of the
  script's checkout. It then reports and removes the worktree and refs, and skips the push. The fetch passes
  `--no-write-fetch-head` in both modes.
- **Rationale**: `git merge-tree --write-tree` in the caller's repository reads `.gitattributes` from the
  caller's working tree, not from the base. The coordinator's checkout may be on any branch. The update's own
  worktree reads the base's attributes, so the prediction equals the update by construction. The merge commit
  object in the temporary worktree is unreferenced and is left for git's garbage collection.
- **Alternatives considered**: `git merge-tree` with `--attr-source` or `attr.tree` (rejected: it needs git 2.40
  or 2.46 and is a second code path that could drift from the update); predicting from GitHub's `mergeable`
  (rejected: it ignores the driver, which is the whole problem).

## R5 – Telling register rows from other files

- **Decision**: after a failed merge, each unmerged path is classified with `git check-attr merge -- <path>`
  (`register` → register file). The driver's lines `merge-registers: <path>: conflict on <ID> in table '<t>':
  <why>` from the merge's output give the IDs. A register file with no such line is reported as "text outside
  the tables". The error is a single line:
  `merge conflict: register rows the driver cannot merge: <path> (<ID>: <why>; …); other files: <paths>; <hint>`.
  The hint is to merge `<base>` into `<head>` by hand in a clone with the register driver (the setup line of
  `AGENTS.md`) and to review the resolution in a round `Kind: technical – base merge: …` (ADR-0071). Git's own
  merge output is still printed to stderr before it.
- **Rationale**: the attribute is the same source the merge itself used, and the driver's message already names
  the ID.
- **Alternatives considered**: a fixed list of register paths in the script (rejected, because products and
  `.gitattributes` can change it).

## R6 – Exit code of `merge-pr.sh --dry-run`

- **Decision**: a predicted conflict ends the dry run with exit 3 after the other dry-run lines are printed. A
  prediction refused for a moved branch (exit 1 of the update script) ends it with exit 1. Clean or up to date
  ends it with exit 0, as today. The answer comes from the coordinator (Q1).
- **Rationale**: `af-merge` step 2 stops on any non-zero dry run, so the maintainer is not asked about a merge
  the train would stop.
