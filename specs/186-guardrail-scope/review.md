# Review record: 186-guardrail-scope

## Round 1 – 2026-12-06 – `89f8dc3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | specs/186-guardrail-scope/tasks.md:5 | I | Tasks T001–T006 are unchecked although the diff carries out every one and the roadmap marks US-08 done. | fixed in d4ea291 |
| R1-2 | P3 | standards | generator/tests/test_sync.py:390 | – | `CorePolicyScope` is defined after the `unittest.main()` guard, so running the module directly skips its two ADR-0058 confirmation tests. | fixed in d4ea291 |
| R1-3 | P3 | spec | docs/tech.md:200 | II | The generator's **Selection** bullet describes only policy-level selection, not the rule's scope note or the policy left without rules. | fixed in d4ea291 |
| R1-4 | P3 | spec | generator/tests/test_policies.py:113 | – | US2/1 says sync fails with the selector grammar and writes nothing; the new tests check neither. | fixed in d4ea291 |
| R1-5 | P3 | standards | generator/factory/policies.py:72 | – | The scope note is parsed here into `Rule.scope` and again in `scripts/ci/check_must_coverage.py:97-103` from `scope_note`; the two can drift. | carried: R2-1 |

Verdict: pass with remarks

## Round 2 – 2026-12-06 – `d4ea291`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | generator/factory/policies.py:72 | – | The scope note is parsed here into `Rule.scope` and again in `scripts/ci/check_must_coverage.py:97-103` from `scope_note`; the two can drift (that script belongs to another item). | carried: R3-1 |
| R2-2 | P3 | standards | generator/tests/test_sync.py:412 | – | The moved `if __name__ == "__main__":` guard has one blank line after `CorePolicyScope`; PEP 8 (E305) asks for two. | fixed in 289dc52 |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `289dc52`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | generator/factory/policies.py:72 | – | The scope note is parsed here into `Rule.scope` and again in `scripts/ci/check_must_coverage.py:97-103` from `scope_note`; the two can drift (that script belongs to another item). | deferred: #257 |
| R3-2 | P3 | standards | generator/tests/test_sync.py:414 | – | Commit 289dc52 leaves three blank lines before `if __name__ == "__main__":`; PEP 8 allows two (E303). | deferred: #257 |

Verdict: pass with remarks
