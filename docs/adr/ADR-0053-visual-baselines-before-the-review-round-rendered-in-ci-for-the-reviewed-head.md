---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0053 Visual baselines before the review round, rendered in CI for the reviewed head

## Context and Problem Statement
Visual baselines are rendered only on Linux, in the Playwright container pinned by digest
(ADR-0037). Two ways produce them:
- CI renders them after a push, and `npm run e2e:accept -- <run id>` commits them;
- `npm run e2e:update` renders them locally with Docker.

`af-code-review` runs before either. Its `ui` axis judges `npm run e2e:shots` screenshots
rendered on the developer's machine (macOS), not the pixels the baselines then approve. A
commit after the last round that changes more than `review.md` needs a delta round
(ADR-0041), so every pull request with a new or changed screen gets one extra round, on
images only, after the review has passed.

Evidence:
- **Pilot:** AdamixD/ai-factory-formula-maker#12 (`specs/011-raw-material-catalogue/review.md`).
  - Round 4 at `4876afb` passed with no findings.
  - `2e3bd56` then added 88 baselines from CI.
  - Escalated round 5 found R5-1, a link styled as an outline button without its border (P2). The code had been there since round 1, and the new baselines would have locked it in.
- **Local container:** on 2026-12-04 a local `npm run e2e:update` on Apple silicon (amd64 emulated) ran its tests for 6.4 minutes (397 s in all). 10 of 78 tests timed out, so it rendered nothing. The same tests pass in CI and locally outside the container (the template smoke of core #142 on the same day).

When are the baselines rendered and approved relative to the review round, and where do
they come from?

## Decision Drivers
- The `ui` reviewer judges the pixels that are approved, not a local approximation.
- No extra review round only because baselines arrived after the review.
- A baseline never approves a defect unseen by a reviewer.
- Shared CI minutes (GitHub Actions shared with the pilot) and the maintainer's explicit
  approval before a push (AGENTS.md).

## Considered Options
1. Baselines current for the reviewed head before any round with the `ui` axis.
2. A short `ui`-only round when a commit after the last round changes only baselines.
3. A baselines-only commit needs no round, like a `review.md`-only commit.

## Decision Outcome
Chosen option: "1", because the reviewer then judges the approved pixels once, in the
round that reviews the change, and the extra round disappears without a new kind of round.

- **Gate.** A round with the `ui` axis (round 1 or a delta) runs only when the baselines
  are current for the reviewed head. That holds when a run of the job that compares them
  (product: `Web` of `react.yml`; core: `Template smoke`) was made on the reviewed head, or on
  a commit that differs from it only under `e2e/__screenshots__/`, and that run either
  passed or failed only on screenshots, with its `baselines` artefact accepted into the head.
  Without such a run, `af-code-review` stops at its screenshot step, as it stops when the
  application does not build.
- **Source: CI by default.** The agent asks the maintainer for a push of the work branch
  (never `develop` or `main`, no pull request). That one explicit yes covers the branch's
  later pushes for baselines in the same session; any other push still needs its own yes.
  The agent then starts the workflow on the branch (`gh workflow run <workflow> --ref
  <branch>`), takes the new or changed baselines with `npm run e2e:accept -- <run id>`,
  looks at them and commits them on the branch. No second run is needed before the review:
  the accepted run satisfies the gate.
- **Container only where it passes.** `npm run e2e:update` is used only where it renders
  the whole suite without failures, for example on Linux; on Apple silicon it is not the
  default.
- **What the reviewer sees.** The `ui` axis judges the current baselines
  (`e2e/__screenshots__/`, every checked state in light and dark mode) and the before and
  after images of the baselines the range changes. `npm run e2e:shots` stays as a tool and
  leaves the review.
- **Fixes.** A fix after a round that changes a screen brings refreshed baselines before
  the next delta round.
- **Requirements.** FR-24 and FR-25 are unchanged: the baselines are the screenshots of
  every checked state that FR-24 requires, and the round format of ADR-0041 stays.
  `scripts/ci/check_review_record.py` is unchanged.
- **Implementation:** core issue #144 covers the following changes:
  - `af-code-review` step 4 and the `ui` axis inputs;
  - the `af-pr` gate;
  - `docs/runbooks/visual-baselines.md` and `docs/tech.md`;
  - the evals of the `ui` axis, with fixtures that carry baselines rendered in CI and a `gh` stub that reports runs.

### Consequences
- Good: one review of the approved pixels; no images-only round; a defect in a new screen
  is seen before its baseline is accepted.
- Good: CI minutes stay about the same. Today the first pull request run fails on the missing baselines and a second run passes. Now one dispatched run comes before the review and the pull request run passes.
- Bad: a push of the work branch before the review, with the maintainer's yes once per
  branch and session.
- Bad: the review waits for a CI run (minutes) whenever a screen changes.
- Bad: until the implementation lands, the skills still follow ADR-0037's "screenshots
  first" with `e2e:shots`.

### Confirmation
- **Eval:** an `af-code-review` eval on a branch with a changed screen and no current baselines stops before the round and asks for the push.
- **Eval:** with current baselines, the eval gives the `ui` reviewer the baseline directory and the pairs.
- **Pilot:** the next pull request with a new screen ends its review without an images-only round.

## Pros and Cons of the Options

### 1. Baselines before the round
- Good: the reviewer judges the approved pixels; no extra round; no change to the record
  format or its check.
- Bad: a push and a CI run before the review; slower on Apple silicon without CI.

### 2. A short `ui`-only round
- Good: keeps today's order; a small round instead of a full one.
- Bad: a new kind of round in the record and in `check_review_record.py`. The defect the baselines lock in is still judged only after the full review has passed.

### 3. A baselines-only commit needs no round
- Good: no extra round, no extra CI.
- Bad: a baseline approves how a screen looks without a reviewer. The `ui` checklist rates an unexplained baseline change P1, and the pilot's R5-1 shows a real defect locked in this way.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Tak, akceptuję") after the decision merged
  as `proposed` in #145 (issue #134); acceptance recorded in issue #154.
- Core issue #134. Grilled with the maintainer on 2026-12-04:
  - option 1 alone;
  - baselines from CI by default, the container only where it passes;
  - the reviewer judges the baselines;
  - the push asked once per branch;
  - no change request;
  - the decision now, the implementation as its own issue.
- Supplements ADR-0037 (the "Screenshots first" step and the baselines' sources) and
  ADR-0041 (rounds); neither is rewritten.
- Related: FR-24, FR-25; ADR-0030, ADR-0037, ADR-0041.
