# Quickstart: validating Spec Kit for GitHub Copilot

Prerequisites: `uv`, `git`, network access to GitHub; run from the repository root.

1. Drift check on core (SC-002):
   ```bash
   python3 scripts/ci/check_speckit_drift.py
   ```
   Expected: `[ok]` for version, integrity, extensions and presets, bundles and upstream.
   Then append a byte to `.github/skills/speckit-tasks/SKILL.md`: the check fails and names it;
   restore the file.
2. A new product (SC-001, User Story 1):
   ```bash
   d="$(mktemp -d)/p"; uv run generator/factory_init.py --product smoke "$d"
   ls "$d/.github/skills" "$d/.claude/skills" | grep speckit- | sort | uniq -c
   python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["ai"])' "$d/.specify/init-options.json"
   git -C "$d" check-ignore -q .vscode/settings.json || echo tracked
   ```
   Expected: each of the 10 Spec Kit skills listed twice; `claude`; `tracked`.
3. Product sync of a product at the previous pin (SC-003, User Story 2): covered by
   `generator/tests/test_product_sync.py` with fake installs, and in practice by the next
   product sync from the release that contains this change.
4. The unit and generator tests and the init smoke (SC-005): the commands of `AGENTS.md`
   "Checks".
