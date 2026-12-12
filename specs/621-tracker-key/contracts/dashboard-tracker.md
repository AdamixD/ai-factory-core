# Contract: `tracker` in `dashboard.json` and its rendering

Producer: `scripts/factory_dashboard.py` (schema 2, additive; `dashboard/dashboard.schema.json` makes
`tracker` required, `null` or the object below). Consumer: the dashboard app.

## Without the overlay

```json
{"tracker": null}
```

No workflow run and no artifact is read.

## With the overlay, available

```json
{
  "tracker": {
    "kind": "jira",
    "site": "https://af-site.atlassian.net",
    "project": "AF",
    "available": true,
    "reason": null,
    "run": {"number": 48774734394, "url": "https://github.com/AdamixD/ai-factory-core/actions/runs/48774734394",
            "updated": "2026-12-11T15:02:11Z"},
    "tickets": {"E9": {"key": "AF-150", "state": "In Progress"}, "#619": {"key": "AF-195", "state": "Done"}}
  }
}
```

## With the overlay, unavailable

```json
{
  "tracker": {"kind": "jira", "site": "https://af-site.atlassian.net", "project": "AF", "available": false,
              "reason": "no report (the artifact has expired)", "run": {"number": 1, "url": "…", "updated": "…"},
              "tickets": {}}
}
```

Reasons (FR-005): `offline`; `GitHub cannot be read (<GitHub's reason>)` (the GitHub notice on the same page
says more); gh missing or silent; and, each ending with what brings the keys back, the reason of `tracker_read.read_report` (no tracker-sync
workflow; no finished run of the bot among the latest 20; no report – the artifact is missing, expired or
unreadable), "the latest report (mode bootstrap) has no tickets" and "the latest report is of project X, the
profile names Y", each followed by "; they come back with the next tracker-sync run in mode project or full"
(the last also "or fix jira.project in .factory/factory.yaml"); a profile that names Jira but cannot be read:
its first error and "; fix .factory/factory.yaml".

## Rendering

| Where | With a ticket | Without |
|---|---|---|
| Work: Item and Epic cells | `T-96↗ AF-201↗` – the key a muted mono link after the ID | the ID alone |
| Delivery: Item and Epic cells | same | the ID alone |
| Execution card: item and epic badges | the key inside the badge after the ID | the ID alone |
| Work and Delivery, top | – | when `tracker` is set and not available: one notice "Jira keys: <reason>" |

The key's link: `<site>/browse/<KEY>`, accessible name "Jira ticket <KEY>" (Polish: "Zgłoszenie Jira
<KEY>"), muted foreground, no colour, no Jira logo. Plan's cards and Overview are not changed (US-55, T-100).
