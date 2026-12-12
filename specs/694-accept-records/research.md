# Research: accept_records.py (#694)

## R1 – Shape: a preview, then `--yes` (as `withdraw.py`)

- **Decision**: Without `--yes` the command prints the plan and changes nothing. With `--yes` it executes the
  plan to an open pull request. It is a managed script, standard library only.
- **Rationale**: The coordinator's answer to Q1. `withdraw.py` (ADR-0082) is the factory's existing gated
  command of the same kind. The preview is what the lead shows next to the maintainer's words.
- **Alternatives**: `--yes` stopping at the local commit, with `af-pr` opening the pull request. Rejected
  (Q1): `af-pr`'s steps add nothing to a status change, and the manual pull requests were opened directly.

## R2 – Reading: reuse the managed parsers

- **Decision**:
  - `check_doc_ids` supplies `cells`, `frontmatter`, `REQ_ROW`, `CR_ROW`, `INDEX_ROW` and the paths;
  - `check_roadmap` supplies `sections`, `parse_items`, `is_epic` and `current_epic`;
  - `withdraw.epic_members` gives an item's epic (a small copy, not an import of `withdraw.py`);
  - `withdrawal_rules.gh_json` and `gh_run` make the `gh` calls with their timeout;
  - `process_rules.INTEGRATION` names the base.
