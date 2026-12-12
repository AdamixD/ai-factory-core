# Data Model: The merge train stops less on register conflicts

## ID-list cell

A cell of a keyed register table (ADR-0073).

| Field | Rule |
|---|---|
| text | the cell between its pipes, trimmed |
| empty | text is `""`, `–` or `-`: the list has no IDs |
| ids | otherwise `text.split(", ")`. Every item matches the driver's `ID_RE` (`FR-NN`, `NFR-NN`, `CR-NNN`, `ADR-NNNN`, `vault:ADR-NNNN`, `E<n>`, `US-NN`, `T-NN`), and no item repeats |

Validation: a cell that is not empty and not such a list is **not** an ID-list cell.

Merge (only when the plain three-way cell merge clashes):

```text
base, ours, theirs all ID-list cells
and ours   with its IDs not in base removed == base   (only added)
and theirs with its IDs not in base removed == base   (only added)
→ union: sorted ascending when base, ours and theirs are each ascending;
         else ours + [id in theirs if id not in ours]
→ written with ours' leading and trailing whitespace
otherwise → conflict on the row, as before
```

## Prediction

The result of `update-pr-branch.sh --dry-run`.

| State | stdout | exit | stderr |
|---|---|---|---|
| up to date | `up-to-date <head SHA>` | 0 | progress |
| clean | `clean` | 0 | progress |
| conflict | `conflict` | 3 | git's merge output, then the split conflict line (contract) |
| refused | – | 1 | an expected SHA did not match, or a protected head |
