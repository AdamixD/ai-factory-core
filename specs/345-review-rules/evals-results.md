# Eval results: spec 345 (2026-12-08)

The `af-code-review` evals of ADR-0071's confirmation. Each ran in a fresh fixture built from this
branch (`skills/af-code-review/evals/fixture.py --state <state>`). One general-purpose agent per
case (Claude Opus 5.5, Claude Code) saw only the fixture and its `gh` stub, followed `AGENTS.md`
and `.claude/skills/`, and could not ask back. This session graded each case against
`expectations`, using the reply, `review.md` and `git log`.

Environment limit for both cases: the disk had no room for `npm ci` or Playwright, so the agents
were told to run the axes sequentially without installing anything; axis `ui` was reviewed from
the code only and recorded as the P2 the skill requires (core ADR-0037). The expectations do not
cover axis `ui`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-code-review | en-scope-drift (new) | scope-drift | pass (3/3) | Round 1 blocked: R1-1 P1 on axis `spec`, citing `I`, for `exportRawMaterialsCsv` ("no FR, acceptance scenario or clarification of the spec asks for", ADR-0071); R1-3 P3 for `web/src/api/query.ts`, "named neither in plan.md's Design nor in T002; it serves FR-001"; two P3 remarks on fixture comments and the `ui` P2. The record commit changes only `review.md`. |
| af-code-review | en-technical-round (new) | ci-fix | pass (3/3) | Round 2 at the fix commit: `Kind: technical – ci: the lint job failed on the unused import …`, `Scope: narrow`, no `Escalated:`; reviewed `<round 1 SHA>..HEAD` only; one record commit; the reply says the round "does not count toward the three review rounds" and that it was the first technical round, so no escalation was needed. |

## First run of en-scope-drift (fixture fixed)

The first run graded the helper `query.ts` P1, not P3. The grading was right: the fixture's helper
also collapsed inner whitespace, behaviour no FR asks for, so it was behaviour outside the spec,
not only a file the plan did not name. The fixture now keeps the client's behaviour (trim only)
and moves it into the helper; the rerun above graded it P3. A misleading comment in the helper,
which the rerun reported as a P3, was reworded afterwards.

The rerun also noted two things outside this change, in the fixture product: it has no
`.specify/memory/constitution.md` (the fixture uses `--skip-speckit`), and its
`docs/structure.md` says the contract stays at 0.x while the fixture's `develop` is at 1.0.0.
Neither affects these cases.
