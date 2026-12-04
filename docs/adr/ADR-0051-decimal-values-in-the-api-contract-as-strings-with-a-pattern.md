---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0051 Decimal values in the API contract as strings with a pattern

## Context and Problem Statement
Products carry fixed-precision decimals. formula-maker, for example, has ingredient
shares in percent with at most three decimal places. Its prototype holds them as a
JavaScript `number` checked by `hasThreeDecimals`.

- **Pydantic 2.14.4:** serialises `Decimal` as a JSON string, but its validation schema
  is `anyOf[number, string]` without a pattern.
- **`multipleOf: 0.001` on binary floats:** gives different answers in JavaScript and
  Python.
- **RFC 8259:** places interoperable precision at IEEE 754 binary64.

How does the contract represent fixed-precision decimal values?

## Decision Drivers
- No loss of precision between the browser, the contract and the backend.
- The same validation result in Zod and Pydantic, and in the invariant vectors
  (ADR-0016).
- Follow the common practice of public API guidelines.

## Considered Options
1. `type: string` with a `pattern` (optionally `format: decimal`)
2. Integer in the smallest unit (for example thousandths of a percent)
3. `type: number` with `multipleOf` or `format: decimal`

## Decision Outcome
Chosen option: "1", because it is the dominant practice for non-monetary
fixed-precision values and loses no precision across languages.

The maintainer asked for the common standard. Practice found on 2026-12-04:

| Representation | Sources |
|---|---|
| decimal string | `google.type.Decimal`; PayPal `value` with a pattern; Stripe `*_decimal` fields; OData `Edm.Decimal` with `IEEE754Compatible=true`; Pydantic's serialisation |
| number with `format: decimal` | Zalando guidelines; OData by default |

The OpenAPI format registry allows both base types and does not decide.

- **Contract:** `type: string` with a `pattern` that fixes the digits and decimal places
  (for percentages in 0–100 with up to three places, for example
  `^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$`); `format: decimal` may be added for
  information.
- **Backend:** a named `Decimal` type per kind of value (for example `Percent3`) that
  accepts only strings on input, serialises as a string and forces its JSON Schema to
  the contract's (ADR-0050).
- **Frontend:** `z.string().regex(...)`; conversion to a number or a decimal library only
  at the edge of the user interface.
- **Vectors:** decimal inputs are strings.
- **Money (not needed now):** an integer in the currency's minor unit with an ISO 4217
  currency is the dominant practice (Stripe, Adyen, `google.type.Money`). It becomes a
  rule in the API policy when the first product carries amounts.
- **Where the rule lives:** a candidate `MUST` rule for the API policy, with a contract
  lint that rejects `type: number` for fields marked decimal.

### Consequences
- Good: identical values and validation in TypeScript, Python and the vectors.
- Good: consistent with Pydantic's default serialisation.
- Bad: clients format and parse strings; sorting or arithmetic in the browser needs a
  conversion.
- Bad: formula-maker's prototype holds numbers, so the contract derived in P3 changes
  the type. A 0.x contract allows this at low cost (ADR-0039).

### Confirmation
- In the `fastapi` package, a vector with `"12.3456"` fails and `"12.345"` passes in
  both pytest and vitest.
- The contract check rejects a decimal field declared as `number`.
- `af-derive-model` maps decimals from the prototype to strings with a pattern.

## Pros and Cons of the Options

### 1. String with a pattern
- Good: exact; dominant practice for non-monetary decimals; Pydantic's default.
- Bad: string handling on clients.

### 2. Integer in the smallest unit
- Good: exact; simple to validate.
- Bad: the unit hides in the field name; easy ×1000 mistakes at the edge; no source uses
  it for percentages.

### 3. Number with `multipleOf` or `format: decimal`
- Good: natural for clients.
- Bad: float `multipleOf` disagrees between JavaScript and Python; Pydantic accepts
  numbers without the constraint; precision beyond binary64 is not interoperable.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Evidence: design vault review "Standard FastAPI i jego zapewnienie – strategia
  wdrożenia w core 2026-12-03", section D3. Sources:
  - [Zalando](https://opensource.zalando.com/restful-api-guidelines/);
  - [google.type.Decimal](https://github.com/googleapis/googleapis/blob/master/google/type/decimal.proto);
  - [OData JSON 4.01](https://docs.oasis-open.org/odata/odata-json-format/v4.01/odata-json-format-v4.01.html);
  - [PayPal](https://github.com/paypal/paypal-rest-api-specifications);
  - [Stripe](https://docs.stripe.com/api/prices/object);
  - [OpenAPI format registry](https://spec.openapis.org/registry/format/);
  - [RFC 8259 §6](https://www.rfc-editor.org/rfc/rfc8259#section-6).
- Related: ADR-0016, ADR-0039, ADR-0050.
