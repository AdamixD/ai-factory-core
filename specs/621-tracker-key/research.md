# Research: The external tracker's ticket key (#621)

## R1. Where the map comes from

- **Decision**: The bot's report artifact `tracker-sync-report`, extended with `tickets` (Q1).
- **Rationale**: The register (Jira user properties of the platform account, ADR-0079) is the one Ref → key
  map, and only the bot reads it; CI and the dashboard never call Jira (FR-49, ADR-0078). The report already
  travels to the router through `tracker_read.py report`.
- **Alternatives considered**: reading Jira from the build with a read token (rejected: a Jira secret in the
  dashboard workflow and a call to Jira from CI); a committed map file (rejected: the bot never writes the
  repository, ADR-0078).

## R2. What `tickets` holds

- **Decision**: Every register entry with a key after the run, `{ref: {key, state}}`, `state` being the
  register's `s` (the state the bot last set or read; null when unknown). Written in modes `project` and
  `full`, a dry-run included; never in `bootstrap` or an error report.
- **Rationale**: In `project` the bot examines only some Refs, but the register holds all, so the map is
  complete after every run; a dry-run's would-be tickets have no key and are left out.
- **Alternatives considered**: only the examined Refs (rejected: a partial map after most runs).

## R3. Which run is read

- **Decision**: `tracker_read.read_report` unchanged in its selection (newest finished run of event
  `issues`, `schedule` or `workflow_dispatch`, not cancelled; #619, ADR-0110), returning also the report's
  `tickets` (None when absent) and `target`. Only that run (Q6).
- **Rationale**: One selection for the router and the dashboard; a fallback to older runs would show a map
  older than the newest run says.
- **Alternatives considered**: walk back until a report with `tickets` (rejected at grilling).

## R4. Labels and other repositories

- **Decision**: The build maps `<owner>/<repo>/<ID>` to `<ID>` and `<owner>/<repo>#<N>` to `#<N>`, comparing
  `<owner>/<repo>` case-insensitively with the repository's `nameWithOwner` from `gh repo view` (already read
  by `read_github`); other prefixes, malformed Refs and keys that are not `<PROJECT>-<n>` of the profile's
  project are dropped. Without GitHub (offline, gh missing) the map is unavailable with GitHub's reason.
- **Rationale**: The labels are exactly T-95's `refLabel()` values, so the app looks a key up by the label it
  already renders.

## R5. Site and project

- **Decision**: From the profile through `tracker_sync.read_target(Path("."))` (Q7). A report whose
  `target.project` differs from the profile's makes the map unavailable: "the latest report is of project X,
  the profile names Y". A profile that names Jira but cannot be read gives an unavailable `tracker` with the
  profile's error (review R1-3: `null` would read as "no overlay"); the build never raises on missing data
  (FR-60).
- **Rationale**: The link must follow the site the repository names now.

## R6. Where the build calls it and how often

- **Decision**: `read_tracker(offline, github)` in `factory_dashboard.py`, called through the build's
  `cached(("tracker", offline), …, DELIVERY_TTL)`; `--offline` gives reason "offline" without any call.
  Errors of `gh` (`FileNotFoundError`, timeout, `tracker_read.Unread`) become the reason.
- **Rationale**: The artifact changes after a bot run (minutes to hours); the local mode rebuilds every 5 s.

## R7. Rendering

- **Decision**: `TicketLink` in `owner-view.tsx`: `ExternalLink` with `mono`, `label` "Jira ticket <KEY>",
  wrapped in `text-muted-foreground` with no link colour; placed right after `RefLink` in `OwnerCell` and
  inside each `OwnerBadges` badge. `TrackerNotice` (an `Alert`, like `GitHubNotice`) shows "Jira keys:
  <reason>" on Work and Delivery only when `tracker` is not null and not available (Q4, Q8).
- **Rationale**: One component reaches every owner cell T-95 renders; the maintainer's colour budget gives no
  colour to the key (#621 comment, 2026-12-11).
- **Alternatives considered**: a third column "Jira" (rejected: the key belongs next to the ID it names).

## R8. Products

- **Decision**: No workflow change: the managed `dashboard.yml` snapshot job already has `actions: read`
  (runs and artifacts of the same repository); `tracker_read.py`, `tracker_sync.py` and `factory_dashboard.py`
  are managed already, and the bundle ships with the release.
- **Rationale**: One product sync brings the whole change (SC-005).

## R9. Visual baselines

- **Decision**: The shared fixture keeps `tracker: null`, so existing screenshots do not change; new e2e
  cases set a tracker (keys shown; unavailable notice) and add their own baselines, taken from CI with
  `e2e:accept` if the local emulation times out.
