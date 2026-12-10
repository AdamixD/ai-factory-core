# Implementation Plan: Spec Kit for GitHub Copilot

**Branch**: `feat/463-speckit-copilot` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/463-speckit-copilot/spec.md`

## Summary

The pin moves to Spec Kit 1.5.0 with `"integrations": ["claude", "copilot"]` (ADR-0087). One
install sequence, used by `factory init`, product sync (`generator/factory/speckit.py` calls
`install_speckit`) and the drift check, installs the first integration with `specify init`, every
further one with `specify integration install <key> --force`, then core's extensions, presets and
bundles, and ends with `specify integration use <key>` for every further integration and back to
the first, so Spec Kit renders the extension command for each integration. The managed Spec Kit
paths gain `.github/skills/speckit-*/**`; core reinstalls its own Spec Kit at the pin (ADR-0014);
`.vscode/settings.json` delivers `SPECKIT_PYTHON_EXECUTABLE` to the VS Code terminal as a
template file and core's own file.

## Technical Context

**Language/Version**: Python 3 (generator: `uv run` with the generator's dependencies; CI
scripts: standard library only); POSIX sh for `scripts/speckit-python` (unchanged).
**Primary Dependencies**: Spec Kit 1.5.0 (`uvx --from git+…@5e688358… specify`), `uv`, `git`.
**Storage**: files: `.factory/speckit.lock.json`, `.specify/`, `.claude/skills/speckit-*`,
`.github/skills/speckit-*`, `.vscode/settings.json`.
**Testing**: `generator/tests` (fake runner for the install order, product sync with fake
installs, the equal constants), `scripts/tests/test_sync_exemption.py`, the drift check online,
the CI init smoke.
**Target Platform**: macOS and Linux for core and CI; products are also worked on Windows.
**Project Type**: generator and CI tooling of core.
**Performance Goals**: two `specify integration use` calls add a few seconds to an install.
**Constraints**: Spec Kit files are never edited by hand (constitution IV); the Claude files stay
as 1.5.0 renders them; product sync stays a clean pull request; no new dependency.
**Scale/Scope**: 10 Copilot skills, 1 Copilot manifest, one more managed path pattern.

## Constitution Check

- I. Spec-driven: issue #463, branch `feat/463-speckit-copilot`, spec, plan, tasks – pass.
- II. `docs/` living state: the Spec Kit lines of `docs/tech.md` and `docs/structure.md`, the
  roadmap row US-43 in the same pull request – pass.
- III. Stable identifiers: US-43, FR-58, ADR-0087; no new ID – pass.
- IV. No fork of Spec Kit: upstream 1.5.0 at its commit; only Spec Kit's own commands write its
  files (no own renderer, Clarifications Q1) – pass.
- V. One source, two agents: the Spec Kit commands reach both agents from one install; core's
  `skills/`, `agents/` and `policies/` are untouched (T-65 owns them) – pass.
- VI. Guardrails are checks: the drift check covers the Copilot files; the init smoke asserts
  them; generator tests cover the install order and the managed paths – pass.
- VII. Decisions recorded: ADR-0087 (accepted); the feature decisions are the spec's
  Clarifications; Q1 and Q3 refine ADR-0087 and ADR-0008, recorded in ADR-0092 (`proposed`,
  review round 1 R1-1, R1-4) – pass.
- VIII. English, attributed, reviewable: repository text in English – pass.

Re-check after design: unchanged – pass.

## Research (Phase 0)

See [research.md](research.md): R1 the pin, R2 the second integration, R3 the extension
command, R4 the hook file, R5 the VS Code variable, R6 the drift check, R7 core's reinstall, R8
the reinstall procedures in `docs/tech.md`.

## Design (Phase 1)

- [data-model.md](data-model.md): the pin, the install sequence, the managed paths.
- [quickstart.md](quickstart.md): the validation scenarios.
- No `contracts/`: the change has no external interface beyond the lock file and the managed
  paths, described in the data model.

### Changes by file

| File | Change |
|---|---|
| `.factory/speckit.lock.json` | 1.5.0, tag `v1.5.0`, commit `5e688358d1b016b4ea9ff0c06d463e0a526bdecf`, released 2026-12-09, `"integrations": ["claude", "copilot"]` |
| `generator/factory/init.py` | `install_speckit`: the install sequence of the data model; docstring names the written paths |
| `generator/factory/speckit.py` | `SPECKIT_PATHS` include `.github/skills/speckit-*/**`; `owned`, `ignored` walk `.claude/skills` and `.github/skills` (a linked `.github`, `.github/skills` hides the Copilot skills, as for `.claude`) |
| `scripts/ci/sync_exemption.py` | the equal `SPECKIT_PATHS` |
| `scripts/ci/check_speckit_drift.py` | `fresh_install` runs the same sequence; `extension_files` reads the extension skills of every integration's skills directory |
| `.specify/`, `.claude/skills/speckit-*`, `.github/skills/speckit-*` | core's reinstall at the pin (R7) |
| `.vscode/settings.json`, `stacks/common/template/.vscode/settings.json` | `terminal.integrated.env.{linux,osx,windows}.SPECKIT_PYTHON_EXECUTABLE = scripts/speckit-python` |
| `.gitignore`, `stacks/common/template/.gitignore` | `!.vscode/settings.json` |
| `.github/workflows/ci.yml` | init smoke: the Copilot skills, manifest, default integration, tracked `.vscode/settings.json` |
| `generator/tests/test_init.py`, `test_product_sync.py`, `helpers.py`; `scripts/tests/test_sync_exemption.py` | the install order with two integrations; Copilot paths in sync and the exemption |
| `docs/tech.md`, `docs/structure.md` | the Spec Kit lines (pin, integrations, paths, variable, reinstall procedures) |
| `docs/roadmap.md` | US-43 `in-progress` (and `done` after the merge, by the coordinator) |
| `AGENTS.md`, `stacks/common/agents-block.md` | the Spec Kit paths name `.github/skills/speckit-*` (core's rule and the product block of `AGENTS.md`) |
| `docs/runbooks/self-install-recovery.md`, `docs/architecture.md` | the recovery reinstall with both integrations; the integrations risk settled (review round 1) |

## Project Structure

### Documentation (this feature)

```text
specs/463-speckit-copilot/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
.factory/speckit.lock.json
generator/factory/{init.py,speckit.py}
generator/tests/{test_init.py,test_product_sync.py,helpers.py}
scripts/ci/{sync_exemption.py,check_speckit_drift.py}
scripts/tests/test_sync_exemption.py
stacks/common/template/{.gitignore,.vscode/settings.json}
.vscode/settings.json, .gitignore
.specify/, .claude/skills/speckit-*, .github/skills/speckit-*   (installed)
.github/workflows/ci.yml
docs/{tech.md,structure.md,roadmap.md}
```

**Structure Decision**: existing generator and CI layout; no new module.

## Complexity Tracking

No constitution violation.
