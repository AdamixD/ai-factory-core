# Quickstart: check the blue primary and the colour budget (#642)

## Tokens and catalogue (a scratch product)

```bash
d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d"
(cd "$d/web" && npm ci && npm run tokens && diff src/styles/tokens.css "$OLDPWD/stacks/react/catalogue/styles/tokens.css")
uv run generator/stack_smoke.py --stack react "$d"
```

Expected: no diff (tokens.css is the regenerated one), and the smoke passes: `tokens.rules.test.ts` holds the
primary and tint pairs, the block tests hold the badge and icon tests, and `e2e/catalogue.spec.ts` passes axe and
the baselines in both modes.

## Catalogue CLI files

```bash
python3 stacks/react/catalogue/postprocess.py --check
grep -rn "text-primary" stacks/react/catalogue/ui stacks/react/catalogue/blocks   # expect nothing
```

## Dashboard

```bash
npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck
npm --prefix dashboard test && npm --prefix dashboard run build && npm --prefix dashboard run e2e
```

Expected: `statusTone` tests hold the state map; e2e passes axe and the retaken baselines in light and dark. On the
Graph, planned items have a grey ring; on Registers, a proposed ADR has a warning tint; the sidebar logo is blue in
both modes; no link is blue.

## Visual baselines

Render in the pinned container (`npm run e2e:update` in `dashboard/` and in the template, see
`docs/runbooks/visual-baselines.md`), review the image diffs, commit them.