- **Rationale**: One parser per register (#338, #574). A product receives all of these as managed copies.
- **Alternatives**: a shared register library. Rejected as out of scope: the modules above already are the
  shared readers.

## R3 – FR amendments from the CR's quoted text

- **Decision**:
  1. Split the CR's Change cell at each mention `<FR|NFR>-NN's criterion`.
  2. In each part, read the operations in order:
     - `"A" becomes "B"`: replace A by B;
     - `"A" gains "X"`: insert `" " + X` after A;
     - `gains: "X"` or `gains "X"` with no quoted anchor before it: append `"; " + X` at the criterion's end.
  3. In an anchor A, `…` matches the shortest text (regular-expression `.*?`), and the rest is literal.
  4. Each anchor must match exactly once in the criterion, which is the register's fifth cell (Acceptance
     criterion).
  5. `--edit FR-NN OLD NEW` adds a replacement for an FR whose CR text has no operation.
  6. `--no-amend FR-NN` records that an FR the CR names needs no text change: the CR is a pure `add`, or the
     text was already changed in the item's pull request, as in CR-030.
  7. An FR named in the CR's Requirements cell with neither an operation nor one of these flags is refused.
- **Rationale**:
  - CR-031 ("In FR-33's criterion "…" becomes "…"; in FR-54's criterion "read the open pull requests (…)"
    gains "…"") and CR-032 (two `becomes` for FR-65) cover the forms in use.
  - CR-029's `FR-65's criterion gains: "WHILE …"` was appended after `; `: FR-65 shows "…; WHILE the
    Environment secret …".
  - The shortest-match `…` reproduces #682's insertion after "commit statuses)".
  - The command never guesses (spec Assumptions).
- **Check of the rule**: SC-001 replays #678 and #682. Their FR edits come out byte for byte.
- **Alternatives**: fuzzy matching. Rejected: an FR is cited by every spec, and a wrong edit is worse than a
  refusal.

## R4 – The FR's Source and the item

- **Decision**:
  - The Source gains `; CR-NNN (<item>; <ADRs>), accepted <date>, implemented by #<pr>`.
  - `<item>` is `US-55, #622` for a roadmap row (row ID, issue) and `Bug #673` for an issue without a row.
    The issue's type comes from `gh`, `Task #N` or `#N` otherwise.
  - `<ADRs>` are the ADR IDs in the CR's Origin cell, ascending. With none, the `; ` part is left out.
  - `#<pr>` is the merged pull request into the integration branch among the issue's
    `closedByPullRequestsReferences`. With none, `, implemented by #<pr>` is left out.
  - The item comes from:
    - for a CR: the last `#N` of its Issue cell;
    - for an ADR: a CR of the same call that cites it in its Origin; else the ADR's own text, by its one
      `specs/<issue>-…` path (the spec directory names its issue, ADR-0004) or its one `roadmap <row>`
      mention (ADR-0116 says "roadmap T-96"); else the one roadmap row that cites it. A row that only
      mentions an ADR, as T-107 mentions ADR-0115, does not count when the ADR names its own spec or row;
    - `--item #N|<row ID>` overrides both.
  - An FR named with `--evidence #PR` becomes `implemented`, and its Source gains `; accepted by the
    maintainer <date>, implemented by #PR`. Named without `--evidence`, it becomes `accepted` and its Source
    gains `; accepted by the maintainer <date>`.
- **Rationale**: These are the exact strings of #678 and #682, and of FR-54's earlier "accepted by the
  maintainer 2026-12-09".

## R5 – Task, comment, branch, title, description

- **Decision**:
  - **Task title**: `Record the acceptance of ADR-0118 and CR-032` or `Record the rejection of …`. IDs are
    listed as ADRs, then CRs, then FRs, joined "A, B and C".
  - **Task parent**: the epic row that precedes the item's row in its section, through `epic_members`; for an
    item without a row, the current epic (`check_roadmap.current_epic`); none without a roadmap.
  - **Task body**: the words, the question, what will be recorded, and "Recorded by `scripts/accept_records.py`
    (lean path)."
  - **Comment**: `The maintainer accepted <IDs> on <date>, in the maintainer's own words: "<words>"` +
    `(to the question "<question>")` when one is given + `. Recorded in #<task>.` and the marker
    `<!-- af-accept-records #<task> -->`. The marker makes a re-run skip the comment.
  - **Branch**: `docs/<task>-<accept|reject>-<ids lowercased, joined by ->`, cut to 60 characters at a hyphen.
  - **Title**: `docs: #<task> accept ADR-0118 and CR-032, amend FR-65`. When it is over 70 characters, it keeps
    the first IDs and ends "and N more".
  - **Description**: the sections of #682: Closes, Spec: lean path, What and why, IDs, Decisions, How it was
    checked, Review summary, Reviewers, the Review line, and the attribution line.
- **Rationale**: The manual precedents. Typed sub-issues follow ADR-0043. The task without a type when the
  owner has none follows `withdraw.create_task`.

## R6 – Worktree and git

- **Decision**:
  1. `git fetch origin <integration>`.
  2. `git worktree add -b <branch> <tmp>/accept-records-<task> origin/<integration>`.
  3. Write the edits in the worktree, then commit with the subject equal to the title. The body is the
     `Co-Authored-By` trailer when `--co-author` is given. An agent passes `--co-author "<name> <address>"`;
     a human omits it.
  4. `git push -u origin <branch>`; the pre-push hook runs as usual.
  5. Open the pull request with `gh pr create --base <integration> --head <branch> --title … --body-file …`.
  6. Remove the worktree with `git worktree remove`.
  - **Re-run**: a branch that already exists on `origin` or locally is reused in a new worktree. Its tip must
    hold the same edits; otherwise the command refuses and names it.
- **Rationale**: The lead's checkout keeps its state (spec Assumptions). A worktree is the factory's way to
  hold a second branch (af-orchestrate).

## R7 – Mechanical review (the review of a status pull request)

- **Decision**: In the worktree, after the edits, the verdict is `pass` only if all of these hold:
  1. Each file re-read gives the planned new text: the frontmatter status and date, each index row's status
     equal to its ADR's, each CR status, each FR status and Source.
  2. For each amendment, the new text is present once and the replaced text is absent.
  3. `git diff --name-only origin/<integration>` lists only paths under `docs/adr/` and `docs/requirements/`.
  4. `scripts/ci/check_doc_ids.py --base origin/<integration>` exits 0.
  5. `scripts/ci/check_roadmap.py --head-branch <branch>`, with the description in its body variable, exits 0.
  6. Where `scripts/tests/test_core_citations.py` and `test_deprecated_citations.py` exist (core), they pass.
  7. After the commit: `check_spec_artifacts.py --base origin/<integration> --head-branch <branch>`,
     `check_commits.py --title <title> --range origin/<integration>..HEAD --head-branch <branch>` and
     `check_review_record.py --base … --head-branch …` with the description in its body variable all exit 0
     (spec SC-004).

  The description's "How it was checked" lists each check with its result. The command writes
  `Review summary: verdict pass; …`, `Reviewers: scripts/accept_records.py (mechanical check)` and
  `Review: round 1 at <short sha>, verdict pass`. The Review line names the commit of step 7. Otherwise the verdict is `blocked` and the command stops
  before the push (exit 3).
- **Rationale**: Q2. CI `Review record` reads only the Review line on the lean path (ADR-0041), and the
  pattern accepts it.

## R8 – The consistency check

- **Decision**: `check_consistency.py` gains `ACCEPTANCE_PREFIXES = ("Record the acceptance of", "Record the
  rejection of")`. The `no-row` exemption covers `DEFERRED_PREFIX`, `WITHDRAWAL_PREFIX` and these.
  `accept_records.py` imports the prefixes for its titles.
- **Rationale**: Q3. The manual pull requests each showed `no-row #<own task>`, and `release.py prepare`
  refuses while drift exists (ADR-0076 rule 6).

## R9 – ADR-0121

- **Decision**: ADR-0121 "The maintainer's status decisions are recorded by one command whose mechanical check
  is the review of the status pull request", `proposed`, refining ADR-0041 (who reviews a lean pull request);
  it follows ADR-0082's preview-and-yes pattern without changing it. ADR-0121 is the coordinator's allocation.
- **Rationale**: It changes who reviews a class of pull requests, so it needs a recorded decision
  (constitution: Decisions Are Recorded).
