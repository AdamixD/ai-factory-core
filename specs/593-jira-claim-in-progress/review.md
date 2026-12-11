# Review record: 593-jira-claim-in-progress

## Round 1 – 2026-12-11 – `73c91366`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/architecture.md:105 | II | The Jira overlay paragraph still lists the triggers of `tracker-sync.yml` as a push, the schedule and a dispatch; FR-65 and ADR-0109 add `project` on `issues` events and the `Relay` job on `pull_request` events. | open |
| R1-2 | P1 | spec | skills/af-handoff/SKILL.md:44 | AC US2/5 | Acceptance scenario US2/5 (a pause keeps the claim, an abandonment removes it) is only skill text: no test, no eval and no recorded check in the spec directory. | open |
| R1-3 | P3 | spec | docs/GLOSSARY.md:76 | – | The glossary term, the `not-in-roadmap` row of `skills/af-factory/references/status.md`, the bundle version bumps and `.specify/bundle-records.json` serve the spec but are named in neither `plan.md` nor `tasks.md`. | open |
| R1-4 | P3 | standards | scripts/ci/check_consistency.py:312 | – | `claims: list[Claim] = ()`: the tuple default does not match the annotation. | open |
| R1-5 | P3 | standards | scripts/factory_status.py:1103 | – | `compute_gates`, in the rules section, now runs `git show` itself; reading develop's roadmap belongs with the facts (`BranchContext`). | open |

Verdict: blocked
