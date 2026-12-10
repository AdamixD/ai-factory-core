# Invariant vectors

An **invariant** is a business rule that always holds, whoever checks it: "a quantity is a
whole number greater than 0". A **vector file** holds that rule's cases as data, so every
implementation of the rule (a prototype, the backend) runs the same cases and must give the
same answers (ai-factory-core ADR-0016, FR-29). The pattern is the
[JSON-Schema-Test-Suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite).

## Format

One file per invariant, `tests/vectors/<invariant>.json`, validated against
`.factory/schemas/invariant-vectors.schema.json` (managed by ai-factory-core; never edit it):

```json
{
  "invariant": "quantity",
  "description": "A quantity is a whole number greater than 0.",
  "rules": ["BR-01"],
  "cases": [
    { "name": "one", "input": 1, "valid": true },
    { "name": "large", "input": 1000000, "valid": true },
    { "name": "zero", "input": 0, "valid": false, "errorCode": "quantity-not-positive" },
    { "name": "a fraction", "input": 1.5, "valid": false, "errorCode": "quantity-not-whole" }
  ]
}
```

The example only shows the format: name the invariant, the rule and the codes after your own
domain model.

- `invariant`: kebab-case, equal to the file name.
- `rules`: the `BR-NN` of `docs/domain-model.md` or the `FR-NN` the invariant implements.
- `cases`: at least one valid and one invalid case; names unique in the file; `input` is any
  JSON value (a field, an object, a list).
- `errorCode`: required for an invalid case, forbidden for a valid one; a stable kebab-case
  code, never a message. Messages belong to the user interface and may change; codes do not.
- An invalid case breaks **exactly one** condition, so the expected code never depends on the
  order in which an implementation checks.
- Fixed-precision decimals are **strings** (`"12.345"`, ai-factory-core ADR-0051), in the
  input and in the domain schema.

## Who writes, completes and passes them

| Stage | What happens |
|---|---|
| P1 prototype (when the product has one) | each business rule implemented in the prototype's domain gets its vector file and a registry entry; the rule's cases live only in the vector, never in a unit test |
| P3 data model and contract | every business rule that maps an input to valid or invalid has a vector, written now when no prototype wrote it; `contracts/openapi.yaml` names it in `x-invariants: [<invariant>]` where it is refused: a rule of the request alone on the schema or property that enforces it, refused with 422 and the vector's `errorCode` as the `code` of a Problem Details `errors[]` entry; a rule over stored state on the operation that refuses it, with 409 and the vector's `errorCode` as the problem's `code` |
| P4 backend | the backend's runner passes the same files; the API's contract test accepts a refusal only with the vector's `errorCode` |

A runner leaves out a vector without a registry entry while the contract names its invariant
only on planned operations (`x-planned`): the entry comes with the pull request that builds the
first of them, and the run names the file until then.

Each stack's runner validates the files and runs every case in the stack's unit tests.

## Check

```bash
python3 scripts/ci/check_vectors.py
```

It checks the format (with the schema, through `uvx`), the file names, unique case names,
that every rule cited exists and, once `contracts/openapi.yaml` exists, that its
`x-invariants` and these files match. CI runs it in the `Contract` job.
