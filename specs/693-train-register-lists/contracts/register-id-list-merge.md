# Contract: ID-list cells in `scripts/merge_registers.py`

Refines the cell merge of ADR-0073 (ADR-0120). It applies only where the plain three-way merge of one cell clashes
(both sides changed the cell differently). Every other rule of the driver is unchanged.

| Base | Ours | Theirs | Result |
|---|---|---|---|
| `ADR-0084, ADR-0097` | `ADR-0084, ADR-0097, ADR-0117` | `ADR-0084, ADR-0097, ADR-0116` | `ADR-0084, ADR-0097, ADR-0116, ADR-0117` (all ascending → sorted) |
| `–` | `FR-03` | `FR-01` | `FR-01, FR-03` |
| `FR-01` | `FR-01, FR-02, FR-05` | `FR-01, FR-05, FR-02` | `FR-01, FR-02, FR-05` (theirs not ascending → ours + theirs' new: none) |
| `T-9, T-2` | `T-9, T-2, T-4` | `T-9, T-2, T-1` | `T-9, T-2, T-4, T-1` (base not ascending → ours + theirs' new) |
| `FR-01, FR-02` | `FR-01` | `FR-01, FR-02, FR-03` | conflict (a removal) |
| `FR-01, FR-02` | `FR-02, FR-01, FR-03` | `FR-01, FR-02, FR-04` | conflict (a reorder) |
| `grilling of #200; ADR-0062` | `… ; ADR-0062; ADR-0120` | `… ; ADR-0062; CR-031` | conflict (not purely IDs) |
| `FR-14 → FR-26` | `FR-14 → FR-26, FR-30` | `FR-14 → FR-26, FR-31` | conflict (not purely IDs) |
| `[ADR-0001](a.md)` | … | … | conflict (links are not bare IDs) |
| `FR-01, FR-01` | … | … | conflict (a repeated ID) |

The conflict message stays `conflict on <ID> in table '<heading>': both sides changed <column>`.
The driver exits 0 when every clash of the file is resolved this way.
