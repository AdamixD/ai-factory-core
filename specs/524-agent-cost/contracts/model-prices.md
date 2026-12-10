# Contract: the price table `scripts/model_prices.json` (spec 524)

- Writer: a person, by hand, in core (a pull request that changes rates updates `as_of` and `source`);
  products receive it by sync (a managed file of the common layer, ADR-0021, ADR-0022).
- Reader: `scripts/factory_dashboard.py` (`read_prices`, `price_problems`), which looks for it next to itself.
- Check: `scripts/tests/test_factory_dashboard.py` runs `price_problems()` on the committed table; CI runs the
  test suite.
- Shape and rules: [../data-model.md](../data-model.md), "Price table".

A reader accepts only `schema: "af-model-prices"`, `version: 1`. A new field that a reader can ignore keeps
the version; a renamed or removed field, or a change of unit or currency, raises it.
