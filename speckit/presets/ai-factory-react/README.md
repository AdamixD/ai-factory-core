# Preset `ai-factory-react`

Spec Kit preset of the stack `react` (ADR-0024, ADR-0027), installed by
`factory init` in products with `--stack react`, after `ai-factory-base`.

| Template | Strategy | What it adds |
|---|---|---|
| `plan-template` | append | section "Stack react (`web/`)": feature directory, schemas, mocks, components and tokens, tests, checks |
| `tasks-template` | append | per-story tasks of the stack: schema, MSW handler, API client, feature, end-to-end test with axe, checks |

Install (at the Spec Kit pin in `.factory/speckit.lock.json`):

```bash
uvx --from git+https://github.com/github/spec-kit.git@<commit> specify preset add --dev speckit/presets/ai-factory-react --priority 5
```

A stack `<name>` links to `speckit/presets/ai-factory-<name>/` and
`speckit/bundles/ai-factory-<name>/` by name. A change here bumps `version` in
`preset.yml` and in `speckit/bundles/ai-factory-react/bundle.yml`.
