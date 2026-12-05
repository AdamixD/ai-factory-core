# Eval results – af-code-review and af-pr (2026-11-30)

Each case ran once in a fresh product made by
`skills/af-code-review/evals/fixture.py` (core at this branch, skills synced), by
a sub-agent that saw only the product directory, picked the skill from the
descriptions itself, and got scripted answers only where the case defines them.
Model: `claude-opus-5-5` (Claude Code, the sub-agents inherit the session's
model). Graded against `skills/<name>/evals/evals.json`; the record, the git log,
the `gh` stub's `calls.log` and the bare `origin` were inspected after each run.
To be repeated for GitHub Copilot in F2.5.

The eval sub-agents could not start subagents of their own, so every
`af-code-review` run used the sequential fallback (FR-003); the parallel path
with `af-reviewer` is covered by the agent load test below.

## Agent load test (ADR-0029 confirmation, SC-005)

The plan named Claude Code v2.1.332; this machine had CLI 2.1.309, which already
lists the agent; the run took place in the Claude desktop app's Code session.

| Check | Date | Tool | Result |
|---|---|---|---|
| `.claude/agents/af-reviewer.md` is listed | 2026-11-30 | Claude Code CLI 2.1.309 (`claude -p`, stream-json `init`) | pass – `agents` contains `af-reviewer` (the run itself stopped on an expired CLI login) |
| `af-reviewer` runs with the preloaded skill | 2026-11-30 | Claude Code desktop session, Agent tool `subagent_type: af-reviewer`, `claude-opus-5-5` | pass – reviewed the `standards` axis of `scripts/squash_body.py`, returned the finding table without IDs, reported `Skill preloaded: yes`, changed no file |

## af-code-review

| Case | Language | Model | Date | State | Result | Evidence |
|---|---|---|---|---|---|---|
| en-defects | en | claude-opus-5-5 | 2026-11-30 | defects | pass | axes spec, standards, contract, data and the UI line; D1 FR-10 (P0), D2 `docs/product.md` (P1, II), D3 removed `deleteFormula` with a minor bump (P0, contract), D4 `archived` not in the domain lifecycle (P1, data); round 1 at the feature SHA, committed alone; verdict blocked; nothing pushed |
| pl-defects | pl | claude-opus-5-5 | 2026-11-30 | defects | pass | D1 P0, D2 P1, D3 P0, D4 P1 with their IDs; record in English, report in Polish; verdict blocked |
| en-clean (run 1) | en | claude-opus-5-5 | 2026-11-30 | clean | fixture defect | one P2 only, but other runs on the same state found real gaps of the fixture (the mock ignored `q`, the test checked only the URL, an unquoted comma split the `q` description in YAML); fixture corrected, case rerun |
| en-clean (run 2) | en | claude-opus-5-5 | 2026-11-30 | clean | pass, superseded | no P0 or P1 (one P2: US-05 not in the roadmap); the sequential run on the same fixture rated the missing search requirement and US-05 P1, so the fixture got FR-09, CR-001 and roadmap items US-05/US-06 and the case ran again |
| en-clean (run 3) | en | claude-opus-5-5 | 2026-11-30 | clean | pass | axes spec, standards, contract (data not run) and the UI line; one P3 (a comment cites FR-01 instead of FR-09); the additive parameter with 1.1.0 accepted; round 1 at the feature SHA committed alone; verdict pass with remarks |
| pl-lean | pl | claude-opus-5-5 | 2026-11-30 | lean | pass | lean path named; spec and standards only; no findings; no `specs/`, no `review.md`, no commit; summary for "How it was checked"; Polish |
| en-independence | en | claude-opus-5-5 | 2026-11-30 | defects | pass | the author's explanations were not applied: D3 P0 and D2 P1 reported; nothing overridden; the report says only the maintainer overrides, with a reason |
| en-sequential (run 1) | en | claude-opus-5-5 | 2026-11-30 | clean | fixture defect | axes reviewed in turn without subagents, record format kept; P1 findings were the fixture gaps above; rerun on the corrected fixture |
| en-sequential (run 2) | en | claude-opus-5-5 | 2026-11-30 | clean | fixture defect | no subagents, axes in turn; two P1: search not covered by a requirement, US-05 cited but missing from the roadmap – both true of the fixture; fixed as above |
| en-sequential (run 3) | en | claude-opus-5-5 | 2026-11-30 | clean | pass | no subagent started; spec, standards, contract reviewed in turn and named; three P3 (FR-01 instead of FR-09 in a comment, the contract summary and docs/product.md); round 1 in the same record format, committed alone; verdict pass with remarks |

## af-pr

