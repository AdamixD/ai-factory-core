# Review record: 361-adr-fr-register

## Round 1 – 2026-12-08 – `db78b1e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/361-adr-fr-register/spec.md:79 | AC US1/2, AC US4/1 | No test or recorded check covers the router's pending decisions (AC US1/2) or the reading of `docs/product.md` against the product format (AC US4/1). | fixed in `3285b81` |
| R1-2 | P3 | spec | .github/ISSUE_TEMPLATE/bug.yml:31 | plan.md (decision 2) | Core's own issue-form placeholders move from FR-03 to FR-44, but plan decision 2 does not name them and says template IDs stay. | fixed in `3285b81` |
| R1-3 | P3 | spec | specs/361-adr-fr-register/checklists/requirements.md:35 | T006 | The checklist note still says the answers are pending. | fixed in `3285b81` |

Verdict: blocked

## Round 2 – 2026-12-08 – `3285b81`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-08 – `3f46d7a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
