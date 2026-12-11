# Contract: `github.cut` in `dashboard.json` (schema 2)

```json
"github": {
  "available": true,
  "reason": null,
  "truncated": true,
  "cut": { "pull_requests": false, "issues": false, "files": [596] },
  "pull_requests": [ … ],
  "deferred": [ … ],
  "bugs": [ … ]
}
```

Schema (`dashboard/dashboard.schema.json`, `$.properties.github`): `cut` is required; an object with
`additionalProperties: false` and the required properties `pull_requests` (boolean), `issues`
(boolean) and `files` (array of integers ≥ 1, unique).

Readers:

- `GitHubNotice` (`dashboard/src/lib/view.tsx`): no notice when `available` and nothing in `cut` is
  set; otherwise one line per set field, in the order pull requests, files, issues.
- `applyOverlay` (`dashboard/src/api/live.ts`): rewrites `cut` as in [data-model.md](../data-model.md).

Compatibility: additive; `truncated` keeps its meaning of "some GitHub list is incomplete" but is no
longer raised for a list that only fills its limit. The application and the document ship together
(the dashboard bundle), so no fallback for a document without `cut`.
