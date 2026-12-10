# Review record: 513-setup-list

## Round 1 – 2026-12-10 – `f0306ef5`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | dashboard/src/test/dashboard.fixture.json:1902 | FR-24, ADR-0037 | The fixture gains the gate `setup-incomplete`, which renders in "What blocks us" on the Overview and under "Next" on My branch, but no baseline under `dashboard/e2e/__screenshots__/` changed: the visual comparison will fail. Regenerate the baselines, or keep the gate out of the shared fixture. | fixed in `5f1eda94` |
| R1-2 | P1 | standards | scripts/factory_status.py:117 | FR-003 (spec 513), Clarifications (actions-policy) | The inline form of the trigger (`on: pull_request_target`, `on: [push, pull_request_target]`) has no test; a regression would turn `actions-policy` into `n/a` unnoticed. | fixed in `2b14ee6d` |
| R1-3 | P1 | spec | docs/GLOSSARY.md:32 | II, FR-010 (spec 513) | The "repository state" row still says schema 2 and lists the sections without `setup`; the "setup list" row (line 66) leaves out the unknown state. | fixed in `e5e238a4` |
| R1-4 | P2 | standards | scripts/tests/test_factory_status.py:1880 | maintainability | `SetupList` and its helpers come after `if __name__ == "__main__": unittest.main()`, so running the file directly skips them silently. | fixed in `2b14ee6d` |
| R1-5 | P2 | spec | scripts/factory_status.py:713 | SC-003 (spec 513) | The readers add one call per active Actions policy and per active branch ruleset, so the hard bound of 15 calls is not enforced; spec, `status.md` and `docs/tech.md` describe a bound the code does not keep. | carried: R2-1 |
| R1-6 | P3 | standards | scripts/factory_status.py:691 | maintainability | Every setup reader takes a `call` parameter none uses; only `rulesets_fact` uses `default`. | fixed in `2b14ee6d` |
| R1-7 | P3 | standards | scripts/factory_status.py:716 | maintainability | `import base64` sits inside `sync_list_fact` (and the test helper `sync_list`), unlike the other standard-library imports. | fixed in `2b14ee6d` |
| R1-8 | P3 | spec | scripts/tests/test_factory_status.py | T008 (tasks.md) | The `next` test writes only `.claude/skills/af-setup/SKILL.md`; core's source path `skills/af-setup/SKILL.md` is untested. | fixed in `2b14ee6d` |
| R1-9 | P3 | spec | specs/513-setup-list/contracts/setup-section.md:8 | contracts/setup-section.md | The contract example's `check` texts of `actions-policy` and `jira` and the rulesets reason differ from what the code prints. | fixed in `e5e238a4` |
| R1-10 | P3 | spec | scripts/tests/test_factory_dashboard.py:225 | plan.md | The change edits `scripts/tests/test_factory_dashboard.py`, which plan.md and tasks.md do not name. | fixed in `e5e238a4` |

Verdict: blocked

## Round 2 – 2026-12-10 – `e5e238a4`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | specs/513-setup-list/plan.md:36 | SC-003 (spec 513) | The plan still says "at most 15 extra `gh` calls" and `test_the_number_of_calls_is_bounded` still checks `<= 15`, while SC-003 now states 13 plus one call per active Actions policy and branch ruleset. | fixed in `4d5f2e3d` |
| R2-2 | P3 | standards | scripts/tests/test_factory_status.py:2155 | maintainability | The expected count `13 - 4 + 1 + 2` does not say what the `- 4` is (the four job lists not read), and the test asserts an exact count under a name about a bound. | fixed in `4d5f2e3d` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `4d5f2e3d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/tests/test_factory_status.py:2161 | maintainability | `assertLessEqual(len(self.calls()), 13 + 1 + 2)` cannot fail after the exact list of calls is asserted; make the bound a comment or assert it on the expected list. | deferred: #546 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `f2c386a8`

Kind: technical – base merge: origin/develop `c2e8af04` (#544, #542) conflicted in `scripts/factory_status.py` and `skills/af-factory/references/status.md` (FR-22 deprecated → FR-60, kept with this branch's ADR-0101) and in `docs/GLOSSARY.md` (this branch's "setup list" row kept with develop's "brief", "stop point" and "board" rows); the generated copies regenerated

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
