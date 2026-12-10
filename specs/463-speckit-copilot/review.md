# Review record: 463-speckit-copilot

## Round 1 – 2026-12-10 – `743a855a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | specs/463-speckit-copilot/spec.md:36 | ADR-0087, VII | ADR-0087 (accepted) has the managed Spec Kit paths, the sync exemption and the drift check cover `.github/hooks/speckit.json`; Clarification Q3 drops it and the diff builds the opposite (`SPECKIT_PATHS`, the tests, the init smoke asserting its absence) with no ADR recording the change. | fixed in `03219045` |
| R1-2 | P1 | standards | scripts/tests/test_check_speckit_drift.py | FR-005, SC-002, AC US3/2 | The drift check's new behaviour (`extension_files` over every integration's skills directory, `skills_dir` refusing an unknown integration, `fresh_install` with two integrations) has no automated test; leaving `.github/skills/speckit-ai-factory-*` out of `extension_files` would fail nothing, and the one-byte edit of T014 is recorded nowhere. | fixed in `d7248b74` |
| R1-3 | P2 | standards | generator/factory/init.py:380 | – | The install sequence is written twice (`install_speckit`, `check_speckit_drift.fresh_install`) and the skills directories twice (`SKILLS_DIRS` tuple and dict); only a docstring keeps them in step, unlike `SPECKIT_PATHS`, which a test keeps equal. | fixed in `03219045` |
| R1-4 | P2 | spec | specs/463-speckit-copilot/spec.md:29 | ADR-0087, ADR-0008, VII | ADR-0087 and ADR-0008 decide that the generator delivers an extension command registered for one integration to the other; Clarification Q1 chooses Spec Kit's `integration use` round trip instead, recorded only in the spec. | fixed in `03219045` |
| R1-5 | P2 | spec | docs/runbooks/self-install-recovery.md:21 | II | The fallback reinstall from the pin still runs only `specify init --here --force --integration claude`; with both integrations and the `integration use` round trip its step 3 (drift check passes) no longer follows. | fixed in `d7248b74` |
| R1-6 | P3 | standards | .vscode/settings.json:9 | – | `terminal.integrated.env.windows` points at `scripts/speckit-python`, a POSIX shell script a native Windows terminal cannot run (also in the template copy); drop the key or say it needs Git Bash or WSL. | fixed in `03219045` |
| R1-7 | P3 | spec | docs/architecture.md:135 | II | The risk "Claude and Copilot integrations conflict in one repository" (mitigation: PoC F1.2) is settled by this change and still reads as open. | fixed in `d7248b74` |
| R1-8 | P3 | spec | AGENTS.md:28 | plan.md | `AGENTS.md` and `stacks/common/agents-block.md` change, but neither plan.md's file table nor tasks.md names them. | fixed in `03219045` |

Verdict: blocked

## Round 2 – 2026-12-10 – `03219045`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-10 – `fdaf6e8a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | docs/roadmap.md:54 | plan.md | Roadmap row US-43 is set `done` in the branch, in a commit of its own (`af-pr` step 4), but plan.md:82 still says the row becomes `done` "after the merge, by the coordinator" and no task covers the step. | deferred: #476 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `5772b2bf`

Kind: technical – ci: the full `scripts/tests` run failed in `test_deprecated_citations` on the installed `.github/skills/speckit-checklist/SKILL.md`, whose upstream example cites a product's `FR-10`.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | standards | scripts/tests/test_deprecated_citations.py:5 | tasks.md | `PRODUCT_FACING` now includes `.github/skills/`, but the module docstring still lists only `skills/`, `agents/`, `.claude/` and `stacks/`, and no task or plan row names the change. | deferred: #476 |

Verdict: pass with remarks
