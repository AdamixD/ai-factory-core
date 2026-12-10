# Contract: the `Usage:` line (spec 238 FR-005)

Printed by `python3 scripts/execution_record.py line` (and by `write` after it writes the record), one line,
for the pull request description under "How it was checked". A program (US-19) reads it with:

```text
^Usage: (unknown \((?P<statuses>[^)]*)\)|(?P<segments>.+))$
segment  = <tool> <models> <tokens> tokens, <requests> requests, active <dur>, waiting <dur>, unattributed <dur>
segments = segment ("; " segment)*
models   = model ("," model)*   |  unknown
tokens, requests = integer | unknown
dur      = <h>h<mm>m  (minutes zero-padded, rounded down from seconds)  |  unknown
statuses = <tool> <status> (", " <tool> <status>)*   |   not recorded: <message>
```

`write` and `line` print the first form or the segments; `Usage: unknown (not recorded: <message>)` is what
`af-pr` writes by hand when the command exits 2 (a refusal or a git error), so that the line is always there
and always says "unknown" when nothing was measured.

- One segment per tool with status `measured`, in the summary's order.
- `models`: the attributed part's model names, sorted; `unknown` when it has none.
- `tokens`: the attributed `totals.all` input + output + cache read + cache write; `unknown` if any is `null`.
- `requests`: the attributed `totals.all.requests`; `unknown` if `null`.
- `active`, `waiting`: the attributed part's seconds; `unattributed`: the unattributed part's active seconds,
  `0h00m` when that part has no session.

Examples:

```text
Usage: claude-code claude-opus-5-5,claude-sonnet-5-5 1234567 tokens, 89 requests, active 2h10m, waiting 0h25m, unattributed 0h05m
Usage: copilot gpt-5 unknown tokens, 12 requests, active unknown, waiting unknown, unattributed 0h00m
Usage: unknown (claude-code none, copilot unavailable)
```
