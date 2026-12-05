---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0054 Deferred review findings shown by the router and due at the stage gate

## Context and Problem Statement
ADR-0041 sends every P2 and P3 review finding that the author does not fix to one issue per
pull request: type Task, titled `Deferred review findings of #<issue>` (`af-pr` step 5).
Nothing brings these issues back after the merge:
- `af-factory` lists open issues only in core on `develop`. In a product it names open bugs,
  but not these Tasks.
- No skill plans them, and no rule says when they fall due.

Evidence:
- **Pilot AdamixD/ai-factory-formula-maker:**
  - eight such issues opened in 28 hours (#7, #9, #13, #15, #21, #25, #27, #30), about
    16 P2 and 16 P3 findings, none touched since;
  - some findings are stale (#21 R2-1) or duplicated (#13 R5-2 and #27 R3-7);
  - P2 UI defects were locked into visual baselines (#13 R5-1);
  - authors write due points in prose ("before the P2 acceptance of the prototype", #27)
    that nothing enforces;
  - three of the eight have a parent epic.
- **Core:** #92 and #111 were closed only because the maintainer picked them from the list.
- **Releases:** neither repository has released; the pilot's proof of concept stops after P3.

Where do deferred findings come back, and when are they due?

## Decision Drivers
- No finding is lost silently (ADR-0041); a list nobody is made to read is lost in practice.
- The cost per pull request stays as it is; any new duty falls where a finding becomes
  expensive: the product owner's acceptance at P2 and the derivation of the model at P3.
- A gate that a script can report, not only a skill step.
- Works for owners without issue types (ADR-0043).

## Considered Options
1. Router visibility, with the findings due at every stage move of a product.
2. Router visibility only.
3. Due at the release (`develop → main`).
4. Due at the end of the story's epic.

## Decision Outcome
Chosen option: "1", because the stage gate is where an unresolved finding starts to cost:
it reaches the product owner's acceptance, the baselines and the derived model. Visibility
alone is what failed in #133, and no product has a release flow yet. The gate comes rarely,
so the cost per pull request is unchanged.

- **Recognition.** A deferred-findings issue is an open issue whose title starts with
  `Deferred review findings of`, whatever its type. Its type stays Task (ADR-0040). A finding
  in it that violates an FR or NFR goes through `af-triage` to its own Bug and is marked
  "moved to #N" in the Task.
- **Router.** `factory_status.py` reports `github.open_deferred`, the count (`null` without
  GitHub, never read as zero). With a count above zero, `next` ends with an entry that lists
  them. The maintainer decides whether one goes first, as with open bugs. This applies in
  products and in core.
- **Gate.** In a product with open deferred-findings issues, `factory_status.py` reports the
  gate `deferred-findings`, blocking `stage`. `af-roadmap` does not move the stage while
  it is closed. Each finding is resolved in one of three ways:
  - fixed, by a commit;
  - closed with a reason, obsolete included;
  - moved to a named roadmap item or issue of the next stage. A move to another
    deferred-findings issue does not count.

  Duplicates may be consolidated. An issue is closed when all its findings are resolved, and
  issues change only on the maintainer's yes. Core has no stages and no gate.
- **Unchanged from ADR-0041.** Every P2 and P3 finding the author does not fix goes to the
  issue, P3 included; the sorting happens once, at the gate.
- **Parent.** `af-pr` makes the deferred-findings issue a sub-issue of the story issue's
  parent epic when there is one (ADR-0040).
- **Requirements.** FR-04 and FR-25 are unchanged; FR-26's stage gates gain this condition.
- **Implementation:** core issue #133:
  - `scripts/factory_status.py` and its tests;
  - `af-factory` (the `stage` block kind), `af-roadmap` step 2 and `af-pr` step 5;
  - `skills/af-factory/references/status.md`;
  - the evals `en-open-deferred`, `pl-gate-deferred-refusal` and `en-defer-remarks`.

### Consequences
- Good: the router names every open deferred finding, and none reaches the next stage
  unexamined. Stale and duplicated findings are cleared in one sitting.
- Good: the per-pull-request flow of ADR-0041 is unchanged.
- Bad: a stage move can wait on a batch of findings (in the pilot, eight issues). The
  resolution "closed with a reason" keeps the triage short but can become a rubber stamp.
- Bad: recognition by title breaks if someone renames an issue.

### Confirmation
- `scripts/tests/test_factory_status.py`: the count by title prefix, `null` without GitHub,
  the `next` entry, the gate in a product and none in core.
- Evals: `af-factory` `en-open-deferred`, `af-roadmap` `pl-gate-deferred-refusal`, `af-pr`
  `en-defer-remarks` with the parent epic.
- Pilot (vault F1.11): the next stage move resolves its open issues. Revisit if the triage
  becomes a rubber stamp, or if more than about ten issues pile up between gates. The
  epic-end option (4) is the next step then.

## Pros and Cons of the Options

### 1. Router visibility and the stage gate
- Good: due where the cost starts; rare; checkable in a script and enforced by a skill.
- Bad: findings batch up until the gate.

### 2. Router visibility only
- Good: cheapest; nothing blocks.
- Bad: what #133 reports, a count nobody acts on.

### 3. Due at the release
- Good: the latest moment before users see the product.
- Bad: no product releases today, and the pilot never will, so the rule would never run. By
  then the findings are in the baselines, the model and the backend.

### 4. Due at the end of the epic
- Good: smaller batches; the epic's progress shows them.
- Bad: needs a parent on every issue, and docs tasks have no epic. In the pilot, the end of E1
  and the P1 → P2 gate coincide anyway.

## More Information
- Accepted by the maintainer on 2026-12-04 ("akceptuję") after the decision merged as
  `proposed` with its implementation in #150 (issue #133); acceptance recorded in issue #156.
- Core issue #133. Grilled with the maintainer on 2026-12-04, with an independent critical
  analysis by a subagent:
  - visibility like open bugs;
  - the findings due at the stage gate, enforced by the router and `af-roadmap`;
  - P3 findings still deferred;
  - a parent epic;
  - recognition by title, type Task;
  - a new ADR.
- Supplements ADR-0041 (deferred findings) and the stage gates of FR-26; ADR-0041 is not
  rewritten.
- Related: ADR-0040, ADR-0043; FR-04, FR-25, FR-26.
