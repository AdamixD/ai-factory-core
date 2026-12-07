# Implementation Plan: Product sync workflow on a core release

**Branch**: `feat/266-sync-workflow` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

A thin CI layer over US-13: the workflow `Product sync` runs on a published core Release (and
on dispatch, by default as a dry run), validates the product list, checks that the sync App
is installed on every listed product, then syncs each product in its own matrix job with an
installation token scoped to that repository. A standard-library script owns the list rules;
the merge train gets the `Core sync` source rule of #268 R4-1. No generator change.

## Technical Context

GitHub Actions (`ubuntu-latest`), actions pinned by full SHA like `ci.yml`:
`actions/checkout` v7.0.1, `astral-sh/setup-uv` v10.4.0, `actions/create-github-app-token`
v3.4.0 (f418cff399f7aef4c2f0ad47e25ca7a6abbdd6fc). `gh` on the runner. Script: Python 3
standard library. Tests: `unittest` in `scripts/tests/` (run by `python3 -m unittest discover
-s scripts/tests` in CI `Sources`) and a bash test with a fake `gh` (CI `Shell scripts`).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this spec |
| II. `docs/` living state | Pass – tech, structure, both runbooks, ADR-0064 sentence in this pull request |
| III. Stable IDs | Pass – no new ID; FR-07 status unchanged |
| IV. No fork of Spec Kit | Pass – not touched |
| V. One source, two agents | Pass – no agent files |
| VI. Guardrails are checks | Pass – list rules and the `Core sync` source rule are tested scripts |
| VII. Decisions recorded | Pass – within ADR-0021 and ADR-0064; ADR-0064 (proposed) gets one sentence |
| VIII. English, attributed | Pass |

## Project Structure

```text
specs/266-sync-workflow/                 spec.md, plan.md, tasks.md
.github/workflows/product-sync.yml       new: Product sync
.github/sync-products.json               new: the product list
scripts/ci/sync_products.py              new: check, matrix, preflight
scripts/merge-pr.sh                      the Core sync source rule (managed into products)
scripts/tests/test_sync_products.py      new
scripts/tests/test_product_sync_workflow.py  new
scripts/tests/test_merge_pr_core_sync.sh new; test_merge_pr_body.sh answers the new read
.github/workflows/ci.yml                 Sources: list format; Shell scripts: the new test
docs/runbooks/product-sync.md, docs/runbooks/sync-app.md (new), docs/tech.md, docs/structure.md
docs/adr/ADR-0064-…                      one sentence (merge train)
```

## Design

### D1. `scripts/ci/sync_products.py`

```text
sync_products.py check     [--file F]
sync_products.py matrix    [--file F] [--product OWNER/NAME]   -> lines owner=<o> and matrix=<json>
sync_products.py preflight [--file F] --installed J
```
Default `F` = `.github/sync-products.json` next to the script's repository. Rules: top level
exactly `schema` (1) and `products` (non-empty list); each item exactly `{"repository": …}`
matching `^[A-Za-z0-9][A-Za-z0-9-]{0,38}/ai-factory-[a-z0-9]+(-[a-z0-9]+)*$`, not
`ai-factory-core`, unique and of one owner (both case-insensitive). The matrix is
`{"include": [{"repository", "name"}]}`; `--product` keeps one entry (case-insensitive match,
printed as listed) or fails naming it. `J` is the output of `gh api --paginate --slurp
/installation/repositories` (a list of pages), one page, or a list of names; every list entry
missing from it is named. Exit 0 ok, 1 problems, 2 usage or unreadable file.

### D2. `.github/workflows/product-sync.yml`

- `on: release: types: [published]` and `workflow_dispatch` (`tag` required string,
  `dry_run` boolean default true, `product` string default empty). `permissions: contents:
  read`. `concurrency: product-sync-<tag>`, `cancel-in-progress: false`.
- Job `preflight` (outputs `tag`, `dry_run`, `owner`, `matrix`): checkout without persisted
  credentials; step "Resolve the release" reads event values from `env` only, checks the tag
  pattern; on `release` refuses `prerelease` or `draft` and sets `dry_run=false`; on dispatch
  reads `isDraft,isPrerelease` with `gh release view` and `GITHUB_TOKEN` and keeps the input.
  Then `sync_products.py check` and `matrix`, an App token for the owner with
  `permission-metadata: read`, and `preflight` against `/installation/repositories`.
- Job `sync` (`needs: preflight`, matrix from its output, `fail-fast: false`): setup-uv; core at
  `refs/tags/<tag>` into `core/` with `fetch-depth: 0`, `persist-credentials: false`, then
  `git fetch --force origin refs/tags/<tag>:refs/tags/<tag>` so the tag stays annotated
  (US-13's guard); App token for `repositories: <name>` with contents, pull-requests and issues
  write; product `develop` into `product/` with that token and `fetch-depth: 0` (the sync
  branch's remote ref for force-with-lease); git identity `<slug>[bot]` and
  `<id>+<slug>[bot]@users.noreply.github.com` (`gh api /users/<slug>[bot]`); then
  `uv run --no-project core/generator/factory_sync.py --root core --product product [--pr]`
  from the workspace root (no product `pyproject.toml` or `uv.toml` is read; no product code
  runs), output kept in a log. Exit 1 → `::error` "conflicts", 2 → "refused", other → "failed";
  the step summary has the product, the mode, the pull request line or (dry run) `git diff
  --stat` of the product checkout, and the sync output.
- No `${{ … }}` of event or input data inside a `run:` block; the private key only in the two
  App-token steps.

### D3. Merge train (#268 R4-1)

`scripts/merge-pr.sh`, pull requests into `develop` only (core-sync runs there), after the
head's checks are green and before the confirmation, and in a dry run as a log line:
1. `gh api repos/<repo>/contents/.github/workflows/core-sync.yml?ref=<base>`: HTTP 404 → no
   rule; another error → refuse (exit 1).
2. Check runs of the head named `Core sync` (`check_name` filter): none → refuse.
3. Each must have `app.slug == github-actions` and its check suite's workflow run
   (`actions/runs?check_suite_id=`) must have `event == pull_request_target` and `path` equal
   to the workflow file (an `@<ref>` suffix ignored); any other → refuse naming it.

### D4. Docs

`product-sync.md`: "For US-25" becomes "Automatic sync on a core release" (trigger, dry run,
failures, rerun) and §4 gets the merge-train rule. New `sync-app.md` (owner tasks). `tech.md`
"Product sync": the workflow and the list. `structure.md`: the two new files. ADR-0064: one
sentence in Consequences and one Confirmation bullet.

## Risks and checks at the first run

- US-13's guard calls `gh release view` on public core with the product-scoped installation
  token; reading a public repository with it is expected to work. The first dispatch (dry
  run) confirms it; if not, a generator change would be needed (report, do not work around).
- The App must have the Issues permission (ADR-0064); the #266 comment lists only contents
  and pull requests. `sync-app.md` tells the owner to add it; the token step fails otherwise.
- F3.6 (SC-001) is confirmed only at release v0.2.0.
