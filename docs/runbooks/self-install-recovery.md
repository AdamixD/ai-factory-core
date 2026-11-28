# Runbook – recovering core's own process

Core installs its own process from the current HEAD (vault:ADR-0018, adopted in
ADR-0001). If a change on HEAD breaks the process – skills, presets or the
generator – the broken process may be needed to fix itself. This runbook restores
a working process from the last release tag.

## When to use it
- A Spec Kit command or factory skill fails in core after a merge to `develop`.
- `factory sync` on core produces a broken managed layer.

## Procedure
1. Create a fix branch from `develop`: `fix/<issue>-restore-process`.
2. Reinstall the process from the last release tag:
   ```bash
   factory sync --from "$(git describe --tags --abbrev=0 origin/main)"
   ```
   *Until `factory sync` exists (F1.5), the only installed process is Spec Kit
   itself; reinstall it from the pin instead:*
   ```bash
   uvx --from "git+https://github.com/github/spec-kit.git@$(python3 -c 'import json;print(json.load(open(".factory/speckit.lock.json"))["commit"])')" \
     specify init --here --force --integration claude --script sh --non-interactive --ignore-agent-tools
   git checkout -- .specify/memory/constitution.md
   ```
3. Run `python3 scripts/ci/check_speckit_drift.py` and confirm it passes.
4. Fix the defect on the same branch using the restored process, then open the
   pull request to `develop`.

## Verification status
- Spec Kit reinstall from the pin: verified during the F1.1 bootstrap (2026-11-28).
  The reinstall kept `constitution.md` and changed only the `installed_at`
  timestamp in `.specify/integrations/claude.manifest.json`; discard that change
  with `git checkout -- .specify/integrations/` if nothing else differs.
- `factory sync --from <tag>`: not testable until the generator exists; verified
  in F1.5 with a fixture product test in CI.
