# Research: The release builds the dashboard asset from the dashboard directory (#637)

## D1 – How npm is pointed at the dashboard

- **Decision**: run `npm ci --no-audit --no-fund` and `npm run build` with the subprocess working directory set to
  `<worktree>/dashboard` (the existing `run(*args, cwd=...)` helper of `release.py`), without `--prefix`.
- **Rationale**: #637 reproduces the failure only with `--prefix` on the temporary worktree; `npm ci` from the
  package directory succeeds in the same worktree. The package directory as the working directory is npm's normal
  use and does not depend on how npm resolves the project root from the caller's directory.
- **Alternatives considered**: keep `--prefix` and add `--include-workspace-root` or a user config – rejected,
  the cause sits in npm's handling of `--prefix` and a flag would be a guess; `cd` in a shell string – rejected,
  `release.py` never uses a shell.

## D2 – Other `npm --prefix dashboard …` commands

- **Decision**: leave them. They are not in the publish path of FR-32 / US-17: `AGENTS.md` checks and spec
  quickstarts are commands a person runs from the repository root with a relative prefix (they work there, CI and
  the maintainer run them daily), `BUILD_HINT` of `scripts/factory_dashboard.py` and `docs/tech.md` §"dashboard"
  print the same hint, and no workflow under `.github/workflows/` uses `--prefix`.
- **Rationale**: the brief allows fixing them only within FR-32 / US-17; the failing form is the absolute prefix
  of a temporary worktree from another checkout's directory.
- **Alternatives considered**: rewrite every hint to `cd dashboard && …` – out of scope, a follow-up if the
  relative form ever fails.

## D3 – How the test pins it

- **Decision**: the fake `npm` writes its working directory and its arguments to the log and exits 1 when it gets
  `--prefix`; the build writes `dist` into its working directory. The publish test asserts both lines: the exact
  arguments and that the working directory is `<temporary worktree>/dashboard`, not the maintainer's working tree.
- **Rationale**: a return to `--prefix` fails the suite twice (the fake refuses it, the assertion compares the
  arguments).
