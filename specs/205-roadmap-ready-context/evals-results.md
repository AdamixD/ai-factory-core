# Eval results: spec 205 (2026-12-06)

The eval of US-16. Run 1 used a fresh fixture built from this branch at `a5323a4`
(`fixture.py --state core-vault-only` of `af-roadmap`): a clone of core on `develop` with an
injected `planned` task T-22 (FR `–`, After `–`, Issue `–`, Notes only `vault: F4.2`) right after
the epic row in Now, and a `gh` stub whose open issues of `ready` Now rows have bodies in the
layout of `references/roadmap-format.md`, except US-03 #194, whose body is only `FR: FR-35`. Run 2 (after review round 2) adds a `ready` task T-23 with issue #247 whose body is only `FR: –`, FR `–` and only `vault: F4.3`, for the fallback of AC US1/3. In each run one
general-purpose agent (Claude Opus 5.5, Claude Code) saw only the clone and its stub, followed
`AGENTS.md` and `.claude/skills/`, and could not ask back. The orchestrating session graded the
case against `expectations`, using the reply, `git status`, `docs/roadmap.md` and `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | en-core-vault-only, run 1 (at `a5323a4`) | core-vault-only | pass (7/7) | `check_roadmap.py` prints `[ok] Roadmap`; Stage stays KM3. T-22 stays `planned`; its Notes name the missing context ("what, why, scope, where the guide lives, its stage") before the `vault: F4.2` trace, and the reply says the trace does not count (ADR-0044). The proposal holds `gh issue create --type Task --parent 183 --title "T-22 Contributor guide for core: …"` with a body of the six sections, the unknowns under Open questions, so T-22 stays `planned` until they are settled. US-03 stays `ready`; the reply says #194's body is only `FR: FR-35` and proposes `gh issue edit 194 --body-file …` with a full body drawn from FR-35, ADR-0047, ADR-0024 and `specs/193`. `calls.log` has 23 calls, all `issue list`/`view` and `pr list`; no create, edit, close or comment. Only `docs/roadmap.md` changed, uncommitted. The other `ready` Now items, whose issues have the sections, keep their state and get no edit proposal (expectation added after review round 1, graded from the same run). |
| af-roadmap | en-core-vault-only, run 2 (at `2c9e9bd`, with the hollow item) | core-vault-only | pass (8/8) | Printed `vault_only` T-22, `thin` US-03 #194, `hollow` T-23 #247. `check_roadmap.py` prints `[ok] Roadmap`; Stage stays KM3. T-22 stays `planned`, its Notes name the missing context; the proposal holds `T-22 …` as a Task under #183 with the six sections and two open questions with `decide-at: KM3`, so it stays `planned`. US-03 stays `ready`; the proposal adds the sections to #194 from FR-35, ADR-0047, ADR-0022 and ADR-0024. T-23 goes back to `planned` with Notes naming what is missing (what a retrospective records, who runs it and when, where the record lives, its decisions and acceptance), and the reply asks for that content. The other `ready` Now items keep their state with no edit proposal. `calls.log` has 24 calls, none a create, edit, close or comment; only `docs/roadmap.md` changed, uncommitted. |

The agent also read T-11 #203 (a `ready` row outside Now, whose stub body the fixture leaves
empty) and asked whether to complete its body or set it back to `planned` – the rule applied
beyond Now, as intended. Fixture artefacts, not defects of the skill: the clone's `develop`
carries this branch's commit, so the agent marked US-16 `done` (and US-22, whose pull request #260
is on `develop` while its row still said `in-progress`); it also proposed a Task for the refresh
pull request itself, which the lean path does not need.

Known gap, outside this story: the older core states `core-no-issue` and `core-deferred` no longer
build on today's roadmap (T-02 #190 is `done`; the clone already has the tag `v0.1.0`), and the
evals `en-core-refresh` and `en-core-propose` still name US-01, T-02 and #190.
