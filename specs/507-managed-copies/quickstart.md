# Quickstart: validate core's managed copies

Prerequisites: `uv`, a clean checkout of this branch.

1. Core is in sync:
   ```bash
   uv run generator/factory_sync.py --check   # [ok] generated files
   ```
2. A difference is caught and names the source (in a scratch copy of the repository):
   ```bash
   d="$(mktemp -d)"; git worktree add -q "$d/core" HEAD
   echo "# drift" >> "$d/core/.github/workflows/tracker-sync.yml"
   uv run generator/factory_sync.py --root "$d/core" --check   # [FAIL] … tracker-sync.yml: differs (managed copy of stacks/common/managed/tracker-sync.yml …)
   uv run generator/factory_sync.py --root "$d/core"           # updated .github/workflows/tracker-sync.yml
   uv run generator/factory_sync.py --root "$d/core" --check   # [ok] generated files
   git worktree remove --force "$d/core"
   ```
3. Tests:
   ```bash
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   python3 -m unittest discover -s scripts/tests -p 'test_*.py'
   ```
Expected: every command as commented; the generator tests cover the invalid keys of
[data-model.md](data-model.md).
