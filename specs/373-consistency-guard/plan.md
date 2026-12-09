# Implementation Plan: Consistency guard

**Branch**: `feat/373-consistency-guard` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

Four guards, each where the grilling put it. (1) Per pull request, offline, in CI: the roadmap
check requires the `done` row of an item whose issue the description closes and the
`implemented` status of a requirement whose items have all ended; the review record check
refuses any `open` finding in the last round. (2) Repository-wide, against GitHub: a new
consistency check lists drift with its fix; the router turns it into a gate `consistency`
(blocks the stage move) and `release.py prepare` runs it and refuses on it. (3) The release: prepare also
checks the release Task and, on a minor or major release, the epic's items, then writes their rows
`done` in the changelog commit; publish closes their issues. (4) Before and after work: the
pre-push hook checks a new branch's type against its issue; a clean-up script removes branches
and worktrees of ended pull requests. Products get (1), (2) without the release, and (4) as
managed files, so the pull request is breaking (`feat!:`).

## Technical Context

**Language/Version**: Python 3 (standard library only, as every managed check), Bash (hook)
**Primary Dependencies**: `gh` (GitHub CLI) for the GitHub reads, `git`
**Storage**: repository files (`docs/roadmap.md`, the registers, ADR frontmatter, `CHANGELOG.md`)
**Testing**: `unittest` with temporary repositories and a fake `gh` (as `test_release.py`,
`test_factory_status.py`); `bash` tests for the hook (as `test_pre_push.sh`)
**Target Platform**: macOS and Linux shells, GitHub Actions `ubuntu-latest`
**Project Type**: process tooling of core, delivered to products as managed files
**Performance Goals**: the consistency check reads GitHub in at most four paginated calls for
core's ~400 issues and one for the repository setting; the router keeps its 20 s timeout per call
**Constraints**: CI checks of a pull request stay offline (Q2); a GitHub failure never blocks a
push (Q8) or the router (Q10); nothing deletes without a yes (Q9)
**Scale/Scope**: one roadmap of ~60 rows, five registers

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path; `scripts/`, `stacks/`, `skills/` change |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/architecture.md` if it names the checks, runbooks, the registers and the roadmap in this pull request |
| III. Stable IDs | Pass – new FR, CR and ADR IDs from the coordinator (ADR-0069) |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes; the branch hook is ours |
| V. One source | Pass – skills edited in `skills/`, generated copies by `factory_sync.py` |
| VI. `MUST` rules are checks | Pass – every new MUST of the new FR has a check or a refusing step (mapping below) |
| VII. Decisions recorded | Pass – the new ADR (`proposed`), the CR, the spec's Clarifications |
| VIII. English, attributed | Pass |

## Design

### Shared rules: `scripts/ci/check_roadmap.py` (managed)

- `closing_issues(body) -> set[int]`: the issue numbers after GitHub's closing keywords
  (`close[sd]?`, `fix(e[sd])?`, `resolve[sd]?`, case-insensitive, `#N` only).
- New check `check_pull_request(items, head_branch, body)`: when the head branch parses as a work
  branch (`process_rules.parse_branch`), its issue is in `closing_issues(body)` and a row has that
  issue, the row must be `done`. Error names the row and `set it done (the pull request closes
  #N; Refs #N marks partial work)`.
- New check `check_statuses(items, rows)`: for each `accepted` FR cited by items that are all
  `done` or `dropped` with one `done`, the error names the FR, its status and the items (it must
  be `implemented`; a `proposed` FR waits for the maintainer, `unparked` reports it).
- CLI: `--head-branch NAME` and the description from the environment `PR_BODY` (as
  `check_review_record.py`), both optional; without them the pull request rule is skipped. The
  docstring's error list gains rules 12 and 13.

### Review record: `scripts/ci/check_review_record.py` (managed)

