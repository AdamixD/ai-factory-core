# Data Model: Core's copies of managed files

## Profile key `managed-copies:` (`.factory/factory.yaml`)

```yaml
kind: core
managed-copies:                 # core only (ADR-0098): managed files core installs into itself
  - .github/workflows/tracker-sync.yml
```

| Rule | Error (prefix `.factory/factory.yaml: `) |
|---|---|
| Allowed only with `kind: core` | `managed-copies is allowed only for kind: core (products get managed files through product sync)` |
| A list of non-empty strings | `managed-copies must be a list of product paths of managed: entries of stacks/common` |
| Each path relative, inside the repository | `managed-copies: <path> must be a relative path inside the repository` |
| No path twice | `managed-copies lists <path> twice` |
| Each path is the `to` of a `managed:` entry of `stacks/common/stack.yaml` | `managed-copies: <path> is not the to of a managed: entry of stacks/common/stack.yaml (ADR-0098)` |
| The entry's `from` exists in core | `managed-copies: <path>: its source <from> is missing` |

Absent or empty key: no copies. Order is kept; it does not matter for the output.

## Managed copy

- **Path**: the listed `to`, from core's root.
- **Content**: the bytes of the entry's `from`, unchanged.
- **Owner**: `factory sync`; written, compared and overwritten like every generated file; never deleted.

## `Result.sources`

`{copy path: managed source}` for every listed copy; read by `factory_sync.py` to name the source on
`--check`.
