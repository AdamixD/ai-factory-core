# Data model format (`docs/data-model.md`)

A **logical** model, independent of the database engine: **tables** for what the
product stores (columns, keys, constraints) and **computed values** for what it
returns without storing. DDL, migrations and indexes for performance belong to the
backend stack (P4).

~~~markdown
# Data model – book-lending

Derived from `docs/domain-model.md`, prototype v1 (`docs/ux/acceptance/prototype-v1.md`)
and the register. Terms: `docs/GLOSSARY.md`.

```mermaid
erDiagram
  BOOK ||--|{ COPY : "is held as"
  COPY ||--o{ LOAN : "is lent in"
  MEMBER ||--o{ LOAN : borrows
```

## copy
One physical item of a book that the library can lend.

| Column | Type | Null | Key | Constraint | Origin |
|---|---|---|---|---|---|
| id | uuid | no | PK | – | – |
| book_id | uuid | no | FK → book.id | – | GLOSSARY copy; FR-01 |
| barcode | text | no | UK | exactly 10 digits | FR-02; SRC-02@v1 §Labels; `web/src/domain/copy.ts` |
| status | enum(available, on_loan, withdrawn) | no | – | – | GLOSSARY copy; domain model lifecycle |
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
- A concept owned by another product (a loan that late-fee-service only
  references) is never a table: it appears as a `<concept>_id` column or field
  whose Origin names the owner (`book-lending contract`, a source).

## Computed values

A value the product returns but does not store (computed on request, from its own
tables or from other systems) gets a section instead of a table; a product may
have both. A product that stores nothing writes `No stored entities: <reason>.`
in place of the diagram.

~~~markdown
# Data model – late-fee-service

Derived from `docs/domain-model.md`, SRC-01@v1 (Fee tariff) and the register.
Terms: `docs/GLOSSARY.md`.

No stored entities: fees are computed on request and not kept (domain model).

## Computed values

### late_fee
The amount a member owes in EUR for returning one loan after its due date.

Computed from: the loan's due and return dates (book-lending, by `loan_id`) and the
daily rate of the tariff (SRC-01@v1 §Rates).

| Field | Type | Null | Constraint | Origin |
|---|---|---|---|---|
| loan_id | uuid | no | an existing loan of book-lending | FR-02; book-lending contract |
| amount | decimal(8,2) | no | ≥ 0, two decimal places | FR-01; GLOSSARY late fee |
| currency | enum(EUR) | no | – | FR-01 |
~~~

| Part | Rule |
|---|---|
| Section | `### <value>` under `## Computed values`, in lower snake case, with a one-sentence meaning from the GLOSSARY |
| Computed from | one line naming every input with its origin (a table of this model, another product by reference, a source) |
| Field table | the columns of a table section without Key; Type, Null, Constraint and Origin follow the same rules |
