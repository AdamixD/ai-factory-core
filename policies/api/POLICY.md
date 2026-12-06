---
domain: api
scope: provides:api
applies-to: [contract, source]
version: 0.1.0
---
# Policy: api

### GR-API-001
**MUST** – A fixed-precision decimal in the API is a string with a `pattern` that fixes its digits and decimal places, never a JSON number; the backend accepts only strings for it and serialises it as a string.

```yaml
# Incorrect
share:
  type: number
  format: decimal
# Correct
share:
  type: string
  format: decimal
  pattern: '^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$'
```
Rationale: a JSON number loses precision across languages and parsers; a string with a pattern gives the same value and the same validation in TypeScript, Python and the invariant vectors (ADR-0051). Money, when a product first carries amounts, becomes a separate rule: an integer in the currency's minor unit with an ISO 4217 currency.
