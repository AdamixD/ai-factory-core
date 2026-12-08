# Research: ADR and FR checks

## The 23 ADRs that refine another

Source: every "refines" in `docs/adr/ADR-*.md` on `develop` at `bdd2fc8` (the "More Information"
bullet and in-text "This refines …"). "Amends", "changes one sentence of", "related" and "cites"
are not counted (spec clarify).

| ADR | `refines` | Where the body says it |
|---|---|---|
| ADR-0016 | ADR-0010 | "Enforcement (refines ADR-0010)" |
| ADR-0017 | ADR-0016 | More Information |
| ADR-0019 | ADR-0006, ADR-0012 | More Information, Decision |
| ADR-0020 | ADR-0016, ADR-0017 | More Information |
| ADR-0021 | ADR-0005, ADR-0013 | More Information |
| ADR-0027 | ADR-0005 | More Information |
| ADR-0029 | ADR-0008, ADR-0017, ADR-0020, ADR-0026 | More Information |
| ADR-0030 | ADR-0010, ADR-0015, ADR-0017, ADR-0019, ADR-0029 | More Information |
| ADR-0031 | ADR-0021, ADR-0026 | More Information (ADR-0024 is "amends") |
| ADR-0034 | ADR-0006, ADR-0019 | More Information |
| ADR-0038 | ADR-0025 | More Information |
| ADR-0039 | ADR-0016, ADR-0038 | More Information, Decision |
| ADR-0040 | ADR-0025, ADR-0034 | More Information |
| ADR-0041 | ADR-0030, ADR-0037 | More Information |
| ADR-0042 | ADR-0002, ADR-0019, ADR-0031 | More Information, Decision |
| ADR-0043 | ADR-0040 | More Information, Decision |
| ADR-0044 | ADR-0025 | More Information (ADR-0040 is "changes one sentence") |
| ADR-0056 | ADR-0041 | More Information, Decision |
| ADR-0057 | ADR-0010, ADR-0046 | More Information |
| ADR-0058 | ADR-0016, ADR-0030, ADR-0041 | More Information |
| ADR-0064 | ADR-0019, ADR-0021, ADR-0031, ADR-0042 | More Information; ADR-0021 in Decision ("this refines ADR-0021's `sync/core-vX.Y.Z`") |
| ADR-0065 | ADR-0002, ADR-0006 | More Information |
| ADR-0071 | ADR-0041, ADR-0056 | More Information, Decision |

## Today's data against the new rules

Checked on `bdd2fc8`: no asymmetric supersede (ADR-0018/0009, ADR-0037/0011, ADR-0047/0015), no
unknown requirement status, every `deprecated (→ X)` target exists. Sources tables of `specs/`
name no unknown register ID; three spec-local IDs appear in Sources tables (`specs/091…` FR-003,
`specs/198…` FR-011, `specs/217…` FR-001), so spec-local IDs must be skipped (zero-padded form).
Eleven specs before ADR-0027 have no Sources section.

## Decisions

- **Spec-local IDs**: Decision – skip FR/NFR IDs with a leading zero and three or more digits.
  Rationale – register IDs are never zero-padded beyond two digits (`FR-01`…`FR-43`), Spec Kit's
  spec IDs always are (`FR-001`). Alternatives – check only the Source column (misses IDs cited
  under Reference / Used for); check only two-digit IDs (breaks at `FR-100`).
- **Three-column product index**: Decision – the column is required only once an ADR has
  `refines`. Rationale – the product's `docs/adr/README.md` is a template file (once), so a sync
  cannot add the column; the managed check must not turn a product red on its first sync.
  Alternative – change the product template and require the column everywhere (breaks every
  existing product at sync).
- **Symmetry while proposed**: Decision – required only when the superseding ADR is `accepted`.
  Rationale – `af-adr` changes the old ADR on acceptance (its "Status change" section).
