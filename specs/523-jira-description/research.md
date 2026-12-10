# Research: Mirror the issue body into the Jira ticket description

## R1. Markdown → Atlassian document format without a dependency

- **Decision**: a converter of GitHub-flavoured Markdown in `scripts/tracker_sync.py`, standard library only: a
  line-based block parser (fences, headings, quotes, lists by indentation, GFM tables, rules, paragraphs) and a
  recursive inline parser (escapes, code spans, links, emphasis, strikethrough, autolinks, `#N`).
- **Rationale**: the bot is a managed, standard-library script (spec 424); issue bodies use a small, known subset
  (the issue forms' `### Section` headings, lists, task lists, code, links, tables).
- **Alternatives**: a Markdown library (a dependency in every product's workflow, against spec 424); sending the
  body as one code block or plain paragraph (unreadable, not "1:1"); Jira's wiki markup through API v2 (deprecated
  for new work, and API v3 is the pinned contract).

## R2. Line breaks

- **Decision**: a single newline inside a paragraph becomes a `hardBreak`.
- **Rationale**: GitHub renders issue bodies and comments with every newline as a line break; the description shows
  what GitHub shows.

## R3. Detecting a person's edit when Jira normalises documents

- **Decision**: after each description write the bot reads the ticket back and records `j`, the fingerprint of the
  description as Jira returned it (canonical JSON with `localId` attributes removed); a later description whose
  fingerprint differs from `j` is a person's edit. `d`, the fingerprint of the document the bot computed, decides
  whether the source changed.
- **Rationale**: Jira may add attributes (`localId`) or reorder marks on storage; comparing the bot's own document
  with Jira's would see an edit in every run and loop into the fuse. Removing `localId` also tolerates Jira's
  regenerating them.
- **Alternatives**: comparing plain text (misses formatting edits); comparing the bot's document with Jira's (false
  edits); Jira's changelog (an extra call per ticket and run).

## R4. Where the restore times live

- **Decision**: in the ticket property `ai-factory` as `restores` (ISO times), next to `corrections` of the state fuse
  (ADR-0081).
- **Rationale**: the same model, the same window and the same write; the register stays small.

## R5. Backfill of the existing tickets

- **Decision**: an entry without `j` is backfilled in the next run that examines it (every registered ticket in
  `full`; in `project` `_differs` sees the missing `j`). A current description equal to the computed one is only
  recorded; one that is empty or exactly the bot's old sentence (`_bot_text`: one paragraph of text whose whole
  text is `OLD_SENTENCE` with this Ref and origin) is replaced; any other becomes a comment first – the old sentence with text a person
  typed into or around it, and a description a lost register leaves, whose edits cannot be told.

## R6. The limit

- **Decision**: `BODY_MAX = 30000` characters of the Markdown body (Python `len`, code points; `jq length` in
  `check_consistency.py` counts the same). Over it: no description write for an existing ticket, a new ticket gets the
  note "The issue body is over 30,000 characters; read it on GitHub." with the footer; a warning per run.
- **Rationale**: Jira's description holds 32,767 characters; the converted body plus the footer stays below it.

## R7. The consistency drift

- **Decision**: `long-body`, listed for the issue of a roadmap row and for each Bug issue without the label `intake`,
  open or closed (the bot mirrors both); fix: shorten the body (paraphrase, link the source).
- **Rationale**: the maintainer chose "check_consistency.py lists the issue"; drift reaches the router's gate
  `consistency` without a router change.

## R8. Valid ADF

- **Decision**: the converter emits only: `doc`, `paragraph`, `heading` (level 1–6), `bulletList`, `orderedList`
  (`order` when not 1), `listItem`, `taskList`/`taskItem` (`localId` from a per-document counter, `state` TODO or
  DONE), `codeBlock` (`language` when given), `blockquote`, `rule`, `table`/`tableRow`/`tableHeader`/`tableCell`,
  `text`, `hardBreak`; marks `strong`, `em`, `strike`, `code`, `link`. A block not allowed where it stands (a heading,
  quote or table inside a list item) is flattened to paragraphs; `code` drops every mark but `link`; empty text nodes
  are never emitted. The tests validate each document structurally.
