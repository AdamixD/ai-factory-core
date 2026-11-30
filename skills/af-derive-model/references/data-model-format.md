# Data model format (`docs/data-model.md`)

A **logical** relational model: tables, columns, keys and constraints, independent
of the database engine. DDL, migrations and indexes for performance belong to the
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
- Every concept of `docs/domain-model.md` that holds data is a table; a
  lifecycle becomes a status column with an `enum` of its states.
- A many-to-many relationship gets its own table named after the relationship.
- Precision and limits come from the FR or the source, never a default.
- Names are the GLOSSARY's English terms; source terms stay in the GLOSSARY.
