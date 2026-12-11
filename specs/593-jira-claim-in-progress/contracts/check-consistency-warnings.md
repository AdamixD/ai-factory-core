# Contract: `check_consistency.py` warnings (`stale-claim`)

## JSON (`--json`)

```json
{
  "available": true,
  "drift": [],
  "skipped": [],
  "warnings": [
    {"kind": "stale-claim", "subject": "#41",
     "problem": "assigned to @alice for 6 working days with no work branch on origin and no pull request",
     "fix": "remove the assignee (gh issue edit 41 --remove-assignee @alice) or start the work (core ADR-0109)"}
  ]
}
```

`warnings` is additive: readers that know only `drift` and `skipped` are unchanged.

## Text

```text
[ok] Consistency: 0 drift(s), 1 warning(s)
  - warning: stale-claim #41: assigned to @alice for 6 working days with no work branch on origin and no pull request; fix: remove the assignee (gh issue edit 41 --remove-assignee @alice) or start the work (core ADR-0109)
```

## Exit code

Unchanged: 0 no drift (warnings allowed), 1 drift, 2 GitHub or git could not answer. The router's gate
`consistency` and `release.py prepare` read `drift` only.

## GitHub reads (only when some open issue is a candidate)

- `GET repos/{owner}/{repo}/branches` (every page): names.
- `GET repos/{owner}/{repo}/pulls?state=all&per_page=100` (every page): number, state, `merged_at`,
  head ref, body.
- `GET repos/{owner}/{repo}/issues/{n}/events` (every page) per candidate: `assigned` events.
