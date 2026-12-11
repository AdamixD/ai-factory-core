# Data model: #640

No stored data changes. The values the steps use:

- **Head branch** (`HEAD_REF`): `sync/<N>-core-vX.Y.Z` (regex `^sync/[1-9][0-9]*-core-v([0-9]+\.[0-9]+\.[0-9]+)$`,
  the helper's `SYNC_BRANCH`); the captured version names the core tag.
- **Lock** (`.factory/factory.lock`, schema 1): unchanged; read only by the helper, which requires `core.tag` to equal
  the branch's `vX.Y.Z` and not to be older than the merge base's.
- **Helper source**: `ai-factory-core vX.Y.Z` | `the merge base` | `none` (contracts/helper-source.md).
