# Research: Parallel pull requests that append to shared registers

Proof of concept run on 2026-11-29 against GitHub (`AdamixD/ai-factory-core`, private,
GitHub Free), git 2.54.0, gh 2.103.3. Scripts were kept outside the repository; the
setup is reproduced below so the experiment can be repeated.

## Setup
- Two throwaway bases from `develop` a0ce338:
  - `chore/4-poc-base-plain` – no attributes;
  - `chore/4-poc-base-union` – plus `.gitattributes` (b4e8f1a):
    ```
    docs/requirements/requirements.md merge=union
    docs/adr/README.md merge=union
    ```
- Branches from each base, every one appending at the end of the NFR table and of
  the ADR index (and adding the ADR file):

  | Branch | Adds | Draft PR |
  |---|---|---|
  | `…-plain-p1`, `…-union-p1` | `NFR-05` "alpha", `ADR-0003-poc-alpha` | – (landed) |
  | `chore/4-poc-plain-p2` | `NFR-06`, `ADR-0004` | [#5](https://github.com/AdamixD/ai-factory-core/pull/5) |
  | `chore/4-poc-plain-dup` | `NFR-05` "gamma", `ADR-0003-poc-gamma` | [#6](https://github.com/AdamixD/ai-factory-core/pull/6) |
  | `chore/4-poc-union-p2` | `NFR-06`, `ADR-0004` | [#7](https://github.com/AdamixD/ai-factory-core/pull/7) |
  | `chore/4-poc-union-dup` | `NFR-05` "gamma", `ADR-0003-poc-gamma` | [#8](https://github.com/AdamixD/ai-factory-core/pull/8) |
  | `chore/4-poc-union-edit` | changes the status of the last row `NFR-04` | [#9](https://github.com/AdamixD/ai-factory-core/pull/9) |
  | `chore/4-poc-union-p3` | same as p2, used for the base-first update | [#10](https://github.com/AdamixD/ai-factory-core/pull/10) |

- "Landing" p1 was simulated by pushing it to the base as a fast-forward
  (`base-plain` → 501da7e, `base-union` → 43ab386): after a squash merge the base
  tree is the same, which is all a later update sees.
- CI on throwaway branches was started with `gh workflow run ci.yml --ref <branch>`
  (the `pull_request` trigger only covers `develop` and `main`).
- All six draft pull requests were closed with `--delete-branch` and the four
  branches without a pull request were deleted; `git ls-remote origin 'refs/heads/chore/4-*'`
  returned nothing afterwards.

## R1 – GitHub ignores `merge=union` on the server
- **Evidence**:
  - After p1 landed, GitHub reported all five pull requests `mergeable: CONFLICTING`,
    `mergeStateStatus: DIRTY` – the union ones (#7, #8, #9) exactly like the plain
    ones (#5, #6).
  - `gh pr update-branch <n>` for #5–#9: `X Cannot update PR branch due to conflicts`,
    exit 1. `gh pr update-branch 7 --rebase`: the same. REST
    `PUT /repos/AdamixD/ai-factory-core/pulls/7/update-branch`:
    `{"message":"merge conflict between base and head","status":"422"}`.
  - `gh pr update-branch` on #10: the same conflict.
  - The same merges done locally with `git merge` (same commits): plain → conflict in
    both files; union → clean (R2).
- **Conclusion**: GitHub's server-side merge (mergeability, "Update branch",
  `update-branch` with merge or rebase) does not apply `.gitattributes` merge
  drivers, not even the built-in `union`. Option A as "just add the attribute" does
  not help the merge train, which updates with `gh pr update-branch`.

## R2 – `merge=union` works locally, and the order depends on the direction
- **Evidence** (local merges of the landed p1 into each branch):

  | Case | Plain | Union |
  |---|---|---|
  | p2 (different IDs) | conflict in both files | clean, `check_doc_ids.py` ok |
  | dup (same `NFR-05`, `ADR-0003`) | conflict in both files | clean, check fails: duplicate `NFR-05`, duplicate ADR number 0003, ADR-0003 listed twice |
  | edit (last row changed while another appends) | – | clean, check fails: duplicate `NFR-04` (union keeps both versions of the changed row) |

- **Order**: `union` writes "ours" before "theirs". Merging the base into the branch
  (what `update-branch` would do) put the branch's rows first: `NFR-06` above
  `NFR-05`, `ADR-0004` above `ADR-0003` (branch `…-union-p2`, b2192c1). Merging the
  head **into the base tip** (`git switch --detach origin/<base>; git merge --no-ff <head>`)
  keeps the base's rows first and appends the branch's after them: `NFR-05`,
  `NFR-06`; `ADR-0003`, `ADR-0004` (#10, e6ee336). That merge commit is a
  descendant of the head, so it is pushed to the pull request branch as a plain
  fast-forward (no force push).

## R3 – GitHub accepts the locally updated head
- **Evidence**: after pushing the local union merges, GitHub reported #7 (b2192c1),
  #8 (83b8910), #9 (d663d49) and #10 (e6ee336) `MERGEABLE` / `CLEAN`: once the head
  contains the base tip, GitHub's own merge needs no file merge, so the squash
  merge of the train is unaffected.
- CI on the updated heads (`workflow_dispatch`):
  - #10 `chore/4-poc-union-p3` e6ee336 – all jobs green:
    https://github.com/AdamixD/ai-factory-core/actions/runs/46236130276
  - #8 `chore/4-poc-union-dup` 83b8910 – `Document IDs` red:
    https://github.com/AdamixD/ai-factory-core/actions/runs/46236132945
    ```
    [FAIL] adr
      - duplicate ADR number 0003: ADR-0003-poc-alpha.md, ADR-0003-poc-gamma.md
      - index link for ADR-0003 is ADR-0003-poc-alpha.md, file is ADR-0003-poc-gamma.md
      - ADR-0003 listed 2 times in index
    [FAIL] requirements
      - duplicate requirement ID NFR-05
    ```
  - #9 `chore/4-poc-union-edit` d663d49 – `Document IDs` red:
    https://github.com/AdamixD/ai-factory-core/actions/runs/46236135052
    ```
    [FAIL] requirements
      - duplicate requirement ID NFR-04
    ```
- **Conclusion**: union + local update + the existing document ID check give
  automatic merges for different IDs and a red CI (so no merge: exit 2 of the
  train) for every collision seen. Without union, collisions stop the train
  earlier, at the update (exit 3).

## R4 – Option B: a generated index
- A generated index that is **committed** conflicts exactly like a hand-edited
  one: the generator writes the same new row at the same place in both pull
  requests. #5 and #6 show this for `docs/adr/README.md`, whose rows are already
  fully derived from the ADR files (title and status) and checked by
  `check_doc_ids.py`. The register's rows are hand-written content (requirement,
  EARS criterion), so there is nothing to generate them from without first
  splitting the register into one file per requirement.
- Option B only removes the conflict when pull requests do not commit the
  aggregate at all: per-entry files (`docs/requirements/NFR-05.md`, ADR files as
  today) and an index produced by a script or a post-merge job. Costs: the register
  is no longer one readable file (`AGENTS.md` tells agents to read it by ID ranges),
  a reader or the dashboard needs the generator, and a post-merge job would need to
  push to `develop`, which ADR-0002 forbids. A generator for the ADR index alone
  does not help with the register, which is the more frequently appended file.
- **Conclusion**: option B as stated (generated, checked in CI, committed) does not
  solve the conflict; the variant that does is a restructure of the register, out
  of proportion for F1.10. Revisit if union causes trouble (for example frequent
  edit-next-to-append collisions, R2).

## R5 – Decision input
- **Recommended**: option A plus a change to the merge train: keep
  `merge=union` for the two files and let the train update a pull request branch
  **locally**, merging the head into the base tip (R2, R3) and pushing the result
  as a fast-forward of the head; never with `gh pr update-branch` or the GitHub
  "Update branch" button (R1). Releases (`develop → main`) keep the server-side
  update: the local update would have to push `develop`, which the hook rejects.
- **Known limits**: union also merges any other conflicting text in these two files
  (intro, rules) by keeping both versions – nothing checks that, so prose changes
  to them need care in review; an edit of the last row next to an append becomes a
  duplicate ID that the author resolves by hand (R2, edit).
- The maintainer's decision is recorded in ADR-0003.

## R6 – Maintainer's decision (2026-11-29)
Asked as three separate decision questions, recommendation first:
1. Which option becomes the rule? → "A + local update" (option 1 of ADR-0003).
2. Status of ADR-0003? → `accepted` (decision-date 2026-11-29, deciders Adam Dąbkowski).
3. Releases (`develop → main`) keep the server-side `gh pr update-branch`? → yes, unchanged.
