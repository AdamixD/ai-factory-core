# Review record: 640-sync-from-older-core

## Round 1 – 2026-12-11 – `9691ad0c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:533 | II | A sync head now always gets core's helper at the tag; "Without one (the first sync of an older product) nothing is exempt, and such a product has no supported sync path" still gives the old reason (no helper at the merge base), which no longer decides the first sync of a product made before US-13 (no base lock, manifest or `core-sync.yml`). | open |
| R1-2 | P1 | spec | docs/runbooks/product-sync.md:330 | II | "First sync of a product created before US-13" still says the pull request is not exempt because its merge base has no helper; under ADR-0112 its own workflows download the tag's helper, and its base has no `core-sync.yml`, so neither `Core sync` nor the train's `Core sync` gate covers an exemption the tag's helper might grant. | open |
| R1-3 | P2 | spec | docs/adr/ADR-0112-a-sync-pull-request-is-judged-by-the-exemption-helper-of-the-release-it-syncs-to.md:58 | ADR-0064 | "Why it is not weaker" says `Core sync` "still proves every file" unconditionally; that holds only when the base has `core-sync.yml`, and the ADR does not cover a base without it. | open |
| R1-4 | P2 | standards | stacks/common/managed/review.yml:87 | – | The 15-line helper-source block is pasted four times (`stacks/common/managed/ci.yml:173`, `review.yml:87` and `:134`, `stacks/react/managed/ci.yml:47`) plus `HELPER_BLOCK` in the test; every change to the rule needs five edits. | open |
| R1-5 | P3 | standards | stacks/common/managed/ci.yml:174 | ADR-0065 | The bash regex is a third copy of `SYNC_BRANCH` (`process_rules.py`, `sync_exemption.py`); no test ties it to them. | open |
| R1-6 | P3 | spec | specs/640-sync-from-older-core/spec.md:92 | spec Clarifications | AC US2/3 says "a sync head whose lock names a valid tag that core does not have"; the tag comes from the branch name (FR-001, the recorded plan answer). | open |

Verdict: blocked
