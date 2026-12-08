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
