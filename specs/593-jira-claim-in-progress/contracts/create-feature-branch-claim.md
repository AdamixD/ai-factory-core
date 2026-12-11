# Contract: `create-feature-branch.sh` claims the issue

Extends `specs/012-branch-template/contracts/create-feature-branch-cli.md`; arguments and refusals are
unchanged.

## Behaviour

After the branch is created (not with `--dry-run`), the script runs once:

```bash
gh issue edit <ISSUE> --add-assignee @me
```

| Outcome | Exit | stdout | stderr |
|---|---|---|---|
| claimed | 0 | JSON with `"CLAIMED":true` (text: `CLAIMED: @me`) | – |
| `gh` missing, not signed in, no remote, refused | 0 | JSON with `"CLAIMED":false` (text: `CLAIMED: no`) | `Warning: branch <B> is created, but issue #<N> is not claimed: <reason>. Claim it with: gh issue edit <N> --add-assignee @me` |
| `--dry-run` | 0 | JSON with `"CLAIMED":false` | – (no `gh` call) |
| refused before the branch (invalid input, existing branch or spec directory) | 1 or 2 | – | the existing errors (no `gh` call) |

JSON (one line, keys in this order):

```json
{"BRANCH_NAME":"feat/593-jira-claim-in-progress","FEATURE_NUM":"593","SPECIFY_FEATURE_DIRECTORY":"specs/593-jira-claim-in-progress","BASE":"develop","DRY_RUN":false,"CLAIMED":true}
```

`<reason>` is the first non-empty line of `gh`'s error output, or `gh is not installed`.