- The last round's rule changes from "no open P0, P1 or P2" to "no open finding"; the narrow
  round's P3 rule loses `or open`. Messages name `fixed in`, `overridden:` (not in a narrow
  round) and `deferred: #<issue>`. Earlier rounds keep their rules (an open P3 in an earlier
  round that the next round does not carry is the same as today).
- `af-code-review` (SKILL.md, `references/review-record.md`) and `af-pr` drop "a P3 may stay
  open (knowingly dropped)": `af-pr` puts P3 findings into the deferred-findings issue with the P2.

### Consistency check: `scripts/ci/check_consistency.py` (new, managed)

- Reads: the roadmap items (`check_roadmap`), the register statuses (`check_doc_ids.register_rows`),
  the CR statuses (rows of `docs/requirements/changes.md`, last cell), ADR statuses (frontmatter),
  `CHANGELOG.md` versions and local tags `v*`, and from GitHub through `gh api`:
  `repos/{owner}/{repo}/issues?state=all&per_page=100` (paginated: number, state, state_reason,
  title, `type.name`, pull request or not) and `repos/{owner}/{repo}` (`delete_branch_on_merge`).
- `find_drift(facts) -> list[Drift]` is pure; each `Drift(kind, subject, fix)`:
  | Kind | Rule | Fix |
  |---|---|---|
  | `row-behind` | a row's issue is closed, the row is not `done`/`dropped` | set it `done` (completed) or `dropped` (not planned) with af-roadmap |
  | `issue-open` | a `done`/`dropped` row's issue is open, outside the release window | close #N, or reopen the item's row |
  | `no-row` | an open issue of type Task or User Story has no row; title `Deferred review findings of` excepted | add a row with af-roadmap, or close it |
  | `unparked` | an ADR, FR, NFR or CR is `proposed` and no row that is not `done`/`dropped` cites its ID (Item, FR or Notes cell) | accept or reject it (the maintainer), or cite it from the item that will implement it |
  | `setting` | `delete_branch_on_merge` is false | turn on "Automatically delete head branches" |
- Release window: a version with a `CHANGELOG.md` section and no local tag `v<version>`; its
  release issue is `N` of the commit subject `chore(release): #N v<version>` on HEAD; the window
  tolerates `issue-open` for row issue `N` and, when the version raises the minor or major version
  over the previous section, for epic rows.
- Without issue types (no issue carries a `type`), `no-row` is skipped and the report says so.
- CLI: `python3 scripts/ci/check_consistency.py [--root DIR] [--json]`; exit 0 no drift, 1 drift,
  2 GitHub could not answer (the reason printed). Not run in pull request CI (Q2).
- `facts_from_github()` raises `Unavailable(reason)`; the router and release turn it into
  "unknown" and "refused" respectively.

### Router: `scripts/factory_status.py` (managed)

- `read_github` gains `consistency`: `{"drift": [...], "skipped": [...]}`, or `None` with
  `consistency_reason` when it could not be read (offline, GitHub error). Additive; schema stays 1;
  `skills/af-factory/references/status.md` documents it.
- `compute_gates`: gate `consistency` with `blocks: "stage"` when drift exists; the reason names
  the count, the first drift and its fix, and says that it also blocks a release. A gate has one
  `blocks` value: `stage` is the existing value that `af-roadmap` honours, and the release is
  blocked by `release.py prepare`, which runs the same check itself (Q10 holds without a new
  `blocks` value).

### Release: `scripts/release.py` (core only)

- `prepare`, after the version is chosen and before the branch is created:
  1. the release issue (`--issue`) is open (`gh issue view N --json state`) and has a row in
     `docs/roadmap.md` at `<remote>/develop`; else refused;
  2. on a minor or major release (the version raises the minor or major number of the last tag):
     every Now item other than the epic and the release row is `done`, `dropped` or `deferred`;
     else refused naming them;
  3. the consistency check finds no drift in `<remote>/develop`; GitHub unavailable → refused
     naming the reason. Prepare runs 1–3 right after it switched to the new branch (whose tree is
     `<remote>/develop`); on any refusal it switches back to the branch it started on and deletes
     the new one, so nothing is left. All refusals of 1–3 are collected and printed together.
  4. In the commit: the release row's state becomes `done`, and on minor/major the epic row's.
     The roadmap is edited by replacing the State cell of those rows only.
