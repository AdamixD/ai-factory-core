# Domain model (conceptual) – golden

The business concepts of the golden slice of the ai-factory-core stack package `fastapi`
(spec 195, spec 196): two concepts that exercise every gate and the invariant vectors. Not a
product.

```mermaid
erDiagram
  CATEGORY ||--o{ ITEM : groups
```

## Concepts

| Concept | Definition | System of record | Stored by this product | Lifecycle |
|---|---|---|---|---|
| category | A group of items. | golden | yes | – |
| item | A thing stored by the golden slice, with its share in percent. | golden | yes | – |

## Relationships

| From | Phrase (from → to) | To | Phrase (to → from) | To per from | From per to | Origin |
|---|---|---|---|---|---|---|
| category | groups | item | belongs to | 0..n | 1 | spec 195 |

Read a row as: each category groups 0..n items; each item belongs to 1 category.

## Business rules

| ID | Rule | Origin |
|---|---|---|
| BR-01 | An item's share is a percent from 0 to 100 with at most three decimals. | spec 196 |
| BR-02 | An item's discount, when given, is a percent from 0 to 100 with at most three decimals. | eval |
