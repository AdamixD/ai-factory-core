# Review record: 332-breaking-change

## Round 1 – 2026-12-08 – `8b5284f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_check_breaking.py:82 | FR-001 (spec 332), ADR-0074 | Every test passes the description as `--body <text>`; neither `--body-file` (the local way named by `AGENTS.md`, `docs/tech.md` and `af-pr`, with its `OSError` exit 2) nor the `--body=<text>` form of both CI steps, nor a description that starts with `-`, has a test. | fixed in `11a9a60` |
| R1-2 | P2 | standards | scripts/ci/check_breaking.py:78 | docs/tech.md | Own git helpers and `--name-status -z` parsing instead of `process_rules.git_status_paths`; `text=True` decodes by the locale, so a non-UTF-8 locale and a non-ASCII `schema.sql` end in a traceback instead of exit 2. | fixed in `11a9a60` |
| R1-3 | P2 | spec | docs/tech.md:811 | II, ADR-0058 | The MUST coverage table lists the other git MUST rules but has no row for GR-GIT-009. | fixed in `11a9a60` |
| R1-4 | P2 | spec | docs/tech.md:938 | II | The `af-pr` bullet lists the checks it runs without `check_breaking.py`, which `af-pr` step 6 now runs. | fixed in `11a9a60` |
| R1-5 | P3 | standards | scripts/ci/check_breaking.py:225 | – | A named lambda kept by suppressing E731; a small function reads more clearly. | fixed in `11a9a60` |
| R1-6 | P3 | spec | stacks/common/template/AGENTS.md:118 | plan.md | The product template's "Checks" list (and `stacks/common/template/docs/tech.md:24`) names `check_commits.py` only, though product CI now runs `check_breaking.py`. | fixed in `11a9a60` |

Verdict: blocked

## Round 2 – 2026-12-08 – `11a9a60`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/tests/test_check_breaking.py:229 | FR-46, ADR-0030 | The UTF-8 fix of R1-2 has no test that fails without it: setting `LC_ALL=C` in a running process does not change its decoding, and the core S1 case never decodes the non-ASCII `schema.sql`; only `product_signals` does. The test passes against the pre-fix script. | fixed in `5e9a769` |
| R2-2 | P3 | spec | specs/332-breaking-change/plan.md:23 | plan | The Constraints line says the script reads paths with `-z`; it now reads them through `process_rules.git_status_paths` and `git_paths` (`core.quotepath=off`) and exits 2 on a quoted path. | fixed in `5e9a769` |

Verdict: blocked

## Round 3 – 2026-12-08 – `5e9a769`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
