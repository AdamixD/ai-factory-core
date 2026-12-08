# Implementation Plan: Process robustness

**Branch**: `chore/352-process-robustness` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Two robustness fixes from #203 Part 5, decided at the feature grilling (D1–D3): one helper in
`scripts/ci/process_rules.py` reads paths from git with `core.quotepath=off` and UTF-8 and fails
closed on a path git still quotes, and every core script that parses git paths uses it (E-3);
`core_commit()` of the generator records `<sha>-dirty` from a dirty core with a warning, and the
router names a `-dirty` core lock in a product (E-4).

## Technical Context

**Language**: Python 3 standard library (scripts, generator), bash (`update-pr-branch.sh`).
**Dependencies**: `git`; no network.
**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`; generator tests
(`uv run … python -m unittest discover -s generator/tests -t generator`); `test_update_branch.sh`.
**Constraints**: `process_rules.py`, the checks, `factory_status.py`, `next_id.py` and
`update-pr-branch.sh` are managed files: products get the fix with their next sync (ADR-0064).
`check_catalogue_changes.py` and `sync_exemption.py` stay standalone (ADR-0065).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; grilling decisions D1–D3 in the spec |
| II. `docs/` is the living state | Pass – `docs/tech.md` and the router's status reference in this pull request |
| VII. Decisions are recorded | Pass – no new decision beyond #203; D1–D3 in the spec and #352 |
| VIII. English | Pass; non-ASCII test names are data (a Polish file name) |

## Design decisions

1. **Helper** (`process_rules.py`), standard library only:
   - `QuotedPath(ValueError)`: "git printed the quoted path <line>: a name with a control
     character, `\"` or `\\` is not supported (core.quotepath=off leaves it quoted)".
   - `git_text(*args, cwd=None) -> str`: `subprocess.run(["git", "-c", "core.quotepath=off", *args],
     cwd=cwd, check=True, capture_output=True, encoding="utf-8")`. Raises `CalledProcessError`
     as the callers' own `git()` does.
   - `plain_path(path) -> str`: the path, or `QuotedPath` when it starts with `"` (git quotes the
     whole name, so a quoted name always starts with one).
   - `git_paths(*args, cwd=None) -> list[str]`: `plain_path` of each non-empty line of `git_text`.
   - `git_status_paths(*args, cwd=None) -> list[tuple[str, str]]`: for `--name-status` output,
     `(status, plain_path(path))` per line.
   The module docstring names the helper; `existing_spec_dirs` uses `git_paths`.
2. **Call sites**:
   - `factory_status.changed_paths`, `check_spec_artifacts.check` →
     `process_rules.git_paths("diff", "--name-only", "--no-renames", …)`.
   - `ci_scope.changed_paths` stays standalone (CI copies it alone from the merge base): inline
     `-c core.quotepath=off`, UTF-8, and its own fail-closed check; `main` reports it with exit 2.
   - `check_review_record`: `changed_paths`, the two `ls-tree` reads of `policies/`, and the three
     `diff-tree` reads → `git_paths`; the FR-30 citation lines stay untouched (T-36).
   - `check_contract`: `documents` (`ls-files`) → `git_paths(…, cwd=root)`; `check_canon_updated`
     and `check_canon_has_spec` (`diff --name-status`) → `git_status_paths(…, cwd=root)`.
     `CalledProcessError` and `QuotedPath` become the existing error strings, so the check still
     reports and exits 1. It imports `process_rules` with the sibling `sys.path` pattern.
   - `factory_dashboard.history`: `git log --name-status` through `process_rules.git_text`
     (it keeps its own record parsing), each path through `plain_path`.
   - `next_id.read_base`: `ls-tree --name-only` of `docs/adr` through `git_paths`; a
     `CalledProcessError` keeps today's "no ADR on the base" meaning. `next_id.py` adds `scripts/ci`
     to `sys.path` as `factory_status.py` does.
   - `update-pr-branch.sh`: `git -C "$work" -c core.quotepath=off diff --name-only --diff-filter=U`.
3. **Pins** (`test_process_rules.py`): `check_catalogue_changes.py`, `sync_exemption.py` and `ci_scope.py` keep
   `-c core.quotePath=false` on every `--name-only` / `--name-status` call (a source scan); no
   other script of `scripts/` calls `--name-only`, `--name-status`, `ls-files` or `ls-tree
   --name-only` without `-z`, quotepath off or the helper (a source scan as SC-002).
4. **Dirty core** (`generator/factory/init.py`): `core_commit(core)` returns the full SHA, or
   `<sha>-dirty` when `git -C <core> status --porcelain` prints anything, or `unknown` without git;
   it stays a pure function (no memo; init reads it for each record, as before). `dirty_warning(core,
   commit)` gives the one line `warning: the core working tree <core> is dirty (uncommitted or
   untracked files); the product records <commit>`; `factory_init.py`'s `main` prints it on stderr once, and
   `factory_stack.py add` once (only `--unreleased` can reach it: a release add runs product sync's
   `guard`, which refuses a dirty core, FR-006). `guard` uses `commit[:12]` in its messages, so the
   suffix never shows there.
5. **Router** (`factory_status.py`): in a product, `read_profile` adds `core_commit` from
   `.factory/factory.lock` (`core.commit`, JSON; `None` when the file is missing or unreadable).
   `beside_next` adds `core_lock_step`: in a product, a `core_commit` ending in `-dirty` gives
   `step("factory sync", "the core lock names <commit>: it was synced or created from a dirty core;
   the next product sync from a release tag records a clean revision (core ADR-0021)")`. No gate.
   The status reference (`skills/af-factory/references/status.md`) documents
   `profile.core_commit`.
6. **Docs**: `docs/tech.md` – the helper under the process checks, and `-dirty` under init.

## Project Structure

```text
scripts/ci/process_rules.py              # helper (1)
scripts/factory_status.py                # call site, router signal (2, 5)
scripts/factory_dashboard.py             # call site (2)
scripts/next_id.py                       # call site (2)
scripts/ci/check_spec_artifacts.py       # call site (2)
scripts/ci/check_contract.py             # call sites (2)
scripts/ci/ci_scope.py                   # call site (2)
scripts/ci/check_review_record.py        # call sites (2)
scripts/ci/review_summary.py             # QuotedPath reported like a git error (2)
scripts/update-pr-branch.sh              # inline option (2)
generator/factory/init.py                # core_commit (4)
scripts/tests/test_process_rules.py      # helper, pins (1, 3)
scripts/tests/test_*.py                  # one non-ASCII case per switched reader
generator/tests/test_init.py             # clean / dirty / untracked / ignored core (4)
skills/af-factory/references/status.md   # profile.core_commit (5)
docs/tech.md                             # (6)
docs/roadmap.md                          # T-25 row
```

## Risks

- The CI `Init smoke` runs from a fresh checkout; if a step before it leaves an untracked,
  unignored file, the smoke product records `-dirty`. Nothing compares the smoke's core commit,
  so it is harmless; the warning line shows it.
- Generator tests that build a core fixture repository and edit it after the commit now record
  `-dirty`: the affected assertions compare against `core_commit()` itself, not `rev-parse`.
