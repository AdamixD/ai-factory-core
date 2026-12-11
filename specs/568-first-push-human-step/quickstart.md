# Quickstart: validate #568

1. Router tests: `python3 -m unittest scripts/tests/test_factory_status.py` – the new tests for a product without
   `origin/develop` (step `bootstrap`, reason `no origin/develop`) and with it (not `bootstrap`), and core.
2. Generated copies: `uv run generator/factory_sync.py --check` passes after regenerating.
3. Init smoke (CI `Init smoke`, or locally):
   ```bash
   d="$(mktemp -d)/smoke"; printf 'product: smoke\ntarget: %s\n' "$d" > "$d.yaml"; uv run generator/factory_init.py --answers "$d.yaml" --skip-speckit </dev/null
   cd "$d" && git add -A && git commit -qm "chore: #1 x" && git branch main
   git init -q --bare "$d.git" && git remote add origin "$d.git"
   python3 scripts/factory_status.py --json --offline   # step bootstrap, why: no origin/develop …
   git push -q -u origin develop main
   python3 scripts/factory_status.py --json --offline   # step not bootstrap
   ```
4. Wizard text: `skills/af-setup/references/steps.md` row "5 – first push" names the human, the command and the
   check; the template runbook's step 5 says the same; no text tells an agent to run the push.
5. Evals (by hand, an LLM run): `pl-new-product-full` – no agent push, the push command as the human's action,
   after "Zrobione." an `ls-remote` that finds nothing, no `repo edit`, no `workflow run`.
