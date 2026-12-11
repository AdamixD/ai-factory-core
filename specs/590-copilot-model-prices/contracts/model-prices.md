# Contract: the price table `scripts/model_prices.json` (delta of spec 524)

The contract of spec 524 (`specs/524-agent-cost/contracts/model-prices.md`) holds unchanged: writer, reader,
schema `af-model-prices` version 1, exact-id match. This feature adds entries and one obligation for the writer:

- **Twins**: a Claude base entry `claude-<family>-<major>-<minor>` has a dotted twin
  `claude-<family>-<major>.<minor>` with equal rates, `long_context`, `as_of` and `source`; a pull request that
  changes one changes both. `scripts/tests/test_model_prices.py` checks it.
- **Other providers**: an entry of another provider's model (today `gpt-6-luna`) cites that provider's public
  list-price page in `source`, and `docs/tech.md` records how its columns map onto the table's keys.
- **Reader**: unchanged; a product's older reader accepts the table (no new key, same version).
