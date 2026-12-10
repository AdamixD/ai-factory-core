# Contract: `factory_status.py` command line and document, schema 2

```text
python3 scripts/factory_status.py [--json | --brief] [--offline] [--root DIR]
```

- Without `--offline`: fetch `origin` (prune, 20 s, no prompt), then fast-forward a clean `develop`
  (data-model.md, `sync`); never on another branch, a dirty tree or a diverged `develop`.
- `--json`: the document, schema 2 (`sync` and `work` added; every schema-1 key keeps its meaning).
- `--brief`: plain text lines, in this order, each only when it has content:
  `Sync: …`, `Alarm: …` (tracker alarms, reopened withdrawn issues), `Worktree: …`, `Branch: …`,
  `Pull request: #n …`, `Clean up: …`, `Bugs: n open`, `Deferred findings: n open`, `Decisions: …`,
  `Gate …`, `Stage: …` (only with a closed gate that blocks `stage`), `Epic: …` (only with
  `issue-parent-mismatch` or `not-in-roadmap`), `Next: …`, `GitHub: unavailable (…)`.
- Without either: the schema-1 text plus a `Sync:` line.
- Exit codes unchanged: 0 when the state was read (a failed sync included), 2 outside a repository with a
  profile.
- `collect()` (the dashboard's reader) never fetches or fast-forwards.
