# Research: "AI Factory" in the sidebar header, the repository line (#579)

## R1 Where the line lives

- **Decision**: a `PageHeading` in `dashboard/src/lib/view.tsx` takes the catalogue `PageHeader`'s
  props (title, description, actions) and renders the `PageHeader` followed by a `RepositoryLine`,
  both in one column with a small gap; the eight page files use it instead of `PageHeader`.
- **Rationale**: one place for every page (FR-003), no catalogue change (the catalogue reaches
  products unchanged, ADR-0036), and the `PageContainer`'s 24 px gap would push a sibling line too
  far from its header. `src/lib/view.tsx` already holds the pieces every view shares and the feature
  pages import it.
- **Alternatives considered**: the line in `PageHeader`'s `description` (a `<p>` cannot hold the
  line's structure and the description is the page's own sentence); the line in the shell above the
  outlet (it would sit above the page's h1, not under the header); a catalogue change to
  `PageHeader` (out of scope, changes every product).

## R2 The header bar's freshness text

- **Decision**: `Freshness` leaves `src/app/Header.tsx` and the shell's actions; its text logic
  (snapshot: "Generated <date time>" in the locale's medium date and short time; local: "Updated
  <time>" of the last load, with seconds) moves into `RepositoryLine` unchanged.
- **Rationale**: grilling Q3; the same fact shown once; the line also shows it below 640 px where
  the bar hid it.
- **Alternatives considered**: keep both (rejected in grilling).

## R3 Missing values

- **Decision**: the line is built from up to three segments joined by " · ": the name (a link when
  the address is known), the revision (`<branch> @ <commit>`, or the one of them that is known), the
  freshness (always present once the document is loaded). A segment without a value is left out
  with its separator.
- **Rationale**: grilling Q2 ("a segment whose value is missing is left out"); a lone branch or
  commit still says something true; the freshness exists whenever the document does.

## R4 Long names

- **Decision**: the line is a wrapping flex row (`flex flex-wrap`, a gap per segment) and the name
  carries `wrap-anywhere` (`overflow-wrap: anywhere`, Tailwind 4.3), which, unlike `break-words`,
  also lowers the element's minimum content width, so a 60-character name without spaces breaks
  inside the inline-flex link instead of widening the page.
- **Rationale**: FR-006; the lint forbids arbitrary values, and `wrap-anywhere` is a theme class.
- **Alternatives considered**: `truncate` (rejected: the maintainer forbade truncation);
  `break-all` (breaks every word, also the short ones).

## R5 Loading and failure

- **Decision**: while there is no document and no error, `RepositoryLine` renders a `Skeleton` one
  text line high (aria-hidden; the page body's loading state is the one status region,
  UX-STATE-03); with an error and no document it renders nothing; with a document it renders the
  line (also during a failed refresh, the stale notice explains).
- **Rationale**: grilling Q8; no layout shift when the document arrives.

## R6 Document title and sidebar

- **Decision**: `t.app.name` becomes "AI Factory" in `en.ts` and `pl.ts`; the shell's `context.name`
  is always `t.app.name`; `appName` is `AI Factory · <last path segment of repository.name>` or
  `AI Factory` without a name, so the catalogue's title reads `<page> · AI Factory · <repo>`.
- **Rationale**: grilling Q6 and Q7; UX-NAV-02's `<page> · <application>` holds, the application
  part naming the repository.

## R7 Tests

- **Decision**: a new `src/app/Shell.test.tsx` (Vitest) covers the sidebar header (both modes, both
  languages, before load), the line's content and link, the missing segments, the skeleton and the
  failure, the removed bar text and the title; a new `e2e/shell.spec.ts` opens every routed page at
  375×812 with a 60-character name and asserts the name is shown whole and the document does not
  scroll sideways; after review finding R1-1 it also checks one phone state (Overview) and one line
  without an address or a branch (a region) with `checkState`, so axe and the `ui` review see the
  narrow layout and the left-out parts. Every existing baseline
  is retaken from CI with `npm run e2e:accept -- <run id>` after a sample of each page is checked in
  the diff.
- **Rationale**: grilling Q5; the protected `e2e/state.ts` takes screenshots only at the configured
  1280×1080 viewport.
