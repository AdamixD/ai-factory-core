# Review record: 467-rulesets

## Round 1 – 2026-12-10 – `b29d538f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | skills/af-factory/references/status.md:143 | II | The status reference still says `PENDING` holds `rulesets` → T-67, while the change removed it: a missing ruleset now reads `todo`. | open |
| R1-2 | P1 | spec | skills/af-setup/references/steps.md:45 | II, ADR-0056 | The af-setup `rulesets` row ("until it lands the step is `n/a` and the wizard skips it") and SKILL.md:90 are now false; the step is `todo` and closes `setup-incomplete`, but the wizard names no action or check; no roadmap item or issue plans that follow-up (Bug #568 is about the first push). | open |
| R1-3 | P1 | spec | scripts/setup_rulesets.py:362 | spec Edge Cases (working tree) | The spec says the command reads the working tree's `.github/workflows/` and says so; the output never says where the check list comes from. | open |
| R1-4 | P1 | standards | scripts/tests/test_setup_rulesets.py:317 | contracts/cli.md (exit 1, `gh` missing) | `test_gh_missing` raises `Failed` from the fake itself; the translation of `FileNotFoundError` and `TimeoutExpired` in `run_gh` is never exercised. | open |
| R1-5 | P1 | standards | scripts/tests/test_setup_rulesets.py:209 | contracts/cli.md (`--repo`) | `test_repo_option_and_default` cannot fail if `--repo` were dropped: the fake ignores the `repo view` arguments, and the default case is not run on its own. | open |
| R1-6 | P2 | spec | scripts/setup_rulesets.py:358 | FR-015, Clarifications Q3 | `--disable` skips the PyYAML check, while FR-015 says the command exits 2 without PyYAML; align the wording or the behaviour. | open |
| R1-7 | P2 | spec | scripts/setup_rulesets.py:286 | spec Edge Cases (another ruleset) | `covers()` counts `~DEFAULT_BRANCH` as covering `main` too; the note then names the wrong branch. | open |
| R1-8 | P2 | spec | scripts/tests/test_setup_rulesets.py:278 | SC-002 | The `main` checks are compared with pull request #563, which went into `develop`; no pull request into `main` is evidence. | open |
| R1-9 | P2 | spec | docs/architecture.md:138 | II, ADR-0089 | The Risks row still says branch protection is not enabled, mitigated "until branch protection is enabled". | open |
| R1-10 | P2 | standards | scripts/tests/test_setup_rulesets.py:379 | – | `test_the_recorded_answer_is_not_changed_by_a_run` is a tautology: the script never gets the answers dict. | open |
| R1-11 | P3 | spec | specs/467-rulesets/contracts/cli.md:32 | FR-005 | The contract refuses path filters only "under `pull_request`" and shows the other-ruleset note in an older wording. | open |
| R1-12 | P3 | spec | specs/467-rulesets/tasks.md:114 | T020 | T020 (the checks and the quickstart dry run) is still open. | open |
| R1-13 | P3 | standards | AGENTS.md | plan.md (Testing) | The Checks section lacks the `uv` line that runs `test_setup_rulesets.py`; the plain unittest line skips it silently. | open |
| R1-14 | P3 | standards | scripts/setup_rulesets.py:364 | – | `listed` holds first the printed check names, then the GitHub ruleset list. | open |

Verdict: blocked
