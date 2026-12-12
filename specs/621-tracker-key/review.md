# Review record: 621-tracker-key

## Round 1 – 2026-12-12 – `6dd5d57b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | dashboard/e2e/__screenshots__/delivery.spec.ts/delivery-without-jira-keys-light.png | AC US2/1 | The state "delivery without Jira keys" has only its dark baseline; with `updateSnapshots: "none"` the light run of "the Jira keys are missing (spec 621)" fails where baselines are compared. | fixed in `89c8ef45` |
| R1-2 | P1 | ui | dashboard/src/lib/owner-view.tsx:43 | FR-005, UX-TEXT-02 | The notice "Jira keys: <reason>" says what is missing but not what to do (start or wait for the next bot run, fix the profile, build without `--offline`); FR-005 asks for a reason a person can act on. | fixed in `89c8ef45` |
| R1-3 | P2 | standards | scripts/factory_dashboard.py:899 | FR-60, ADR-0116 | An unreadable profile with `external-tracker: jira` gives `tracker: null`, the same as no overlay, so the pages say nothing, while the status reports the profile's error. | fixed in `89c8ef45` |
| R1-4 | P2 | spec | docs/tech.md:1122 | II, FR-001 | The bullet describing the bot's JSON report lists its fields but not the new `tickets` of modes `project` and `full`. | fixed in `89c8ef45` |
| R1-5 | P2 | spec | dashboard/src/app/App.test.tsx:269 | tasks.md T014 | No app test shows that an available tracker with an empty map shows no notice; only the Python test covers the empty map. | fixed in `89c8ef45` |
| R1-6 | P2 | spec | specs/621-tracker-key/tasks.md | tasks.md T025 | T025 (the quickstart and the AGENTS.md checks) is not checked off. | fixed in `0318f757` |
| R1-7 | P2 | ui | dashboard/src/lib/text/pl.ts | UX-TEXT-01 | The reason is English text from the build, so the Polish page shows a mixed-language line ("Klucze Jira: the latest report …"); a reason code translated in the dictionaries would keep one language. | carried: R2-3 |
| R1-8 | P3 | standards | scripts/factory_dashboard.py:911 | – | With the overlay on, a build reads the bot's newest run and artifact twice (the status's read and this one with `tickets=True`). | carried: R2-8 |
| R1-9 | P3 | standards | dashboard/src/lib/view.tsx:53 | – | The muted look is made by a string `replace` on `INLINE_LINK_LOOK`, which silently stops matching if the constant changes; `face` repeats `text-muted-foreground`. | fixed in `89c8ef45` |
| R1-10 | P3 | standards | scripts/tests/test_factory_dashboard.py:1799 | – | `test_an_empty_map_is_available` runs the whole read twice to compare two fields. | fixed in `89c8ef45` |
| R1-11 | P3 | spec | specs/621-tracker-key/plan.md | – | plan.md does not name `src/test/tracker.ts` or `src/lib/view.tsx` (the `muted` prop); T010 names `tracker_sync.read_target` where the code uses `tracker_read.overlay`. | fixed in `89c8ef45` |
| R1-12 | P3 | ui | dashboard/src/lib/owner-view.tsx:21 | FR-006 | In the tables the key always wraps under the ID, making the rows two lines high. | carried: R2-6 |

Verdict: blocked

## Round 2 – 2026-12-12 – `0318f757`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/factory_dashboard.py:926 | AC US2/3, II | The offline reason became "offline; build without --offline to read them", while AC US2/3, the clarification and quickstart.md fix it as "offline". | fixed in `bfa92735` |
| R2-2 | P1 | spec | docs/tech.md:1734 | II, FR-005 | docs/tech.md and the contract say every reason ends with what brings the keys back, but the GitHub case ("GitHub cannot be read (…)") and the gh errors do not. | fixed in `bfa92735` |
| R2-3 | P2 | ui | dashboard/src/lib/text/pl.ts | UX-TEXT-01 | The reason is English text from the build, so the Polish page shows a mixed-language line ("Klucze Jira: the latest report …"). | carried: R3-1 |
| R2-4 | P3 | standards | scripts/factory_dashboard.py:897 | – | `unreadable_jira` reads and parses the profile again after `read_target` failed, and keeps an unreachable fallback reason. | carried: R3-2 |
| R2-5 | P3 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/delivery-without-jira-keys-light.png | – | The e2e scenarios set reasons the build no longer writes in that form, so the baselines do not show the longer notice. | carried: R3-3 |
| R2-6 | P3 | ui | dashboard/src/lib/owner-view.tsx:21 | FR-006 | In the tables the key always wraps under the ID, making the rows two lines high. | carried: R3-4 |
| R2-7 | P3 | spec | scripts/factory_dashboard.py:897 | tasks.md | The unavailable `tracker` of an unreadable Jira profile has no task in tasks.md. | fixed in `bfa92735` |
| R2-8 | P3 | standards | scripts/factory_dashboard.py:911 | – | With the overlay on, a build reads the bot's newest run and artifact twice (the status's read and this one with `tickets=True`). | carried: R3-5 |

Verdict: blocked

## Round 3 – 2026-12-12 – `bfa92735`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | ui | dashboard/src/lib/text/pl.ts | UX-TEXT-01 | The reason is English text from the build, so the Polish page shows a mixed-language line ("Klucze Jira: the latest report …"). | deferred: #675 |
| R3-2 | P3 | standards | scripts/factory_dashboard.py:897 | – | `unreadable_jira` reads and parses the profile again after `read_target` failed, and keeps an unreachable fallback reason. | deferred: #675 |
| R3-3 | P3 | ui | dashboard/e2e/__screenshots__/work.spec.ts/work-without-jira-keys-light.png | – | The Work e2e scenario sets a reason the build no longer writes in that form ("no report (the artifact has expired)" without the next-run hint), so its baselines do not show the longer notice. | deferred: #675 |
| R3-4 | P3 | ui | dashboard/src/lib/owner-view.tsx:21 | FR-006 | In the tables the key always wraps under the ID, making the rows two lines high. | deferred: #675 |
| R3-5 | P3 | standards | scripts/factory_dashboard.py:911 | – | With the overlay on, a build reads the bot's newest run and artifact twice (the status's read and this one with `tickets=True`). | deferred: #675 |
| R3-6 | P3 | spec | docs/tech.md:1734 | II | The reasons that stand alone omit the catch-all "the tracker-sync report could not be read: <error>" of `read_tracker`. | deferred: #675 |

Verdict: pass with remarks
