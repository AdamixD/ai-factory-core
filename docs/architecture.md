# Architecture – ai-factory-core

Arc42-lite with C4 levels 1–2. This describes the target; the parts marked
*planned* do not exist yet (see `docs/structure.md`).

## 1. Goals and constraints
- Standardise how every product repository works with AI agents.
- Build on Spec Kit without forking it; Spec Kit releases every few days, so the
  version is pinned and upgraded deliberately.
- Support Claude Code and GitHub Copilot from one source.
- Work offline and without catalog tokens: distribution is a pull request.

## 2. Context (C4 level 1)

```mermaid
flowchart LR
  dev[Product developer<br/>Claude Code / Copilot]
  lead[Standards owner]
  core[ai-factory-core]
  product[ai-factory-&lt;product&gt; repositories]
  speckit[github/spec-kit<br/>pinned release]
  gh[GitHub<br/>Issues, Actions, PRs]

  lead -->|changes standards and skills| core
  speckit -->|pinned install| core
  core -->|sync pull request from a release tag| product
  dev -->|works through the factory process| product
  product --> gh
  core --> gh
```

## 3. Containers (C4 level 2)

```mermaid
flowchart TB
  subgraph core[ai-factory-core]
    sources[skills/, agents/, rules<br/>planned]
    speckitsrc[speckit/: presets, extension, bundles<br/>planned]
    generator[generator: factory sync<br/>planned]
    ci[CI checks<br/>now: drift, document IDs]
    docs[docs/ and specs/<br/>now]
  end
  subgraph product[ai-factory-&lt;product&gt;]
    managed[managed layer<br/>.specify, .claude, .github, AGENTS.md]
    local[local layer<br/>.factory/local]
    lock[.factory/factory.lock + manifest.json]
  end
  sources --> generator
  speckitsrc --> generator
  generator -->|writes per manifest| managed
  generator --> lock
  generator -. never touches .-> local
```

## 4. Key mechanisms
- **Pinning and drift:** `.factory/speckit.lock.json` holds the Spec Kit version
  and commit; CI reinstalls that commit and compares files.
- **Self-install from HEAD:** core runs its own process from the current HEAD;
  `docs/runbooks/self-install-recovery.md` describes the fallback.
- **Router and repository state:** every session starts with the `af-factory`
  skill, which reads `scripts/factory_status.py --json` (deterministic, standard
  library, managed into products), names the step and the next skill, and refuses
  steps whose gate is closed; bugs go through `af-triage` first (ADR-0033,
  ADR-0034).
- **Managed and local layers:** sync writes only managed files listed in the
  manifest; a locally modified managed file becomes a conflict in the sync
  pull request instead of being overwritten.

## 5. Decisions
See `docs/adr/README.md`.

## 6. Risks
| Risk | Mitigation |
|---|---|
| Spec Kit API changes between releases | exact pin, drift test, monthly upgrade PR |
| A broken HEAD blocks core's own process | recovery from the last tag; fixture product test in CI (planned) |
| Claude and Copilot integrations conflict in one repository | PoC F1.2 before the generator is built |
| No enforced branch protection (available since core became public, ADR-0046, but not enabled) | CI checks, the merge train and review discipline until branch protection is enabled or core moves to an organisation |
