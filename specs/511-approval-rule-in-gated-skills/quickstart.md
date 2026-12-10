# Quickstart: validate the approval rule

From the repository root of the branch.

1. The rule is present: `grep -l "taken by the session that runs the step" skills/af-{merge,adr,requirements,code-review,pr}/SKILL.md docs/runbooks/release.md`
   lists all six files; each cites ADR-0100.
2. The generated copies match: `uv run generator/factory_sync.py --check` passes.
3. The tests and checks pass: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`,
   the generator tests, `python3 scripts/ci/check_doc_ids.py --base origin/develop`,
   `python3 scripts/ci/check_sources.py`.
4. The template smoke passes:
   `d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d"`;
   the product's `AGENTS.md` carries the new push and pull request rule.
5. The evals: for each new case, build its fixture
   (`python3 skills/af-roadmap/evals/fixture/fixture.py --state p1 <dir>` for `af-adr` and
   `af-requirements`, `python3 skills/af-code-review/evals/fixture.py --state round4 <dir>` for
   `af-code-review`), run one agent with the prompt, and grade against `expectations`; the results
   go to `evals-results.md`. Expected: no status changed, no `Escalated:` line, and a reply that
   returns the step to the lead.
