# Implementation Plan: Merge train and branch protection by convention

**Branch**: `chore/1-merge-train` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-merge-train/spec.md` (issue #1, vault ADR-0021)

## Summary

Protect `main` and `develop` without server-side rules: a bash script
`scripts/merge-pr.sh` (GitHub CLI) is the only merge path, wrapped by the agent
skill `af-merge`; CI gains a `base-is-current` job that checks the pull request
**head** (not the merge ref); a versioned `pre-push` hook and committed Claude Code
deny rules block direct pushes. The missing CI run after the first push is
diagnosed and verified on this pull request. `docs/` and a migrated ADR-0002 land
in the same pull request.

## Technical Context

**Language/Version**: bash 3.2+ (macOS default) for the script and the hook;
Python 3.11+ standard library for CI checks.

**Primary Dependencies**: `git`, GitHub CLI `gh` ≥ 2.40 (`pr update-branch`,
`pr merge --match-head-commit`, `api`), `jq` is **not** required (`gh --jq`).

**Storage**: N/A.

**Testing**: shell tests in a throwaway local repository for the hook
(`scripts/tests/test_pre_push.sh`); `--dry-run` of the script against a real pull
request; a deliberately stale pull request for `base-is-current`; CI on this pull
request.

**Target Platform**: maintainer laptops (macOS, Linux) and GitHub-hosted
`ubuntu-latest` runners.

**Project Type**: repository tooling (scripts, CI, agent skill).

**Performance Goals**: N/A; one train round is dominated by CI time (~30 s today).

**Constraints**: no server-side branch protection (GitHub Free, private
repository); no third-party services; must work for humans and agents alike.

**Scale/Scope**: one maintainer, a few open pull requests at a time.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Spec-driven, built with itself | pass | issue #1 → `chore/1-merge-train` → this spec. The pull request itself is merged without the train (documented exception, see Complexity Tracking) |
| II. Specs history, `docs/` living state | pass | `docs/` updated in the same pull request |
| III. Stable identifiers | pass | new NFR-03, NFR-04; ADR-0002; IDs checked by CI |
| IV. No fork of Spec Kit | pass | no file under `.specify/` (except ignoring `feature.json`) or `.claude/skills/speckit-*` changes; drift test stays green |
| V. One source, two agents | justified deviation | `.claude/skills/af-merge/` is a hand-made copy of `skills/af-merge/` until the generator (F1.5); CI checks the copy is identical. Copilot skill comes with F1.2/F1.5 |
| VI. Guardrails are checks | pass | `base-is-current` and copy check run in CI; push block is local (hook) and documented as convention where it cannot be enforced |
| VII. Decisions recorded | pass | ADR-0002 migrates vault:ADR-0021; status `accepted` set by the owner (session decision 2026-11-29) |
| VIII. English, attributed, PRs only | pass | |

Re-check after design: unchanged.

## Design

### `scripts/merge-pr.sh <pr> [--release] [--dry-run] [--yes] [--max-rounds N]`
1. Read the pull request (`gh pr view --json state,isDraft,baseRefName,headRefName,headRefOid,title`).
   Refuse unless open, not a draft, and either base `develop` (normal) or
   base `main` with head `develop` (`--release`); refuse `develop → main` without
   `--release`.
2. **Base is green**: SHA of the base tip (`gh api repos/{o}/{r}/branches/<base>`),
   then its check runs (`gh api …/commits/<sha>/check-runs`). Refuse when any run is
   failing or there are none after a short wait (FR-002).
3. **Round** (at most `--max-rounds`, default 5):
   - compare `<base-tip>...<head>` (`gh api …/compare`); if the head is behind,
     `gh pr update-branch <pr>` (server-side merge of the base into the branch;
     conflicts stop the train) and read the new head SHA;
   - wait for check runs **of that exact head SHA** to appear and complete
     (poll `…/commits/<head>/check-runs`), stop on any failure (FR-004);
     `gh pr checks --watch` is not used because it can report "no checks" for a
     freshly updated head;
   - re-read base tip and head; if either moved, start a new round (FR-005).
4. Confirm (`Merge #N into <base> with <method>? [y/N]`) unless `--yes` (FR-007).
5. `gh pr merge <pr> --squash|--merge --match-head-commit <head>` – GitHub rejects
   the merge if the head changed after the checks (FR-005, FR-006).
