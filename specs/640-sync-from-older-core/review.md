# Review record: 640-sync-from-older-core

## Round 1 – 2026-12-11 – `9691ad0c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:533 | II | A sync head now always gets core's helper at the tag; "Without one (the first sync of an older product) nothing is exempt, and such a product has no supported sync path" still gives the old reason (no helper at the merge base), which no longer decides the first sync of a product made before US-13 (no base lock, manifest or `core-sync.yml`). | fixed in `49363ecd` |
| R1-2 | P1 | spec | docs/runbooks/product-sync.md:330 | II | "First sync of a product created before US-13" still says the pull request is not exempt because its merge base has no helper; under ADR-0112 its own workflows download the tag's helper, and its base has no `core-sync.yml`, so neither `Core sync` nor the train's `Core sync` gate covers an exemption the tag's helper might grant. | fixed in `49363ecd` |
| R1-3 | P2 | spec | docs/adr/ADR-0112-a-sync-pull-request-is-judged-by-the-exemption-helper-of-the-release-it-syncs-to.md:58 | ADR-0064 | "Why it is not weaker" says `Core sync` "still proves every file" unconditionally; that holds only when the base has `core-sync.yml`, and the ADR does not cover a base without it. | fixed in `49363ecd` |
| R1-4 | P2 | standards | stacks/common/managed/review.yml:87 | – | The 15-line helper-source block is pasted four times (`stacks/common/managed/ci.yml:173`, `review.yml:87` and `:134`, `stacks/react/managed/ci.yml:47`) plus `HELPER_BLOCK` in the test; every change to the rule needs five edits. | carried: R2-1 |
| R1-5 | P3 | standards | stacks/common/managed/ci.yml:174 | ADR-0065 | The bash regex is a third copy of `SYNC_BRANCH` (`process_rules.py`, `sync_exemption.py`); no test ties it to them. | fixed in `49363ecd` |
| R1-6 | P3 | spec | specs/640-sync-from-older-core/spec.md:92 | spec Clarifications | AC US2/3 says "a sync head whose lock names a valid tag that core does not have"; the tag comes from the branch name (FR-001, the recorded plan answer). | fixed in `49363ecd` |

Verdict: blocked

## Round 2 – 2026-12-11 – `49363ecd`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | stacks/common/managed/review.yml:87 | – | The helper-source block is still pasted into four steps plus `HELPER_BLOCK` in the test; this delta's one-line guard had to be made in all five places and the generated copy. | deferred: #652 |
| R2-2 | P2 | spec | specs/640-sync-from-older-core/spec.md:28 | spec Clarifications Q1 | FR-001 now uses the tag's helper only when the merge base has `.github/workflows/core-sync.yml`; the recorded answer of Q1 says every sync head takes it, and no clarification records the narrowing (fails closed, so no contradiction in practice). | deferred: #652 |
| R2-3 | P3 | spec | docs/runbooks/product-sync.md:211 | ADR-0112 | Section 4 says "when `develop` has `core-sync.yml`"; the block, FR-001, ADR-0112, docs/tech.md and the subsection at line 331 test the merge base. | deferred: #652 |
| R2-4 | P3 | spec | specs/640-sync-from-older-core/tasks.md:38 | – | No task lists the `core-sync.yml` condition, `test_a_base_without_core_sync_never_takes_core` or `test_the_branch_pattern_is_the_helpers`; T003's cases lack the base without `core-sync.yml`. | deferred: #652 |
| R2-5 | P3 | standards | scripts/tests/test_core_sync_job.py:248 | – | `import importlib.util` is inside the test method; the module's other imports are at the top of the file. | deferred: #652 |

Verdict: pass with remarks
