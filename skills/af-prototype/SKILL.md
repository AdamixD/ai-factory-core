---
name: af-prototype
description: "Build prototype user stories in web/ on mocks (stage P1) and record the product owner's acceptance of the prototype (stage P2) in docs/ux/acceptance/. Use when planning or implementing a prototype user story, or when the prototype is ready to show or be accepted."
metadata:
  author: ai-factory-core
  scope: "provides:ui"
---

# af-prototype

The prototype is the product owner's first look at the product: a web app in
`web/` that runs on mocks (MSW) and shows the Now user stories of
`docs/roadmap.md` (core FR-15, core ADR-0025). Its acceptance is **evidence** for the data
model and the contract (stage P3): it names the commit shown and the source
versions it was built from (core ADR-0023).

Pick the **mode** from the request:
- **build** (stage P1): planning or implementing a prototype user story;
- **acceptance** (stage P2): showing the prototype and recording the outcome.

## Build

A prototype user story goes the feature path like any other (`af-grilling`, then
the Spec Kit steps); this skill shapes its plan and its implementation.

1. **Confirm the story is next.** It is a `ready` or `in-progress` Now item of
   `docs/roadmap.md` and the Stage is P1. Otherwise stop and name the
   `af-roadmap` step that makes it ready. Done when the story's ID, FR and
   `after:` are known.
2. **Plan by layers** with the checklist in
   [references/build.md](references/build.md): domain schema, invariant vectors
   and their registry entries, mock handler, API client, feature, app
   composition, tests, walkthrough line. Done when the plan names a file for every
   layer the story touches and a vector file for every business rule it
   implements (core FR-29).
3. **Implement and check** in `web/`: `npm run lint`, `npm run typecheck`,
   `npm test` (it runs the vectors), `npm run e2e`; at the product root
   `python3 scripts/ci/check_vectors.py`. Done when all five pass and the story's
   e2e test ends each state with `checkState` (the axe scan and the screenshot).
4. **Close the loop.** After the story's pull request merges, run `af-roadmap`:
   it marks the story `done` and makes the next ones `ready`. Done when the
   roadmap shows the story `done`.

## Acceptance

1. **Check the gate.** The Stage is P2 and the current epic's acceptance task
   (`T-<nn>`) is in Now: `af-roadmap` moved the plan there when every prototype
   story was `done`, and the stories are in Done (core ADR-0040). At P1 with
   every Now story `done`, run `af-roadmap` first; at P1 otherwise, only when the
   maintainer names the stories to show. Done when the stories to show are listed.
2. **Prepare.** Pick the version: the next free N for which no tag
   `prototype-vN` exists (`git tag --list 'prototype-v*'`); a tag is never moved.
   Record the commit to show: `git fetch` then `git rev-parse origin/develop`, and
   run the app at that commit (`npm ci && npm run dev` in `web/`). For each story,
   the FR it covers and, through the register's Source column, the sources those
   FR cite; for each source, its `current` version in `docs/sources/README.md`.
   Done when every story has its FR and every cited source a version.
3. **Walk through** with the product owner, story by story, in their language,
   using the walkthrough lines; record for each story `accepted`, `changes` (what
   exactly) or `rejected` (why), and every decision the product owner makes. Done
   when every story has an outcome.
4. **Write** `docs/ux/acceptance/prototype-vN.md` in the format of
   [references/acceptance-record.md](references/acceptance-record.md), then run
   `python3 scripts/ci/check_sources.py`. Done when it passes.
5. **Tag** the commit shown (the recorded SHA, not your current HEAD) locally:
   `git tag -a prototype-vN <sha> -m "Prototype vN shown to the product owner on <date>"`.
   Push the tag only after the maintainer says yes. Done when the tag exists.
6. **Hand over.** Each `changes` or `rejected` outcome and each decision that
   changes a requirement becomes a change request: record it with the
   `af-requirements` skill (row in `docs/requirements/changes.md`, status
   `proposed`) and cite its `CR-NNN` in the record's "Changes requested". An
   outcome that only asks the prototype to meet an existing FR is a fix. Then tell
   the maintainer to run `af-roadmap` to pass the P2 gate (or to plan the changes
   as prototype vN+1). The record and the change requests go in one `docs/` pull
   request (lean path) for the issue of the roadmap's acceptance task (`T-<nn>`,
   core ADR-0040); without one, `af-roadmap` proposes it. Done when every
   change requested has a `CR-NNN` with a row and
   `python3 scripts/ci/check_doc_ids.py` passes.
