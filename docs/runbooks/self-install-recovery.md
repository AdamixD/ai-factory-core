# Runbook – recovering core's own process

Core installs its own process from the current HEAD (ADR-0014). If a change on HEAD breaks the process – skills, presets or the
generator – the broken process may be needed to fix itself. This runbook restores
a working process from the last release tag.

The same holds for the managed files core runs itself: `factory sync` writes each path listed under
`managed-copies:` of `.factory/factory.yaml` byte for byte from its managed source (today the Jira bot's
`.github/workflows/tracker-sync.yml` and the review gate's `.github/workflows/review.yml`; ADR-0098,
spec 507, spec 554). A broken managed source therefore breaks core's
copy at the next sync; restoring the source from the last tag and running `factory sync` restores the copy.

## When to use it
- A Spec Kit command or factory skill fails in core after a merge to `develop`.
- `factory sync` on core produces a broken managed layer.
- A managed copy of core (`managed-copies:`) breaks core's own run of that file, such as the Jira bot's
  workflow or the review gate (`Review record`, `Review summary`). A pull request runs `review.yml` as it
  is on its head, so the fix branch's restored copy checks the fix itself.

## Procedure
1. Create a fix branch from `develop`: `fix/<issue>-restore-process`.
2. Reinstall the process from the last release tag:
   ```bash
   factory sync --from "$(git describe --tags --abbrev=0 origin/main)"
   ```
   *To restore Spec Kit alone, reinstall it from the pin with both integrations, the core
   extension, preset and bundle, in the order of `install_speckit` (spec 463):*
   ```bash
   s="git+https://github.com/github/spec-kit.git@$(python3 -c 'import json;print(json.load(open(".factory/speckit.lock.json"))["commit"])')"
   uvx --from "$s" specify init --here --force --integration claude --script sh --non-interactive --ignore-agent-tools
   uvx --from "$s" specify integration install copilot --script sh --force
   uvx --from "$s" specify extension add --dev speckit/extensions/ai-factory --force
   uvx --from "$s" specify preset remove ai-factory-base
   uvx --from "$s" specify preset add --dev speckit/presets/ai-factory-base --priority 10
   uvx --from "$s" specify bundle install speckit/bundles/ai-factory --offline --refresh
   uvx --from "$s" specify integration use copilot
   uvx --from "$s" specify integration use claude
   git checkout -- .specify/memory/constitution.md
   ```
3. Run `python3 scripts/ci/check_speckit_drift.py` and confirm it passes.
4. Fix the defect on the same branch using the restored process, then open the
   pull request to `develop`.

## Verification status
- Spec Kit reinstall from the pin: verified during the F1.1 bootstrap (2026-11-28), and
  with both integrations at Spec Kit 1.5.0 on a copy of core (2026-12-10, spec 463): it
  changed only the install timestamps (`installed_at`, `updated_at`) of
  `.specify/integrations/claude.manifest.json`, the two `.registry` files and
  `.specify/bundle-records.json`, and the offline drift check passed; discard those changes
  with `git checkout -- .specify/` if nothing else differs.
- `factory sync --from <tag>`: not testable until the generator exists; verified
  in F1.5 with a fixture product test in CI.
