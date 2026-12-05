# Review record: 168-secret-scanning

## Round 1 – 2026-12-05 – `65e628c`

Axes: spec, standards

Reviewers: sequential, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | .github/workflows/ci.yml:41 | FR-001 | The choice of the scanned range (pull request, push, new branch or unknown `before`, manual run) lives in inline bash of two workflows and has no automated test; only a manual run in tasks.md T011 covers it. | fixed in `89b5b46` |
| R1-2 | P1 | spec | stacks/common/template/docs/runbooks/bootstrap.md:17 | FR-010 | FR-010 says a private repository records its choice, but the runbook only states that a private repository has no secret scanning; nothing tells the maintainer to record the choice. | fixed in `89b5b46` |
| R1-3 | P3 | spec | specs/168-secret-scanning/spec.md:40 | – | The clarification says `key` as a whole part "between underscores", while the plan and the script also split on `-` and `.`. | fixed in `89b5b46` |

Verdict: blocked

## Round 2 – 2026-12-05 – `89b5b46`

Axes: spec, standards

Reviewers: sequential, claude-opus-5-5

No findings.

Verdict: pass
