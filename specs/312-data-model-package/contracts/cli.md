# Contract: commands, configuration and CI

## Commands (standard library only, managed: copied to products by init and sync)

```text
python3 scripts/data_model_ddl.py     [--model docs/data-model.md] [--out docs/generated/schema.sql]
                                       [--config .factory/factory.yaml] [--check]
python3 scripts/data_model_package.py [--model docs/data-model.md] [--out-dir docs/generated/data-model]
                                       [--schema docs/generated/schema.sql] [--config .factory/factory.yaml] [--check]
```

| Case | `data_model_ddl.py` | `data_model_package.py` |
|---|---|---|
| no model | ok unless `--out` exists | ok unless the directory holds a package file |
| `No stored entities` | ok unless `--out` exists | ok unless a package file exists |
| previous format, marker | legacy generator (output unchanged), `WARN FR-42 …` on stderr, exit 0 | no package; `WARN FR-42 …`; a leftover package file is an error |
| previous format, no marker | exit 1: names the convention and the marker | exit 1, same message |
| convention + marker | exit 1: the marker is only for the previous format | exit 1 |
| convention | lint (ERROR → exit 1, WARN printed), DDL | lint, the 11 CSV files and `model.json`; `--check` also compares with `--schema` (GR-DATA-012) |

Exit codes: 0 ok, 1 findings or outdated files, 2 usage. Both run the same lint, so CI sees each
finding once per step.

## Configuration: the `data-model:` block of `.factory/factory.yaml` (FR-008)

Every key optional; read by `scripts/data_model.py` with a small indentation parser (scalars,
nested mappings, `#` comments, single- or double-quoted strings); an unknown key is an error.

| Key | Default |
|---|---|
| `name` | the `product:` value, words split on `-`/`_`, each capitalised (`rental-desk` → `Rental Desk`) |
| `schema` | the `product:` value with `-` → `_` |
| `audit-prefix` | `audit` |
| `user-table` | `app_user` |
| `domains` | empty: core's catalogue only (else a repository path, data-model.md §2) |
| `abbreviations` | empty (else a repository path, data-model.md §3) |
| `export.file-name` | the model name |
| `export.mart-path`, `export.er360-path`, `export.created-by` | empty |
| `export.created-on` | empty (`MM/DD/YYYY hh:mm AM`) |
| `export.latest-version` | `1` |
| `entity-defaults.scd-type` | `Not SCD` |
| `entity-defaults.refresh-period` | `Monthly` |
| `entity-defaults.released-on-production` | `No` |

## Contract check (FR-011)

`scripts/ci/check_contract.py` adds error 7: when `docs/generated/data-model/model.json` exists,
every mapping key, every `name:` value of a parameter and every `{variable}` of a path in
`contracts/openapi.yaml` is compared with `surrogate_key_columns` and their lower camel case
forms; a match prints `Contract: GR-DATA-013 contracts/openapi.yaml:<line>: <name> is the surrogate
key column <column>; identify the resource by its public identifier`. No `model.json` → skipped.

## CI

- Core `.github/workflows/ci.yml` job `data-model`: the format's example generates DDL and the
  package; PostgreSQL 16 executes the DDL; queries check tables, comments, identity, uuid
  defaults, AK and IF indexes and rule checks; step names cite the GR-DATA IDs they guard.
- `stacks/common/managed/ci.yml` job `data-model`: `python3 scripts/data_model_ddl.py --check`
  and `python3 scripts/data_model_package.py --check`, step names citing GR-DATA-001…012
  (common-layer evidence for CI `MUST coverage`); the `Contract` step cites GR-DATA-013.
- File class `data` (`stacks/common/stack.yaml`): adds `docs/generated/data-model/**`.
- `scripts/ci/sync_exemption.py`: a path under `docs/generated/data-model/` is owned by sync.
- Product sync (`generator/factory/data_model.py`, one call in `generator/factory/product.py`):
  after the managed files are written, runs the product's `scripts/data_model_package.py` and
  reports the changed package files; a failing model stops the sync with its findings.
