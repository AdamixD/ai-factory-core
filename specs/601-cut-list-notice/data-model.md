# Data model: The cut-list notice only when GitHub actually cut a list (#601)

## `github.cut` (new, required, schema 2)

| Field | Type | Meaning |
|---|---|---|
| `pull_requests` | boolean | GitHub has more open pull requests than `github.pull_requests` lists (more than 100) |
| `issues` | boolean | GitHub has more open issues than the document read (more than 200); `bugs` and `deferred` come from the first 200 |
| `files` | array of integers ≥ 1, ascending, unique | open pull requests whose `files` hold fewer paths than the pull request changes, after the full read |

Rules:

- `github.truncated` = `cut.pull_requests or cut.issues or cut.files != []` (kept for schema 2 readers).
- GitHub unavailable (`available: false`): `cut` is `{pull_requests: false, issues: false, files: []}`.
- A list at exactly its limit is not cut.
- A pull request is in `files` when its count of changed files is known and exceeds its listed files,
  or when the full read was needed and failed.

## Live overlay

| Field | From |
|---|---|
| `cut.pull_requests` | the live read: a pull request exists past the first page of 100 |
| `cut.issues` | the snapshot |
| `cut.files` | the snapshot, only numbers still open in the live list |
| `truncated` | derived as above |

## Raw read (internal to `read_github`)

Each pull request of `gh pr list` gains `changedFiles` (integer or missing). After the full read, its
`files` hold every path read, and a failed read sets `filesUnread: true`. The open issue and pull
request lists keep at most limit + 1 records, and `shape_github` drops the extra one.
