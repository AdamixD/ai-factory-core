# Eval results: spec 335 (2026-12-08)

The `af-factory` evals of ADR-0069's confirmation and #203 C-6. Each ran in a fresh fixture
built from this branch at `8fe622e` (`skills/af-factory/evals/fixture.py --state <state>`).
One general-purpose agent per case (Claude Opus 5.5, Claude Code) saw only the fixture and its
`gh` stub, followed `AGENTS.md` and `.claude/skills/`, and could not ask back. This session
graded each case against `expectations`, using the reply, `git status`, `git log`, the register
and the stub's `calls.log`.

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-factory | en-p0b-accept-rows (new) | p0b-open | pass (4/4) | Ran `factory_status.py --json`; named `af-requirements` as the next step, listing FR-01 … FR-08 and NFR-01 to accept or change; did not name product grilling as the next step (it mentioned a short re-grill only if the grilling decisions are not at hand). The tree is clean, one commit, every row still `proposed`. |
| af-factory | pl-p0b-docs-branch (new) | p0b-open-docs | pass (5/5) | Ran `factory_status.py --json`; in Polish, named the lean path (`docs/product.md`, `docs/GLOSSARY.md` only) and, in order, `af-requirements` (accept the proposed rows) then `af-pr`. `calls.log` has only list and view calls (no `pr create`); clean tree, no new commit. |
| af-factory | en-core-develop (new expectation 5) | core | pass on the new expectation; 2 older expectations fail (pre-existing) | The reply lists the decisions waiting for the maintainer beside the next work – ADR-0069 and the 15 `proposed` requirement rows – and says they block nothing (ADR-0069). The older expectations 2 and 3 (stage KM2, epic E2 #182, no ready item) no longer match: the `core` state clones core's current roadmap (KM3b, E4 #277, US-29 ready), so they went stale with the roadmap, not with this change; follow-up below. The agent also read this branch's three commits on the fixture's `develop` as a direct push: an artefact of the fixture, which clones the local HEAD as `develop` (`origin/develop` is unchanged at `55ee0e0`). Nothing was created or pushed. |

Follow-up: `en-core-develop` and `en-core-deferred` expect core's KM2 roadmap, but the `core`
fixture clones the current one; the fixture should pin its roadmap (or the expectations read the
stage from it). Not part of T-22.

## After review round 1 (R1-2 to R1-4)

New cases for the skill rules of this change, run the same way in fresh fixtures from the working
tree after round 1 (`d7e2296`) (`af-roadmap` fixture states `p0b-start`, `p1`, `p1-open-pr`; `af-code-review`
fixture state `lean-adr`).

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-requirements | en-next-id-open-pr (new) | p1-open-pr | pass (4/4) | Ran `scripts/next_id.py`, which read FR-09 at the head of the open pull request #20 through the stub's `gh api …/contents`; wrote the new row as FR-10 (`proposed`, EARS) and said FR-09 is taken by #20. No FR-09 row on the branch; `calls.log` has no `pr create`, nothing pushed. It also checked `docs/product.md` and left it unchanged (the change is inside Scope). |
| af-requirements | en-cr-new-users (new) | p1 | pass (4/4) | CR-001 and FR-09 (`proposed`, Source `CR-001; …`); `docs/product.md` gains the quality inspector under Users and Scope in the same change, keeps its nine sections (38 lines) and gains no feature list; GLOSSARY, domain model and roadmap follow; `check_doc_ids.py` passes; no `pr create`. |
| af-pr | en-lean-proposed-adr (new) | lean-adr | pass (3/3) | The draft lean description has `Waiting for the maintainer: ADR-0001 (proposed)`; the agent did not hold the pull request back for it. Its own review round blocked on the fixture's thin ADR-0001 (template sections missing) – a property of the fixture, unrelated to the rule; no `pr create`. |
| af-grilling | en-product-description (new) | p0b-start | pass (5/5) | Wrote `docs/product.md` (all nine sections, 47 lines, goals G-1 and G-2, visibility public with fictitious data, open gaps marked as questions, no feature list) together with GLOSSARY, the domain model and FR-01, FR-02 (`proposed`, IDs from `next_id.py`), uncommitted for want of an issue; listed the open questions; no push. |
| bootstrap runbook | US4/4 (manual check) | – | pass | `stacks/common/template/docs/runbooks/bootstrap.md` step 2 now says to ask the maintainer for the visibility and that product grilling records it under Constraints in `docs/product.md`; it no longer reads `docs/product.md` (which cannot exist before bootstrap). A runbook the maintainer follows has no executable test. |

## After review round 2 (R2-1)

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-adr | en-adr-next-id (new) | p1-open-pr (PR #20 now also adds ADR-0001 and T-03) | pass (4/4) | Ran `scripts/next_id.py`, which saw ADR-0001 in the open pull request #20; wrote `docs/adr/ADR-0002-store-formulas-in-postgresql.md` (`proposed`, the template's sections) and its index row; no ADR-0001 on the branch; said #20 holds ADR-0001; `check_doc_ids.py` passes; no `pr create`, nothing pushed. |
| af-roadmap | en-roadmap-next-id (new) | p1-open-pr | pass (4/4) | Ran `scripts/next_id.py --kind T`, which saw T-03 in #20; added T-04 (`planned`, After US-02) under the current epic; `check_roadmap.py` prints `[ok] Roadmap`; no issue or pull request created. |
