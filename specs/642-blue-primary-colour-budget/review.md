# Review record: 642-blue-primary-colour-budget

## Round 1 – 2026-12-11 – `b19f74ad`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/restored-view-light.png | FR-011 | The template baselines `tasks.spec.ts/restored-view-{light,dark}.png` were not retaken (the state times out under emulation), but the change alters them (blue primary button, "In review" as info), so the template e2e fails at HEAD. | carried: R2-1 |
| R1-2 | P1 | ui | stacks/react/template/src/features/activity/ActivityPage.tsx:18 | E10, AC US1/1 | The reference application gives the routine event "Assigned" the `warning` tone, so every "Assigned" row is now tinted although it is no exception. | fixed in `14d861d7` |
| R1-3 | P2 | standards | design/DESIGN.md:299 | FR-003, ADR-0113, ADR-0058 | The new E10 MUST ("the primary colour MUST NOT colour text or links") has no lasting check: no lint rule rejects `text-primary` (other than `text-primary-foreground`) in product code. | fixed in `14d861d7` |
| R1-4 | P2 | ui | stacks/react/template/src/features/tasks/labels.ts:12 | E10 | The template's task priorities use status tones: "High" is a destructive tint on many rows and "Medium" an info dot, so the tasks screen shows four hues besides grey. | fixed in `14d861d7` |
| R1-5 | P2 | ui | dashboard/src/features/graph/GraphCanvas.tsx:79 | AC US1/4 | The selected graph node's border is `--ring`, now the primary blue in light mode: a selected node looks like the legend's "In progress, ready or open", and selection differs between the modes. | fixed in `14d861d7` |
| R1-6 | P2 | ui | design/DESIGN.md:184 | DESIGN.md Colors | DESIGN.md and ADR-0113 name "a selected segment" as a primary fill, but the toggle group and tabs draw the selected segment in grey (`bg-muted`, `bg-background`). | fixed in `14d861d7` |
| R1-7 | P3 | spec | dashboard/src/domain/dashboard.test.ts:63 | AC US1/3 | The state-map test lacks `dropped`, `deferred`, `in-review` and `in progress`, which the scenario lists or the regex matches. | fixed in `14d861d7` |
| R1-8 | P3 | spec | docs/adr/README.md:86 | – | The ADR-0036 row lacks the space before `ADR-0113` in its last cell. | fixed in `14d861d7` |
| R1-9 | P3 | spec | docs/roadmap.md:116 | II | The `done` T-99 row still says the ADR "is allocated when the work starts" and breaking "is decided with ADR-0074"; it should name ADR-0113 and the breaking decision. | fixed in `14d861d7` |
| R1-10 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:252 | E10 | The showcase's status card shows two destructive styles side by side: `Badge variant="destructive"` (red label) and the tinted `StatusBadge` (text colour, border, dot). | carried: R2-3 |

Verdict: blocked

## Round 2 – 2026-12-11 – `09c9dd3c`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/restored-view-light.png | FR-011, ADR-0037 | Template baselines of `tasks.spec.ts` that show the changed tasks table are still stale: `restored-view-{light,dark}`, `filter-menu-open-dark`, `after-delete-{light,dark}` and `polish-table-{light,dark}` (their tests time out in the emulated container), so the template screenshot comparison fails at HEAD until they are retaken from CI. | carried: R3-1 |
| R2-2 | P3 | spec | stacks/react/template/eslint.config.js:149 | plan.md, tasks.md | The round-1 fixes change files that plan.md and tasks.md do not name: the lint rule and its test, `ActivityPage.tsx`, `GraphCanvas.tsx`. | fixed in `bb4b4a40` |
| R2-3 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:252 | E10 | The showcase's status card still shows two destructive styles side by side (`Badge variant="destructive"` and the tinted `StatusBadge`). | carried: R3-3 |

Verdict: blocked

## Round 3 – 2026-12-11 – `34f57db6`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | stacks/react/template/e2e/__screenshots__/tasks.spec.ts/polish-table-light.png | FR-011, ADR-0037, T030 | CI's images replaced five stale `tasks.spec.ts` baselines, but `polish-table-{light,dark}.png` still show "Medium" with the blue info dot (CI's comparison passed within its threshold, so the artefact did not carry them); T030 is marked done. | fixed in `81a8d644` |
| R3-2 | P3 | spec | dashboard/eslint.config.js:149 | plan.md, tasks.md | The delta copies the E10 lint rule into `dashboard/eslint.config.js`, which neither plan.md nor tasks.md names. | carried: R4-1 |
| R3-3 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:252 | E10 | The showcase's status card still shows two destructive styles side by side (`Badge variant="destructive"` and the tinted `StatusBadge`). | carried: R4-2 |

Verdict: blocked

## Round 4 – 2026-12-11 – `81a8d644`

Escalated: Zgoda na rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | spec | dashboard/eslint.config.js:149 | plan.md, tasks.md | The dashboard copy of the E10 lint rule is not named in plan.md or tasks.md. | deferred: #666 |
| R4-2 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:252 | E10 | The showcase's status card shows two destructive styles side by side (`Badge variant="destructive"` and the tinted `StatusBadge`). | deferred: #666 |

Verdict: pass with remarks
