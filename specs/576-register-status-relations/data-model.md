# Data model: register rows, status words and relations

## Register row (read, never written)

| Register | Header cells | Leading fields (first cells) | Trailing fields (last cells) |
|---|---|---|---|
| `docs/requirements/requirements.md`, FR and NFR tables | 7 | ID, Requirement, MoSCoW, Phase | Source, Status |
| `docs/requirements/changes.md` | 8 | ID (the Change is the free text between) | Type, Requirements, Origin, Impact, Issue, Status |

- Cells: split on `|` not preceded by `\`; the outer pipes give no cell; each cell is stripped.
- A cell's `\|` is shown as `|` (`unescape`).
- Validation (CI `Document IDs`): a row's cell count equals its table's header (the line before the
  `|---|` separator); otherwise `file:line ID has N cells, the header has M`.
- In the contract a row with the wrong count is read by the table above (never shifted); fields the
  row does not reach are empty strings.

## Status word

| Register | Source of the word | Allowed words |
|---|---|---|
| Requirement | `REQ_STATUS` match of the Status cell: the text before the first space; unmatched → the raw cell | proposed, accepted, implemented, verified, deprecated |
| ADR | frontmatter `status` | accepted, proposed, superseded, rejected, deprecated (MADR) |
| Change request | the Status cell | accepted, proposed, rejected |

Lifecycle order for the filter: proposed, accepted, implemented, verified, deprecated, superseded,
rejected; others after them, alphabetically.

## Relation

`{kind, target}`; `target` is an ID (`FR-46`, `ADR-0041`, `CR-014`, `T-64`), `#N` for an issue, or
null for `withdrawn`.

| Kind | Rows | From | Link |
|---|---|---|---|
| `replaced-by` | requirement | `deprecated (→ X)` | graph node X |
| `replaces` | requirement | `replaces X` in Source | graph node X |
| `change` | requirement | `CR-NNN` in Source | graph node |
| `adr` | requirement | `ADR-NNNN` in Source | ADR file on GitHub |
| `requirement` | requirement, change request | other FR/NFR in Source; the CR's Requirements cell | graph node |
| `item` | requirement | `E<n>`, `US-NN`, `T-NN` in Source that the roadmap holds | graph node |
| `issue` | requirement, change request | `#N` in Source; the CR's Issue cell | GitHub issue |
| `withdrawn` | requirement | `withdrawn:` in Source | none |
| `supersedes`, `superseded-by`, `refines` | ADR | frontmatter | ADR file on GitHub |
| `refined-by` | ADR | other ADRs' `refines` | ADR file on GitHub |

Rules: one relation per target (the first kind of the table order wins); sorted by kind order, then
by appearance (ADR kinds: ascending ID); only targets that exist (a row, an ADR file, a roadmap item);
no relation to the row itself.

## Contract fields (schema 2, additive)

- `requirements[]`: `status` (the word), `replaced_by` (ID or null), `relations[]`; `source` (raw,
  unescaped), `cites` unchanged.
- `adrs[]`: `relations[]`.
- `changes[]`: `relations[]`; `requirements`, `issue` unchanged.
- `graph.nodes[]` of type `requirement`: `status` is the word.
