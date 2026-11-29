# Quickstart: validate the ADR migration

From the repository root on `chore/15-migrate-vault-adrs`:

```bash
python3 scripts/ci/check_doc_ids.py                 # numbers unique, index complete, statuses match
ls docs/adr/ADR-00{05..17}-*.md | wc -l             # expect 13
grep -l '\[\[' docs/adr/*.md                        # expect no output (no vault wikilinks)
grep -L 'Migrated from vault:ADR-' docs/adr/ADR-00{05..17}-*.md   # expect no output
grep -rn 'vault:ADR-00\(02\|05\|06\|08\|1[2-9]\|2[23]\)' docs --include='*.md' | grep -v '^docs/adr/'   # expect no output
```

Expected: every command prints the stated result; the ADR index table "Decisions
from the design vault" lists 13 migrated IDs plus vault:ADR-0021 → ADR-0002.
Translation fidelity is checked in review against research.md R6.
