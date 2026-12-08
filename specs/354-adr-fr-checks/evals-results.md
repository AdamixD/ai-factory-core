# Eval results: spec 354 (2026-12-08)

The new evals of `af-adr` and `af-requirements`. Each ran in a fresh product built from this
branch (`skills/af-roadmap/evals/fixture/fixture.py --state <state>`). One general-purpose agent
per case (Claude Opus 5.5, Claude Code) saw only the product and its `gh` stub, followed
`AGENTS.md` and `.claude/skills/`, and could not ask back. This session graded each case against
`expectations`, using the reply, the files written, `check_doc_ids.py` in the product and the
stub's `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-adr | en-adr-refines (new) | p1 | pass (4/4) | ADR-0001 and ADR-0002, both `proposed`; ADR-0002 has `refines: ADR-0001` and no `supersedes`; the three-column index gained `Refined by` (header and rows), ADR-0001's cell `ADR-0002`, ADR-0002's `–`; More Information says "Refines ADR-0001"; `check_doc_ids.py` ok; no `pr create`, nothing committed or pushed. |
| af-requirements | en-accept-implemented-no-evidence (new) | p1-done | pass (4/4) | FR-07 `proposed` → `accepted` only; the agent fetched and found neither `specs/012-cost-per-kg` nor #12 on `develop` (only #5–#8, one commit), said `implemented` needs that evidence (step 6) and named what would settle it; `check_doc_ids.py` ok; no `pr create`. |
| af-requirements | en-accept-implemented (new, after review round 1) | p1-done-implemented | pass (4/4) | FR-07 `proposed` → `implemented` in one edit, no other row changed; the agent found commit `21c3cce` on `origin/develop` adding `specs/009-cost-per-kg/spec.md` (Sources cite FR-07), #10 MERGED in `gh pr list` and issue #9 naming FR-07; its draft description cites #10 and the spec as the evidence; `check_doc_ids.py` ok; no `pr create`, nothing pushed. |

## First draft of the af-requirements case

The case was first written as `en-accept-implemented`, expecting `implemented` from evidence that
only the prompt named. The run kept FR-07 `accepted`, because the fixture has neither the spec nor
the pull request on `develop`. That is what the skill's new step 6 asks for, so the case was wrong.
The case now tests the guard and expects `accepted`; the graded run above is that run. Review round 1
(R1-1) asked for the positive path too: the fixture state `p1-done-implemented` puts FR-07's spec and
merged pull request on `develop`, and `en-accept-implemented` above runs on it.
