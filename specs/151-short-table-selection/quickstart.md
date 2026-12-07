# Quickstart: validate the short mode

API and rules: [contracts/short-mode-api.md](contracts/short-mode-api.md),
[data-model.md](data-model.md). Node 26; run from the repository root unless stated.

## 1. Block tests and the UX standard

```bash
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" \
  && uv run generator/stack_smoke.py --stack react "$d"
python3 -m unittest scripts/tests/test_design_rules.py
```

Expected: the Template smoke runs typecheck, lint and Vitest in the fresh product, including
`src/components/blocks/data-table/short-table.test.tsx` (every scenario of spec User Stories
1–3 that a unit test can check) and the i18n key comparison; the design-rules test finds every
check named in UX-TABLE-01/02/06/07 and UX-ACT-04/05. Locally on macOS the end-to-end run scans
the showcase with axe but skips the screenshot comparison.

## 2. Manual look (optional)

In the smoke product's `web/`: `npm run dev`, open `/catalogue`, section "Short table":
tick two versions → the third and fourth checkboxes are disabled, "Compare" is a link, the hint
reads "Select 2 · 2 of 2 selected"; sort by "Version" → the ticks stay; untick one → "Compare"
is a disabled button again.

## 3. Baselines from CI (ADR-0053, `docs/runbooks/visual-baselines.md`)

1. Ask the maintainer for a push of `feat/151-short-table-selection` (never `develop`/`main`).
2. `gh workflow run ci.yml --ref feat/151-short-table-selection`; wait for `Template smoke`
   (fails on the missing snapshots, uploads `baselines`).
3. `cd stacks/react/template && npm run e2e:accept -- <run id>`.
4. Look at the new images (`at-rest-short-table-*`, `short-table-at-the-maximum-*`) and any
   changed one; commit them on the branch. The next run of `Template smoke` passes.

## 4. Remaining checks

Every check of `AGENTS.md` › Checks that the change touches, in particular
`python3 -m unittest discover -s scripts/tests -p 'test_*.py'`,
`uv run generator/factory_sync.py --check`, `python3 scripts/ci/check_sources.py` and
`python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"`.
