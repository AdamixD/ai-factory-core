# Research: Every change since the latest release on Overview (#575)

Facts read on `develop` `ce556379`; the decisions of the spec's Clarifications are not repeated.

## R1. Where the count goes wrong

- Decision: count every commit of the integration branch that the latest tag does not contain
  (`since_total`), and append to `since` only while it is below the cap: `SINCE_LIMIT = 1000` with a
  tag, `SINCE_LIMIT_UNTAGGED = 100` without one.
- Rationale: `read_history` already walks every commit of `develop` (for `merged` and the spec
  pull requests), so counting costs nothing; the cut is the only change. 1,000 is the client-mode
  limit of the data table (`ClientTableProps.data`: "Up to 1,000 rows", UX-TABLE-05).
- Alternatives considered: no cap with a tag (rejected in grilling: unbounded document, UX-TABLE-05);
  `git rev-list --count <tag>..<ref>` for the total (a second git call for a number the loop already
  has, and it would disagree with the loop if `released` and the walk ever differed).

## R2. Where `release.since` is read

- Decision: only Overview changes; nothing else reads `release.since`.
- Rationale: `grep` over `dashboard/src` and `scripts/` finds one reader (`OverviewPage.tsx`).
  Delivery's release window (`delivery_window`) reads `release.latest` and the merges itself; the
  graph does not use `release`.

## R3. The table

- Decision: `DataTable` in client mode with `tableSearch({ filters: ["type"] })` in a new
  `features/overview/search.ts`, wired on `/` through `routeSearch` in `routes.tsx`. Columns:
  `subject` (`textColumn`, strong, not hideable, a wrapping cell), `type` (`textColumn` with
  `filterFn: "oneOf"`, a `Badge` cell), `pull_request` (a mono `ExternalLink` to
  `githubUrl(dashboard, "pull", n)`, "–" without one, not sortable), `date` (`dateColumn`). No
  default sort: the rows keep the document's order (newest merge first).
- Rationale: the same pattern as Work and the registers; `tableSearch` gives `q`, `page`, `size`,
  `sort` and the filter with validation and fallbacks (an unknown page, size or filter value falls
  back), so the edge cases of the spec need no code of their own.
- Alternatives considered: the short mode (`mode: "short"`) – only for at most 25 records of one
  parent record (UX-TABLE-02), and 59 rows exceed it; a new route – rejected in grilling.

## R4. A change without a type

- Decision: the row's `type` is the Conventional type, or the sentinel `-` for a change without one;
  the filter offers the present types sorted by name and then "No type" (`-`), and the badge shows
  "No type" for it.
- Rationale: the faceted filter matches a row's value against string option values held in the URL;
  `null` cannot be an option. The contract's `type` matches `[a-z]+` (`SUBJECT`), so `-` can never
  collide with a real type.
- Alternatives considered: an empty string (the URL state drops empty values less clearly and the
  facet count would read oddly); the word `none` (could collide with a type named `none`).

## R5. Numbers in the count line

- Decision: `since(n)` keeps its wording; new `sinceCut(shown, total)` ("Newest 1,000 of 1,234
  changes since") and `newestOf(shown, total)` ("Newest 100 of 140 changes"), numbers through
  `toLocaleString` like the existing `count` helpers of `en.ts` and `pl.ts`.
- Rationale: the dictionaries already format counts this way. A cut line appears only when the total
  is above the cap (100 or 1,000), and after "z" Polish takes the genitive plural for every such count
  ("Najnowsze 100 z 140 zmian"), so the total needs one form.

## R6. Visual baselines

- Decision: three new states compare the Release section as a region ("overview release paged", "overview release cut, filtered and searched" and "overview release without a tag"; review round 1, R1-1); the other Overview states end above the section, so their viewport baselines stay as they are. The images
  come from CI with `npm run e2e:accept -- <run id>` after the first push (`docs/runbooks/visual-baselines.md`);
  local runs on macOS skip the comparison and still run axe.
- Rationale: CI's amd64 container is the reference; this session does not push (the coordinator
  pushes), so the hand-over names the step.

## R7. The test document

- Decision: regenerate `src/test/dashboard.fixture.json` with `DASHBOARD_FIXTURE_UPDATE=1`; the only
  difference is `"since_total": 5`.
- Rationale: the fixture drift test fails otherwise; the edit is local and additive, so a parallel
  change to another part of the fixture merges or regenerates cleanly.
