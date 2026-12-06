# Implementation Plan: Dashboard contract `dashboard.json`

**Branch**: `feat/200-dashboard-contract` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library script, `scripts/factory_dashboard.py`, builds one versioned document from what
the repository already holds – the `factory_status.py` state, the roadmap, the registers, the
specs and their review records, the history of HEAD and its tags – and, through `gh`, the open
pull requests and issues. It computes the collisions of open pull requests and the knowledge
graph. A JSON Schema in `dashboard/` describes the document; a test builds it in temporary
repositories with a `gh` stub and validates it. The application (US-21) and the graph tab (US-22)
come in their own pull requests.

## Technical Context

Python 3.11+ standard library and `gh` (as `factory_status.py`); no new dependency. Reads only;
never writes in the repository. Runs in core now; products receive it with US-17.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `dashboard/`), this directory |
| III. Stable IDs | Pass – cites FR-22, FR-33, FR-34, ADR-0033, ADR-0062; no new ID |
| II. Specs history, `docs/` living | Pass – `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md` in this pull request |
| IV. No fork of Spec Kit | Pass – no Spec Kit file changes |
| VII. Decisions as ADR | Pass – ADR-0062 decides the contract; the grilling's answers are in Clarifications |
| VIII. English | Pass (the maintainer's Polish answers paraphrased in English) |

## Design

1. **Reuse, not copy.** The script imports `factory_status` and its CI helpers
   (`check_roadmap.py` for the stage, items, register and epic; `check_review_record.py` for the
   rounds of `review.md`). `factory_status.collect` gains one keyword argument, `github`, the
   function that reads GitHub (default `read_github`): the local mode (US-21) passes a cached one,
   so `gh` runs at most once a minute while the local state is read every few seconds. The output
   of `factory_status.py` is unchanged.
2. **Document, schema 1** (`dashboard/dashboard.schema.json`, JSON Schema 2020-12):
   `schema`, `generated` (`at`, `mode`, `head`, `branch`), `repository` (`name`, `kind`, `url`,
   `visibility`), `status` (the `factory_status.py` document), `stage` (`current`, `stages`,
   `gate`, `done_when`, `reason`), `items`, `requirements`, `adrs`, `changes`, `specs`, `merged`,
   `release` (`latest`, `since`), `github` (`available`, `reason`, `truncated`,
   `pull_requests`, `deferred`, `bugs`), `collisions`, `graph` (`nodes`, `edges`). Every object
   is closed (`additionalProperties: false`) except `status`, whose format and tests are those of
   `factory_status.py` (the schema checks its top-level keys), so a renamed field fails the test; a new field
   means a schema change the application (US-21) follows. A breaking change raises `schema`.
3. **History, one `git log`.** `git log --no-renames --name-status` over HEAD gives each change's
   SHA, date and subject; the squash subject `<type>: #<issue> … (#<pr>)` (NFR-07, merge train)
   gives its type, issue and pull request. One `git log` of `develop` (`origin/develop` first), so a
   feature branch's own commits are not "merged". The commit that adds `specs/<dir>/spec.md` links the
   spec to its pull request; that commit's other paths, without `specs/` and the `merge=union`
   paths of `.gitattributes`, are the file nodes (grilling). Cached by HEAD in a process.
4. **Release.** The newest tag `v*` (`git tag --sort=-v:refname`; the release tags `main`, so the tag
   is not on `develop`); `since` lists the commits of `develop` the tag does not contain, newest
   first, at most 100.
5. **GitHub.** Three `gh` calls besides those of `factory_status.py`: `gh repo view` (URL,
   visibility), `gh pr list --state open` (number, title, URL, author, branch, draft, dates,
   checks, files, comments), `gh issue list --state open` (type, title). The review verdict and
   gate come from the comment that starts with `<!-- af-review -->` (`review_summary.py`). CI
   state uses `factory_status.checks`. Any failure → `available: false`, the reason, empty lists
   (FR-22). The build takes a `github` cache argument for both readers (design 1).
6. **Collisions.** For each pair of open pull requests: shared paths minus union paths and
   shared spec directories → `conflict`; only union paths → `union`; same issue → `same-item`.
7. **Graph.** Node IDs: the document ID (`FR-33`, `NFR-10`, `ADR-0062`, `CR-007`, `US-14`),
   `spec:<dir>`, `issue:<n>`, `pr:<n>`, `file:<path>`. Edges: `cites` from the text of an ADR,
   a register row, a CR row, a roadmap item and a spec's `spec.md` and `plan.md` to every
   existing node ID they name (never to itself), and from a merged change's subject and an open
   pull request's title; roadmap item IDs (`E<n>`, `US-<nn>`, `T-<nn>`) only from the roadmap,
   the registers and pull request titles, because ADRs and specs use the same shapes for other
   things (the aesthetic rules E1–E10, a pilot product's items); `after` between items; `issue` from an item, a
   spec and a pull request to its issue; `pull-request` from a spec to the pull request that
   added it; `file` from such a pull request to its files, except `specs/`, union files and files
   that are nodes already (the roadmap, ADR files). Horizons: an item's own; its issue's,
   spec's and pull requests' through the issue; FR, NFR, ADR and CR take the horizons of the
   items that cite them directly. Sorted for determinism.
8. **CLI.** `--json` prints, `--output FILE` writes (the CI snapshot, US-21); `--offline`,
   `--root`, `--mode` (`local` default, `snapshot` in CI). `generated.at` from
   `SOURCE_DATE_EPOCH` when set, else now (UTC). Exit 0 when read, 2 outside a repository with a
   profile (`factory_status.NotARepository`).
9. **Docs.** `docs/tech.md` (a section next to the router's), `docs/structure.md` (`dashboard/`,
   the script), `docs/GLOSSARY.md` (dashboard contract), roadmap US-14 `in-progress`.

## Risks

- The squash subject is the merge train's; a merge from outside it has no `(#<pr>)`: such a change
  is listed without a pull request (edge case in the spec).
- `gh pr list --json files` lists at most 100 files per pull request; larger ones are marked
  truncated through `github.truncated`.
