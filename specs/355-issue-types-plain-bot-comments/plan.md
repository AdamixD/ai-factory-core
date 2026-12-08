# Implementation Plan: Issue types instead of labels, and plain bot comments

**Branch**: `chore/355-issue-types-plain-bot-comments` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

A one-off migration types every core issue, removes the labels that repeat the types and drops
commit prefixes from titles (done on GitHub, listed in [migration.md](migration.md)). One way to
file an issue is written down in `docs/runbooks/issue-types.md` and named by every skill and
runbook that files one; GR-GIT-007 carries the rule into every repository; CI `Issue type` fails
an untyped issue where the repository offers types. The review comment keeps its full content
but drops "advisory", the IDs and the footer; the sync and skill-drift texts drop their IDs.
ADR-0072, CR-012 and FR-46 record the decisions.

## Technical Context

**Language**: Python 3 standard library (checks, summary, sync, tests); Markdown (skills,
runbooks, policy, ADR).
**Dependencies**: `gh` (REST for the issue, GraphQL `repository.issueTypes` for the offered
types).
**Testing**: `python3 -m unittest discover -s scripts/tests` (`test_review_summary.py`,
`test_check_issue_type.py`, `test_factory_dashboard.py`, `test_fastapi_skill_drift.py`);
`generator/tests/test_product_sync.py`.
**Constraints**: `review_summary.py`, `check_issue_type.py` and the review workflow are managed
files: products get the changes with their next sync. The marker `<!-- af-review -->` stays,
so the comment of a pull request opened before the change is edited in place.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; the maintainer's decisions in Clarifications |
| II. `docs/` is the living state | Pass – `docs/tech.md`, runbooks, CR-012 / FR-46 in this pull request |
| VI. Guardrails | Pass – GR-GIT-007 is a SHOULD (no MUST check needed); CI `Issue type` enforces it where types exist |
| VII. Decisions are recorded | Pass – ADR-0072 `proposed`; the maintainer sets its status |
| VIII. English | Pass; the maintainer's quoted words are translated by the coordinator as relayed |

## Design decisions

1. **Migration** (done before the check lands): every issue without a type gets Bug (a
   defect), User Story (new behaviour, the old `feat:` items) or Task; typed issues keep their
   type; `bug`, `documentation`, `enhancement` are removed from issues (the coordinator then
   deleted the labels); a Conventional Commits prefix is dropped and the next letter
   capitalised unless the title starts with an identifier such as `af-pr`.
2. **Filing an issue** (`docs/runbooks/issue-types.md`): `gh issue create --type …`, plain
   title, `--repo <owner>/ai-factory-core` from a product, fallback without `--type` only when
   `gh` refuses the type. `af-ui` (step 5), `af-triage` (step 5), `af-roadmap` (steps 4 and 5)
   and `docs/runbooks/product-sync.md` point to it. The two scripts that file issues
   (`generator/factory/product.py`, `scripts/fastapi_skill_drift.py`) already set Task.
3. **GR-GIT-007** in `policies/git/POLICY.md` (MINOR bump 0.1.3 → 0.2.0), generated into
   `.claude/rules/af-git.md` and every product's rules by sync.
4. **CI `Issue type`**: when the REST answer has no type, one GraphQL call reads the
   repository's enabled issue types; none → pass (ADR-0043); some → fail with
   `gh issue edit <n> --type "<first allowed type>"`; a GitHub error → fail. A typed issue
   makes no second call.
5. **Review comment** (`review_summary.py`): `heading(verdict)` gives `### AI review: passed |
   passed with remarks | blocked | no round yet`; pull requests into `main` and exempt sync pull
   requests get `### AI review: not needed` and their line; the footer constant goes; the lean
   record line says "(lean path)". The gate line, record line, per-axis table, findings,
   settled findings and earlier rounds are unchanged, so `factory_dashboard.py`'s regular
   expressions still read verdict, gate and round. The workflow step names and the CI
   init-smoke grep follow.
6. **Other texts**: the sync issue and pull request bodies and the skill-drift issue (body and
   title, which also loses its `chore:` prefix) drop ADR IDs; `GR-GIT-005` and runbook paths
   stay because the reader acts on them.
7. **Records**: ADR-0072 (refines ADR-0041 "Review comment" and ADR-0043 "Fallback"), CR-012
   (FR-43 → FR-46), the ADR index row in the current format, `docs/tech.md`.
