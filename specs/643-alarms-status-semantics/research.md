# Research: Alarms and status semantics (#643)

## R1 – Where the previous window is computed

- **Decision**: `scripts/factory_dashboard.py` computes it. `delivery_window` gains an optional `end` (and computes
  its start from `days` or a given `start`); `build_delivery` writes each window with a `previous` object that is
  `delivery_window` over `(start − seconds, start]`, without `id`, `release` and `cost`, or `null` when the window
  has no start. The new bounds are keyword-only parameters with defaults (`*, bounds=None`), so the existing
  positional calls – among them T-90's `test_short_window_bounds` (#672) – keep working unchanged.
- **Rationale**: ADR-0097 decided that the contract computes every window (option 2, the application computing
  windows, was rejected); one definition, tested once in Python. Reusing `delivery_window` keeps the definitions
  identical by construction. The window list (`WINDOWS`) and the selector are T-90's (#577): the previous window is
  derived per window, so the windows T-90 adds get one without a change here.
- **Alternatives considered**: computing the previous values in the page from `delivery.pull_requests` (only merges
  and lead time are possible there, and it repeats ADR-0097's rejected option); a separate `previous` array of
  windows (a second list to keep in step with T-90's ids).

## R2 – The previous window's bounds and the data behind it

- **Decision**: `(start − seconds, start]`, the same half-open rule as every window; `previous.seconds` equals the
  window's. Facts come from the whole history of the integration branch (`read_history` keeps every merge), so
  merges, types and review records reach back as far as needed; times from GitHub (opening of a pull request) exist
  only for the newest 300 pull requests (ADR-0097 point 2), so an older merge has no lead time and the median's `n`
  says so; bugs come from all issues (`ISSUES_ALL_LIMIT`).
- **Rationale**: the maintainer chose "the same length right before"; counts stay comparable.
- **Alternatives considered**: the previous release cycle for the release window (rejected in grilling).

## R3 – Which measures compare, and their direction

- **Decision**: a table in `dashboard/src/domain/delivery.ts`:

  | Measure | Value compared | Better |
  |---|---|---|
  | merges | `merges` | up |
  | releases | `releases` (not in the `release` window, whose tile shows the tag) | up |
  | lead time | `lead_time.median` | down |
  | change failure | `bugs / features` | down |
  | time to restore | `restore.median` | down |
  | first-round pass | `first_pass.passed / n` | up |
  | mean rounds | `rounds.total / n` | down |
  | P0/P1 per pull request | `(P0 + P1) / n`, shown as today's two values compared on their sum | down |

  `compare(current, previous, better)` returns `none` (with the reason: no previous window, unknown, no sample,
  unavailable) when either value is `null`, `same` when equal, else `better`/`worse` by the sign and the direction.
  No comparison for cost and deferred findings.
- **Rationale**: directions are a property of the measure's meaning, not data: the contract carries values (as
  today) and the page declares the direction once; the ADR records the table.
- **Alternatives considered**: directions in the contract (no reader needs them); comparing P0 and P1 separately (two
  arrows on one tile).

## R4 – Severity counts of a deferred-findings issue

- **Decision**: the open-issue list of the collector also reads `body` (`gh issue list … --json
  number,title,url,issueType,body`); for each issue whose title starts with `Deferred review findings of`, a new
  `finding_counts(body)` counts the table rows whose severity cell is exactly `P0`–`P3` (the table af-pr writes:
  `| ID | Severity | Axis | Location | Finding |`, located by its header's `Severity` column) and writes
  `findings: {P0, P1, P2, P3}` on the entry, or `null` when no row counts. Other issues (bugs) get no `findings`.
- **Rationale**: one list call already returns the issues; the body is the only place the severities live. A
  header-located column survives a reordered table.
- **Alternatives considered**: one `gh issue view` per deferred issue (a call per issue); counting `P0`… anywhere in
  the body (prose mentions would count).

## R5 – Contract compatibility

- **Decision**: schema stays 2. `dashboard.schema.json`: `window.previous` (required, `previousWindow` or `null`) and
  `issueRef.findings` (optional, the counts or `null`; `bugs` use the same `issueRef`). The TypeScript types mark
  both optional (`previous?`, `findings?`), and the page reads a missing one as `null`, as spec 565 did for review
  fields, so a snapshot written by an older collector still renders (without arrows and counts).
- **Rationale**: `dashboard.json` is written and read by the same release, but a Pages snapshot can lag a release.

## R6 – Catalogue parts

- **Decision**: by the catalogue procedure with the pinned CLI (`shadcn@4.23.1`, style `base-rhea`):
  - `progress` → `ui/progress.tsx` (Base UI `Progress`, dependency `cn` only; exports `ProgressTrack`,
    `ProgressIndicator`, so the dashboard composes a grey indicator with `bg-muted-foreground`).
  - `chart` → `ui/chart.tsx` (`ChartContainer`, `ChartTooltip`, `ChartLegend`, `ChartStyle`; dependency
    `recharts@3.8.0` as the CLI declares, registry dependency `card`); `react-is` is recharts' peer dependency and
    is pinned beside it (the version React 19.3.1 matches).
  - `sparkline` → `blocks/sparkline.tsx`, a core block on `chart`: `ChartContainer` with one `Line` of
    `var(--muted-foreground)`, no axes, grid, tooltip, legend, dots or animation (`isAnimationActive={false}`, so
    nothing moves, E8), `connectNulls={false}` for gaps, `aria-hidden` on the wrapper; props `data: (number |
    null)[]`, optional `className`; fewer than two values render nothing. Its Vitest test sits beside it.
  - `postprocess.py --check` runs on the new CLI files; a literal duration in them (the progress indicator's
    `transition-all`) gets a token mapping if the check reports one.
  - `registry.json`: three items; `stacks/react/template/package.json` and the dashboard's `package.json` pin
    `recharts` and `react-is` with regenerated lockfiles; the template's licence check reads the lockfile (recharts
    and its dependencies are MIT, ISC or BSD).
- **Rationale**: the maintainer chose the chart component for the long term; the design's `chart-1…5` tokens belong
  to it. Recharts animates by default: the sparkline turns it off, so the motion rules (E8, reduced motion) hold.
- **Alternatives considered**: a hand-drawn SVG sparkline (rejected by the maintainer for the long term).

## R7 – Breaking for products, and the sync step

- **Decision**: breaking (ADR-0074 point 1): product sync copies the catalogue files but does not add npm
  dependencies (`generator/factory/catalogue.py` only validates them), so a synced product fails `typecheck`
  without `recharts`. The title carries `!`; `docs/runbooks/product-sync.md` gets the step for the first sync to
  this release (add `recharts` and `react-is` at the pinned versions to `web/package.json`, `npm install`).
- **Alternatives considered**: sync adding dependencies (a generator change for its own item); the SVG block
  (rejected).

## R8 – Bundle and the Delivery route

- **Decision**: the Delivery page loads lazily (`lazyRouteComponent`, as the Graph page does), so recharts is not in
  the first chunk (the execution card draws no chart and stays eager); the motion budget (`check-bundle.mjs`) measures only the motion chunk and
  stays unchanged. The Content-Security-Policy already allows inline styles (`style-src 'unsafe-inline'`), which
  the chart's `<style>` element and recharts' style attributes need.
- **Rationale**: Overview is the landing view and needs only `progress`.

## R9 – Overview's blockers

- **Decision**: one list of rows, each `{tone, icon, label badge, text, link}`: gates (destructive, `clarification-due`
  warning; icons `OctagonAlertIcon` and `TriangleAlertIcon` from lucide), failing pull requests (one row each,
  `StatusBadge` "Failing" destructive), collisions (warning, link to Work), decisions (warning, links to Decisions,
  Changes and Requirements with `?status=proposed`). The badge is T-99's tinted `StatusBadge`; the icon is
  `aria-hidden` because the badge says the tone in words. The tone of a gate is decided in the domain
  (`gateTone(gate)`).
- **Rationale**: one shape for every alarm keeps the list scannable and testable.

## R10 – Registers

- **Decision**: the ID cell of a row whose status is `superseded` or `deprecated` gets `text-muted-foreground
  line-through` (links keep their underline on hover); tones come from `statusTone` (T-99). Findings gets a
  `severity` column: badges from `PriorityBadge` with the count after the label inside a wrapper
  (`P3 ×2`), sorted by the highest severity present; "–" without counts.
- **Rationale**: strike and mute say "retired" twice (shape and contrast), and the status column says it in words.

## R11 – Sparkline series

- **Decision**: `dailySeries(window, facts)` in `src/domain/delivery.ts`: the window's days as the 24-hour periods
  that end at its end (the end is the generation time, not midnight, so calendar days would cut the first and last
  day short); merges = count per day (0 on a day without one); lead time = median of that day's lead times
  (seconds, floor of the mean of the two middle values as ADR-0097), `null` on a day without a merge. The window's
  facts are `mergedIn(dashboard, window)`.
- **Rationale**: the same day axis for both lines; the median rule of ADR-0097.

## R12 – Graph

- **Decision**: no code change expected: with T-99 merged, `statusTone("planned")` is neutral and `SHADES` are grey;
  the graph e2e states are retaken and a unit test pins a planned node's tone to neutral.