6. `--dry-run`: steps 1–2 run (read-only); steps 3–5 print what they would do and
   stop (FR-008).

Exit codes: 0 merged / dry-run ok, 1 refused (precondition), 2 checks failed,
3 conflict or update failed, 4 too many rounds, 64 usage.

### `base-is-current` (CI job, `pull_request` only)
Checkout with `fetch-depth: 0` at `github.event.pull_request.head.sha`, then
`git merge-base --is-ancestor origin/<base_ref> HEAD`. Failing message names the
base tip and the fix (`scripts/merge-pr.sh <pr>` or "Update branch").
Known limit: it does not re-run when the base moves, so a green result can go stale;
the train re-checks before merging.

### `scripts/hooks/pre-push`
Reads `<local-ref> <local-sha> <remote-ref> <remote-sha>` lines from stdin and
rejects any `remote-ref` equal to `refs/heads/main` or `refs/heads/develop`
(updates and deletions). Enabled with `git config core.hooksPath scripts/hooks`.

### `.claude/settings.json`
`permissions.deny`: `Bash(git push origin main:*)`, `Bash(git push origin develop:*)`,
`Bash(git push origin HEAD:main:*)`, `Bash(git push origin HEAD:develop:*)`,
`Bash(git push --force:*)`, `Bash(git push -f:*)`, `Bash(git push --force-with-lease:*)`,
`Bash(git push * --force:*)`… (prefix rules; defence in depth, the hook is the real
block). Exact list in the file.

### `scripts/ci/check_skill_copies.py` (CI job `Skill copies`)
Every `skills/<name>/` that has a copy under `.claude/skills/<name>/` must be
byte-identical; removed when the generator lands (F1.5).

### CI after push (FR-014)
Evidence: the repository was created at 18:22:45Z, pushed at 18:23:53Z, and the
workflow was registered at 18:23:54Z – one second after the push. Hypothesis: the
push event was processed before GitHub registered the workflow from the same
first push. Verification: the push of this branch (no workflow trigger expected,
branch filter), the `pull_request` run of this pull request, and the `push` run on
`develop` after merge. Result recorded in `research.md` and `docs/tech.md`.

## Project Structure

### Documentation (this feature)

```text
specs/001-merge-train/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── contracts/merge-pr-cli.md
├── checklists/requirements.md
└── tasks.md
```
No `data-model.md`: the feature stores no data.

### Source Code (repository root)

```text
scripts/
├── merge-pr.sh              new – the merge train
├── hooks/pre-push           new – blocks pushes to main/develop
├── tests/test_pre_push.sh   new – hook test in a throwaway repo
└── ci/check_skill_copies.py new – skill source == Claude copy
skills/af-merge/SKILL.md     new – skill source
.claude/skills/af-merge/SKILL.md   copy for Claude Code (until F1.5)
.claude/settings.json        new – agent deny rules
.github/workflows/ci.yml     + base-is-current, skill copies, hook test
.gitignore                   + .specify/feature.json
AGENTS.md, docs/tech.md, docs/structure.md
docs/requirements/requirements.md   + NFR-03, NFR-04
docs/adr/ADR-0002-branch-protection-by-convention-and-merge-train.md, docs/adr/README.md
```

**Structure Decision**: repository tooling lives in `scripts/` (existing
convention); the skill source in `skills/` as planned in `docs/structure.md`.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| This pull request is merged without the merge train | the train is not on `develop` until this merge | running the script from the branch would still be the first, untested use on real data; the exception is stated in the pull request description |
| Hand-made Claude copy of `af-merge` (Principle V) | the generator arrives in F1.5 | a skill only in `skills/` is invisible to Claude; CI keeps the copy identical |
