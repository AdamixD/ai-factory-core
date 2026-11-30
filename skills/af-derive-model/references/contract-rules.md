# Contract rules (`contracts/openapi.yaml`)

`contracts/openapi.yaml` is the product's only API canon (ADR-0024, NFR-09): a
feature's draft lives in `specs/<feature>/contracts/` and the same pull request
updates the canon. CI `Contract` checks the location, the update and validity.

| Rule | Detail |
|---|---|
| Version | `openapi: 3.1.0`; `info.version` `0.x.y` until the backend is accepted; bump `x` for a breaking change, `y` otherwise |
| Self-contained | every `$ref` is local (`#/components/...`); never `http://` or `https://` |
| Resources | one path per table exposed to clients: `/<plural>` (list, create) and `/<plural>/{id}` (read, update, delete), only the operations a FR or the prototype uses |
| Names | paths in kebab-case plurals, properties in camelCase, schema names in PascalCase; all are GLOSSARY terms in English |
| Schemas | in `components/schemas`, one per entity (`Formula`) plus input schemas where they differ (`FormulaInput`); types, formats, `required`, `minimum`/`maximum`, `maxLength`, `pattern`, `enum` from the data model's columns and constraints |
| Identifiers | `id` as `string`, `format: uuid`, `readOnly: true` |
| Decimals | `type: number` with `minimum`/`maximum`; the precision goes into `description` (for example "three decimal places") |
| Errors | `4xx` and `5xx` as RFC 9457 Problem Details (`application/problem+json`, `type`, `title`, `status`, optional `detail`, `errors` for field validation) |
| Lists | paginate with `limit` and `cursor` query parameters when a FR mentions volume; otherwise return an array |
| Operations | `operationId` in camelCase (`listFormulas`), a `summary`, and `tags` per area |
| Traceability | `x-fr: [FR-02]` on each operation; `description` of a schema names its table in `docs/data-model.md` |

Validate with
`uvx --from 'openapi-spec-validator==0.9.0' openapi-spec-validator contracts/openapi.yaml`
(OpenAPI 3.1, JSON Schema 2020-12). Validation proves the document is
well-formed; the rules above are for review.
