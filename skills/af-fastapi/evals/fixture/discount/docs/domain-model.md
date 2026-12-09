# Domain model (conceptual) – golden

The business concepts of the golden slice of the ai-factory-core stack package `fastapi`
(spec 195, spec 196, core US-32): the concepts that exercise every gate and the invariant vectors.
Not a product.

```mermaid
erDiagram
  CATEGORY ||--o{ ITEM : groups
```

## Concepts

| Concept | Definition | System of record | Stored by this product | Lifecycle |
|---|---|---|---|---|
| user | A person or application that calls the golden API with a bearer token, or the system user that the baseline migration seeds. Created by the API on the first write of the subject, by the system user, and never deleted. | identity provider | yes | the system user seeded by the baseline migration; every other user created on the first write of its subject |
| category | A group of items, kept by the golden slice while items belong to it. | golden | yes | – |
| item | A thing stored by the golden slice, with its share in percent; a draft until it has a note. | golden | yes | draft until it has a note |

## Relationships

| From | Phrase (from → to) | To | Phrase (to → from) | To per from | From per to | Origin |
|---|---|---|---|---|---|---|
| category | groups | item | belongs to | 0..n | 1 | spec 195 |

Read a row as: each category groups 0..n items; each item belongs to 1 category.

## Business rules

| ID | Rule | Origin |
|---|---|---|
| BR-01 | An item's share is a percent from 0 to 100 with at most three decimals. | spec 196 |
| BR-02 | An item's note has 1 to 500 characters. | core #395 |
| BR-03 | An item whose share is above 50 has a note. | core #403 |
| BR-04 | An item's discount, when given, is a percent from 0 to 100 with at most three decimals. | eval |
