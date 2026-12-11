---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0008, ADR-0087
---
# ADR-0092 Spec Kit renders the extension skills for both integrations, and only the paths its install writes are managed

## Context and Problem Statement
ADR-0087 installs Spec Kit with the integrations `claude` and `copilot` and decides two details
ahead of the install test of US-43 (#463):
- "the managed Spec Kit paths, the sync exemption and the drift check cover
  `.github/skills/speckit-*` and `.github/hooks/speckit.json`";
- "when an extension or preset command registers only for the first integration, the generator
  delivers it to the other as a skill (ADR-0008); US-43 checks which case holds".

The install test of Spec Kit 1.5.0 (commit `5e688358`, 2026-12-10, `specs/463-speckit-copilot/research.md`)
found:
- `specify integration install copilot --force` writes `.github/skills/speckit-<command>/SKILL.md`
  for the nine core commands and `.specify/integrations/copilot.manifest.json`; it writes no
  `.github/hooks/speckit.json`. The Copilot integration writes that file only for extension
  *events* (`session_start` and similar); core's extension has none, only the `before_specify`
  hook in `.specify/extensions.yml`, which the Copilot `speckit-specify` skill reads like the
  Claude one.
- An extension command registers for the active integration only (upstream #2948, by design).
  `specify integration use <key>` renders it for the selected integration and keeps the other's.
  Core's presets carry templates only, no commands.

How does the extension command reach the second integration, and which paths are managed?

## Decision Drivers
- No fork of Spec Kit and no hand-written Spec Kit files (constitution IV, ADR-0005).
- The drift check compares with what upstream itself produces.
- Manage what the install writes; a managed path nothing writes is never checked against anything.
- No symbolic links in what products check out (ADR-0087's drivers: Windows).

## Considered Options
1. Spec Kit renders the extension skill for each integration through `specify integration use`;
   the managed paths are those the pinned install writes.
2. The generator renders the Copilot skill of each extension command (ADR-0008's plan), and the
   managed paths include `.github/hooks/speckit.json` as ADR-0087 wrote.

## Decision Outcome
Chosen option: "1", because Spec Kit already renders the skill in its own format, so core keeps
no copy of that format and the drift check compares the result with upstream.

- **Extension commands.** The Spec Kit install (`install_speckit` in `generator/factory/init.py`,
  repeated by `check_speckit_drift.fresh_install` and kept equal by a generator test) ends, when
  the lock lists more than one integration, with `specify integration use` of each further
  integration and then of the first, which stays the default. Every extension command then has a
  regular-file skill in each integration's skills directory (`.claude/skills/speckit-<id>-*`,
  `.github/skills/speckit-<id>-*`). A reinstall of an extension (`specify extension add --dev
  --force`) repeats the round trip (`docs/tech.md`). The generator renders no Spec Kit skill; this
  replaces ADR-0008's "the generator copies them as skills for the other tool" and the matching
  sentence of ADR-0087.
- **Managed paths.** `SPECKIT_PATHS` (`generator/factory/speckit.py`, `scripts/ci/sync_exemption.py`)
  include `.specify/**` (the integration manifests included), `.claude/skills/speckit-*/**` and
  `.github/skills/speckit-*/**`. `.github/hooks/speckit.json` is not managed while the pinned
  install does not write it; the change that brings an extension with events, or a pin whose
  install writes the file, adds the path to the managed paths, the exemption and the drift check.
  This replaces that path in ADR-0087's Spec Kit paragraph.

### Consequences
- Good: no renderer of Spec Kit's skill format in core; upstream format changes arrive with the pin.
- Good: the drift check covers every Spec Kit file of both integrations; none is managed blind.
- Good: the Claude extension skill becomes a regular file (it was a `--dev` symbolic link).
- Bad: the install depends on the behaviour of `specify integration use` (rescaffold of extension
  commands, upstream #2948); a pin upgrade must re-check it (the drift check and the init smoke fail
  when a skill is missing).
- Bad: a later extension with events needs a change to the managed paths.

### Confirmation
- The CI init smoke asserts the Claude and Copilot skills of every core command and of
  `speckit-ai-factory-feature`, `claude` as the default and no `.github/hooks/speckit.json`.
- `python3 scripts/ci/check_speckit_drift.py` passes with both integrations and fails on an edit of
  a Copilot skill (`scripts/tests/test_check_speckit_drift.py`).
- `generator/tests/test_init.py` keeps the install sequences of `install_speckit` and the drift
  check equal.

## Pros and Cons of the Options

### 1. Spec Kit renders; only installed paths are managed
- Good: upstream's own output, checked against upstream; no core renderer.
- Good: the managed paths match the files that exist.
- Bad: depends on `integration use` rescaffolding extension commands.

### 2. Generator renders; the hook file is managed
- Good: independent of `integration use`.
- Bad: a second renderer of Spec Kit's skill format in core, drifting from upstream on each pin.
- Bad: a managed path that no install writes: sync and the drift check compare nothing there.

## More Information
- Refines ADR-0087 (the extension commands and the hook file of its Spec Kit paragraph) and
  ADR-0008 (its Spec Kit row: who delivers extension commands to the other tool).
- Related: FR-58; ADR-0005, ADR-0027; roadmap US-43; spec `specs/463-speckit-copilot/`
  (Clarifications Q1 and Q3 of the feature grilling, 2026-12-10, review round 1 R1-1 and R1-4).
- Sources (read 2026-12-10): Spec Kit `v1.5.0`, `src/specify_cli/integrations/copilot/__init__.py`
  (`events_config_file`) and `src/specify_cli/extensions/__init__.py` (active-integration
  registration), https://github.com/github/spec-kit.
