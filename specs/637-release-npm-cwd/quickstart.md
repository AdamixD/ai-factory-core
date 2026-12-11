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

## Result (2026-12-11, Node 26.13.0, npm 11.20.0, macOS)

- Step 2 on `origin/main` `5fd8b3ec9c005099e2d77e8ff5e12bd57c031c07`: `ai-factory-dashboard-v0.4.0.tar.gz`, 566,404
  bytes, sha256 `bbf588f7e3c2566ed76e26534f3016885191c70cc548ee2507f9098cc39175f8`; `git worktree list` showed no
  temporary worktree afterwards.
- Step 3 (`origin/develop`'s `release.py`, `npm --prefix`): refused with "npm ci --no-audit --no-fund of the
  dashboard failed"; npm's log names "Missing: dashboard@0.0.0 from lock file" – the defect of #637.
