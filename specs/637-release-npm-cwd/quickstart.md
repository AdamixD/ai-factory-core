# Quickstart: verify #637

Prerequisites: Node 26, npm, `origin/main` fetched (`v0.4.0` release merge `5fd8b3ec`).

1. Unit tests: `python3 -m unittest scripts/tests/test_release.py` – the publish test pins the working directory
   and the arguments of both npm calls; the refusal tests keep their messages.
2. Real build without publishing: call `release.build_dashboard("<sha of origin/main>", "v0.4.0", <temp dir>)`
   from a short Python snippet in the repository root (no tag, no Release, no push). Expected: the path of
   `ai-factory-dashboard-v0.4.0.tar.gz` in the temp dir, its SHA-256, and no temporary worktree left in
   `git worktree list`.
3. Optional contrast: the same call on the code before the fix fails with "Missing: dashboard@0.0.0 from lock
   file" (#637).
