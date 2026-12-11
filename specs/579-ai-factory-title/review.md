# Review record: 579-ai-factory-title

## Round 1 – 2026-12-11 – `b184cc38`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | dashboard/e2e/shell.spec.ts:31 | AC US2/5, SC-002, SC-003, ADR-0037 | The 375×812 state with a 60-character name is reached on 11 pages, but no test of it ends with `checkState`: the narrow layout (the wrapped repository line, the phone header bar) gets no axe scan, no screenshot and no `ui` review, only box and scroll-width numbers; US2/3 and US2/4 reach a visible state only in unit tests. | open |
| R1-2 | P1 | ui | dashboard/e2e/__screenshots__/ | FR-24, ADR-0037 | Every screen differs from its committed baseline (the sidebar header, the new repository line, the header bar without "Updated …"), but the range changes no baseline; T016 is open, so CI's visual comparison fails on this range. | open |
| R1-3 | P2 | spec | dashboard/src/app/Shell.test.tsx:97 | AC US2/2 | No test shows that the local line's "Updated <time>" changes with a refresh that brings a new document. | open |
| R1-4 | P2 | spec | dashboard/src/app/Shell.test.tsx:180 | AC US3/2 | The title "<page> · AI Factory" before the document loads is not tested, only the one without a name. | open |
| R1-5 | P3 | spec | dashboard/src/features/overview/OverviewPage.tsx:43 | plan.md, tasks.md T009, T013 | The `wrap-anywhere` wrapper of Overview's description and the adjusted tests in `App.test.tsx` and `e2e/overview.spec.ts` are named in neither the plan nor the tasks. | open |
| R1-6 | P3 | standards | dashboard/e2e/shell.spec.ts:26 | axis-standards (no tautologies) | The test "the name is 60 characters long" asserts only the file's own constant. | open |
| R1-7 | P3 | standards | dashboard/src/lib/view.tsx:87 | axis-standards (maintainability) | `RepositoryLine` is exported though only `PageHeading` uses it; a second entry point invites a page with the line but not the header, or the reverse. | open |
| R1-8 | P3 | standards | docs/tech.md:1680 | axis-standards (maintainability) | The new sentences are one line of about 700 characters in a paragraph wrapped at about 100. | open |
| R1-9 | P3 | ui | dashboard/src/lib/view.tsx:116 | – | When the line wraps, the next row starts with "·"; wrapped metadata rows usually keep the separator at the end of the previous row or hide it at the start of a row. | open |
| R1-10 | P3 | ui | dashboard/src/lib/view.tsx:72 | – | The line says "Updated 10:00:00 AM" (seconds) while the panel source labels under it say "local, 10:00 AM". | open |

Verdict: blocked
