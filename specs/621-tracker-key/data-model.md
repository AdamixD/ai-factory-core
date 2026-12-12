# Data Model: The external tracker's ticket key (#621)

## Ticket map of the bot's report (`tracker-sync-report.json`)

| Field | Type | Rule |
|---|---|---|
| `tickets` | object | only in modes `project` and `full`; absent in `bootstrap` and error reports |
| `tickets.<ref>` | object | `<ref>` is a Ref of the register: `<owner>/<repo>/<row ID>` or `<owner>/<repo>#<N>` (ADR-0079) |
| `tickets.<ref>.key` | string | the Jira key; entries without a key are left out |
| `tickets.<ref>.state` | string or null | the register's last state (`s`) |

Unchanged fields used: `mode`, `target.project`, `status`.

## `tracker` of `dashboard.json`

`null` while `external-tracker` is not `jira` (or the profile is missing). A profile that names Jira but cannot be
read gives `available: false` with the profile's error. Otherwise:

| Field | Type | Rule |
|---|---|---|
| `kind` | `"jira"` | |
| `site` | string | the profile's `jira.site` (`https://<name>.atlassian.net`) |
| `project` | string | the profile's `jira.project` |
| `available` | boolean | true when the newest bot report was read and holds `tickets` of the profile's project |
| `reason` | string or null | null when available; otherwise why not (offline, no run, no artifact, no tickets, other project, a gh error) |
| `run` | object or null | the run read: `number` (integer), `url` (string), `updated` (string, ISO time); null when no run was found |
| `tickets` | object | `{label: {key, state}}`, empty when not available; label `<row ID>` (`T-96`, `E9`) or `#<N>` |

Validation: a label is a roadmap row ID (`E<n>`, `US-<n>`, `T-<n>`) or `#<N>`; a key matches
`^<project>-[1-9]\d*$`; anything else is dropped by the build.

## Look-up in the app

- An owner reference (T-95 `OwnerRef`) is named by `refLabel(ref)` – its row ID, else `#<issue>`.
- `ticketOf(dashboard, label)` → the ticket when `tracker?.available` and `tracker.tickets[label]` exist.
- `jiraUrl(tracker, key)` → `<site>/browse/<key>`.

No state transitions: the map is a read-only snapshot of the bot's latest report.
