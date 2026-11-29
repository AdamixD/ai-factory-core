# Contract: `create-feature-branch.sh`

```text
.specify/extensions/ai-factory/scripts/bash/create-feature-branch.sh
    --type <type> --issue <number> --short-name <name>
    [--base <branch>] [--json] [--dry-run]
```

| Input | Rule |
|---|---|
| `--type` | one of `feat fix chore docs refactor spike hotfix sync` |
| `--issue` | positive integer, optional leading `#`, at most 999999 |
| `--short-name` | cleaned to lowercase `a-z0-9-`; must not be empty after cleaning |
| `--base` | default `develop`; `main` for `hotfix`; must exist locally |
| `--dry-run` | compute and validate, do not create the branch |

Output (`--json`, one line):

```json
{"BRANCH_NAME":"chore/12-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-branch-template","BASE":"develop","DRY_RUN":false}
```

Without `--json`: the same keys as `KEY: value` lines.

| Exit | Meaning |
|---|---|
| 0 | branch created and switched to (or, with `--dry-run`, would be) |
| 1 | refused: invalid type or issue, empty short name, not a git repository, base missing, branch exists, `specs/<NNN>-*` exists for the issue, `git switch` failed |
| 2 | usage error (missing or unknown argument) |

Side effects: only `git switch --create <branch> <base>`. No network, no writes to
`specs/` or `.specify/feature.json` (the specify command creates both).
