# Data model – golden

The logical relational model of the golden slice of the ai-factory-core stack package
`fastapi`: two tables that exercise every gate (spec 195). Not a product.

```mermaid
erDiagram
  CATEGORY ||--o{ ITEM : groups
```

## Relationships

| Parent | Child | Foreign key | Phrase (parent → child) | Phrase (child → parent) | Cardinality (parents per child : children per parent) | On delete |
|---|---|---|---|---|---|---|
| category | item | category_id | groups | belongs to | 1 : 0..n | restrict |

## category
**Category** – A group of items.
Concept: category · System of record: golden

| Column | Type | Null | Key | Constraint | Class | Meaning | Origin |
|---|---|---|---|---|---|---|---|
| id | uuid | no | PK | – | – | Identifier of the category. | – |
| name | text | no | UK | length 1..100 | – | Name shown in lists. | spec 195 |

## item
**Item** – A thing stored by the golden slice.
Concept: item · System of record: golden

| Column | Type | Null | Key | Constraint | Class | Meaning | Origin |
|---|---|---|---|---|---|---|---|
| id | uuid | no | PK | – | – | Identifier of the item. | – |
| category_id | uuid | no | FK → category.id | – | – | The category of the item. | spec 195 |
| name | text | no | UK | length 1..100 | – | Name of the item. | spec 195 |
| note | text | yes | – | length 1..500 | – | Optional free text. | spec 195 |
| share | decimal(6,3) | no | – | range 0..100 | – | Share in percent, up to three decimals (ADR-0051). | spec 195 |
| discount | decimal(6,3) | yes | – | range 0..100 | – | Discount in percent, up to three decimals (ADR-0051). | eval |
| created_at | timestamp | no | – | – | – | When the item was created. | – |
