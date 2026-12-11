# Review record: 593-jira-claim-in-progress

## Round 1 – 2026-12-11 – `73c91366`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/architecture.md:105 | II | The Jira overlay paragraph still lists the triggers of `tracker-sync.yml` as a push, the schedule and a dispatch; FR-65 and ADR-0109 add `project` on `issues` events and the `Relay` job on `pull_request` events. | fixed in `cdbabb89` |
| R1-2 | P1 | spec | skills/af-handoff/SKILL.md:44 | AC US2/5 | Acceptance scenario US2/5 (a pause keeps the claim, an abandonment removes it) is only skill text: no test, no eval and no recorded check in the spec directory. | fixed in `cdbabb89` |
| R1-3 | P3 | spec | docs/GLOSSARY.md:76 | – | The glossary term, the `not-in-roadmap` row of `skills/af-factory/references/status.md`, the bundle version bumps and `.specify/bundle-records.json` serve the spec but are named in neither `plan.md` nor `tasks.md`. | fixed in `cdbabb89` |
| R1-4 | P3 | standards | scripts/ci/check_consistency.py:312 | – | `claims: list[Claim] = ()`: the tuple default does not match the annotation. | fixed in `cdbabb89` |
| R1-5 | P3 | standards | scripts/factory_status.py:1103 | – | `compute_gates`, in the rules section, now runs `git show` itself; reading develop's roadmap belongs with the facts (`BranchContext`). | fixed in `cdbabb89` |

Verdict: blocked

## Round 2 – 2026-12-11 – `cdbabb89`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | skills/af-orchestrate/SKILL.md:74 | – | **Abandon** keeps the worktree and the brief until the human deletes them, while the item "goes back to the plan for anyone to take"; the overlap check of `references/brief.md` says an item owns its files until its worktree is removed, and neither text says what the leftover brief does to it. | fixed in `327776ca` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `327776ca`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | specs/593-jira-claim-in-progress/tasks.md:177 | – | T027 names the overlap check of `references/brief.md`, which the delta leaves unchanged; its list of states that own files ("in flight, waiting for an answer, `pr-ready` or parked") does not name an abandoned item, though its closing clause covers it. | deferred: #604 |
| R3-2 | P3 | standards | skills/af-orchestrate/SKILL.md:77 | – | The Abandon text points to the overlap check of `references/brief.md`, whose list of states does not include an abandoned item; add it there so both files say the same. | deferred: #604 |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `80d5f56d`

Kind: technical – ci: CI `Sources` failed in `test_core_citations.py`: `skills/af-orchestrate/SKILL.md` cited ADR-0109 with `core` on the line before

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-11 – `21881cb7`

Kind: technical – base merge: `.specify/bundle-records.json` conflicted with develop's base preset 0.1.4; the record was reinstalled and the merged bundles take the next versions

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