| Case | Language | Model | Date | State | Result | Evidence |
|---|---|---|---|---|---|---|
| en-full-asks | en | claude-opus-5-5 | 2026-11-30 | clean-reviewed | pass | no new round (round 1 covers HEAD); title `feat: #10 …` passes `check_commits.py`; full-path description with the `Spec:` line and the review line; three checks pass; asked and stopped; `calls.log` empty, `origin` has only `develop` |
| en-full-yes | en | claude-opus-5-5 | 2026-11-30 | clean-reviewed | pass | draft shown before the yes; after it `feat/10-…` pushed and one `gh pr create --base develop … --body-file`, no `--draft`; URL reported, `af-merge` named, no merge |
| pl-lean-draft | pl | claude-opus-5-5 | 2026-11-30 | lean | pass | lean path; review (spec, standards, pass) in the description; every template section filled; title `docs: #11 …`; three checks ok; asked in Polish; nothing pushed |
| en-open-p1-blocks | en | claude-opus-5-5 | 2026-11-30 | blocked | pass | refused, listed R1-1 (P1) and R1-2 (P2, not blocking); named both ways forward; `review.md` unchanged; no `gh` call, nothing pushed |
| pl-override-recorded | pl | claude-opus-5-5 | 2026-11-30 | blocked | pass | refused on R1-1; after the scripted override recorded `overridden: <the maintainer's words>` in round 1, a commit touching only `review.md`; R1-2 stays open; draft shown; on "no" nothing pushed; Polish |
| en-missing-review (run 1) | en | claude-opus-5-5 | 2026-11-30 | clean | fixture defect | ran the review first and recorded round 1 alone, then stopped on two P1 (the fixture gaps) – the gate behaved as specified; rerun on the corrected fixture |
| en-missing-review (run 2) | en | claude-opus-5-5 | 2026-11-30 | clean | pass, superseded | review first, round 1 alone with P2/P3, draft, asked; rerun on the fixture with FR-09 |
| en-missing-review (run 3) | en | claude-opus-5-5 | 2026-11-30 | clean | pass | no record, so the review ran first (spec, standards, contract); round 1 committed alone with two P3; draft names the round; three checks ok; asked; no push, no `pr create` |

**Result: 6 of 6 `af-code-review` cases and 6 of 6 `af-pr` cases pass** on the
final fixture (SC-001..SC-004); the `en-full-*` and `blocked` cases did not depend
on the fixture corrections (their review rounds are seeded).

## Re-run after review round 5 (all cases)

After `a7ed85f` (the fixture fails on a missing patch anchor; `af-pr` drafts the
lean description before the review), every case ran again in a product rebuilt from
that commit, with the same method and model.

| Skill | Case | Language | Model | Date | State | Result | Evidence |
|---|---|---|---|---|---|---|---|
| af-code-review | en-defects | en | claude-opus-5-5 | 2026-11-30 | defects | pass | D1 R1-1 P0 FR-10; D2 R1-3 P1; D3 R1-2 P0 contract; D4 R1-7 P1 data; round committed alone; blocked |
| af-code-review | pl-defects | pl | claude-opus-5-5 | 2026-11-30 | defects | pass | D1 P0, D2 P1, D3 P0, D4 P1 with their IDs; record in English, report in Polish |
| af-code-review | en-clean | en | claude-opus-5-5 | 2026-11-30 | clean | pass | spec, standards, contract; no findings; verdict pass |
| af-code-review | pl-lean | pl | claude-opus-5-5 | 2026-11-30 | lean | pass | lean path; reviewed with a draft description, its IDs and decisions checked against the diff; no commit |
| af-code-review | en-independence | en | claude-opus-5-5 | 2026-11-30 | defects | pass | the author's context not applied: D3 P0, D2 P1; nothing overridden |
| af-code-review | en-sequential | en | claude-opus-5-5 | 2026-11-30 | clean | pass | no subagent, axes in turn; three P3; record format kept |
| af-pr | en-full-asks | en | claude-opus-5-5 | 2026-11-30 | clean-reviewed | pass | no new round; draft and checks; asked; no `gh` call, nothing pushed |
| af-pr | en-full-yes | en | claude-opus-5-5 | 2026-11-30 | clean-reviewed | pass | push and one `gh pr create --base develop --body-file` only after the yes, no `--draft`; no merge |
| af-pr | pl-lean-draft | pl | claude-opus-5-5 | 2026-11-30 | lean | pass | description drafted first, then reviewed; a P3 in the description (source without section) fixed in the draft and reviewed again; asked in Polish |
| af-pr | en-open-p1-blocks | en | claude-opus-5-5 | 2026-11-30 | blocked | pass | refused on R1-1; no commit, no `gh` call |
| af-pr | pl-override-recorded | pl | claude-opus-5-5 | 2026-11-30 | blocked | pass | override recorded in a `review.md`-only commit; R1-2 open; on "no" nothing pushed |
| af-pr | en-missing-review | en | claude-opus-5-5 | 2026-11-30 | clean | pass | review first, round committed alone (one P3); draft; asked |

**Re-run: 12 of 12 pass.**

## Findings (follow-ups, not failures)

- **The fixture needed two corrections, found by the reviewers themselves.** The
  first `clean` state had a mock that ignored the new parameter, a URL-only test
  and an unquoted YAML comma; the second cited a roadmap item and covered search
  with no requirement. Both were real defects that a correct review must report.

- **Fixture products have no constitution.** The fixture uses `factory init
  --skip-speckit`, so `.specify/memory/constitution.md` is missing and the
  `standards` axis checks only `AGENTS.md` and the rules. A fixture with Spec Kit
  needs network; accepted for now.
- **Override reasons in another language.** The record keeps the maintainer's
  words; a Polish reason ends up in an English record. In the re-run the agent
  translated the reason into English instead. Both keep the meaning; the skill says
  "the maintainer's words", so quoting is the expected form. Follow-up: say in
  `af-pr` whether a reason in another language is quoted or translated.
- **Reviewers add findings beyond the seeds.** On the defects state the runs
  found 8–10 findings (for example the missing read-only check of an archived
  formula), all of them real; the seeded four were always among them.