- `publish`, after the Release is published: reads `docs/roadmap.md` at the merge commit, closes
  the release issue (from the subject `chore(release): #N vX.Y.Z`) and, on minor/major, every epic
  row `done` whose issue is open, each with `gh issue close N --comment "Released in vX.Y.Z."`; a
  failure is logged as a warning (exit 0 stays: the release exists; the router's check lists the
  open issue).

### Pre-push: `scripts/hooks/pre-push` (managed)

- For every pushed `refs/heads/<branch>` whose remote SHA is all zeros (a new remote branch) and
  that parses as a work branch: run `python3 scripts/ci/check_issue_type.py --head-branch <branch>
  --repo <owner/name> --warn-unavailable`. The repository comes from the remote URL (`$2`).
  Exit 1 refuses the push; the new option turns a GitHub error into a warning and exit 0.
- `check_issue_type.py --warn-unavailable`: GitHub errors print `warning: … (CI checks it)` and
  return 0; a wrong or missing type still returns 1.

### Clean-up: `scripts/clean_merged.py` (new, managed)

- Reads `gh pr list --state all --limit 1000 --json number,state,headRefName,headRefOid` (one
  call), `git for-each-ref` (local branches and their upstream), `git ls-remote --heads <remote>`
  and `git worktree list --porcelain`.
- Candidates: remote branches (not `main`, `develop`) whose newest pull request is merged or closed
  and that have no open pull request; local branches (not `main`, `develop`, not checked out in the
  current worktree) whose newest pull request is merged or closed and whose tip is that pull
  request's head (`headRefOid`) or behind it, else kept with `local commits not in #N`; a branch with no pull
  request is kept (`no pull request`). Worktrees of a candidate local branch: removed when clean
  (`git status --porcelain` empty), else kept (`changes in <path>`); the branch is then kept too.
- Default prints the plan; `--yes` executes: `git worktree remove`, `git branch -D`,
  `git push <remote> --delete <branch>`. Exit 0 done, 1 a step failed (others still run), 2 GitHub
  unavailable.
- `af-merge` step 5: after the sync, run it without `--yes`, show the list, and with the
  maintainer's yes run it with `--yes`.

### CI and products

- `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`, job `Roadmap`: env `PR_BODY` and
  `HEAD_REF` from the pull request event, `--head-branch "$HEAD_REF"` when set.
- `.github/workflows/review.yml` and `stacks/common/managed/review.yml`, job `Review record`: a step
  runs `check_roadmap.py --only-closing --head-branch "$HEAD_REF"` (rule 12 alone), because
  `review.yml` also runs when the description is edited and `ci.yml` does not (review R1-6); in
  products it runs from a copy in `$RUNNER_TEMP`, as the job's other checks.
- `stacks/common/stack.yaml` `managed:` gains `scripts/ci/check_consistency.py` and
  `scripts/clean_merged.py`.
- `stacks/common/template/docs/runbooks/bootstrap.md`: turn on "Automatically delete head
  branches".
- Init smoke in `ci.yml` copies the new files; `check_must_coverage` lists the new MUSTs if a
  policy changes (no policy changes: the rules are FR rules, not GR rules).

### Records

- New FR (Consistency guard, `proposed`), a new FR replacing FR-46 (no open P3, `proposed`), CR
  (`proposed`: adds the first, replaces FR-46 by the second), ADR (proposed):
  the decisions Q1–Q12, refines ADR-0041/ADR-0056 (P3 status), ADR-0060 (release gate and closes),
  ADR-0044 (prepare writes two rows).
