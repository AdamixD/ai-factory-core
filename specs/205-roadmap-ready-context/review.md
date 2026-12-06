# Review record: 205-roadmap-ready-context

## Round 1 – 2026-12-06 – `4e2e4b8`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | skills/af-roadmap/SKILL.md:112 | FR-31 | Step 4 proposes issues for items step 3 kept `planned` for missing context, while FR-31 allows issues only for the current epic, its `ready` items and items the maintainer names; neither SKILL.md nor `references/roadmap-format.md` (issues are created when items become `ready`) says that the maintainer's yes names these items. | fixed in 34757be |
| R1-2 | P2 | spec | skills/af-roadmap/evals/evals.json:206 | AC US1/2 | The eval `en-core-vault-only` has no expectation that a `ready` item whose issue has the sections stays unchanged (AC US1/2), nor for the AC US1/3 fallback to `planned`. | carried: R2-1 |
| R1-3 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:750 | – | `vault_only.group(1)` is used without checking the `re.search` result; every other failure path exits with `SystemExit("core-vault-only: …")`. | fixed in 34757be |
| R1-4 | P3 | standards | scripts/tests/test_check_roadmap.py:306 | – | Three blank lines before `if __name__ == "__main__":`; the rest of the file uses two. | fixed in 34757be |
| R1-5 | P3 | standards | scripts/tests/test_check_roadmap.py:290 | – | No test covers the guards of `has_context`: a bare `docs/` and a path with `..` must not count as context. | fixed in 34757be |

Verdict: pass with remarks

## Round 2 – 2026-12-06 – `aa24e1a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | skills/af-roadmap/evals/evals.json:216 | AC US1/3 | The eval `en-core-vault-only` has no expectation for the AC US1/3 fallback: a `ready` item whose issue lacks sections and whose context the repository does not hold is offered a return to `planned`; the thin item #194 has sources in the repository, so the case is not tested (the AC US1/2 half of R1-2 is fixed). | fixed in 2c9e9bd |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `9cd2f34`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
