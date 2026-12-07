# Review record: 199-sync-pr

## Round 1 – 2026-12-06 – `b84b7a6`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/ci/sync_exemption.py:96 | ADR-0064, AC US5 | `AGENTS.md` is a manifest key, so the exemption covers any change to the whole file, but `Core sync` hashes only the generated block (generator/factory/product.py:315-325). An edit to the product-owned part of `AGENTS.md` merges in a sync pull request with no spec, no review round and a green `Core sync`. Fix: require `AGENTS.md` outside the block to equal the merge base; add a test. | fixed in `102fe0b` |
| R1-2 | P1 | standards | scripts/ci/sync_exemption.py:96 | ADR-0064, AC US4/2 | Keys of the merge-base manifest are allowed whether the path is deleted or modified, while `check()` walks only the head manifest (generator/factory/product.py:467, 481). When core drops a managed file, a sync pull request can keep that path with edited content and stay exempt and green. Fix: allow a base-only key only when the path is absent at the head; add a test. | fixed in `102fe0b` |
| R1-3 | P1 | standards | stacks/common/managed/ci.yml:163 | ADR-0064, ADR-0021 | When the merge base has no lock (the first sync of an existing product, which the runbook already tells the maintainer to override once), `Core sync` takes the core repository from the pull request's own lock. A forged lock naming a fork whose `--check` always passes makes `Core sync` green for any manifest; `test_first_sync_pull_request_uses_its_own_lock` asserts this. Fix: without a base lock, pin the repository to a constant written by the generator. | fixed in `102fe0b` |
| R1-4 | P1 | standards | stacks/common/managed/ci.yml:136 | ADR-0064 | The exemption is safe only together with `Core sync`, but `.github/workflows/ci.yml`, `review.yml` and `scripts/ci/*` are manifest keys, and on `pull_request` the pull request's own copies run (`Spec artefacts` ci.yml:129, `Review record` review.yml:65). An exempt sync pull request can replace the `Core sync` step or `sync_exemption.py` and add product code to the manifest with every gate green. Fix: run the exemption decision and `Core sync` as at the merge base, as `Catalogue` does; add a test. | fixed in `102fe0b` |
| R1-5 | P1 | spec | generator/factory/product.py:568 | FR-006, AC US1/1 | `--pr` ignores the exit status of `git add -A -- *report.touched`. A removed path git does not track (an ignored file collected by `speckit.owned()`, e.g. `.DS_Store` under `.specify/`) fails the whole `add`, `git diff --cached --quiet` then reports "already matches … no pull request" with exit 0, and the original branch is restored with sync's changes unstaged. Fix: check the `add` result and keep untracked or ignored files out of the removed list. | fixed in `463e702` |
| R1-6 | P1 | spec | docs/roadmap.md:36 | II, spec Clarifications Q5 | The US-13 row names the sync branch `sync/core-vX.Y.Z`; Q5, FR-006, ADR-0064, generator/factory/product.py:55 and the other docs use `sync/<N>-core-vX.Y.Z`. Fix: correct the row. | fixed in `102fe0b` |
| R1-7 | P2 | standards | generator/factory/product.py:583 | FR-006 | After the issue step, a failed `git switch -C`, `git commit` or push, and a failed Spec Kit install inside `apply` (line 382), raise `Refused` without restoring the original branch, leaving the product detached or on the sync branch with sync's changes; only the issue-failure path (576-580) cleans up. | fixed in `463e702` |
| R1-8 | P2 | standards | generator/factory/product.py:514 | – | The return codes of `git switch` in `restore()` (514) and of `git reset --hard` and `git clean` (577-578) are ignored, so sync can report success while the product stays detached or half written. | fixed in `463e702` |
| R1-9 | P2 | standards | generator/factory/product.py:226 | FR-005 | `json.loads` on `gh release view` (226), `gh issue list` (522) and `gh pr list` (600) output, and in generator/factory/speckit.py:82, is unguarded: unexpected output gives a `JSONDecodeError` traceback instead of a refusal naming the step. | fixed in `463e702` |
| R1-10 | P2 | standards | stacks/common/managed/ci.yml:140 | – | The product checkout of `Core sync` keeps `persist-credentials: true` while the job runs code checked out from core; the core checkout (182) sets `false`, the product checkout should too. | fixed in `102fe0b` |
| R1-11 | P2 | standards | scripts/ci/sync_exemption.py:38 | ADR-0064 | `.specify/init-options.json` and `.specify/feature.json` match the exempt Spec Kit paths, but `--check` skips them (`speckit.excluded`, `MACHINE_LOCAL`), so a sync pull request can change them unchecked and unreviewed. Exclude both from the exemption. | fixed in `102fe0b` |
| R1-12 | P2 | spec | generator/factory/speckit.py:52 | FR-007, AC US4/1 | `owned()` does not skip git-ignored or untracked files other than `.cache` and `feature.json`: a local `--check` on a clean synced product fails on OS or editor files under `.specify/`, and a sync deletes them and lists them as removed. | fixed in `463e702` |
| R1-13 | P2 | spec | generator/factory/product.py:203 | ADR-0021, ADR-0060 | The Release guard does not check that the core working tree is clean (`expected()` and `build()` read it, untracked `skills/af-*` included) or that origin's `vX.Y.Z` is the local tag's commit, so content that is not the release can be written under the release's lock. | fixed in `463e702` |
| R1-14 | P2 | spec | generator/tests/test_product_sync.py:563 | FR-006 | No test covers a failed `gh issue list` or `gh issue create` (the cleanup at product.py:576-580), a failed `gh pr list` or `gh pr edit`, or the edge case of a rerun after a gh failure. | fixed in `463e702` |
| R1-15 | P2 | spec | docs/runbooks/product-sync.md:59 | ADR-0013, FR-008 | "Take core's version: … delete the file" leaves the managed file missing on `develop` at the old lock, so that pull request's `Core sync` is red; only restoring the last sync's content passes. | fixed in `102fe0b` |
| R1-16 | P2 | spec | docs/tech.md:353 | II | Exit code `2` is described as "refused before writing" yet lists a failed push or `gh`, which stop after the files are written and committed (runbook product-sync.md:49 is right); a failed Spec Kit install (product.py:340) is not listed. | fixed in `102fe0b` |
| R1-17 | P2 | spec | docs/adr/ADR-0064-a-sync-pull-request-limited-to-the-files-of-the-sync-skips-the-full-path-the-review-record-and-the-catalogue-check.md:73 | ADR-0021 | The ADR says it refines ADR-0021's `sync/<N>-core-vX.Y.Z`, but ADR-0021:69 names `sync/core-vX.Y.Z`; the refinement presents the new name as the old one. | fixed in `102fe0b` |
| R1-18 | P2 | spec | scripts/tests/test_check_commits.sh:40 | AC US5/1 | US5/1 requires `Commit messages` to pass on `chore: #<N> sync ai-factory-core v0.2.0`; only the branch name is tested, not the title or commit subject. | fixed in `102fe0b` |
| R1-19 | P2 | spec | docs/architecture.md:92 | II | The risk table still lists "fixture product test in CI (planned)", which this change adds (product-mode `--check --unreleased` in `Init smoke`). | fixed in `102fe0b` |
| R1-20 | P3 | standards | generator/factory/product.py:538 | – | The pull request body names an internal task ("T-11 may rename it") that ADR-0064 already settled; the `lambda` with `noqa: E731` at 547 would read better as a method. | fixed in `463e702` |
| R1-21 | P3 | standards | generator/factory/product.py:315 | ADR-0064 | `--check` compares content only, never `Wanted.mode`; a sync pull request can flip a managed file's executable bit or make it a symlink and stay green. | fixed in `463e702` |
| R1-22 | P3 | standards | stacks/common/managed/ci.yml:171 | ADR-0064 | `repository` and `tag` from the lock are echoed into a `::error` command unescaped; a value with a newline can emit workflow commands. | fixed in `102fe0b` |
| R1-23 | P3 | spec | docs/tech.md:355 | II | `Core sync` in a pull request takes the core repository from the lock at the merge base; neither docs/tech.md nor ADR-0064 says so. | fixed in `102fe0b` |
| R1-24 | P3 | spec | docs/tech.md:279 | II | Says init takes the tag from `git describe --exact-match`; the code takes an annotated `vX.Y.Z` from `git tag --points-at HEAD`. | fixed in `102fe0b` |
| R1-25 | P3 | spec | generator/factory/product.py:451 | FR-007 | `check_source` accepts only an annotated tag at core HEAD, so `Core sync` depends on the checkout keeping the annotated tag object; a lightweight or peeled tag fails it. | fixed in `463e702` |

