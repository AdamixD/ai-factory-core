# Research: Merge the shared registers by ID

## R1 – Replay of the merges of 2026-12-08

Each merge commit below was re-run from its two parents in a temporary worktree with the four
files set to `merge=register` (`.git/info/attributes`) and the driver passed by `git -c`, then
the four files were compared with the commit the session made (`git diff <merge> -- <file>`).

| Merge | Pull request | Hand result | With the driver |
|---|---|---|---|
| `9170156` | #349 (T-23) | union kept `ADR-0069 … proposed` beside `accepted`; removed by hand in `3c36b63` | clean; the stale row is not there – the result equals `3c36b63`'s fix |
| `159a447` | #357 (US-32) | roadmap conflict resolved by hand, technical round 4 | clean; the four files equal the hand result |
| `814f4ca` | #358 (T-24) | roadmap conflict resolved by hand | clean; the four files equal the hand result |
| `9e7a749` | #359 (T-38) | union doubled the ADR index after the "Refined by" column; rebuilt by hand | stops: `conflict on ADR-0072 in table '## Index': 3 cells, but the table header has 4`; every other row merged, the table once |

The first run of the #359 replay also flagged FR-46 (8 cells against a 7-column header): its
acceptance criterion holds `` `<ci|base merge>` `` and GitHub's table syntax splits cells at
that `|` even inside backticks. The layout check now applies only when a table's column count
changed, so such a row is not a layout conflict. The split cell itself is a rendering defect of
the FR-46 row, reported to the coordinator.

## R2 – How git runs a merge driver

- An attribute that names a driver with no `merge.<name>.driver` in the config falls back to
  git's ordinary text merge (tried with git 2.54): a clone without the setup line sees a text
  conflict, never a union.
- `git -c merge.register.driver=… merge` and `git -c … merge-tree --write-tree` both use the
  driver; `merge-tree` without it reports a conflict (exit 1) where the driver merges cleanly.
  So CI `Review record`, which re-merges merge commits with `git merge-tree` (ADR-0071), must
  pass the driver too, or every train update and set-up hand merge would count as a resolution.
- The driver gets temporary files (`%O %A %B`) and the path (`%P`); it writes the result to
  `%A` and exits 0 (clean) or non-zero (conflict, the path stays unmerged). Its standard error
  reaches the caller, so `update-pr-branch.sh` (which sends `git merge` output to standard
  error) shows the ID in its own error output.

## R3 – Table shapes in the four files and in products

- Core: every table in the four files has unique IDs in its first column (`FR-NN`, `NFR-NN`,
  `CR-NNN`, `[ADR-NNNN](…)`, `vault:ADR-NNNN`, `E<n>`, `US-NN`, `T-NN`); roadmap IDs are unique
  across Now, Next, Later and Done, so an item that moves to Done is one ID in two tables of the
  base and the result.
- Products: the same four files exist (`stacks/common/template/docs/`, the roadmap from
  `af-roadmap`); `docs/sources/README.md` has one row per version of a source, so its IDs repeat
  and it must stay `merge=union`.
- Products' `.gitattributes` was a template file, copied once by `factory init` and never
  synced (ADR-0022, ADR-0064); D2 gives sync a block in it (ADR-0073).

## Decision

D1 – option A, the driver (ADR-0073). D2 – see the spec's Clarifications.
