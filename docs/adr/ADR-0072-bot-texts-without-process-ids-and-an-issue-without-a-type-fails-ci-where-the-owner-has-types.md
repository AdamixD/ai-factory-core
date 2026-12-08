---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041, ADR-0043
---
# ADR-0072 Bot texts without process IDs, and an issue without a type fails CI where the owner has types

## Context and Problem Statement
The maintainer read core's pull requests and issues on GitHub before v0.3.0 (T-38, #355) and
found two kinds of noise:

- **Bot texts cite the process, not the reader's next step.** The review comment of
  `scripts/ci/review_summary.py` reads "AI review (advisory)", "lean path, ADR-0019" and ends
  with "The AI review is advisory (ADR-0010, ADR-0041): it judges what CI cannot check; the
  maintainer decides the merge." ADR-0041 ("Review comment") prescribes that wording, and FR-43
  says the comment is "worded as advisory". The sync issue and sync pull request bodies of
  `factory sync --pr` and the skill-drift issue cite ADR numbers in the same way.
- **Issues carry their kind twice or not at all.** About 15 core issues had no type but a `bug`
  or `documentation` label, filed from product sessions with `gh issue create --label bug`;
  others had both; old titles carried `fix:` and `feat:` prefixes. ADR-0040 already rules out
  labels that repeat the types, but CI `Issue type` lets an issue without a type pass, because
  ADR-0043 allows untyped issues for an owner without types – so nothing named the gap.

What do the bot texts say, and how is an issue without a type caught?

## Decision Drivers
- The maintainer wants the full review result in the pull request: what passed and what did
  not, per axis and per finding, and the earlier rounds (his words: "I don't want to lose the
  summary – on the contrary, I want detailed information on how the review went").
- Words aimed at the process – "advisory", ADR and FR IDs, the justification of the comment –
  do not help the reader act.
- An issue's kind is read by the router and CI only from its type (ADR-0040, ADR-0043).
- An owner without issue types must keep working (ADR-0043).

## Considered Options
1. Keep the full review comment, drop only "advisory", the IDs and the footer; CI `Issue type`
   fails on an untyped issue where the repository offers types; a SHOULD rule GR-GIT-007
2. A two-line review comment (heading and one record line)
3. As 1, with the untyped issue only named by the router, not by CI

## Decision Outcome
Chosen option: 1, by the maintainer on 2026-12-08 (relayed by the coordinating session of
v0.3.0).

### Review comment (refines ADR-0041, "Review comment")
- Heading `### AI review: <verdict>` – `passed`, `passed with remarks` or `blocked` from the
  last round's verdict, `no round yet` without one – instead of "AI review (advisory)".
- The content of ADR-0041 stays: the gate result, the record line (round, SHA, kind, scope,
  verdict, where the record is), the table per axis, the findings of the last round, the
  findings overridden, deferred or moved to a Bug in earlier rounds, earlier rounds folded.
- No word "advisory", no ADR, FR or NFR IDs, and no footer that justifies the comment. The lean
  path is named as such ("record: the pull request description (lean path)").
- Never "approved" (unchanged). The marker `<!-- af-review -->`, the deterministic rendering
  and the permissions stay as ADR-0041 decides.
- The meaning of "advisory" in ADR-0016, ADR-0030, ADR-0041 and ADR-0058 is unchanged: the
  review is not a gate by itself; only the comment stops saying so.

### Other bot texts
The sync issue and sync pull request bodies of `factory sync --pr` and the skill-drift issue of
`scripts/fastapi_skill_drift.py` say what happened and what to
do, without IDs aimed at the process. A rule ID the reader acts on (`GR-GIT-005`) and a runbook
path stay.

### Issues (refines ADR-0043, "Fallback")
- CI `Issue type` (`scripts/ci/check_issue_type.py`) fails when the branch's issue has no type
  and the repository offers issue types; the message names `gh issue edit <n> --type …`. Where
  the repository offers none, an untyped issue passes as before.
- GR-GIT-007 (SHOULD, `policies/git/POLICY.md`): an issue's kind is its type, never a label,
  and its title has no Conventional Commits prefix. It reaches every product through sync.
- `docs/runbooks/issue-types.md`, "Filing an issue", is the one way to file an issue; `af-ui`,
  `af-triage`, `af-roadmap` and the sync runbook point to it.
- Core's issues were migrated once (types set, the labels `bug`, `documentation` and
  `enhancement` removed and then deleted, prefixes dropped; `specs/355-…/migration.md`).

### Consequences
- Good: the review comment keeps every detail and reads without process vocabulary.
- Good: an issue without a type is named on the first pull request that uses it.
- Bad: a product pull request whose issue has no type turns red until the issue gets one (one
  `gh` command); a product's old untyped issues are cleaned when its session resumes.
- Bad: one more GitHub API call in CI `Issue type`.

### Confirmation
`scripts/tests/test_review_summary.py` asserts the heading, the kept content and the absence of
"advisory" and IDs; `scripts/tests/test_check_issue_type.py` the untyped cases;
`generator/tests/test_product_sync.py` the sync bodies; CI `MUST coverage` is unaffected
(GR-GIT-007 is a SHOULD).

## Pros and Cons of the Options

### 1. Full comment without process words; CI on untyped issues; GR-GIT-007
- Good: the detail the maintainer asked for stays; the gap is caught where work starts.
- Bad: a new failure mode in product CI.

### 2. Two-line review comment
- Good: shortest.
- Bad: the maintainer loses what passed and what did not; rejected by him.

### 3. Router signal only
- Good: no CI change.
- Bad: a product session that skips the router never sees it; the next labelled issue goes
  unnoticed.

## More Information
- Refines ADR-0041 ("Review comment", wording only) and ADR-0043 ("Fallback"); supersedes
  neither. Cites ADR-0040; CR-012 and FR-46 replace FR-43's "worded as advisory".
- Merged as `proposed` in #359 and accepted by the maintainer on 2026-12-08 (#361).
- Issue #355 (T-38, epic E4 #277).
