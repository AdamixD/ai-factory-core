# Contract: `scripts/setup_rulesets.py`

```text
uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py [--repo <owner>/<name>] [--dry-run]
                                                                     [--disable [develop|main]]
```

- `--repo`: default `gh repo view --json nameWithOwner`.
- `--dry-run`: GET only; prints the plan and each body it would send.
- `--disable [branch]`: sets `enforcement: disabled` on that ruleset (both without a branch); nothing else changes.
  A plain run afterwards restores `active` (the emergency step of `docs/runbooks/merge-train.md#rulesets`).
- Reads `.github/workflows/*.yml` and `*.yaml` of the working directory (run it in the repository root, on an
  up-to-date `develop`).

## Output (stdout, one line per item)

```text
required checks read from .github/workflows/ of the working tree (run this on an up-to-date develop):
required checks on develop (25): Base is current, CI scope, …
required checks on main (25): …
ai-factory: develop: create            | update (<what changed>) | unchanged | disable
ai-factory: main: …
note: ruleset <name> (<id>) also applies to develop; left as it is   # another active ruleset
note: <workflow>: pull_request types leave out opened or synchronize; its jobs are not required
```

## Exit codes

| Code | When |
|---|---|
| 0 | done (created, updated or unchanged), a dry run, or the plan offers no rulesets (the line says the convention of ADR-0002 applies) |
| 1 | GitHub refused or failed (its answer is printed), `gh` missing, `--disable` of a ruleset that does not exist |
| 2 | usage error, PyYAML missing on a run that reads the workflows (prints the `uv` command), or the workflows refused: `paths:`/`paths-ignore:` under any trigger of `on:`, a name not known before the run, a matrix that is not fixed lists, a reusable-workflow job, invalid YAML |

Nothing is written when the code is 2, and nothing is written in a dry run.
