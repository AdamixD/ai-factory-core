# Data model: Mirror the issue body into the Jira ticket description

## Register entry (per Ref; the register of ADR-0079)

Existing: `k` key, `s` last state set, `h` summary fingerprint, `v` tag, `l` linked, `i` intake key, `r`/`q`
resolution and reason of Done.

New:

| Field | Meaning | Set when |
|---|---|---|
| `d` | fingerprint of the description document the bot computed (canonical JSON) | the bot wrote it, or found Jira already holding it |
| `j` | fingerprint of the description as Jira returned it after that write (canonical JSON, `localId` removed) | the same moment, from the read-back |

Rules: write when `d` differs from the computed document's fingerprint, or the ticket's current description no
longer matches `j` (a person's edit), or `j` is missing (backfill). In a dry run neither is recorded.

## Ticket property `ai-factory` (per ticket)

New: `restores` – ISO times of the restores after a person's edit within the last 7 days (the fuse, ADR-0081's
model). The third restore with an unchanged `d` within 7 days is not made: an alarm with `until` = the first restore
+ 7 days. A write because `d` changed is not a restore and is never held by the fuse.

## Desired (computed per Ref)

New: `body` – the Markdown the description comes from: the issue body (a row with an issue, a Bug issue), else
`**Item:** <Item>` and, when Notes is not `–`, `**Notes:** <Notes>`; None for an intake ticket.

## Description document

`doc` = converted body blocks, then `rule`, then the footer paragraph "Mirrored by tracker-sync from <Ref linked to
the issue or roadmap URL> (<origin>). The repository owns this description, the summary, the state and the label
(ADR-0078, ADR-0081, ADR-0102): change the work there; an edit here becomes a comment. Comments here are welcome."
Over the limit (new ticket only): the paragraph "The issue body is over 30,000 characters; read it on GitHub." in
place of the body.

## Restore comment

`doc` = a paragraph "tracker-sync restored this description from <Ref>: the repository owns it (ADR-0102). The text it
replaced:" (backfill: "tracker-sync now mirrors <Ref> into this description (ADR-0102). The text it replaced:"),
then the replaced document's blocks; an empty replaced description: "The description was empty." instead.

## Consistency drift `long-body`

`{kind: "long-body", subject: "#N", detail: "the body has <n> characters, over the 30,000 of the Jira description",
fix: "shorten the body: paraphrase and link the source (af-roadmap, af-triage; core ADR-0102)"}`.
