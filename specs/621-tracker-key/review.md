# Review record: 621-tracker-key

## Round 1 – 2026-12-12 – `6dd5d57b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | dashboard/e2e/__screenshots__/delivery.spec.ts/delivery-without-jira-keys-light.png | AC US2/1 | The state "delivery without Jira keys" has only its dark baseline; with `updateSnapshots: "none"` the light run of "the Jira keys are missing (spec 621)" fails where baselines are compared. | open |
| R1-2 | P1 | ui | dashboard/src/lib/owner-view.tsx:43 | FR-005, UX-TEXT-02 | The notice "Jira keys: <reason>" says what is missing but not what to do (start or wait for the next bot run, fix the profile, build without `--offline`); FR-005 asks for a reason a person can act on. | open |
| R1-3 | P2 | standards | scripts/factory_dashboard.py:899 | FR-60, ADR-0116 | An unreadable profile with `external-tracker: jira` gives `tracker: null`, the same as no overlay, so the pages say nothing, while the status reports the profile's error. | open |
| R1-4 | P2 | spec | docs/tech.md:1122 | II, FR-001 | The bullet describing the bot's JSON report lists its fields but not the new `tickets` of modes `project` and `full`. | open |
| R1-5 | P2 | spec | dashboard/src/app/App.test.tsx:269 | tasks.md T014 | No app test shows that an available tracker with an empty map shows no notice; only the Python test covers the empty map. | open |
| R1-6 | P2 | spec | specs/621-tracker-key/tasks.md | tasks.md T025 | T025 (the quickstart and the AGENTS.md checks) is not checked off. | open |
| R1-7 | P2 | ui | dashboard/src/lib/text/pl.ts | UX-TEXT-01 | The reason is English text from the build, so the Polish page shows a mixed-language line ("Klucze Jira: the latest report …"); a reason code translated in the dictionaries would keep one language. | open |
| R1-8 | P3 | standards | scripts/factory_dashboard.py:911 | – | With the overlay on, a build reads the bot's newest run and artifact twice (the status's read and this one with `tickets=True`). | open |
| R1-9 | P3 | standards | dashboard/src/lib/view.tsx:53 | – | The muted look is made by a string `replace` on `INLINE_LINK_LOOK`, which silently stops matching if the constant changes; `face` repeats `text-muted-foreground`. | open |
| R1-10 | P3 | standards | scripts/tests/test_factory_dashboard.py:1799 | – | `test_an_empty_map_is_available` runs the whole read twice to compare two fields. | open |
| R1-11 | P3 | spec | specs/621-tracker-key/plan.md | – | plan.md does not name `src/test/tracker.ts` or `src/lib/view.tsx` (the `muted` prop); T010 names `tracker_sync.read_target` where the code uses `tracker_read.overlay`. | open |
| R1-12 | P3 | ui | dashboard/src/lib/owner-view.tsx:21 | FR-006 | In the tables the key always wraps under the ID, making the rows two lines high. | open |

Verdict: blocked
