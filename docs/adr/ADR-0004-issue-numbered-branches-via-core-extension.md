---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0004 Issue-numbered work branches and spec directories through a core Spec Kit extension

## Context and Problem Statement
The constitution ("Branching and Delivery") names work branches
`<type>/<issue>-<slug>`; `.factory/factory.yaml` records the target
`{type}/{number}-{slug}` (vault ADR-0005, in ADR-0001) "to be verified in PoC F1.3".
Spec Kit v1.4.5 is installed without its `git` extension, so `/speckit-specify`
creates no branch and numbers `specs/NNN-…` sequentially, which diverges from the
issue number (GitHub shares numbers between issues and pull requests). Today the
branch and `SPECIFY_FEATURE_DIRECTORY` are set by hand.

The PoC (`specs/012-branch-template/research.md`) found:
- the `git` extension's `branch_template` has no `{type}` token, numbers
  sequentially from `specs/` and branch names, and zero-pads `--number`; only
  `GIT_BRANCH_NAME` gives an exact name (R1);
- the spec directory is independent of the branch: it carries the issue number only
  if `SPECIFY_FEATURE_DIRECTORY` is provided (R2);
- a core-owned extension installed with `specify extension add --dev` works through
  supported primitives and leaves the integration manifests unchanged (R3);
- the drift test does not cover extension files today (R4).

## Decision Drivers
- branch and spec directory carry the issue number with no hand-typed step
- wrong input stops the step instead of producing a wrong name
- no fork, pin unchanged, drift test meaningful (constitution IV)
- small surface; fits the `ai-factory` extension planned for F1.6

## Considered Options
1. Core extension `ai-factory` with a `before_specify` hook
2. Spec Kit's `git` extension with `branch_template` (plus `GIT_BRANCH_NAME` and
   `SPECIFY_FEATURE_DIRECTORY` typed per feature)
3. Keep the manual workflow

## Decision Outcome
Chosen option: "1", because it is the only option that derives the type, the issue
number, the base branch and the spec directory from one input and refuses wrong
input, while staying inside Spec Kit's extension mechanism.

| Element | Decision |
|---|---|
| Source | `speckit/extensions/ai-factory/` (seed of the F1.6 extension) |
| Install | `specify extension add --dev speckit/extensions/ai-factory` at the pinned Spec Kit; installed files are committed |
| Command | `speckit.ai-factory.feature` (skill `speckit-ai-factory-feature`), mandatory `before_specify` hook |
| Branch | `<type>/<issue>-<slug>`, issue number not padded; types from the constitution; base `develop`, `hotfix` → `main` |
| Spec directory | `specs/<issue, 3 digits>-<slug>`, passed to specify as `SPECIFY_FEATURE_DIRECTORY` |
| Refusals | unknown type, invalid issue, existing branch, existing spec directory for the issue |
| Drift | the drift test's upstream step installs the pin, then the core extensions listed in the lock, and compares the extension files too; offline, the installed copy must equal the source |
| `git` extension | not installed |

### Consequences
- Good: one command starts a feature with the right branch, base and spec
  directory; a wrong or missing issue number stops it.
- Good: no new dependency on upstream behaviour beyond the documented extension
  API and `SPECIFY_FEATURE_DIRECTORY`.
- Bad: the spec directory relies on the agent following the hook's output (as
  Spec Kit's own `git` extension does for the branch); `feature.json` and the review
  show a mismatch.
- Bad: core maintains one more script and must reinstall the extension when its
  source changes (the drift test says when).
- Neutral: issues above 999 give 4-digit spec directories.
- Neutral: the `--dev` install links the generated skill to Spec Kit's
  `.specify-dev/` copy (a relative symlink, committed). `specify init --extension
  ./<path>` installs plain files instead but re-runs init; revisit with
  `factory sync` (F1.5) and the bundle (F1.6).

### Confirmation
- `scripts/tests/test_create_feature_branch.sh` (CI `Shell scripts`): names, bases
  and refusals.
- `check_speckit_drift.py` online reproduces the extension's installed files.
- The next feature is started with `/speckit-specify` and the hook.

## Pros and Cons of the Options

### 1. Core extension
- Good: type, issue, base and spec directory from one input; validated.
- Bad: core-owned code (about 80 lines of bash) to maintain.

### 2. `git` extension
- Good: upstream code, no core script.
- Bad: no `{type}` token; default numbering ignores the issue; `--number` is
  padded and discouraged; an agent that forgets `GIT_BRANCH_NAME` silently gets
  `005-…`; brings 5 commands and 17 hooks; does not set the spec directory.

### 3. Manual
- Good: nothing to build.
- Bad: every feature repeats hand steps that are easy to get wrong.

## More Information
- Evidence: `specs/012-branch-template/research.md` (R1–R5).
- Related: constitution IV and "Branching and Delivery"; ADR-0001 (vault ADR-0005);
  ADR-0002 (merge train, unchanged).
- Requirements: NFR-06.
- Decision: proposed by the agent on 2026-11-29; the maintainer answered the
  decision questions with option 1, branch numbers not padded, source in
  `speckit/extensions/ai-factory/`, status `accepted` (recorded in
  `specs/012-branch-template/research.md`, R6).
