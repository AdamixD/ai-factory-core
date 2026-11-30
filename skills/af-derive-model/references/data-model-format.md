# Data model format (`docs/data-model.md`)

A **logical** model, independent of the database engine: **tables** for what the
product stores (columns, keys, constraints) and **computed values** for what it
returns without storing. DDL, migrations and indexes for performance belong to the
backend stack (P4).

~~~markdown
# Data model – formula-maker

Derived from `docs/domain-model.md`, prototype v1 (`docs/ux/acceptance/prototype-v1.md`)
and the register. Terms: `docs/GLOSSARY.md`.

```mermaid
erDiagram
  RAW_MATERIAL ||--o{ FORMULA_LINE : "used in"
  FORMULA ||--|{ PHASE : has
  PHASE ||--|{ FORMULA_LINE : contains
```

## raw_material
A substance from the supplier catalogue.

| Column | Type | Null | Key | Constraint | Origin |
|---|---|---|---|---|---|
| id | uuid | no | PK | – | – |
| inci_name | text | no | UK | 1–200 characters | GLOSSARY raw material; `web/src/domain/raw-material.ts` |
| max_concentration | decimal(6,3) | no | – | 0 < value ≤ 100 | FR-03; SRC-03@v1 §Limits |
~~~

| Part | Rule |
|---|---|
| Diagram | Mermaid `erDiagram`; entity names in upper snake case; every relationship with cardinality and a verb phrase from the domain model |
| Table section | one `## <table>` per entity, in lower snake case, with a one-sentence meaning from the GLOSSARY |
| Type | logical: `uuid`, `text`, `integer`, `decimal(p,s)`, `boolean`, `date`, `timestamp`, `enum(a, b)`, `json` |
| Null | `yes` or `no` |
| Key | `PK`, `FK → <table>.<column>`, `UK`, or `–` |
| Constraint | ranges, lengths, patterns, enumerations, cross-column rules; `–` when none |
| Origin | at least one of: a GLOSSARY term, an FR ID, a prototype schema file, a source citation `SRC-NN@vN §<section>`; `–` only for technical columns (ids, timestamps) |

Rules:
- Every concept of `docs/domain-model.md` that the product stores is a table; a
  lifecycle becomes a status column with an `enum` of its states.
- A many-to-many relationship gets its own table named after the relationship.
- Precision and limits come from the FR or the source, never a default.
- Names are the GLOSSARY's English terms; source terms stay in the GLOSSARY.
- A concept owned by another product (a formula that pricing-service only
  references) is never a table: it appears as a `<concept>_id` column or field
  whose Origin names the owner (`formula-maker contract`, a source).

## Computed values

A value the product returns but does not store (computed on request, from its own
tables or from other systems) gets a section instead of a table; a product may
have both. A product that stores nothing writes `No stored entities: <reason>.`
in place of the diagram.

~~~markdown
# Data model – pricing-service

Derived from `docs/domain-model.md`, SRC-01@v1 (Pricing API) and the register.
Terms: `docs/GLOSSARY.md`.

No stored entities: prices are computed on request and not kept (domain model).

## Computed values

### price
The cost of one formula in EUR, computed from current raw material prices.

Computed from: the formula's lines (formula-maker, by `formula_id`) and the current
raw material prices (SRC-01@v1 §Prices).

| Field | Type | Null | Constraint | Origin |
|---|---|---|---|---|
| formula_id | uuid | no | an existing formula of formula-maker | FR-02; formula-maker contract |
| amount | decimal(12,2) | no | ≥ 0, two decimal places | FR-01; GLOSSARY price |
| currency | enum(EUR) | no | – | FR-01 |
~~~

| Part | Rule |
|---|---|
| Section | `### <value>` under `## Computed values`, in lower snake case, with a one-sentence meaning from the GLOSSARY |
| Computed from | one line naming every input with its origin (a table of this model, another product by reference, a source) |
| Field table | the columns of a table section without Key; Type, Null, Constraint and Origin follow the same rules |
