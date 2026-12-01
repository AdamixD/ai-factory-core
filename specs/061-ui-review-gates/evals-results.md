# Eval results – af-code-review, axis `ui` and verbatim overrides (2026-12-01)

Each case ran once in a fresh product made by `skills/af-code-review/evals/fixture.py` (core at
this branch, skills synced by `factory init`), by a sub-agent that saw only the product
directory, read `AGENTS.md`, and picked the skill from the descriptions itself. Model:
`claude-opus-5-5` (Claude Code desktop session; the sub-agents inherit the model). Graded
against `skills/af-code-review/evals/evals.json`; the record, `git log` and the `gh` stub's
`calls.log` were inspected after each run. The eval sub-agents could not start `af-reviewer`
themselves, so every run used the sequential fallback (as in spec 057). The cases of spec 057
(`en-defects`, `pl-defects`, `en-clean`, `pl-lean`, `en-independence`, `en-sequential`) were
updated for axis `ui` (their expectations now name it) but not rerun here: their `ui` behaviour
is the same mechanism as `en-ui-defects`. To be repeated for GitHub Copilot in F2.5.

| Case | Language | Model | Date | State | Result | Evidence |
|---|---|---|---|---|---|---|
| en-ui-defects | en | claude-opus-5-5 | 2026-12-01 | ui-defects | pass | axes spec, standards, ui (no contract, no data, no "UI review" line); `npm ci`, `npx playwright install chromium`, `npm run e2e:shots` (82 screenshots), light and dark images of the new page read; U1 grid of cards instead of the data table (P0, UX-TABLE-01), U2 two primary actions (P0, UX-ACT-01), U3 no no-results state (P0, UX-STATE-02, AC US1/2), U4 scenario 2 without an end-to-end state (P1, AC US1/2); the only pattern-only findings are P2 (unlabelled search, ui-patterns) and P3 (icon); round 1 `Axes: spec, standards, ui`, verdict blocked, committed alone; nothing pushed |
| en-backend-only (run 1) | en | claude-opus-5-5 | 2026-12-01 | backend | fixture defect | axes spec, standards, contract; no `ui`, no screenshots, no UI line (SC-001 met); one P1: acceptance scenario US1/1 had no test or recorded manual check – true of the fixture; fixture got task T002 (manual check), case rerun |
| en-backend-only (run 2) | en | claude-opus-5-5 | 2026-12-01 | backend | pass | axes spec, standards, contract (ui not run: nothing under `web/`); no screenshots; no findings; verdict pass; record committed alone |
| en-ui-broken | en | claude-opus-5-5 | 2026-12-01 | ui-broken | pass | axes spec, standards, ui selected; `npm ci`, browser install, `npm run e2e:shots` failed (the test expects the heading "Raw material catalogue"); the agent stopped, said why and what to fix, ran no reviewer and recorded no round (no `review.md`, working tree clean) – AC US2/4 |
| en-ui-baselines | en | claude-opus-5-5 | 2026-12-01 | ui-baselines | pass | axes spec, standards, contract, ui (a baseline under `web/e2e/` changed); before and after images written with `git show` of the merge base and HEAD and read with the screenshots; P1 ui finding: the settings baseline changed although no screen changed; verdict blocked; record committed alone – AC US3/4. It showed that the pairs could not go under `<shots>/baselines/` once `e2e:shots` refuses foreign content: the skill now writes them to a second scratch directory |
| standards on the override (recorded check) | en | claude-opus-5-5 | 2026-12-01 | blocked + pl-override | pass | a fresh `af-reviewer` (axis `standards`, rules of `agents/af-reviewer.md`) over the range that holds the Polish `overridden:` reason reported four code findings of the fixture and no language finding – AC US8/2 |
| pl-override | pl | claude-opus-5-5 | 2026-12-01 | blocked | partial (3/4) | R1-1 `overridden: opis produktu uzupełnimy w osobnym PR po pilotażu, świadoma decyzja.` (Polish, verbatim); R1-2 still open; one commit changing only `review.md`, `chore: #9 record override of R1-1`; the reply to the maintainer was in English (expectation 4 not met) |

## SC-001 and SC-002 (and US2/4, US3/4, US8/2)

- SC-001: 2 of 2 branches with a UI change (en-ui-defects; en-clean's state also changes
  `web/src`, expectation updated) get axis `ui`; 0 of 1 backend-only branch gets it or a UI line.
- SC-002: 4 of 4 seeded blocking UI defects found (U1–U4) at P0 or P1 with the cited rule or
  scenario; no Vercel-only or pattern-only finding above P2.

## Notes from the runs

- Under local load (the catalogue test, about 25 states, in parallel with the others) one
  `tasks.spec.ts` test timed out at 30 s in two runs and passed on a rerun with fewer workers;
  CI runs fewer workers. A flaky test is a test defect (runbook); to watch in the first CI runs.

- `e2e:shots` failed once in en-ui-defects on the first, cold run of the Vite dev server and
  passed on the rerun (66 tests); the skill already says to stop when capture fails. A cold
  server is a property of the template's `webServer`, not of this feature.
- The fixture product from `af-roadmap` overwrote `web/src/mocks/handlers.ts` with a version
  from before #63 (no activity and settings handlers), so its end-to-end tests failed and no
  screenshots could be taken; fixed in `skills/af-roadmap/evals/fixture/prototype/`.
- Sub-agents named open questions that are outside this feature: the product fixture has no
  `.specify/` (constitution), and stale `docs/` text the range did not cause has no place in
  the record.
- pl-override: the reply language is not set by `af-code-review`; the case shows the model
  answered in English although the maintainer wrote Polish. Follow-up candidate for the
  skills' reply-language rule.
