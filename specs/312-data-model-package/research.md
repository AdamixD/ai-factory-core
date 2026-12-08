# Research: data model convention and package (US-29, PR 1)

Every decision of the maintainer is in the spec's Clarifications; these are the technical
choices the plan makes inside them.

## R1. One shared module, two commands, one legacy module
- Decision: `scripts/data_model.py` holds the parser, the catalogues, the configuration reader,
  the generated content, the GR-DATA checks and the `Model` (with `to_json()`);
  `scripts/data_model_ddl.py` (DDL) and `scripts/data_model_package.py` (CSV + `model.json`)
  are thin commands that import it as a sibling module. Today's code moves unchanged to
  `scripts/data_model_legacy.py`, used only for a model with the legacy marker.
- Rationale: ADR-0068 point 6 wants the package script to share the DDL script's parser; one
  `build()` gives both commands the same findings; deleting the legacy mode later (point 11) is
  deleting one file and one branch.
- Alternatives: grow `data_model_ddl.py` to ~1500 lines (hard to review); have the package
  script import `data_model_ddl.py` (the DDL CLI would carry the whole model).

## R2. Catalogue and abbreviations as constants
- Decision: core's domain catalogue and abbreviation list are constants in
  `scripts/data_model.py`; the format reference shows them as tables and a test keeps the
  tables equal to the constants. A product's additions are CSV files at configured paths.
- Rationale: the script is already managed and reaches products by init and sync; a separate
  managed CSV would need a second path in core (where there is no product layout) and in
  products; the constant cannot drift from the code that reads it.
- Alternatives: managed `.factory/data-model/domains.csv` (two locations, a path to resolve in
  core and in products).

## R3. Identity and uuid in the DDL
- Decision: `bigint GENERATED ALWAYS AS IDENTITY` on the single-column Surrogate Key PK of an
  independent table; `uuid DEFAULT gen_random_uuid()` on a Public Identifier; `DEFAULT now()` on
  audit timestamps; audit user columns have no default (the application writes them, US-29b).
- Rationale: `ALWAYS` keeps keys out of application control; seeding a system user uses
  `OVERRIDING SYSTEM VALUE` (US-29b). `gen_random_uuid()` is built into PostgreSQL 13+.
- Alternatives: `BY DEFAULT` (lets code choose keys); application-generated uuids (two sources).

## R4. Reading `.factory/factory.yaml` without PyYAML
- Decision: a small indentation parser for the `data-model:` block only (mappings, scalars,
  quoted strings, comments), with errors for unknown keys and bad indentation.
- Rationale: managed product scripts are standard library only (`docs/tech.md`); the block is
  two levels deep with scalar values.

## R5. Evidence for CI `MUST coverage`
- Decision: GR-DATA has `scope: kind:product`, `applies-to: [data, contract]` – the common layer.
  Its evidence are the step names of the managed `stacks/common/managed/ci.yml` (`Data model`
  steps naming GR-DATA-001…012, the `Contract` step naming GR-DATA-013). Core additionally has
  one unit test per MUST named `test_gr_data_NNN_…` in `scripts/tests/` (ADR-0068
  "Confirmation"); the core `data-model` job's step names cite the IDs too.
- Rationale: `check_must_coverage.py` reads CI step names and test names of each layer; the
  common layer's tests would have to ship to products, its workflow steps already do.

## R6. Product sync regenerates the package
- Decision: `generator/factory/data_model.py` with `regenerate(product, out) -> list[str]`
  (changed paths) runs the product's managed `scripts/data_model_package.py` after the managed
  files are written; `generator/factory/product.py` gets one call line in `apply()`. A failing
  model stops the sync with the script's findings (the product adds the legacy marker first,
  ADR-0068 point 11). `scripts/ci/sync_exemption.py` treats `docs/generated/data-model/**` as
  owned; `docs/generated/schema.sql` is not (a DDL change takes the full path).
- Rationale: the coordinator's file split (track B owns the sync generator; one call line).

## R7. Fixtures in core's words
- Decision: the service-order golden fixture (`scripts/tests/fixtures/data-model/service-order/`:
  `data-model.md`, `factory.yaml`, the expected package and `schema.sql`) is written for core
  with its own tables, names and definitions; only the 11 export header lines are copied from
  the reference export into `export-headers.txt`. Tests assert the neutral defaults
  (audit prefix `audit`, schema = product name, empty paths and Created On/By, file name = model
  name) and that the fixtures' configuration sets only fictitious values (SC-004); no deny-list of
  real values is written anywhere, not even as digests.
- Rationale: ADR-0046, ADR-0068 point 10, and the hard rule that the kit's organisation values
  appear nowhere.

## R8. A DDL change is breaking
- Decision: the squash commit is `feat!: #312 …` with a `BREAKING CHANGE:` footer naming the new
  DDL; git-cliff (`cliff.toml`, `protect_breaking_commits`) lists it under Changed with
  "Breaking:"; `CHANGELOG.md` is not edited by hand (it is written at release, FR-32).

## R9. The golden slice between the two pull requests
- Decision: `stacks/fastapi/golden/docs/data-model.md` gets `Format: legacy – migrating in
  #<US-29b>`; its `schema.sql`, migration and app stay unchanged; `golden.py run` and the template
  smoke stay green. US-29b removes the marker.

## R10. Inversion-entry indexes on key prefixes
- Decision: every relationship gets its `if<n>_<table>` index, also when its columns lead the
  primary key (an identifying relationship), as erwin generates them.
- Rationale: the package lists the index (parity); the cost is one redundant index per
  identifying relationship. Squawk's index rules do not apply to tables created in the same
  migration (US-29b verifies).

## R11. Contract check stays line-based
- Decision: collect mapping keys, `name:` values and `{path variables}` with regular
  expressions, as the rest of `check_contract.py` does (no YAML library in a managed check).
- Rationale: a surrogate-key name anywhere in the canon (even in an example) is a leak.

## R12. Audit user column names follow the FK rule
- Decision: `<prefix>_create_by_<user key>` (`audit_create_by_app_user_key`), so GR-DATA-003
  holds for generated columns too; the role is `<prefix>_create_by`.

## R13. Skills, review and evals
- Decision: `af-derive-model` (SKILL.md, the format reference, the handoff checklist) and its
  evals' expectations are rewritten for the convention; the evals run in a fresh product
  (`skills/af-derive-model/evals/evals.json`) at the implementation's end if the budget allows,
  otherwise the pull request says they were not run. Review axis `data`
  (`skills/af-code-review/references/axis-data.md`) belongs to track D's files: the change (cite
  GR-DATA, check the package) is asked of the coordinator before it is made.
