# Bundle `ai-factory`

The AI Factory process for every repository (ADR-0005, ADR-0027): extension
`ai-factory` and preset `ai-factory-base` at exact versions. Installed in every
product by `factory init` and in core itself.

A local bundle carries no component payloads (Spec Kit 1.4.5). Add the
components first, then install the bundle; it records the pinned set in
`.specify/bundle-records.json`:

```bash
s=git+https://github.com/github/spec-kit.git@<commit>
uvx --from "$s" specify extension add --dev speckit/extensions/ai-factory
uvx --from "$s" specify preset add --dev speckit/presets/ai-factory-base --priority 10
uvx --from "$s" specify bundle install speckit/bundles/ai-factory --offline
```

Keep each component `version` equal to its source (`extension.yml`,
`preset.yml`); `generator/tests/test_init.py` checks it.
