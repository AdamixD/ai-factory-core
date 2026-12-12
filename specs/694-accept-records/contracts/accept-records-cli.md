# Contract: `scripts/accept_records.py`

## Synopsis

```text
python3 scripts/accept_records.py ID [ID ...] --words TEXT [--question TEXT] [--reject]
        [--item #N|ROW] [--evidence #PR] [--edit FR-NN OLD NEW]... [--no-amend FR-NN]...
        [--date YYYY-MM-DD] [--co-author "NAME <ADDRESS>"] [--footer LINE] [--repo OWNER/NAME] [--json] [--yes]
```

`ID` is `ADR-NNNN`, `CR-NNN`, `FR-NN` or `NFR-NN`. It runs from the repository root (core or a product).

## Output

- **Preview**: a plain list under the heading `Plan (nothing changed – run again with --yes)`:
  - one line per edit, `path: <why>`;
  - for each amendment, an `old:` line and a `new:` line, showing the criterion's changed part with 40
    characters of context;
  - the Task (title, parent, or "reuses #N");
  - the comment, the branch and the title;
  - the FRs that stay `proposed`, each with the line `add FR-NN to the IDs to accept its wording`;
  - finally, the description.
- **`--yes`**: one line per step done (`task #N`, `comment on #N`, `branch …`, `checks: …`, `pushed`,
  `pull request #N <url> at <sha>`), then `Next: af-merge <N>`.
- **`--json`**: `{"mode", "ids", "plan": {...}, "refusals": [...], "done": [...], "pull_request": {"number",
  "url", "head"} | null, "review": {"verdict", "checks": [{"name", "ok", "detail"}]}}`.
- **Refusal**: `Refused: <reason>` per reason on stderr. Nothing is done.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | the preview has something to do, or `--yes` opened the pull request |
| 1 | refused (spec FR-003): nothing written, no `gh` write |
| 2 | cannot read (`gh`, `git`, a register missing) |
| 3 | a step of `--yes` failed, or the mechanical review is `blocked`; the output names what was done |

## The pull request it opens

- **Base**: `develop`.
- **Head**: `docs/<task>-<accept|reject>-<ids>`.
- **Title**: `docs: #<task> <accept|reject> <IDs>[, amend <FRs>]`.
- **Body**:

```markdown
Closes #<task>

Spec: lean path

## What and why
The maintainer accepted <IDs> (<item>[, merged in #<pr> as `<sha>`]) on <date>, in the maintainer's own words "<words>" (recorded under #<item issue>). This records them:
- <ADR>: `status: accepted`, `decision-date: <date>`, its row in `docs/adr/README.md`.
- <CR> `accepted`: <FR> amended in place as the request says: "<old>" becomes "<new>" … Its source gains "<source part>". <FR> stays `<status>`.

<No FR is deprecated. | <FR> becomes `deprecated (→ FR)`.> / No FR changes.

## IDs
<ADR> (accepted); <CR> (accepted); <FR> (<status>, amended).

## Decisions
- Q: <question or "Accept <IDs>?"> → A: Yes, the maintainer, <date> ("<words>").

## How it was checked
<one line per check with its result>; lean path (<n> files).

Review summary: verdict pass; every FR change checked word for word against the change request's quoted text by `scripts/accept_records.py`; no overrides.
Reviewers: scripts/accept_records.py (mechanical check)

Review: round 1 at <sha>, verdict pass

<attribution line, when --co-author is given>
```

## Side effects of `--yes`, in order

1. `gh issue create --type Task [--parent <epic>]`, or reuse of the open issue with the same title.
2. `gh issue comment <item issue> --body …`, skipped when a comment with the marker exists.
3. `git fetch`, `git worktree add -b <branch> <tmp> origin/develop`.
4. Write the files and run the review (research R7).
5. `git commit`, `git push -u origin <branch>`, `gh pr create`.
6. `git worktree remove <tmp>`.
