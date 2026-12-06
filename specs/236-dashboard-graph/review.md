# Review record: 236-dashboard-graph

## Round 1 – 2026-12-06 – `804c563`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/graph/GraphCanvas.tsx:77 | E10, UX-TABLE-04, FR-007 | The status of every node but the selected one is shown only by the border colour: the legend lists types only and the list of shown nodes leaves the status out. | fixed in `c02322e` |
| R1-2 | P0 | ui | dashboard/src/features/graph/GraphPage.tsx:79 | UX-ACT-01, AC US4/4 | The only button of the trace-start state reads "Neighbourhood", a noun instead of a verb saying what happens. | fixed in `c02322e` |
| R1-3 | P1 | spec | dashboard/src/app/Graph.test.tsx:122 | AC US4/3, VI | No page or end-to-end test selects the collapsed "N files" node and checks that its files are listed in the details panel. | fixed in `c02322e` |
| R1-4 | P1 | spec | dashboard/src/app/Graph.test.tsx:72 | AC US1/3 | Two steps are tested only from a URL with `depth=2`; no test uses the depth switch and checks that the URL keeps `depth=2`. | fixed in `c02322e` |
| R1-5 | P1 | spec | dashboard/src/app/Graph.test.tsx:81 | AC US1/4 | No test asserts that selecting a node from the list, the canvas or the search names it in the URL. | fixed in `c02322e` |
| R1-6 | P1 | ui | dashboard/src/features/graph/GraphCanvas.tsx:152 | AC US4/1, FR-006 | In the trace, fitting five layers 220 px apart shrinks nodes to about 10 px and labels to about 5 px while most of the canvas stays empty. | carried: R2-2 |
| R1-7 | P1 | ui | dashboard/e2e/graph.spec.ts:30 | AC US2/5, AC US4/3, AC US4/4, UX-STATE-01 | The states "filters hide N neighbours", the collapsed files node with its details, the trace-start state and the empty graph have no end-to-end test ending in `checkState`. | fixed in `c02322e` |
| R1-8 | P2 | spec | dashboard/src/features/graph/GraphPage.tsx:53 | FR-002 | The selected file group lives in component state, not in the URL, so a reload or a shared link loses it. | fixed in `c02322e` |
| R1-9 | P2 | standards | dashboard/src/features/graph/GraphPage.tsx:53 | – | The group is cleared only on a node selection, so changing the view, depth or filters keeps showing an old group's files in the details panel. | fixed in `c02322e` |
| R1-10 | P2 | standards | dashboard/src/features/graph/GraphCanvas.tsx:48 | – | `RETIRED` repeats the hidden-status rule of graph.ts:18 with `dropped` added, so a dropped node is drawn retired but never hidden; keep one rule. | fixed in `c02322e` |
| R1-11 | P2 | standards | dashboard/src/features/graph/Legend.tsx:18 | – | The legend copies the canvas's type-to-token map by hand, so the two can drift. | fixed in `c02322e` |
| R1-12 | P2 | ui | dashboard/src/features/graph/GraphCanvas.tsx:90 | E4, E3 | Labels scale with the fit zoom (up to 3×), so in the neighbourhood they are about 22 px bold, out of scale with the page's text. | fixed in `c02322e` |
| R1-13 | P2 | ui | dashboard/src/features/graph/GraphPage.tsx:131 | web-interface-guidelines | The search results dropdown does not close on Escape or an outside click and arrow keys do not move through it. | fixed in `c02322e` |
| R1-14 | P3 | standards | dashboard/src/features/graph/graph.ts:192 | – | A large pull request whose files all stay as nodes of their own still gets an empty "0" group node. | fixed in `c02322e` |
| R1-15 | P3 | standards | dashboard/src/features/graph/graph.test.ts:175 | – | `expect(ALL.types).toHaveLength(8)` is a tautology, and line 18 copies `HORIZONS` instead of importing it. | fixed in `c02322e` |
| R1-16 | P3 | standards | dashboard/src/features/plan/search.ts:3 | – | `HORIZONS` is re-exported only for compatibility; callers should import it from `@/domain/dashboard`. | fixed in `c02322e` |
| R1-17 | P3 | ui | dashboard/src/features/graph/GraphPage.tsx:69 | UX-STATE-05 | In the not-found state the whole filter toolbar stays above the message although only the search applies there. | fixed in `c02322e` |
| R1-18 | P3 | ui | dashboard/src/features/graph/Legend.tsx:41 | UX-TEXT-03 | Headings skip a level: h1 is followed by h3 (the legend, the details groups) before the h2 "Shown nodes". | fixed in `c02322e` |

Verdict: blocked

## Round 2 – 2026-12-06 – `c02322e`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | dashboard/src/features/graph/search.ts:18 | FR-002 | The URL gains `files`, but FR-002 says nothing else lives in the URL and plan decision 2 lists the old parameters. | fixed in `dc34154` |
| R2-2 | P1 | ui | dashboard/src/features/graph/GraphCanvas.tsx:17 | E3, E4, AC US4/1 | In the trace the zoom is held at 0.75, so 11 px labels render at about 8 px, below the smallest type size (12 px), and cannot be read. | fixed in `70974e8` |
| R2-3 | P3 | ui | dashboard/src/lib/text/en.ts:190 | UX-TEXT | "Rejected" is in two status-legend entries (red border and dashed border), so the legend does not say which mark means rejected. | fixed in `70974e8` |

Verdict: blocked

## Round 3 – 2026-12-06 – `70974e8`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | ui | dashboard/e2e/__screenshots__/graph.spec.ts/graph-trace-light.png | E3, AC US4/1 | In the container-rendered trace baselines the 16 px label "004-edit-formulas" loses half of its last glyph (label width measured short, no ellipsis); the host rendering shows it whole. | deferred: #259 |

Verdict: pass with remarks

## Round 4 – 2026-12-06 – `c455cea`

Escalated: Tak, rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | standards | dashboard/src/features/graph/GraphCanvas.tsx:169 | VI | `drawDirectly()` replaces private internals of the pinned Cytoscape 3.35.0 (it fails safe), but nothing detects an upgrade that renames them, so the baselines would quietly turn flaky again. | deferred: #259 |
| R4-2 | P3 | standards | dashboard/src/features/graph/GraphCanvas.tsx:210 | – | No guard or timeout when `document.fonts` is missing or never resolves: the canvas would stay empty. | deferred: #259 |
| R4-3 | P3 | standards | dashboard/src/features/graph/GraphCanvas.tsx:166 | – | Drawing without texture caches is called free for small graphs, but depth 2 reaches about 200 nodes and no measurement is recorded. | deferred: #259 |

Verdict: pass with remarks