- The replacing row's acceptance text: FR-46's with "no P3 other than deferred or open" → "no P3
  other than deferred" and "no open P0, P1 or P2 in the last round" → "no open finding in the
  last round". FR-46 is deprecated only when the maintainer accepts the CR (`af-requirements`).
- FR-31 → `implemented` (Clarifications). Roadmap: T-41 `done` with the new FR; Notes cite the ADR.
- `docs/tech.md`: the checks section (roadmap rules 12–13, review record, consistency check, clean
  up, pre-push); `docs/runbooks/release.md` (Before, step 1 and step 3); `docs/runbooks/merge-train.md`
  if it lists the post-merge steps; `AGENTS.md` Checks (the consistency check and clean-up).
- `CHANGELOG.md` is not edited (release prep writes it).

### Breaking (ADR-0074 1.5)

Products' CI gets stricter: an open P3 fails `Review record`; a pull request that closes its item
must carry the `done` row; a requirement whose items have ended must be `implemented`; the pre-push
hook refuses a wrong branch type. The title is `feat!: #373 …`; the description says what a
product does after the sync: set its ended items' FR statuses, resolve open P3s in a review record
of an open pull request, turn on the repository setting, and run the clean-up once.

## Mapping of the issue's drift classes (SC-002)

| Class of 2026-12-08 | Guard |
|---|---|
| rows not `done` though issues closed by merged pull requests | roadmap rule 12 (CI) + `row-behind` |
| ADR / NFR / CR merged and `proposed` | `unparked` (router gate, release refusal) |
| FR `accepted` after its items are done | roadmap rule 13 (CI) |
| epic open after its release | `issue-open`; publish closes it |
| epic body names moved items | out of scope (free text; the epic's sub-issues are checked by `issue-parent-mismatch`) |
| no release Task | prepare refuses |
| open issue without a row | `no-row` |
| review findings `open` without an issue | review record check (CI) |
| branches and worktrees of merged work | repository setting + `clean_merged.py` + `setting` drift |
| branch type vs issue type only in CI | pre-push hook |

## Tests

- `scripts/tests/test_check_roadmap.py`: rules 12 and 13 (the acceptance scenarios of US1).
- `scripts/tests/test_check_review_record.py`: open P3 in the last round, narrow round, earlier round.
- `scripts/tests/test_check_consistency.py` (new): `find_drift` per kind, the window, the skip
  without types, parking; the CLI with a fake `gh` (exit 0, 1, 2).
- `scripts/tests/test_factory_status.py`: the gate with drift, none, GitHub unavailable.
- `scripts/tests/test_release.py`: prepare refusals (no row, closed issue, unfinished epic item on
  minor, drift), the rows written on patch and minor; publish closes the issues.
- `scripts/tests/test_pre_push.sh`: new branch of wrong type refused, right type passes, gh failure
  warns, existing remote branch not checked.
- `scripts/tests/test_check_issue_type.py`: `--warn-unavailable`.
- `scripts/tests/test_clean_merged.py` (new): candidates, kept reasons, dry run, `--yes`.
- Init smoke and template smoke unchanged in kind; the managed list grows.

## Result against core's GitHub (SC-001, T026)

- 2026-12-09, `develop` at `852ba64` (after `v0.3.1` and the release prep of `v0.3.2`): one drift,
  `row-behind US-24: #246 is closed but the row is planned`. #381 had closed #246 through "fix
  #246's type" in its description; the coordinator reopened it, and rule 12 now reads every issue a
  description closes, not only the branch's.
- 2026-12-09, `develop` at `852ba64` after the reopening: `[ok] Consistency: 0 drift(s)`.
- On this branch: `issue-open T-41` (#373 closes when this pull request merges) and `unparked`
  ADR-0076, CR-014, FR-47 and FR-48 until the maintainer accepts or rejects them – the guard
  reporting its own records, as intended. `scripts/clean_merged.py` (dry run) lists four local
  branches of merged pull requests.
