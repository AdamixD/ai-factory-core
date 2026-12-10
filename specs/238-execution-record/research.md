# Research: the execution record at af-pr (spec 238)

## R1 – Wrap the branch summary, do not map it
- **Decision**: the record is an envelope (`schema`, `version`, feature, branch, base, head, times) around the
  summary's tool objects copied unchanged, the summary's gaps and a step timeline of its own.
- **Rationale**: the tool objects are the one shape T-68 tests; mapping them would give US-19 a second shape
  to trust. `summary_version` tells the reader which tool-object shape it holds; the envelope's `version`
  moves only when the envelope breaks.
- **Alternatives**: the raw summary plus `feature` (no own version, the reader would depend on T-68's
  version alone); a flatter shape (drops the attributed / unattributed split FR-38 asks for).

## R2 – A record commit keeps the review round
- **Decision**: `check_review_record.commits_after` and `fix_problem` exclude, beside the record path
  `specs/<f>/review.md`, its sibling `specs/<f>/usage.json`; `factory_status.read_review` calls the same
  `commits_after`, so `covers_head` follows without a change there.
- **Rationale**: the record measures the branch, it changes no behaviour, and FR-38 forbids it to need a new
  round. Only the record's own spec directory is excluded: a `usage.json` elsewhere is an ordinary change.
- **Alternatives**: write the record before the review (it would be stale after every round); a separate
  exemption list in CI (two rules for one idea).

## R3 – Commit fallback by author date over the branch's own commits
- **Decision**: `git log --reverse --no-merges --format=%H %aI --name-status HEAD --not <base>`; the first
  commit adding `spec.md`, `plan.md`, `tasks.md` of the feature; implement = the first commit at or after the
  tasks commit (in that order) that changes a path outside `specs/<feature>/`.
- **Rationale**: author dates survive a rebase; `--not <base>` leaves out the base's commits a merge brought
  in; merges are left out because a base merge changes paths outside the spec directory.
- **Alternatives**: committer dates (rewritten by a rebase); `merge_base..HEAD` (the same set, but reads the
  base's commits after a base merge whose merge base moved).

## R4 – The feature directory
- **Decision**: `process_rules.new_spec_dirs(diff merge_base..HEAD, existing at merge_base)`, the rule CI
  `Spec artefacts` and `Review record` use; exactly one, else exit 2.
- **Rationale**: one definition of "the branch's feature" across the checks and the record.

## R5 – No session id or path in the record
- **Decision**: the record copies only the summary's tool objects and gaps; T-68's summary holds no session
  id, working directory or text (spec 468 FR-008). The record adds the spec directory's name, the branch and
  base names and the head SHA. The base is recorded as given (`origin/develop`), not as a path.
- **Check**: the tests search the record and the line for the fixtures' `SENTINEL` text, the session ids and
  the temporary directory's path.
