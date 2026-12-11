# Review record: 466-template-copilot

## Round 1 – 2026-12-11 – `eecb9d71`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | policies/README.md:108 | AC US4/1, AC US4/2 | User Story 4's scenarios (the Copilot rows of "Where a rule reaches" citing ADR-0103; `docs/tech.md` describing the `vscode` check and pointing to the runbook from the `.claude/settings.json` row) have no test and no recorded check. | fixed in `71f04743` |
| R1-2 | P1 | spec | scripts/tests/test_vscode_runbook.py:88 | AC US1/3 | Only the heading of `## 4. Hooks` is checked; nothing covers what the scenario requires (under `ChatHooks = false` nothing to set up, the always-on rule starts, how to see the policy; where hooks are allowed, trust the folder and check that `af-session.json` and `af-guard.json` will run). | fixed in `71f04743` |
| R1-3 | P1 | spec | skills/af-setup/evals/fixture.py:323 | FR-013 | `assert_setup` runs the state reader with the real `HOME`, `XDG_CONFIG_HOME` and `APPDATA`, so it reads the real user's VS Code settings; the fixture drops `vscode` from `EXPECTED` instead of giving the run a scratch home. | fixed in `71f04743` |
| R1-4 | P3 | spec | skills/af-setup/evals/fixture.py:10 | tasks.md | The eval fixture edit is outside what the spec's Assumptions, plan.md and tasks.md record. | fixed in `71f04743` |
| R1-5 | P3 | spec | .github/workflows/ci.yml:487 | tasks.md | The spec says CI `Init smoke` passes "unchanged", but the diff adds an assertion on the `vscode` reason; plan.md and tasks.md do not name `ci.yml`. | fixed in `71f04743` |
| R1-6 | P3 | spec | stacks/common/template/docs/structure.md:36 | tasks.md T011 | The new `.vscode/settings.json` row goes beyond T011 and FR-010; no task names it. | fixed in `71f04743` |
| R1-7 | P3 | spec | docs/runbooks/vscode-copilot.md:109 | data-model.md (VS Code user settings) | Section 5 says `done` needs the entry to be `true`; the check also accepts `{"approve": true}`. | fixed in `71f04743` |
| R1-8 | P3 | standards | docs/runbooks/vscode-copilot.md:71 | AGENTS.md (Rules) | "`AGENTS.md`: never skip hooks" cites a rule neither `AGENTS.md` holds; cite the real source or reword. | fixed in `71f04743` |
| R1-9 | P3 | standards | scripts/tests/test_factory_status.py:2187 | – | The helper `vscode(self, extra_profile: str = "")` never uses `extra_profile`. | fixed in `71f04743` |
| R1-10 | P3 | standards | scripts/tests/test_factory_status.py:2204 | – | An invisible U+FEFF character sits inside a string literal; write it as an escape. | fixed in `71f04743` |
| R1-11 | P3 | standards | scripts/tests/test_factory_status.py:30 | – | `load_status()` repeats the loader of `scripts/tests/test_vscode_runbook.py:56`, and has one blank line before it where the module uses two. | fixed in `71f04743` |
| R1-12 | P3 | standards | docs/runbooks/vscode-copilot.md:22 | – | The "Agents window" bullet is one unwrapped 231-character line. | fixed in `71f04743` |

Verdict: blocked

## Round 2 – 2026-12-11 – `71f04743`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | docs/runbooks/vscode-copilot.md:112 | – | The edited `done` bullet is one 139-character line; the runbook wraps at 120 (as R1-12). | deferred: #600 |
| R2-2 | P3 | standards | skills/af-setup/evals/fixture.py:328 | – | The `GH_CONFIG_DIR` fallback `~/.config/gh` is wrong where gh keeps its configuration under `$XDG_CONFIG_HOME/gh` or `%AppData%\GitHub CLI`, and every `gh` call of the fixture goes to its stub anyway: drop it or derive the path as gh does. | deferred: #600 |

Verdict: pass with remarks
