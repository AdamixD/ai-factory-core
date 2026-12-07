# Review record: 296-manifest-digest-allowlist

## Round 1 – 2026-12-07 – `34a500c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | specs/296-manifest-digest-allowlist/spec.md:60 | SC-002 | SC-002 has no recorded result: the Sources table names only the findings without the configuration, not the clean run with it. | fixed in `baad47a` |
| R1-2 | P3 | standards | scripts/ci/scan_secrets.sh:31 | – | The managed `scan_secrets.sh` and `.gitleaks.toml` cite ADR-0057 and ADR-0067 without the `core` prefix, which is ambiguous in product CI. | fixed in `baad47a` |

Verdict: pass with remarks

## Round 2 – 2026-12-07 – `baad47a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-07 – `987ffc5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
