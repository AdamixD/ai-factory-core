# Data model: ER diagrams (US-30)

The script's internal entities; the input is `model.json` format 1
([US-29 schema](../312-data-model-package/contracts/data-model.schema.json)).

## View

One per diagram (`logical`, `physical`), built from `model.json`:

| Field | Logical | Physical |
|---|---|---|
| tables | `tables` whose `kind` ≠ `technical`, in model order | all `tables` |
| columns | non-audit columns | all columns |
| row text | `name`, ` (FK)` when `fk` is non-empty, ` (<keys>)` when `ak` is non-empty: `IF<n>` of `if` (only when the column is a foreign key) then `AK<number>.<position>`, comma-separated | `physical`, ` (FK)` when `fk` is non-empty |
| row colour | `#0048be` when `fk` is non-empty, else black | same |
| key area | columns with `pk` | same |
| relationships | non-audit relationships between shown tables | all relationships |

## Box

- `key`: the table's physical name, or `~sub:<supertype>` for a subtype symbol.
- `title`: logical or physical table name; `keys`, `rest`: rows.
- `x`, `y`, `w`, `h`: integers, multiples of 8; the name strip is the 24 px above `y`.
- Ends: points on the sides every 8 px, ≥ 16 px from corners; the top side starts right of the name.
- A subtype symbol: 32 px half circle (flat top, centre 16 px from the left), X when exclusive,
  the discriminator (logical or physical column name) at 12.06 px beside it; ends: the flat top's
  centre (from the supertype) and one point 24 px below (to the subtypes).

## Line

- `rid`: relationship id; `parent`, `child`: box keys; `net`: the subtype group or none.
- `style`: dashed for `Non-Identifying`, else solid.
- `parent_end`: `one` (`parents_per_child` `1`) or `zero-one` (`0..1`); none for subtype lines.
- `child_end`: `zero-many` (`0..n`), `one-many` (`1..n`), `zero-one` (`0..1`); none for subtype lines.
- `points`: orthogonal polyline, first point on the parent's border, last on the child's.

## Placement

`(column, row)` per box and diagram: automatic, or pinned by the placement file
([contracts/layout-file.md](contracts/layout-file.md)).

## Finding

`level` (`ERROR`, `WARN`), rule `GR-DATA-019`, `diagram` (`logical`, `physical`), message naming
the boxes or `R/<id>` involved. Errors exit 1.
