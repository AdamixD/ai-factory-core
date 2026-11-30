# Review record: 057-pr-code-review

Core has no file classes (`.factory/file-classes.json` is empty for `kind: core`),
so every round ran the `spec` and `standards` axes only. Round 1 ran each axis in a
fresh general-purpose sub-agent given the `af-reviewer` prompt (the agent was not
yet loadable in the session) and includes the findings of the agent load test on
`scripts/squash_body.py`; from round 2 on, the agent `af-reviewer` ran once per
axis, in parallel.

## Round 1 – 2026-11-30 – `3842393`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/057-pr-code-review/spec.md:12 | III | The Input line cites ADR-0009, which is superseded by ADR-0018. | fixed in `c9931ab` |
| R1-2 | P1 | spec | scripts/merge-pr.sh:213 | AC US3/2 | No test or recorded check that release merges are unchanged and that only squash merges get `--body-file`. | fixed in `c9931ab` |
| R1-3 | P2 | standards | scripts/merge-pr.sh:213 | – | The squash-body wiring of the merge train has no test (body file, release without body, exit 3 on failure). | fixed in `c9931ab` |
| R1-4 | P2 | standards | scripts/squash_body.py:36 | – | Whitespace normalisation also ran inside fenced code, although the docstring says code is kept verbatim. | fixed in `c9931ab` |
| R1-5 | P3 | standards | scripts/squash_body.py:27 | – | An inline code span could pair a stray backtick across paragraphs and protect a template comment. | fixed in `c9931ab` |
| R1-6 | P3 | standards | scripts/tests/test_check_review_record.py | – | No tests for a round SHA not on the branch, a wrong cell count, a table without Severity/Status, two new spec directories. | fixed in `c9931ab` |
| R1-7 | P3 | standards | AGENTS.md:23 | – | `.factory/file-classes.json` listed as generated, but its source (`file-classes` in `stack.yaml`) not named; line too long. | fixed in `c9931ab` |

Verdict: blocked

## Round 2 – 2026-11-30 – `54f61b7`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | scripts/ci/check_review_record.py:71 | – | Cells were split on every pipe, so an escaped `\|` inside a finding broke a valid record. | fixed in `d8ef197` |
| R2-2 | P2 | spec | skills/af-pr/SKILL.md:30 | FR-008 | The skill did not say where a lean-path override and its reason are recorded. | fixed in `d8ef197` |
| R2-3 | P2 | spec | specs/057-pr-code-review/review.md | FR-005 | Round 1 was addressed (`c9931ab`) but not yet recorded. | fixed in `d0eb6be` |
| R2-4 | P3 | standards | scripts/ci/check_review_record.py:20 | – | New-spec-directory detection and skip rules duplicate `check_spec_artifacts.py`; the two could drift. | open |
| R2-5 | P3 | standards | scripts/tests/test_check_review_record.py | – | One test method covered two cases with an unchecked intermediate amend. | fixed in `d8ef197` |
| R2-6 | P3 | spec | skills/af-code-review/SKILL.md:58 | plan §1 | The UI line triggers on any `source` glob, the plan says under the UI stack's directory (equivalent today: only `react` declares `source`). | open |
| R2-7 | P3 | spec | docs/adr/ADR-0030-review-axes-with-a-generic-reviewer-and-a-review-record.md:83 | ADR-0030 | Confirmation did not name `test_merge_pr_body.sh`. | fixed in `d8ef197` |
| R2-8 | P3 | spec | docs/tech.md:17 | II | The stack table did not list `af-code-review`, `af-pr` and the agent. | fixed in `d8ef197` |
| R2-9 | P3 | spec | specs/057-pr-code-review/evals-results.md:20 | plan | The agent load test ran on Claude Code 2.1.309, not the 2.1.332 the plan names; not explained. | fixed in `d8ef197` |

Verdict: pass with remarks

## Round 3 – 2026-11-30 – `d8ef197`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | docs/tech.md:245 | II, ADR-0018 | `--body-file` replaces GitHub's default squash message, which carried the branch commits' `Co-Authored-By` trailers that ADR-0018 and docs/tech.md rely on. | fixed in `f2c7125` |
| R3-2 | P2 | spec | stacks/common/template/docs/tech.md:11 | II | The product's "Agent files" row did not list `.claude/agents/af-*` and `.factory/file-classes.json`. | fixed in `f2c7125` |
| R3-3 | P3 | standards | scripts/ci/check_review_record.py:20 | – | Same as R2-4 (duplicated detection; standalone managed scripts). | open |

Verdict: blocked

## Round 4 – 2026-11-30 – `f2c7125`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | standards | skills/af-code-review/evals/fixture.py | – | Patches by `str.replace` (gh stub, seeded defects, mock handler) fail silently when the pattern is missing. | open |
| R4-2 | P3 | standards | skills/af-code-review/evals/fixture.py | – | The af-roadmap fixture is imported as module `fixture` by path order; an explicit load by path would be clearer. | open |
| R4-3 | P3 | spec | specs/057-pr-code-review/plan.md:218 | FR-011 | Plan §7 and T010/T011 do not mention the `Co-Authored-By` trailers or `test_merge_pr_body.sh`. | open |

Verdict: pass with remarks

## Round 5 – 2026-11-30 – `97f400f`

Axes: spec, standards

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P1 | spec | specs/057-pr-code-review/tasks.md:52 | FR-005, FR-014 | T020 and T021 are marked done, but the rounds were not yet recorded in review.md. | fixed in `d0eb6be` |
| R5-2 | P2 | spec | skills/af-code-review/SKILL.md:44 | plan §1 | The UI line triggers on any `source` glob; with a backend stack and `ui: web`, a backend-only change would report a skipped UI review. | open |
| R5-3 | P2 | spec | skills/af-pr/SKILL.md:29 | FR-003 | On the lean path `af-pr` runs the review before drafting the description, so the description cannot be checked against the diff (axis-spec item 7). | open |
| R5-4 | P2 | standards | skills/af-code-review/evals/fixture.py | – | Same as R4-1: patches by `str.replace` fail silently when the anchor is missing. | open |
| R5-5 | P3 | standards | skills/af-code-review/references/review-record.md:44 | – | The rule omits that commits of the base after the round are allowed, as the check does. | open |

Verdict: blocked
