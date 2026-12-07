# Bundle `ai-factory-fastapi`

The AI Factory process for products with the stack `fastapi` (FR-02, ADR-0027):
extension `ai-factory`, presets `ai-factory-base` and `ai-factory-fastapi` at exact
versions. `factory init --stack fastapi` installs it after bundle `ai-factory`; the
bundles share the extension and the base preset.

A local bundle carries no component payloads (Spec Kit 1.4.5): `factory init`
adds the components with `--dev` first, then runs
`specify bundle install speckit/bundles/ai-factory-fastapi --offline`, which
records the pinned set in `.specify/bundle-records.json`.

Keep each component `version` equal to its source; `generator/tests/test_init.py`
checks it.
