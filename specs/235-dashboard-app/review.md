# Review record: 235-dashboard-app

## Round 1 – 2026-12-06 – `c053a6f`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/lib/view.tsx:57 | UX-NAV-02, UX-STATE-03 | The loading and load-error states replace the whole page: no page header (h1) and the same table-like skeleton on every view. | fixed in cafe4f0 |
| R1-2 | P0 | ui | dashboard/src/api/dashboard.ts:16 | UX-TEXT-02 | The load error shows "dashboard.json could not be read: dashboard.json: HTTP 404": an HTTP code, the file named twice, no next step; the stale and schema errors pass the raw reason through. | fixed in cafe4f0 |
| R1-3 | P0 | ui | dashboard/src/features/registers/RegisterPages.tsx:167 | UX-TEXT-01 | The ADR date column shows raw ISO dates instead of a locale date column. | fixed in cafe4f0 |
| R1-4 | P0 | ui | dashboard/src/features/registers/RegisterPages.tsx:43 | UX-TABLE-01 | Linked ID cells lose the monospace face (registers and the Work table's PR number), so codes appear in two faces in one row. | fixed in cafe4f0 |
| R1-5 | P1 | spec | specs/235-dashboard-app/tasks.md:10 | SC-001, SC-003 | T006 is done but no baseline is committed; `Dashboard app` runs with `AF_BASELINES=1` and fails on missing snapshots. | fixed in f7b4b87 |
| R1-6 | P1 | ui | dashboard/src/app/routes.tsx:72 | ADR-0036 | The app shell's account shows a made-up person ("Local, live", the HEAD as e-mail) with an empty menu, repeating the mode. | fixed in cafe4f0 |
| R1-7 | P1 | ui | dashboard/e2e/overview.spec.ts:31 | FR-003 | No test reaches the stale state (a refresh failed after a load) or the loading state, and neither is checked by `checkState`. | fixed in cafe4f0 |
| R1-8 | P2 | standards | scripts/factory_dashboard.py:662 | FR-004 | The local server does not check `Host`: a page that rebinds its DNS name to 127.0.0.1 can read `dashboard.json` (branch state, GitHub data read with the user's `gh`). | fixed in 263d925 |
| R1-9 | P2 | standards | scripts/factory_dashboard.py:667 | – | The 500 path puts the exception into the status line (latin-1, newlines) and the overridden `log_message` silences it; untested. | fixed in 263d925 |
| R1-10 | P2 | standards | dashboard/eslint.config.js:254 | – | The template tooling copied into `dashboard/` has no guard against drifting from `stacks/react/template`, and its comments name rule tests that do not run for the dashboard. | fixed in 263d925 |
| R1-11 | P2 | spec | docs/tech.md:700 | II | The usage line of `factory_dashboard.py` still shows `--json` or `--output` as required. | carried: R2-1 |
| R1-12 | P2 | spec | docs/structure.md:26 | II, FR-007 | The `.github/` tree does not list `workflows/dashboard.yml`. | fixed in 808b312 |
| R1-13 | P2 | spec | dashboard/e2e/registers.spec.ts:21 | AC US4/1 | Status filters, links and status labels of the registers are untested. | fixed in cafe4f0 |
| R1-14 | P2 | spec | dashboard/e2e/work.spec.ts:14 | AC US3/1 | The CI-state filter's URL is not asserted. | fixed in cafe4f0 |
| R1-15 | P2 | spec | dashboard/src/app/App.test.tsx:101 | AC US5/1 | The review round of My branch (round, covers HEAD, blocking) is never rendered in a test. | fixed in cafe4f0 |
| R1-16 | P2 | spec | .github/workflows/dashboard.yml:152 | AC US6/2, FR-005 | No test holds the publication rules (Pages only on push or dispatch, only when not private, never on a pull request event, no `pull_request_target` or `workflow_run`). | fixed in 263d925 |
| R1-17 | P2 | ui | dashboard/src/app/Header.tsx:21 | web-interface-guidelines | The freshness text is a live region that changes every 5 s, so screen readers announce it every 5 s. | fixed in cafe4f0 |
| R1-18 | P2 | ui | dashboard/src/app/routes.tsx:44 | – | Until the document loads or when it fails, the shell says "CI snapshot" and hides My branch even locally. | fixed in cafe4f0 |
| R1-19 | P2 | ui | dashboard/src/app/routes.tsx:52 | – | The "2" badge on Work in progress counts collisions without saying so. | fixed in cafe4f0 |
| R1-20 | P2 | ui | dashboard/src/features/branch/BranchPage.tsx:33 | ui-patterns | Without a work branch the next steps and gates sit below the empty state without a heading. | fixed in cafe4f0 |
| R1-21 | P2 | ui | dashboard/src/lib/text/en.ts:123 | spec Edge Cases | "Run \`factory dashboard\`…" shows the backticks literally (also pl.ts). | fixed in cafe4f0 |
| R1-22 | P3 | standards | scripts/factory_dashboard.py:681 | – | `/dashboard.json` gets two `Cache-Control` headers. | fixed in 263d925 |
| R1-23 | P3 | standards | .github/workflows/dashboard.yml:39 | – | Both checkouts keep `persist-credentials: true` although no job pushes. | fixed in 263d925 |
| R1-24 | P3 | spec | specs/235-dashboard-app/plan.md:72 | – | The plan says twelve states; the specs check seventeen. | carried: R2-4 |
| R1-25 | P3 | spec | docs/roadmap.md:37 | I | US-14 done is not covered by a task. | fixed in 808b312 |
| R1-26 | P3 | ui | dashboard/src/features/overview/OverviewPage.tsx:59 | ui-patterns | Locally the next step appears twice (branch card and What comes next). | fixed in cafe4f0 |
| R1-27 | P3 | ui | dashboard/src/features/overview/OverviewPage.tsx:149 | – | The collisions link does not look like a link and sits off the list's edge. | fixed in cafe4f0 |
| R1-28 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:150 | – | A union collision gets the same warning triangle as a conflict; pull request numbers in collision titles are not links. | fixed in cafe4f0 |
| R1-29 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:116 | – | Collisions is a page section, the pull requests a bare heading: two section layouts on one page. | fixed in cafe4f0 |
| R1-30 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:51 | – | "pass with remarks (2)" gives the round as a bare number. | fixed in cafe4f0 |
| R1-31 | P3 | ui | dashboard/src/features/registers/RegisterPages.tsx:124 | – | Every requirement and CR row links to the same register file; the CR issue is plain text. | fixed in cafe4f0 |
| R1-32 | P3 | ui | dashboard/src/features/registers/RegisterPages.tsx:232 | – | The Deferred findings status column is always "open". | fixed in cafe4f0 |
| R1-33 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:60 | E5 | Board columns (`rounded-lg`) hold cards with a larger radius; the epic line above the board has no label. | fixed in cafe4f0 |
| R1-34 | P3 | ui | dashboard/src/lib/text/pl.ts:50 | UX-TEXT-02 | The Polish texts use anglicisms ("itemów", "checki", "gotowe itemy"). | carried: R2-7 |

Verdict: blocked

## Round 2 – 2026-12-06 – `86801b7`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | docs/tech.md:700 | II | The usage line still writes `(--json \| --output <file>)` as a required group while the text says both may be left out. | fixed in 1e6367b |
| R2-2 | P2 | spec | docs/tech.md:747 | II | The dashboard section does not describe the server's host check (403) nor that `scripts/tests/test_dashboard_tooling.py` holds the copied tooling equal to the template and the Pages rules. | fixed in 1e6367b |
| R2-3 | P2 | standards | stacks/react/catalogue/blocks/app-shell.tsx:302 | stacks/react/catalogue/README.md | The block's new branch (no `account`, no footer) has no Vitest test next to the block. | fixed in 06f1aba |
| R2-4 | P3 | spec | specs/235-dashboard-app/plan.md:72 | – | The plan says seventeen states; the specs check twenty. | carried: R3-3 |
| R2-5 | P3 | standards | scripts/factory_dashboard.py:688 | – | The alias `/./dashboard.json` still gets both `no-store` and `no-cache`. | fixed in 6702ab6 |
| R2-6 | P3 | standards | dashboard/src/lib/text/en.ts:57 | – | The text key `overview.nextNow` is used nowhere. | fixed in 6702ab6 |
| R2-7 | P3 | ui | dashboard/src/lib/text/pl.ts:122 | UX-TEXT-02 | `findingsDescription` still says "do późniejszego itemu". | fixed in 6702ab6 |
| R2-8 | P3 | ui | dashboard/src/features/overview/OverviewPage.tsx:23 | – | While loading or after a failed load the description reads "Where Dashboard stands…". | fixed in 6702ab6 |
| R2-9 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:64 | ui-patterns | Work in progress loads with a bare table shape although collisions come first, and no end-to-end state shows the board or table loading shapes. | fixed in a85cae8 |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `1e6367b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P0 | ui | dashboard/src/lib/view.tsx:58 | UX-STATE-03 | The `alerts-table` loading shape has two `role="status"` regions (its wrapper and the catalogue's `LoadingState`), so the loading of Work in progress can be announced twice; the end-to-end test hides it with `.first()`. | fixed in 65d7837 |
| R3-2 | P1 | ui | dashboard/e2e/__screenshots__/work.spec.ts/failing-pull-requests-dark.png | ADR-0037 | The baseline changed although nothing touches that screen: the main panel moved 2 px left after the filter popup closed, so the capture is not stable. | fixed in 65d7837 |
| R3-3 | P3 | spec | specs/235-dashboard-app/plan.md:72 | – | The plan says twenty states; the specs now check twenty-three. | open |
| R3-4 | P3 | standards | scripts/factory_dashboard.py:688 | – | No test covers the single cache header of the alias `/./dashboard.json`. | open |

Verdict: blocked

## Round 4 – 2026-12-06 – `65d7837`

Escalated: Pozwól na rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P1 | ui | dashboard/src/lib/view.tsx:67 | ADR-0036, UX-STATE-03 | The `alerts-table` loading shape rebuilds the rows of the catalogue's `LoadingState` from `Skeleton` instead of using the block; keep the block as the shape's only status region. | fixed in da5b0bc |

Verdict: blocked

## Round 5 – 2026-12-06 – `da5b0bc`

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 6 – 2026-12-06 – `8904e94`

Escalated: Tak, runda 6 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 7 – 2026-12-06 – `743e68c`

Escalated: Wyrażam zgodę ale czy nie lepiej kontynuować w nowej sesji bo ta już jest bardzo droga, oczywiście jeśli uważasz że to dobry pomysł

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R7-1 | P2 | standards | dashboard/src/test/fixture.ts:4 | plan.md step 8 | The fixture's requirement IDs were renamed after it was built, while its source (the synthetic repository of `scripts/tests/test_factory_dashboard.py`) still uses FR-01, FR-02 and NFR-01; rebuilding it would bring back IDs core deprecates. | deferred: #249 |

Verdict: pass with remarks

