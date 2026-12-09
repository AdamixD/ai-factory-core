# Implementation Plan: Consistent pull request titles

**Branch**: `feat/380-pr-title-types` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

`check_commits.py` checks a pull request title against its head branch: the title's type must be
one the branch type allows, a `(scope)` is only `chore(release)` and only (and always) on a
release-prep branch or head `develop`, and a description over 70 characters warns. The pairs live
in `process_rules.py` beside the branch rules. CI `Commit messages` passes the head branch to the
title check, in core and in the managed workflow of products. GR-GIT-001, NFR-13 (CR-016), `af-pr`
and `docs/` say the same. Commits inside the branch keep today's syntax check.

## Technical Context

**Language/Version**: Python 3 (standard library only, as every `scripts/ci/` check), bash tests,
GitHub Actions YAML.

**Primary Dependencies**: none new.

**Testing**: `scripts/tests/test_check_commits.sh` (title and branch cases),
`scripts/tests/test_process_rules.py` (the pairs table), the init smoke for the managed workflow,
`generator/factory_sync.py --check` for the policy's generated rule.

**Target Platform**: CI of core and of every product (managed copies of `check_commits.py`,
`process_rules.py` and `.github/workflows/ci.yml`).

**Constraints**: `process_rules.py` imports nothing at import time beyond the standard library and
its optional `sync_exemption`; the title check must keep working from a product's managed copy.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/ci/`, `stacks/common/managed/ci.yml`, `policies/`, `skills/`) |
| II. `docs/` living state | Pass – `docs/tech.md` (Commit messages), the requirement register (NFR-13, CR-016), T-44's roadmap row, the templates and `AGENTS.md` lines on titles |
| III. Stable IDs | Pass – CR-016 and NFR-13 reserved by the coordinating session; NFR-13 replaces NFR-07, which becomes `deprecated (→ NFR-13)` (review R1-1); no new ADR |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source | Pass – the policy is edited in `policies/git/POLICY.md` and regenerated; `af-pr` in `skills/af-pr/` |
| VI. `MUST` rules have checks | Pass – GR-GIT-001 stays a MUST checked by `Commit messages`; its new clauses are checked by the same job |
| VII. Decisions recorded | Pass – the grilling's decisions are the spec's Clarifications; CR-016 records the requirement change; no ADR (maintainer, P5) |
| VIII. English, attributed | Pass |

## Design

### `scripts/ci/process_rules.py`

- `TITLE_TYPES`: branch type → allowed title types, with the head `develop` (`RELEASE_HEAD`) as a
  key: `feat` → (`feat`, `fix`); `fix` → (`fix`, `ci`, `test`, `build`); `chore` → (`chore`, `ci`,
  `test`, `build`); `docs` → (`docs`,); `refactor` → (`refactor`,); `hotfix` → (`fix`,); `sync` →
  (`chore`,); `spike` → (`chore`,); `develop` → (`chore`,). A test pins that every branch type
  has an entry.
- `RELEASE_SCOPE = "release"` and `RELEASE_BRANCH = re.compile(r"^chore/([1-9][0-9]*)-release-v\d+\.\d+\.\d+$")`
  (the name `scripts/release.py prepare` creates); `is_release_head(name)` is true for it and for
  `develop`.
- `title_problems(type, scope, head) -> list[str]`: the pairing and scope problems of a parsed
  title for a head branch (`head` None: scope only). Pure, so both checks and tests use it.

### `scripts/ci/check_commits.py`

- The subject regex captures type, scope and description; `check_subject` (commits) is unchanged
  in what it accepts.
- `check_title(title, head_branch)` returns `(errors, warnings)`: the syntax error first (then
  nothing else), else `process_rules.title_problems` and the length warning (description after
  `#<issue> ` over `TITLE_DESCRIPTION_LIMIT = 70` characters). An invalid head branch adds no
  pairing error (the branch error already names it).
- `main` prints errors as `::error::` and warnings as `::warning::`; warnings never change the exit
  code. The fix hint names the pairs when a title failed on them.
- The docstring describes the pairs, the scope rule and the warning.

### CI

- `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`: the title step gets
  `HEAD_REF` and runs `check_commits.py --title … --range … --head-branch "$HEAD_REF"`; the separate
  branch step goes (the same call checks the branch and reports GR-GIT-003). The step name cites
  GR-GIT-001 and GR-GIT-003.

### Records

- `policies/git/POLICY.md`: GR-GIT-001 states the pairs, the scope rule and the 70-character
  warning, with an incorrect and a correct example; version 0.3.0 → 0.4.0; regenerate
  (`.claude/rules/af-git.md`).
- `docs/requirements/requirements.md`: NFR-13 appended with NFR-07's text plus "or the title's
  type is not one its head branch's type allows, or it has a scope other than `release` on a
  release head", Source `CR-016; replaces NFR-07; …`, status `implemented` (its wording accepted by
  the maintainer); NFR-07 becomes `deprecated (→ NFR-13)`; `docs/requirements/changes.md`: CR-016
  (change, NFR-07 → NFR-13, origin: the maintainer in the feature grilling of #380 2026-12-09,
  accepted by the maintainer 2026-12-09). Citations of NFR-07 outside `docs/` and `specs/` (CI step
  names, `af-pr`, `af-code-review`, the templates, `cliff.toml`, the check) move to NFR-13.
- `docs/roadmap.md`: T-44's row names NFR-13 and CR-016 in Notes (its Requirements column takes FRs only) and becomes `done` in this pull request (ADR-0076
  rule: the pull request that closes the item sets it).
- `docs/tech.md` (Commit messages), `.github/pull_request_template.md` and
  `stacks/common/template/.github/pull_request_template.md` (title comment), `AGENTS.md` and
  `stacks/common/template/AGENTS.md` (title line): the pairs and the scope rule in one sentence each.

### `skills/af-pr/SKILL.md`

Step 3 (Title): the type from the branch by the pairs (default: the branch type; `hotfix` → `fix`,
`sync`/`spike` → `chore`), the description written from the branch slug and the change, never the
issue title, at most 70 characters; a scope only on release heads. Its eval asserts that the title
is not the issue title. Regenerate `.claude/skills/af-pr/`.

## Breaking change (ADR-0074)

Breaking for products (category: a managed check becomes stricter). After the sync, a product's
pull request fails `Commit messages` when its title has a scope or a type outside its branch
type's pairs; the product retitles open pull requests. The title carries `!`:
`feat!: #380 tie pull request titles to branch types`.

## Tests

- Red first: new cases in `test_check_commits.sh` (every pair, a forbidden pair per branch type,
  scopes, release heads, the length warning, a title without `--head-branch`, an invalid branch)
  fail on `develop`'s check.
- `test_process_rules.py`: `TITLE_TYPES` covers `BRANCH_TYPES` plus `develop`; `RELEASE_BRANCH`
  matches the branch `release.py prepare` builds.
- Replay (SC-001): the 182 merged titles with their heads fail exactly the 5 non-release scopes
  and #215's pre-ADR-0060 release title (a one-off run, recorded in the review, not a test).
- Green: the checks of `AGENTS.md`, including the init smoke and `factory_sync.py --check`.
