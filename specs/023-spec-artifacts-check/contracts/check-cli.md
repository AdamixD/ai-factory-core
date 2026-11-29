# Contract: `scripts/ci/check_spec_artifacts.py`

```text
check_spec_artifacts.py --base REV [--head REV] [--target-branch NAME] [--head-branch NAME]
```

| Argument | Default | Meaning |
|---|---|---|
| `--base` | required | base revision, e.g. `origin/develop`; the merge base with the head is used |
| `--head` | `HEAD` | head revision |
| `--target-branch` | `develop` | branch the pull request merges into; anything else → skipped |
| `--head-branch` | empty | pull request branch; `sync/…` → skipped |

Output (stdout on success, stderr on problems), one line per finding:

```text
Spec artefacts: lean path (docs/ only, 2 files)
Spec artefacts: full path (specs/023-spec-artifacts-check)
Spec artefacts: skipped (target main)
Spec artefacts: <path>: changes outside docs/ need a new spec directory with spec.md, plan.md, tasks.md (ADR-0019)
Spec artefacts: specs/030-x: missing plan.md
Spec artefacts: specs/016-commit-message-check/spec.md: spec directory exists on the base; specs are immutable
Spec artefacts: more than one new spec directory: specs/030-x, specs/031-y
```

Changes outside `docs/` are listed up to 10 paths, then `… and N more`.

| Exit code | Meaning |
|---|---|
| 0 | ok (lean, full or skipped) |
| 1 | problems found |
| 2 | usage or git error |
