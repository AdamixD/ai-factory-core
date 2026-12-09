# Implementation Plan: Live open pull requests on the published dashboard

**Branch**: `feat/436-live-dashboard` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/436-live-dashboard/spec.md`

## Summary

A live layer in the dashboard application reads the open pull requests of a public repository
from the anonymous GitHub REST API and overlays the snapshot's `github.pull_requests` (and hides
the snapshot's collisions with pull requests that are no longer open) through
`src/api/provider.tsx`. The layer is a `LiveSource` interface with one implementation
(`GitHubPublicSource`); its output is a document in the snapshot's shape plus a per-part
provenance, so the views stay unaware of the source. Every panel shows a source label with a
"Refresh" button where the live source applies. A Content-Security-Policy `<meta>` is added to
the built page. No change to `scripts/factory_dashboard.py`, the workflow triggers or the
permissions.

## Technical Context

**Language/Version**: TypeScript 5 (strict) in `dashboard/`, React 19, Node 26 for the tooling

**Primary Dependencies**: existing only – the UI catalogue (`@/components/ui`, `@/components/blocks`),
Vite, Vitest, Playwright with axe, Ajv (tests). No new dependency.

**Storage**: in memory for the page's life: the `ETag` per URL with its body, and the final CI
state per head SHA

**Testing**: Vitest (domain rule, merge, source with a fake `fetch`, provider, views, and
`dashboard/parity.rules.test.ts`, which compares the rule's constants and the branch rule with the
Python sources), Playwright
end-to-end on the built application with a stubbed `api.github.com`, visual baselines from the
pinned container (`npm run e2e:update`)

**Target Platform**: evergreen browsers; GitHub Pages and the local `factory dashboard` server

**Project Type**: web application (the core dashboard, ADR-0062)

**Performance Goals**: one refresh = 1 request for the list + 2 per open pull request whose CI is
not final (check runs, commit statuses; more pages only above 100 entries); a refresh with every
CI final costs 1 request (SC-002)

**Constraints**: the anonymous limit of 60 requests an hour per address, 304 included (measured);
`GET /rate_limit` and the CORS preflight do not count (measured 2026-12-09: 56 before and after);
Pages sets no HTTP headers (the policy is a `<meta>`); the catalogue, `e2e/state.ts`,
`playwright.config.ts` and the template's tooling are not edited (ADR-0036, spec 061)

**Scale/Scope**: up to 100 open pull requests (the snapshot's `PR_LIMIT`), nine pages

## Constitution Check

- I. Spec-driven: issue #436, branch `feat/436-live-dashboard`, spec, plan, tasks – pass.
- II. `docs/` living state: `docs/tech.md` (dashboard section), `docs/structure.md`,
  `docs/GLOSSARY.md` (source label), ADR-0084, FR-54 and the roadmap row in the same pull request – pass.
- III. Stable identifiers: US-41, ADR-0084, FR-54 reserved by the coordinator – pass.
- IV. No fork of Spec Kit: untouched – pass.
- V. One source, two agents: no generated file changes – pass.
- VI. Guardrails are checks: lint, typecheck, Vitest, the end-to-end tests (a CSP violation and a
  request to the network fail them) – pass.
- VII. Decisions recorded: ADR-0084 `proposed`, FR-54 `proposed` – pass.
- VIII. English: repository text in English; the Polish dictionary keeps its language – pass.

Re-check after design: unchanged – pass.

## Research (Phase 0)

1. **Rate limit and conditional requests.** Decision: send `If-None-Match` with the stored `ETag`
   and reuse the stored body on 304; read `GET /rate_limit` (free) before a refresh; reuse the
   final CI state of a head SHA. Rationale: an anonymous 304 counts (measured), so only the reuse
   of final states and the manual refresh save budget; `ETag` still saves transfer and keeps the
   code ready for a token-backed source, where a 304 is free. Alternative: the browser's HTTP
   cache (`cache: "no-cache"`) – rejected: the page cannot tell what it cost and tests cannot see it.
   `If-None-Match` causes a CORS preflight, allowed by GitHub (`Access-Control-Allow-Headers`),
   cached 86400 s and free.
2. **CI rule.** Decision: `checksOf(checkRuns, statuses)` in `src/domain/dashboard.ts`, the mirror
   of `checks()` in `scripts/factory_status.py`: a check run gives (status, conclusion), a commit
   status gives (`COMPLETED`, state), both upper-cased; any conclusion in FAILED → failure; all
   `COMPLETED` with a conclusion in PASSED → success; none → none; else pending. FAILED and PASSED
   are the Python tuples. Check runs: `GET /repos/{o}/{r}/commits/{sha}/check-runs?filter=latest&per_page=100`
   paged by `page` until `total_count`; statuses: `GET /repos/{o}/{r}/commits/{sha}/status?per_page=100`
   (the combined status: the latest per context) paged likewise. A state is final when every run
   is `completed` and no status is `pending`, and it is not `none` (CI may not have started).
   Required checks stay a later option in ADR-0084.
3. **Item from the branch.** Decision: the regular expression of `BRANCH` in
   `scripts/ci/process_rules.py` (type, issue, slug of kebab-case words or dotted versions) in the
   domain; the item is the snapshot's item whose `issue` is that number, as `items_by_issue` of the
   snapshot script.
4. **Content-Security-Policy.** Decision: a Vite plugin with `apply: "build"` inserts the
   `<meta http-equiv="Content-Security-Policy">` of FR-012 as the first element of `<head>`; the dev
   server stays without it (HMR). A `<meta>` policy cannot carry `frame-ancestors`; recorded in
   ADR-0084. An end-to-end test visits every page in both modes and fails on a console message of a
   violation.
5. **Where the button and labels live.** Decision: a `PanelSource` view in `src/lib/view.tsx` that
   takes the parts a panel shows and renders the distinct sources of those parts and, when the
   live source covers one of them, the "Refresh" button (catalogue `Button`, `variant="outline"`,
   `size="sm"`). No catalogue change.

## Design (Phase 1)

### Data model

- `Part` = `"document"` | `"pull-requests"`: the pieces a source can provide. The snapshot or
  local document provides `document` and, until a live read succeeds, `pull-requests`.
- `Source` = `{ kind: "live" | "snapshot" | "local"; at: number; branch: string | null; head: string | null }`.
- `Provenance` = `{ parts: Record<Part, Source>; notInSnapshot: number[]; live: LiveState | null }`.
- `LiveState` = `{ parts: Part[]; refreshing: boolean; blocked: { reset: number } | null;
  failure: LiveFailure | null; refresh: () => void }` – null when no live source applies.
- `LiveFailure` = `{ kind: "limit" | "not-found" | "network" | "http" | "unreadable" | "page"; status: number | null; reset: number | null }`
  (`http`: another refusal; `unreadable`: an answer the page cannot read; `page`: a fault of the page itself).
- `Overlay` = `{ pullRequests: PullRequest[]; truncated: boolean; at: number }` – what a live
  source returns; `applyOverlay(base, overlay)` in `src/api/live.ts` gives the document:
  `github.pull_requests` from the overlay, each known number keeping the snapshot's `review`,
  `artefacts`, `files`, `spec`, `specs` and `path`, an unknown number getting `null`, `null`, `[]`,
  `null`, `[]`, `"full"`; `github.truncated` = base or overlay; `collisions` without those whose two
  pull requests are not both open in the overlay. The result validates against
  `dashboard.schema.json` (a Vitest with Ajv).

### Interfaces (`src/api/live.ts`)

```text
interface LiveSource {
  parts: Part[];                                   // what it overlays: ["pull-requests"]
  applies(base: Dashboard): boolean;               // snapshot mode, public, owner/name known
  budget(base: Dashboard): Promise<Budget>;        // { remaining, reset, needed }, no cost
  read(base: Dashboard): Promise<Overlay>;         // all or nothing; throws LiveError
}
class LiveError extends Error { failure: LiveFailure }
class GitHubPublicSource implements LiveSource    // fetch, ETag store, final CI per SHA
```

`DashboardProvider` takes `live?: LiveSource` (default `GitHubPublicSource`). After the first
document that the source applies to, it runs one refresh; later refreshes only from the button.
A refresh asks `budget` first: with `remaining < needed` it stops with `blocked` and a `limit`
failure, sends nothing more. A failed `read` keeps the previous overlay (or none). `useDashboard()`
keeps its shape (`data` is the overlaid document); a new `useProvenance()` gives the provenance.
`needed` = 1 + 2 × the open pull requests known so far (the last overlay, otherwise the snapshot)
whose head has no final CI state – an estimate; `read` checks again once the list names the heads
(the limit left, from the list's `X-RateLimit-*` headers, against 2 per head without a final state)
and reads no CI when it falls short. Pages beyond the first 100 check runs or statuses are not
counted ahead; every page is read (no cap).

### Views

- `PanelSource({ parts })`: "live, 18:52", "snapshot of `develop` @ `578f906`, 08:50" or
  "local, 09:00" (time `HH:MM` in the chosen locale), joined with " · " when the parts differ;
  the "Refresh" button when `live` covers a part, disabled while `refreshing` or `blocked`, with
  the reset time in the label when blocked.
- Panels: Overview – branch card, Stage, What blocks us (`document`, `pull-requests`), Next,
  Release; Plan – the board; Work – Collisions (`document`, plus the note that new collisions come
  with the next snapshot when the pull requests are live), Pull requests (`pull-requests`); My
  branch – each section; Graph – the graph; the four registers – the table.
- Work: review and artefacts of a number in `notInSnapshot` read "–, next snapshot".
- `GitHubNotice` also shows the live failure: the limit with its reset time, a repository that
  cannot be read (404), the network, or another HTTP status – each saying the snapshot is shown.
- Texts in `src/lib/text/en.ts` and `pl.ts`.

### Validation (quickstart)

1. `npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build`.
2. `npm --prefix dashboard run e2e:update` (Docker, the pinned container) renders the baselines;
   then `npm --prefix dashboard run e2e` passes.
3. By hand: `python3 scripts/factory_dashboard.py --mode snapshot --output dashboard/public/dashboard.json`
   (or the CI artefact), `npm --prefix dashboard run build && npx --prefix dashboard vite preview`;
   the Work page shows "live, <time>" and today's open pull requests; DevTools shows 1 + 2 × n
   requests to `api.github.com` and none in the local mode (`python3 scripts/factory_dashboard.py`).

## Project Structure

### Documentation (this feature)

```text
specs/436-live-dashboard/
├── spec.md
├── plan.md
├── tasks.md
├── review.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
dashboard/
├── vite.config.ts                 # + the CSP plugin (build only)
├── src/domain/dashboard.ts        # + checksOf, issueOfBranch, FAILED/PASSED
├── src/api/live.ts                # new: LiveSource, LiveError, GitHubPublicSource, applyOverlay
├── src/api/dashboard.ts           # + Provenance, useProvenance
├── src/api/provider.tsx           # + live layer, provenance
├── src/lib/view.tsx               # + PanelSource, the live failure in GitHubNotice
├── src/lib/text/{en,pl}.ts        # + texts
├── src/features/*/…Page.tsx       # PanelSource on every panel; Work: "–, next snapshot"
├── src/**/*.test.ts(x)            # unit tests
└── e2e/                           # scenario.ts: a default api.github.com route; live.spec.ts,
                                   # csp.spec.ts; new baselines in __screenshots__/
docs/adr/ADR-0084-….md, docs/adr/README.md, docs/requirements/requirements.md (FR-54),
docs/roadmap.md (US-41), docs/tech.md, docs/structure.md, docs/GLOSSARY.md
```

**Structure Decision**: everything stays inside the existing `dashboard/` layers (domain → api →
lib → features); the live source is in `api/`, the only layer that talks to the network.

## Complexity Tracking

None.
