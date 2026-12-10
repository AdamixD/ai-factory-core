# Quickstart: validate the non-interactive `factory init` (#512)

Run from the repository root; needs `uv`. `--skip-speckit` keeps it offline.

1. Unit tests (all without a terminal):

   ```bash
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   ```

   Expected: green, including the new cases in `generator/tests/test_init.py` (flags, `--answers`,
   flags over the file, wrong files, the error without a terminal, prompts at a terminal).

2. From an answers file, no terminal:

   ```bash
   d="$(mktemp -d)"; printf 'product: smoke\ntarget: %s/p\nstacks: []\nagents: [claude]\nskip-speckit: true\n' "$d" > "$d/answers.yaml"
   uv run generator/factory_init.py --answers "$d/answers.yaml" </dev/null; echo "exit $?"
   ```

   Expected: `[ok] factory init: …/p`, exit 0, `agents: [claude]` in `$d/p/.factory/factory.yaml`.

3. Missing parameters, no terminal:

   ```bash
   d="$(mktemp -d)"; uv run generator/factory_init.py "$d/p" </dev/null; echo "exit $?"; test ! -e "$d/p" && echo "nothing written"
   ```

   Expected: the missing-parameters line, `  - --product (answers: product)`, exit 64, `nothing written`.

4. Wrong answers file:

   ```bash
   d="$(mktemp -d)"; printf 'product: smoke\nstack: [react]\n' > "$d/a.yaml"
   uv run generator/factory_init.py --answers "$d/a.yaml" "$d/p" </dev/null; echo "exit $?"
   ```

   Expected: the unknown key `stack` named with the known keys, exit 64, `$d/p` absent.

5. CI: the `Init smoke` job's first init step and the missing-parameter step pass.

See [contracts/cli.md](contracts/cli.md) for the exact messages and
[data-model.md](data-model.md) for the merge rules.
