---
status: proposed
date: 2026-12-08
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0003
---
# ADR-0073 Shared registers and the roadmap merge by row ID through a git merge driver

## Context and Problem Statement
ADR-0003 gave the requirements register, the change requests and the ADR index `merge=union`
and made the merge train update branches locally. Union handles parallel appends, but the
parallel wave of 2026-12-08 hit its limits three times:
- a row changed on one side next to a row appended on the other kept both versions: the index
  showed `ADR-0069 … proposed` beside `accepted` (#349, fixed by hand);
- a changed column layout ("Refined by", #354) doubled the whole ADR index table (#359);
- `docs/roadmap.md` has no driver, so every parallel pull request that touched its rows
  conflicted (#357, #358) and needed a manual base merge and a technical review round
  (ADR-0071).

Every pull request adds or changes rows in these four files. How should parallel changes to
them merge, in the train and in a session that merges `develop` by hand?

## Decision Drivers
- parallel pull requests that change their own rows land without a hand resolution
- no stale or doubled rows; a real conflict stops and names the ID
- the same result in the train, in a session's clone and in CI's re-merge of a merge commit
  (ADR-0071)
- registers stay single readable files; standard library only; no force pushes (ADR-0002)

## Considered Options
1. A git merge driver `merge=register` that merges table rows by ID, three-way
2. Keep union and normalise after `git merge` (rebuild rows by ID, drop duplicates)
3. Option 2 plus the ADR index rows generated from the ADR frontmatter

## Decision Outcome
Chosen option: "1", because only a three-way merge by ID knows which of two versions of a row
is the newer one, and it covers the roadmap, the registers and a column change with one rule.

| Element | Decision |
|---|---|
| Files | `docs/requirements/requirements.md`, `docs/requirements/changes.md`, `docs/adr/README.md`, `docs/roadmap.md`: `merge=register` in `.gitattributes`, instead of `merge=union` |
| Driver | `scripts/merge_registers.py %O %A %B %P`, standard library: text outside the tables (headers included) merges with `git merge-file`; rows of a table whose first cells are unique IDs merge by ID against the base – one side changed takes that side, both changed merge cell by cell, a row moved to another table follows the mover, appended columns of one side are kept |
| Conflict | the same cell changed differently, change against deletion, a row in the old layout after a column change: markers around that row only, `merge-registers: <file>: conflict on <ID> …`, exit 1 (the train exits 3 as before) |
| ID collision | a new ID added on both sides with different rows keeps both rows; CI `Document IDs` reports it (NFR-05, as with union) |
| Fallback | a table without IDs merges as text; a file with an ID in two tables merges as text |
| Train | `scripts/update-pr-branch.sh` passes the driver by `git -c` from its own checkout: no change to the clone's config; everything else of ADR-0003 stays |
| Sessions | once per clone: `git config merge.register.driver 'python3 scripts/merge_registers.py %O %A %B %P'` (AGENTS.md "Setup"); without it git uses its text merge and stops on the conflict, never a silent union |
| CI | `check_review_record.py` re-merges merge commits with the same driver, so a merge it resolved is git's own merge (ADR-0071) |
| Products | PRODUCTS |

### Consequences
- Good: the cases of #349, #357 and #358 merge with no hand step (replayed in
  `specs/360-register-merge-by-id/research.md`); #359 stops at once, naming the row.
- Good: a status change and a new "Refined by" entry in the same row merge cell by cell.
- Good: conflicting prose in a register is now a text conflict instead of both versions kept.
- Bad: one more script in the train's path; a clone that skipped the setup gets text conflicts
  in these files when it merges by hand.
- Bad: GitHub still shows such pull requests as conflicting until the train updates them
  (ADR-0003).
- Bad: derived cells ("Refined by") are merged as data, not recomputed; `Document IDs` still
  checks them.

### Confirmation
- `scripts/tests/test_merge_registers.py` (row, cell, move, layout, collision, prose and
  fallback cases) and `scripts/tests/test_update_branch.sh` (the train with changed and appended
  rows, a same-cell conflict naming the ID, a hand merge with the setup line), in the CI jobs
  `Sources` (the Python tests) and `Shell scripts`.
- `scripts/tests/test_check_review_record.py`: a merge the driver resolved needs no round.

## Pros and Cons of the Options

### 1. Merge driver by row ID
- Good: three-way, so it knows which side changed a row; one rule for all four files; the
  roadmap gets a merge it never had.
- Bad: only local git and CI's explicit configuration honour it.

### 2. Union plus a normaliser after the merge
- Good: no driver configuration.
- Bad: after union both versions of a row look alike – without the base the normaliser cannot
  tell which is newer; the roadmap (no union) still conflicts; every session must remember to
  run it.

### 3. Option 2 plus a generated ADR index
- Good: the index can never drift from the ADR files.
- Bad: covers one file of four; a generated, committed index conflicts like a hand-written one
  (ADR-0003, R4).

## More Information
- Refines ADR-0003: the local branch update stays; the union merge of these files is replaced.
- Related: ADR-0002, ADR-0069, ADR-0071, NFR-05; roadmap T-39 (#360).
- Decision: the maintainer chose option 1 at the feature grilling on 2026-12-08 (relayed by the
  coordinating session).
