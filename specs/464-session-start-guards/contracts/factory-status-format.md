# Contract: `factory_status.py --format`

```text
python3 scripts/factory_status.py [--brief] --format claude|copilot [--offline] [--root DIR]
```

- `--format` implies `--brief`; `--brief` may be given too (ADR-0090's documented call).
- Output: one JSON object on stdout (data-model "Start-hook output"); exit code 0 in every case, including a
  directory that is not a repository with a profile, `--format` combined with `--json`, an unknown format value
  and any exception while reading the state.
- `--format copilot`: reads one JSON object from stdin when stdin is not a terminal; `source: "resume"` → `{}`.
  Unreadable or empty stdin is ignored.
- Without `--format` the behaviour of `--json`, `--brief` and the plain text is unchanged (exit 2 when DIR is not
  a repository with a profile).
- With `--offline` (the hooks always pass it) nothing is fetched, fast-forwarded or asked of `gh`.
