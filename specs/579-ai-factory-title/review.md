# Review record: 579-ai-factory-title

## Round 1 – 2026-12-11 – `b184cc38`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | dashboard/e2e/shell.spec.ts:31 | AC US2/5, SC-002, SC-003, ADR-0037 | The 375×812 state with a 60-character name is reached on 11 pages, but no test of it ends with `checkState`: the narrow layout (the wrapped repository line, the phone header bar) gets no axe scan, no screenshot and no `ui` review, only box and scroll-width numbers; US2/3 and US2/4 reach a visible state only in unit tests. | fixed in `ebcdaa39` |
| R1-2 | P1 | ui | dashboard/e2e/__screenshots__/ | FR-24, ADR-0037 | Every screen differs from its committed baseline (the sidebar header, the new repository line, the header bar without "Updated …"), but the range changes no baseline; T016 is open, so CI's visual comparison fails on this range. | fixed in `98a48e0f` |
| R1-3 | P2 | spec | dashboard/src/app/Shell.test.tsx:97 | AC US2/2 | No test shows that the local line's "Updated <time>" changes with a refresh that brings a new document. | fixed in `ebcdaa39` |
| R1-4 | P2 | spec | dashboard/src/app/Shell.test.tsx:180 | AC US3/2 | The title "<page> · AI Factory" before the document loads is not tested, only the one without a name. | fixed in `ebcdaa39` |
| R1-5 | P3 | spec | dashboard/src/features/overview/OverviewPage.tsx:43 | plan.md, tasks.md T009, T013 | The `wrap-anywhere` wrapper of Overview's description and the adjusted tests in `App.test.tsx` and `e2e/overview.spec.ts` are named in neither the plan nor the tasks. | fixed in `98a48e0f` |
| R1-6 | P3 | standards | dashboard/e2e/shell.spec.ts:26 | axis-standards (no tautologies) | The test "the name is 60 characters long" asserts only the file's own constant. | fixed in `ebcdaa39` |
| R1-7 | P3 | standards | dashboard/src/lib/view.tsx:87 | axis-standards (maintainability) | `RepositoryLine` is exported though only `PageHeading` uses it; a second entry point invites a page with the line but not the header, or the reverse. | fixed in `ebcdaa39` |
| R1-8 | P3 | standards | docs/tech.md:1680 | axis-standards (maintainability) | The new sentences are one line of about 700 characters in a paragraph wrapped at about 100. | fixed in `efda4124` |
| R1-9 | P3 | ui | dashboard/src/lib/view.tsx:116 | – | When the line wraps, the next row starts with "·"; wrapped metadata rows usually keep the separator at the end of the previous row or hide it at the start of a row. | fixed in `ebcdaa39` |
| R1-10 | P3 | ui | dashboard/src/lib/view.tsx:72 | – | The line says "Updated 10:00:00 AM" (seconds) while the panel source labels under it say "local, 10:00 AM". | carried: R2-1 |

Verdict: blocked

## Round 2 – 2026-12-11 – `98a48e0f`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | ui | dashboard/src/lib/view.tsx:72 | – | The line still says "Updated 9:00:00 AM" (seconds) next to panel labels "local, 9:00 AM"; the delta only adds a comment explaining the seconds. | carried: R3-1 |
| R2-2 | P3 | spec | specs/579-ai-factory-title/tasks.md:105 | tasks.md T016, plan.md | T016 is done in the container but its text, the dependency note (tasks.md:116), plan.md:99 and quickstart.md:30–32 still describe only the CI route and not the two new `shell.spec.ts` baselines. | fixed in `0419bcc1` |
| R2-3 | P3 | standards | dashboard/src/lib/view.tsx:41 | axis-standards (maintainability) | `INLINE_LINK_LOOK` repeats the class string of `LINK_LOOK` and `ExternalLink`, three copies of the link look; the inline anchor also repeats `ExternalLink`'s `target`/`rel`. | fixed in `0419bcc1` |
| R2-4 | P3 | standards | dashboard/e2e/shell.spec.ts:50 | axis-standards (unclear names) | The test title says "without an address, a branch or a commit", but the test removes only the address and the branch and asserts the commit is shown. | fixed in `0419bcc1` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `0419bcc1`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | ui | dashboard/src/lib/view.tsx:72 | – | The line still says "Updated 10:00:00 AM" (seconds) next to panel labels "local, 10:00 AM"; only an explanatory comment was added. | carried: R4-1 |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `642f15e3`

Kind: technical – ci: the four `overview-github-cut` baselines that #610 added on develop were rendered with the old shell and fail the visual comparison

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | ui | dashboard/src/lib/view.tsx:72 | – | The line still says "Updated 9:00:00 AM" (seconds) next to panel labels "local, 9:00 AM"; the seconds are kept for AC US2/2 (the time moves on with each 5 s refresh), and the panel labels are unchanged by FR-011. | deferred: #611 |

Verdict: pass with remarks

## Round 5 – 2026-12-11 – `69fc0942`

Kind: technical – ci: CI run 48772025968 failed three emulated baselines (the version 1 execution card, light, off by a 5 px scroll; the failing pull requests, light and dark, off by a 2 px sidebar shift), and CI's native images are taken

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
