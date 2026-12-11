# UI contract: the shell texts and the repository line (#579)

What a user and the tests see. Example document: `repository.name` `AdamixD/ai-factory-core`,
`repository.url` `https://github.com/AdamixD/ai-factory-core`, `generated.branch` `develop`,
`generated.head` `8da21de`.

## Sidebar header (every page, expanded and collapsed)

| State | Name | Second line (en / pl) |
|---|---|---|
| before the document loads | AI Factory | – |
| CI snapshot | AI Factory | CI snapshot / Migawka z CI |
| local mode | AI Factory | Local mode / Tryb lokalny |

The repository name never appears in the sidebar.

## Repository line (under the header of every routed page)

Pages: Overview, Plan, Work in progress, Delivery, the execution card, Graph, Requirements,
Decisions, Changes, Findings, My branch (local). Not: not-found, route error.

| Mode | Line (en) | Line (pl) |
|---|---|---|
| CI snapshot | AdamixD/ai-factory-core · `develop` @ `8da21de` · Generated <date time> | … · Wygenerowano <date time> |
| local | AdamixD/ai-factory-core · `develop` @ `8da21de` · Updated <time> | … · Odświeżono <time> |

- The name is a link (role `link`, accessible name the repository name) to `repository.url`,
  `target="_blank"`, `rel="noreferrer"`, with the external-link icon; plain text without a URL.
- A missing name, branch or commit drops its part and separator (`develop · Generated …`,
  `AdamixD/ai-factory-core · Generated …`, `` `8da21de` · … ``).
- It wraps; the name is never truncated; at 375 px no page scrolls sideways with a 60-character
  name.
- Loading: a one-line skeleton in its place; failure to load: nothing.

## Header bar

Sidebar trigger, breadcrumbs, language switch, colour mode switch. No "Generated …" / "Updated …".

## Document title

| Repository name | Title on Plan |
|---|---|
| `AdamixD/ai-factory-core` | Plan · AI Factory · ai-factory-core |
| none, or before the document loads | Plan · AI Factory |
