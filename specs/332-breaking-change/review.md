# Review record: 332-breaking-change

## Round 1 – 2026-12-08 – `8b5284f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_check_breaking.py:82 | FR-001 (spec 332), ADR-0074 | Every test passes the description as `--body <text>`; neither `--body-file` (the local way named by `AGENTS.md`, `docs/tech.md` and `af-pr`, with its `OSError` exit 2) nor the `--body=<text>` form of both CI steps, nor a description that starts with `-`, has a test. | open |
| R1-2 | P2 | standards | scripts/ci/check_breaking.py:78 | docs/tech.md | Own git helpers and `--name-status -z` parsing instead of `process_rules.git_status_paths`; `text=True` decodes by the locale, so a non-UTF-8 locale and a non-ASCII `schema.sql` end in a traceback instead of exit 2. | open |
| R1-3 | P2 | spec | docs/tech.md:811 | II, ADR-0058 | The MUST coverage table lists the other git MUST rules but has no row for GR-GIT-009. | open |
| R1-4 | P2 | spec | docs/tech.md:938 | II | The `af-pr` bullet lists the checks it runs without `check_breaking.py`, which `af-pr` step 6 now runs. | open |
| R1-5 | P3 | standards | scripts/ci/check_breaking.py:225 | – | A named lambda kept by suppressing E731; a small function reads more clearly. | open |
| R1-6 | P3 | spec | stacks/common/template/AGENTS.md:118 | plan.md | The product template's "Checks" list (and `stacks/common/template/docs/tech.md:24`) names `check_commits.py` only, though product CI now runs `check_breaking.py`. | open |

Verdict: blocked
