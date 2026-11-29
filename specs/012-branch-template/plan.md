# Implementation Plan: Work branches and spec directories named after the GitHub issue

**Branch**: `chore/12-branch-template` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/012-branch-template/spec.md`

## Summary

The PoC (`research.md`) showed that Spec Kit's `git` extension cannot express
`<type>/` or the issue number in its template and never names the spec directory
(R1, R2), while a core-owned extension installed with `specify extension add --dev`
works through supported primitives (R3). ADR-0004 (accepted, R6) adopts the core
extension `ai-factory` with one command `speckit.ai-factory.feature`, run by a
mandatory `before_specify` hook: it creates `<type>/<issue>-<slug>` from `develop`
(`hotfix` from `main`) and hands specify `SPECIFY_FEATURE_DIRECTORY=specs/<NNN>-<slug>`.
The drift test learns to reproduce core extensions on top of the pinned install (R4).

## Technical Context

**Language/Version**: bash (macOS bash 3.2 compatible), Python 3.11 standard library for the drift test

**Primary Dependencies**: git; Spec Kit CLI at the pin via `uvx` (install and drift test only)

**Storage**: N/A (files in the repository)

**Testing**: offline bash test against a temporary repository (`scripts/tests/test_create_feature_branch.sh`), ShellCheck, drift test online and offline

**Target Platform**: maintainer's clone (macOS), GitHub Actions `ubuntu-latest`

**Project Type**: repository tooling (Spec Kit extension + CI)

**Performance Goals**: N/A

**Constraints**: no edits of Spec Kit-installed files; pin unchanged; branch step works offline

**Scale/Scope**: one extension (manifest, command, script), its installed copy, drift-test changes, one test, docs

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I Built with itself | this feature's branch came from the PoC script; the next feature uses the hook | pass |
| II `docs/` living state | structure, tech, roadmap, requirements, ADR index, `AGENTS.md` in this PR | pass |
| III Stable IDs | new NFR-06, ADR-0004 appended at the end | pass |
| IV No fork | extension API only; pin unchanged; drift test extended to extension files | pass |
| V One source, two agents | the extension command is generated per integration by Spec Kit; Copilot comes with F1.2 | pass (Claude only for now) |
| VI Guardrails are checks | refusals tested; installed copy checked by the drift test | pass |
| VII Decisions recorded | ADR-0004 accepted by the maintainer | pass |
| VIII English, attributed | yes | pass |

## Design

### Extension source `speckit/extensions/ai-factory/`
- `extension.yml`: id `ai-factory`, version `0.1.0`, requires Spec Kit `>=1.4.5` and git;
  command `speckit.ai-factory.feature`; hook `before_specify` (mandatory).
- `commands/speckit.ai-factory.feature.md`: get issue (ask if missing), type, short
  name; run the script once; pass `SPECIFY_FEATURE_DIRECTORY` on to specify.
- `scripts/bash/create-feature-branch.sh`: contract in [contracts/create-feature-branch-cli.md](contracts/create-feature-branch-cli.md).

### Installed copy
`uvx --from git+https://github.com/github/spec-kit.git@<pin> specify extension add --dev speckit/extensions/ai-factory`
writes `.specify/extensions.yml`, `.specify/extensions/.registry`,
`.specify/extensions/ai-factory/**` and `.claude/skills/speckit-ai-factory-feature/`;
all committed.

### Lock and drift test
- `.factory/speckit.lock.json` gains `"extensions": [{"id": "ai-factory", "source": "speckit/extensions/ai-factory"}]`.
- Offline step `extensions`: each listed extension's installed copy equals its source
  (except Spec Kit's `.specify-dev/` folder).
- Upstream step: after the fresh `specify init`, run `specify extension add --dev`
  for each listed extension into the fresh tree, and compare `.specify/extensions.yml`,
  `.specify/extensions/**` and the extensions' generated skills
  (`.claude/skills/speckit-<id>-*`) byte for byte (JSON timestamps ignored); files
  under those paths that the fresh install does not produce are reported.

## Project Structure

```text
speckit/extensions/ai-factory/       source (new)
.specify/extensions.yml, .specify/extensions/   installed copy (Spec Kit)
.claude/skills/speckit-ai-factory-feature/      generated skill (Spec Kit)
.factory/speckit.lock.json           + extensions
scripts/ci/check_speckit_drift.py    + extension checks
scripts/tests/test_create_feature_branch.sh     new
.github/workflows/ci.yml             ShellCheck path + new test
docs/, AGENTS.md                     updated
```

## Complexity Tracking

None.