Verdict: blocked

## Round 2 – 2026-12-06 – `102fe0b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | docs/adr/ADR-0064-a-sync-pull-request-limited-to-the-files-of-the-sync-skips-the-full-path-the-review-record-and-the-catalogue-check.md:76 | spec Clarifications Q2, Edge Cases, FR-010 | The first sync of a product created before US-13 now has several red checks (`Spec artefacts`, `Review record`, `Catalogue`) overridden and no `Core sync`, with a local `--check` instead (ADR-0064:76-81, docs/runbooks/product-sync.md:224-230, docs/tech.md:328-329, generator/factory/product.py:614). spec.md (Q2, Edge Cases, FR-010) still records one overridden `Catalogue` check. Fix: the maintainer re-answers Q2 and spec.md records it, or the design returns to one red check. | fixed in `fac25f9` |
| R2-2 | P1 | spec | stacks/common/managed/core-sync.yml:14 | FR-008, US4 | `Core sync` is now its own `pull_request_target` workflow on `develop` with the constant `AdamixD/ai-factory-core`, ignoring the lock's `repository`; spec FR-008 ("checks out the core repository it names"), US4 ("every product pull request and push") and its Independent Test, plan I4 and B.6, and tasks T025 still describe the old job in `stacks/common/managed/ci.yml`. Fix: update spec, plan and tasks. | fixed in `fac25f9` |
| R2-3 | P1 | standards | scripts/ci/sync_exemption.py:43 | ADR-0064, AC US5 | `SPECKIT_PATHS` exempts paths with a `.cache` component, but `--check` ignores them (`is_speckit`, generator/factory/speckit.py:40, `IGNORED_PARTS`). A sync pull request can add `.specify/.cache/<anything>` or `.claude/skills/speckit-plan/.cache/<anything>` and stay exempt with `Core sync` green. Fix: do not exempt a `.cache` component (share the predicate) and add a bypass test. | fixed in `fac25f9` |
| R2-4 | P1 | standards | stacks/common/managed/core-sync.yml:74 | ADR-0064 | With `core/` and `product/` side by side, `--check` reads stacks from the head's `.factory/profile.yaml` without validating names (generator/factory/profile.py:93) or confining managed `from:` to core (generator/factory/init.py:183). A stack `../../product/x` makes the product's own files the expected content, so managed workflows and scripts can be weakened with `Core sync` green, and later sync pull requests can change the mapped paths exempt. Fix: validate stack names (`^[a-z0-9-]+$` or listed core stacks), require `from` to resolve inside core, add tests. | fixed in `fac25f9` |
| R2-5 | P1 | standards | scripts/ci/check_review_record.py:59 | ADR-0064 | `check_review_record.py`, `check_spec_artifacts.py:33` and `review_summary.py:37` fall back to "nothing is exempt" when the merge base has no `sync_exemption.py`; no test covers that path for these three (only `check_catalogue_changes.py` has one). Fix: add the tests. | fixed in `fac25f9` |
| R2-6 | P2 | spec | generator/factory/product.py:646 | FR-006 | Rollback catches only `Refused`: an `OSError` or `RuntimeError` in `apply`, `stage` or `publish` skips reset, clean and switch back; a `Refused` from `self.excluded()` after writes leaves new untracked files because `touched` is still empty. docs/tech.md promises a restore after any refusal. | fixed in `345bdef` |
| R2-7 | P2 | standards | generator/factory/product.py:241 | FR-005 | The new refusals on unexpected output have no test: `isinstance(release, dict)` after `gh release view`, the `gh pr list` number guard (677) and `speckit.excluded` raising `ValueError` (362). | fixed in `345bdef` |
| R2-8 | P2 | standards | stacks/common/managed/core-sync.yml:50 | ADR-0064 | "Not synced yet" looks only at the head lock: a pull request can delete `.factory/factory.lock` (or null its tag) when the merge base has a released lock and get a green `Core sync` while editing managed files. Fix: fail when the base has a tagged lock and the head has none. | fixed in `fac25f9` |
| R2-9 | P2 | standards | stacks/common/managed/core-sync.yml:26 | ADR-0064 | The required check is matched by name; a pull request can add a `Core sync` job to a head-run workflow (`ci.yml`, `review.yml`) that always passes. ADR-0064 and the runbook should require the check from its workflow source or a unique name. | carried: R3-2 |
| R2-10 | P2 | standards | scripts/ci/sync_exemption.py:119 | ADR-0064 | The exemption accepts any existing `vX.Y.Z`, also one older than the base lock's, so an exempt pull request can downgrade the product's core. Fix: require the head tag to be at least the base tag; add a test. | fixed in `fac25f9` |
| R2-11 | P3 | standards | stacks/common/managed/review.yml:69 | – | The block that copies a check and the merge base's `sync_exemption.py` repeats four times (review.yml:69, 101, stacks/common/managed/ci.yml:131, stacks/react/managed/ci.yml:38). | carried: R3-5 |
| R2-12 | P3 | standards | generator/factory/speckit.py:52 | ADR-0064 | The symlink and mode checks of managed files do not cover Spec Kit paths: `owned()` follows symlinks and `content_hash` reads the target. | fixed in `345bdef` |
| R2-13 | P3 | standards | scripts/ci/sync_exemption.py:48 | ADR-0064 | `NOT_EXEMPT` is hard-coded while `--check` skips the pin's `owned_files_excluded_from_drift`; no test ties them together. | fixed in `fac25f9` |
| R2-14 | P3 | spec | docs/runbooks/product-sync.md:227 | II | Says the first-sync body "names the red `Catalogue` check"; generator/factory/product.py:615-618 names `Spec artefacts`, `Review record` and `Catalogue`. | fixed in `fac25f9` |

