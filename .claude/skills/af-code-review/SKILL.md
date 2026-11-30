---
name: af-code-review
description: "Review the change on a work branch by axes (spec, standards, contract, data), one fresh reviewer per axis, and record the round in specs/<feature>/review.md. Use before a pull request, when asked to review a branch or a change, or when af-pr finds no review of the current HEAD."
---

# af-code-review

The review is the quality gate CI cannot provide (FR-19, ADR-0030; layer L4 of
ADR-0010): does the change do what its spec says, and does it follow the
standards? It judges; it does not repeat CI checks (IDs, commit messages, spec
artefacts, generated files, tests passing).

## Severity

| Severity | Meaning |
|---|---|
| P0 | Violates a MUST rule, the constitution, an accepted ADR or an acceptance criterion; or breaks the contract. |
| P1 | Deviates from the spec; a missing test; a missing `docs/` update for changed behaviour. |
| P2 | Violates a SHOULD rule; maintainability. |
| P3 | Nit. |

Open P0 and P1 findings block the pull request (`af-pr`, CI `Review record`).

## Finding format

One table row per finding, the same for every reviewer and for the record:

```markdown
| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/tech.md:12 | II | Behaviour of X changed; docs/tech.md still describes Y. | open |
```

- **Location**: `path:line` (or `path` for a whole file, `–` for a missing file
  named in the finding).
- **Cites**: the rule, requirement, ADR or principle the finding rests on
  (`GR-GIT-001`, `FR-03`, `ADR-0019`, `II` for a constitution principle, `AC US1/2`
  for acceptance scenario 2 of User Story 1). A finding with nothing to cite is
  at most P2.
- **Status**: `open`, `fixed in <sha>`, or `overridden: <reason>`.

## Steps

1. **Range.** The base is the pull request's base when one exists, else `develop`
   (`main` for a `hotfix/` branch). Run `git fetch origin <base>` and take the
   range `$(git merge-base origin/<base> HEAD)..HEAD`. With no commits in the
   range, report "nothing to review" and stop.
2. **Path and inputs.** Full path: the range adds a spec directory
   `specs/<feature>/`; the inputs are the range and that directory's `spec.md`,
   `plan.md` and `tasks.md`. Lean path (only `docs/` changed, ADR-0019): the
   range and the pull request description (or its draft). Nothing else goes to
   a reviewer: not your own reasoning, not the author's explanations, not the
   conversation (FR-003). A reviewer reads the repository's rules and registers
   that its checklist names.
3. **Axes.** Always `spec` and `standards`. Read `.factory/file-classes.json`
   (written by `factory sync`); list the changed paths with
   `git diff --name-only <range>`. Add `contract` when a changed path matches a
   glob of class `contract`, and `data` when one matches a glob of class `data`.
   When `.factory/factory.yaml` has `ui: web` and a changed path matches a glob of
   class `source`, the report says `UI review: not run (no UI reviewer installed)`.
4. **Run.** When you can start subagents, start the agent `af-reviewer` once per
   axis, all in parallel, each with exactly: the axis, the range, the input
   files of step 2 and the checklist `references/axis-<axis>.md` of this skill
   (`.claude/skills/af-code-review/references/` once generated). Otherwise review the
   axes yourself, one after another, each time reading only the same inputs and
   that axis's checklist. Done when every axis has returned a table of findings
   or `No findings.`
5. **Merge.** Drop duplicates (same location and cause: keep the higher
   severity), number the findings `R<round>-<n>` in severity order, and set the
   verdict: `blocked` (any open P0 or P1), `pass with remarks` (only P2 or P3),
   `pass` (no findings).
6. **Record.**
   - Full path: append a round to `specs/<feature>/review.md` in the format of
     [references/review-record.md](references/review-record.md), with the
     reviewed HEAD SHA (`git rev-parse --short HEAD` before the record commit).
     For each finding still `open` in the previous round, set its status there:
     `fixed in <sha>` when this round no longer finds it, otherwise it appears
     again in this round. Commit the record alone:
     `chore: #<issue> record review round <n>` (NFR-07, the issue from the branch
     name). A commit that changes only `review.md` does not need a new round.
   - Lean path: return the summary (verdict, axes, findings) for the pull
     request description; `af-pr` puts it under "How it was checked".
7. **Report** to the maintainer: verdict, axes run (and the UI line when it
   applies), the findings table, and what comes next: fix the open P0 and P1
   findings as new commits, then a new round.

## Overrides

A finding the maintainer rejects becomes `overridden: <reason>` in the round
where it is open, with the maintainer's reason in their words. Only the
maintainer overrides; never mark a finding overridden or fixed on your own
judgement, and never edit a finding's severity to unblock a pull request.

## Gotchas

- A new commit after a round (other than the record itself or a merge of the
  base) needs a new round; CI `Review record` fails otherwise.
- A finding about something CI already checks is noise; leave it out.
- The review reads the diff of the whole range, not only the last commit.
