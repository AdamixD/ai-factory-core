# Data model: accept_records.py (#694)

## Record request (from the command line)

| Field | Source | Rule |
|---|---|---|
| ids | positional | at least one; each `ADR-NNNN`, `CR-NNN`, `FR-NN` or `NFR-NN`; no duplicates |
| mode | `--reject` | `accept` (default) or `reject` |
| words | `--words` | required, non-empty after stripping; kept verbatim |
| question | `--question` | optional; quoted in the Task, comment and Decisions |
| item | `--item` | optional `#N` or a roadmap row ID; else derived (research R4) |
| evidence | `--evidence #PR` | optional; the named FRs become `implemented` |
| edits | `--edit FR-NN OLD NEW` (repeatable) | an explicit replacement in the FR's criterion |
| no_amend | `--no-amend FR-NN` (repeatable) | the CR names this FR without a text change |
| date | `--date YYYY-MM-DD` | default today (local) |
| co_author | `--co-author` | optional trailer value |
| yes, json, repo | flags | execution, machine output, `gh --repo` |

## Item

`label` (`US-55, #622` / `Bug #673`), `issue` (int), `row` (roadmap `Item` or none), `epic_issue` (int or none),
`implemented_by` (merged pull request number or none), `merge_sha` (short, or none).

## Edit

`path`, `line` (1-based), `old` (the whole line), `new` (the whole line), `why` (one phrase for the preview and
the description). Edits to the same line are composed in order before they are written; nothing else of a
line changes.

## Amendment

`fr`, `kind` (`becomes` | `gains-after` | `gains-end`), `anchor` (A, may contain `…`), `text` (B or X),
`origin` (`CR-NNN` or `--edit`). Valid only when the anchor matches exactly once in the FR's criterion cell.

## Plan

`mode`, `request`, `item`, `edits`, `amendments`, `stays_proposed` (FR IDs a CR adds that the words do not
cover), `task` (`title`, `parent`, `existing` number or none), `comment`, `branch`, `title`, `body`,
`refusals` (non-empty → exit 1, nothing done).

## Status transitions written

| Record | Accept | Reject |
|---|---|---|
| ADR `proposed` | `accepted`, `decision-date` set; superseded targets `superseded` + `superseded-by` | `rejected`, `decision-date` set |
| CR `proposed` | `accepted` | `rejected` |
| FR replaced by a `change` CR (`FR-a → FR-b`) | `deprecated (→ FR-b)` | unchanged |
| FR withdrawn by a `withdraw` CR | `deprecated`, Source `; withdrawn: accepted <date> (CR-NNN)` | unchanged |
| FR added by the CR (right side of `→`, or listed in an `add`) | `accepted` / `implemented` only if named; else stays `proposed` | `deprecated`, Source `; withdrawn: rejected <date> (CR-NNN)` (only if `proposed`) |
| FR amended in place (named in a `change` CR without `→`) | criterion amended, Source extended, status kept | unchanged |
| FR named alone (`proposed`) | `accepted` / `implemented` with `--evidence` | refused (withdraw it with `af-requirements`) |

Any other starting status is refused (spec FR-003).