Verdict: blocked

## Round 3 – 2026-12-06 – `fac25f9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | standards | generator/factory/product.py:502 | FR-007 | `mode differs` now compares only git's executable bit, but no test covers a managed file that differs only in non-executable bits (e.g. 0o664 against 0o644, a umask 002 checkout); the existing tests (generator/tests/test_product_sync.py:528, :843) flip the executable bit and pass with the old comparison too. Fix: add that test and assert `--check` reports no difference. | fixed in `6845c50` |
| R3-2 | P2 | standards | stacks/common/managed/core-sync.yml:26 | ADR-0064 | The required check is still matched by the name `Core sync` only; a head-run workflow (`ci.yml`, `review.yml`) can add a passing job of that name. ADR-0064 and the runbook should require the check from its `pull_request_target` workflow or app source. | carried: R4-1 |
| R3-3 | P2 | standards | scripts/ci/sync_exemption.py:328 | ADR-0064 | `drift_excluded` and `lock_tag` (337) return an empty result on unreadable JSON, so the exemption fails open: an unreadable pin at head and base makes its drift-excluded files exempt, and an unreadable base lock skips the downgrade check (147). Fix: refuse the exemption when an existing lock or pin cannot be parsed; add tests. | carried: R4-2 |
| R3-4 | P2 | spec | generator/factory/profile.py:93 | II | The new `stack.yaml` refusals (stack name `[a-z][a-z0-9-]*`; managed `from`/`to` relative without `..`, `\` or empty segments; source inside core, generator/factory/init.py:180) are described neither in the stack contract of `stacks/README.md` nor in the init refusals of docs/tech.md:289. | carried: R4-3 |
| R3-5 | P3 | standards | stacks/common/managed/review.yml:69 | – | The block that copies a check and the merge base's `sync_exemption.py` repeats four times (review.yml:69, 101, stacks/common/managed/ci.yml:131, stacks/react/managed/ci.yml:38). | carried: R4-4 |
| R3-6 | P3 | standards | stacks/common/managed/core-sync.yml:619 | ADR-0064 | The merge-base lock check discards parse errors (`2>/dev/null` or `true`), so an invalid base lock counts as no released tag and a pull request that removes the lock passes with a notice. Fix: fail when the base lock exists but is not valid JSON. | carried: R4-5 |
| R3-7 | P3 | standards | generator/factory/speckit.py:138 | ADR-0064 | `apply` unlinks a symlinked target file but not a symlinked parent directory: with `.specify/scripts` linked outside the product, a local `factory sync` writes outside it (CI reports such files as missing). Fix: refuse when a parent under the product is a symlink; add a test. | carried: R4-6 |
| R3-8 | P3 | spec | specs/199-sync-pr/plan.md:195 | II | Design step 6 adds the first-sync line only when the base has the catalogue check but no helper; generator/factory/product.py:613-618 adds it whenever the base has no helper and names `Catalogue` only when the base has that check (docs/tech.md:349-351 is right). | carried: R4-7 |
| R3-9 | P3 | spec | specs/199-sync-pr/spec.md:106 | II | The bullet "Design after review round 1 (coordinator, within ADR-0064)" sits under the heading of the maintainer's re-answer session, presenting a coordinator design choice as a maintainer clarification. | carried: R4-8 |

Verdict: blocked

## Round 4 – 2026-12-07 – `6845c50`

Escalated: rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | standards | stacks/common/managed/core-sync.yml:26 | ADR-0064 | The required check is still matched by the name `Core sync` only; a head-run workflow (`ci.yml`, `review.yml`) can add a passing job of that name. ADR-0064 and the runbook should require the check from its `pull_request_target` workflow or app source. | deferred: #268 |
| R4-2 | P2 | standards | scripts/ci/sync_exemption.py:328 | ADR-0064 | `drift_excluded` and `lock_tag` (337) return an empty result on unreadable JSON, so the exemption fails open: an unreadable pin at head and base makes its drift-excluded files exempt, and an unreadable base lock skips the downgrade check (147). Fix: refuse the exemption when an existing lock or pin cannot be parsed; add tests. | deferred: #268 |
| R4-3 | P2 | spec | generator/factory/profile.py:93 | II | The new `stack.yaml` refusals (stack name `[a-z][a-z0-9-]*`; managed `from`/`to` relative without `..`, `\` or empty segments; source inside core, generator/factory/init.py:180) are described neither in the stack contract of `stacks/README.md` nor in the init refusals of docs/tech.md:289. | deferred: #268 |
| R4-4 | P3 | standards | stacks/common/managed/review.yml:69 | – | The block that copies a check and the merge base's `sync_exemption.py` repeats four times (review.yml:69, 101, stacks/common/managed/ci.yml:131, stacks/react/managed/ci.yml:38). | deferred: #268 |
| R4-5 | P3 | standards | stacks/common/managed/core-sync.yml:619 | ADR-0064 | The merge-base lock check discards parse errors (`2>/dev/null` or `true`), so an invalid base lock counts as no released tag and a pull request that removes the lock passes with a notice. Fix: fail when the base lock exists but is not valid JSON. | deferred: #268 |
| R4-6 | P3 | standards | generator/factory/speckit.py:138 | ADR-0064 | `apply` unlinks a symlinked target file but not a symlinked parent directory: with `.specify/scripts` linked outside the product, a local `factory sync` writes outside it (CI reports such files as missing). Fix: refuse when a parent under the product is a symlink; add a test. | deferred: #268 |
| R4-7 | P3 | spec | specs/199-sync-pr/plan.md:195 | II | Design step 6 adds the first-sync line only when the base has the catalogue check but no helper; generator/factory/product.py:613-618 adds it whenever the base has no helper and names `Catalogue` only when the base has that check (docs/tech.md:349-351 is right). | deferred: #268 |
| R4-8 | P3 | spec | specs/199-sync-pr/spec.md:106 | II | The bullet "Design after review round 1 (coordinator, within ADR-0064)" sits under the heading of the maintainer's re-answer session, presenting a coordinator design choice as a maintainer clarification. | deferred: #268 |

Verdict: pass with remarks

## Round 5 – 2026-12-07 – `54601f8`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P2 | standards | generator/tests/test_product_sync.py:875 | ADR-0064, FR-007 | The new test covers a link replaced by a regular file with equal content and two equal links, but not a product link whose target differs from the install or escapes the product (`..` or absolute), a dangling link, or a link where Spec Kit installs a regular file; those branches of `same()` and `owned()` have no regression test. | deferred: #268 |
| R5-2 | P3 | standards | generator/factory/speckit.py:62 | ADR-0064, FR-007 | `owned()` records a symlink under a base directory but follows a base that is itself a symlink (`.specify`, `.claude/skills/speckit-*`): a sync pull request can replace a Spec Kit skill directory with a link to an identical product-owned directory, exempt and green in `Core sync`; later edits there surface only as drift on the next `--check`. | deferred: #268 |

Verdict: pass with remarks
