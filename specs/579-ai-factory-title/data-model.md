# Data model: the repository line (#579)

No contract change: `dashboard.json` (schema 2) is read as it is. The line is a view of it.

| Segment | From the document | Shown as | Left out when |
|---|---|---|---|
| name | `repository.name`, `repository.url` | the name, a link to `url` (new tab, external-link icon) or plain text without `url`; wraps anywhere | `name` is null |
| revision | `generated.branch`, `generated.head` | `` `<branch>` @ `<head>` `` as code; the known one alone when the other is null | both are null |
| freshness | `generated.mode`, `generated.at`, the time of the last load | `Generated <date time>` (`snapshot`), `Updated <time>` (`local`, the time of the last load; before a load time exists, `Generated <date time>` as today) | never (the document is loaded) |

Segments are joined by " · ". States of the line:

| Document | Error | Line |
|---|---|---|
| none | none | a one-line skeleton (aria-hidden) |
| none | yes | nothing |
| loaded | none or a failed refresh | the segments above |

Derived elsewhere:

- Sidebar header: name `t.app.name` ("AI Factory"); description "CI snapshot" / "Local mode"
  (Polish "Migawka z CI" / "Tryb lokalny") once loaded, none before.
- Application name for the document title: `AI Factory · <repository.name after its last "/">`, or
  `AI Factory` when `repository.name` is null.
