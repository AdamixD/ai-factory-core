# Contract rules (`contracts/openapi.yaml`)

`contracts/openapi.yaml` is the product's only API canon (core ADR-0024, core NFR-09): a
feature's draft lives in `specs/<feature>/contracts/` and the same pull request
updates the canon. CI `Contract` checks the location, the update and validity.

| Rule | Detail | Checked by |
|---|---|---|
| Version | `openapi: 3.1.x`; `info.version` `0.x.y` until the backend is accepted; bump `x` for a breaking change, `y` otherwise | CI (validator); `info.version` 0.x review |
| Self-contained | every `$ref` is local (`#/components/...`); never `http://` or `https://` | CI (`Contract`) |
| Resources | one path per table with `Exposed: yes` in the data model: `/<plural>` (list, create) and `/<plural>/{id}` (read, update, delete), only the operations a FR or the prototype uses | review |
| Names | paths in kebab-case plurals, properties in camelCase, schema names in PascalCase; all are GLOSSARY terms in English | review |
| Schemas | in `components/schemas`, one per entity (`Formula`) plus input schemas where they differ (`FormulaInput`); types, formats, `required`, `minimum`/`maximum`, `maxLength`, `pattern` from the data model's domains and constraints, `enum` from its validation rules | review |
| Identifiers | `id` as `string`, `format: uuid`, `readOnly: true`, holding the table's public identifier `<table>_uid`; a reference to another resource is `<parent>Id`, named after the foreign key `<parent>_key` (a role kept: `leadTechnicianAppUserId`), holding that resource's public identifier; every other property is its column's name in camelCase; never the name of a `_key` column, in snake or camel case (GR-DATA-013) | CI (`Contract`: the `_key` names); review |
| Decimals | a fixed-precision value is `type: string` with a `pattern` that fixes its digits and decimal places (for 0–100 with up to three places `^(100(\.0{1,3})?\|[0-9]{1,2}(\.[0-9]{1,3})?)$`), optionally `format: decimal` (core ADR-0051); never `type: number` with `multipleOf`; money waits for the API policy | review |
| Invariants | the schema or property that enforces an invariant names it in `x-invariants: [<invariant>]`, written as a flow list on one line; every `tests/vectors/<invariant>.json` is named at least once and every name has its file (core FR-29) | CI (`Contract`, `check_vectors.py`) |
| Errors | `4xx` and `5xx` as RFC 9457 Problem Details (`application/problem+json`, `type`, `title`, `status`, optional `detail`, `errors` for field validation); an `errors[]` entry has `pointer` (JSON Pointer to the field), `code` and `detail`, and its `code` is the `errorCode` of the invariant's vector, so the client maps codes to its messages | review |
| Lists | paginate with `limit` and `cursor` query parameters when a FR mentions volume; otherwise return an array | review |
| Operations | `operationId` in camelCase (`listFormulas`), a `summary`, and `tags` per area | review |
| Traceability | `x-fr: [FR-02]` on each operation; `description` of a schema names its table in `docs/data-model.md` | review |

Validate with
`uvx --from 'openapi-spec-validator==0.9.0' openapi-spec-validator contracts/openapi.yaml`
(OpenAPI 3.1, JSON Schema 2020-12) and `python3 scripts/ci/check_vectors.py`. Validation proves the document is
well-formed; rules marked review are checked in the pull request review.
