# Contract: `scripts/next_id.py` command line (#692)

`python3 scripts/next_id.py [--kind ADR|FR|NFR|CR|E|US|T] [--json] [--offline] [--root DIR]` – unchanged options.

## Text (stdout)

```text
clash: CR-034 is taken by separate work on working tree, feat/700-other: all but one renumber before merging
ADR-0120  (highest ADR-0119 on feat/692-next-id-branches (#697))
  ADR-0119 taken on feat/692-next-id-branches (#697)
CR-034  (highest CR-033 on feat/687-plan-board-by-state)
  CR-033 taken on claude/agitated-dhawan-7b08ac, feat/687-plan-board-by-state
```

A `clash:` line per clash opens the output; the first line per kind is unchanged; an indented line follows per ID
above the base's highest.

## stderr

- `warning: <ID> is taken by separate work on <place>, <place>: all but one renumber before merging` – per clash,
  in text and JSON mode.
- `warning: <message>` – per reading warning (text mode; JSON carries them in `warnings`).
- `open pull requests and live remote branches not read: <why>` – offline, `gh` missing or failing.
- `neither origin/develop nor develop exists: only branches and worktrees were read`.

## JSON (stdout, `--json`)

```json
{
  "base": "origin/develop",
  "ids": {
    "CR": {"highest": "CR-033", "next": "CR-034", "source": "feat/687-plan-board-by-state",
           "taken": [{"id": "CR-033", "on": ["claude/agitated-dhawan-7b08ac", "feat/687-plan-board-by-state"],
                      "clash": false}]}
  },
  "pull_requests": true,
  "unread": null,
  "remote_branches": "github",
  "warnings": []
}
```

Added: `ids.<kind>.taken`, `remote_branches` (`github` or `fetched`). Kept: every other key and its meaning;
`source` now names a branch or `<branch> (#N)` for a pull request whose head branch is in the same repository
(`#N` for a cross-repository one or when the head branch is unknown).

## Exit

0 when the state was read (clashes included); 2 outside a git repository, when `--root` cannot be entered, or on an
ADR file name git quotes even with `core.quotepath=off`.
