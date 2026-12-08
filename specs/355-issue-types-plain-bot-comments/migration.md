# Issue migration (T-38, FR-001)

Run on 2026-12-08 against `AdamixD/ai-factory-core`, all issues open and closed (198, pull requests excluded). Rule: an issue without a type gets Bug for a defect, User Story for new behaviour from an old `feat:` item, Task for anything else; an issue that already had a type keeps it; the labels `bug`, `documentation` and `enhancement` are removed from issues; a Conventional Commits prefix is dropped from the title and the next letter capitalised (an identifier such as `af-pr` keeps its case).

| Issue | State | Type | Labels removed | Title (old → new) |
|---|---|---|---|---|
| #1 | closed | – → Task | – | chore: merge train and branch protection by convention (vault ADR-0021) → Merge train and branch protection by convention (vault ADR-0021) |
| #4 | closed | – → Task | – | chore: PoC – parallel pull requests that append to the requirements register and ADR index (F1.10) → PoC – parallel pull requests that append to the requirements register and ADR index (F1.10) |
| #12 | closed | – → Task | – | (unchanged) |
| #14 | closed | – → Task | – | chore: PoC – Claude Code as the first generator target (F1.2) → PoC – Claude Code as the first generator target (F1.2) |
| #15 | closed | – → Task | – | chore: migrate accepted vault ADRs to docs/adr (F1.7) → Migrate accepted vault ADRs to docs/adr (F1.7) |
| #16 | closed | – → Task | – | chore: commit message check in CI (F1.8) → Commit message check in CI (F1.8) |
| #19 | closed | – → Task | – | docs: accept ADR-0018 commit message check (supersedes ADR-0009) → Accept ADR-0018 commit message check (supersedes ADR-0009) |
| #21 | closed | – → Task | – | docs: ADR-0019 lean path for documentation-only changes (F1.4) → ADR-0019 lean path for documentation-only changes (F1.4) |
| #23 | closed | – → Task | – | chore: Spec artefacts check for the lean and full paths (F1.4, ADR-0019) → Spec artefacts check for the lean and full paths (F1.4, ADR-0019) |
| #25 | closed | – → Task | – | chore: factory sync v0 with exported policies, Claude target (F1.5) → Factory sync v0 with exported policies, Claude target (F1.5) |
| #27 | closed | – → User Story | – | feat: Core knowledge skills af-grilling, af-requirements, af-adr, af-handoff (F1.4) → Core knowledge skills af-grilling, af-requirements, af-adr, af-handoff (F1.4) |
| #29 | closed | – → Task | – | docs: Core-to-product sync – one channel, pushed from core tags (F0.9) → Core-to-product sync – one channel, pushed from core tags (F0.9) |
| #31 | closed | – → Task | – | docs: accept ADR-0020 factory sync v0 scope → Accept ADR-0020 factory sync v0 scope |
| #33 | closed | – → User Story | – | feat: common product layer, factory init v0, af-intake and Sources check → Common product layer, factory init v0, af-intake and Sources check |
| #35 | closed | – → Task | – | docs: accept ADR-0022 and ADR-0023 → Accept ADR-0022 and ADR-0023 |
| #37 | closed | – → User Story | – | feat: stack react, per-stack docs sections and template smoke (F1.6 PR 2) → Stack react, per-stack docs sections and template smoke (F1.6 PR 2) |
| #39 | closed | – → Task | – | docs: accept ADR-0024 product repository structure conventions → Accept ADR-0024 product repository structure conventions |
| #41 | closed | – → User Story | – | (unchanged) |
| #43 | closed | – → Task | – | docs: accept ADR-0025 and ADR-0026 → Accept ADR-0025 and ADR-0026 |
| #45 | closed | – → User Story | – | (unchanged) |
| #46 | closed | – → Task | – | (unchanged) |
| #48 | closed | – → Task | – | docs: accept ADR-0027 and FR-17 → Accept ADR-0027 and FR-17 |
| #51 | closed | – → Task | – | docs: accept ADR-0028 and FR-18 → Accept ADR-0028 and FR-18 |
| #52 | closed | – → User Story | – | feat: factory sync generates Claude agents from agents/af-<name>.md → Factory sync generates Claude agents from agents/af-<name>.md |
| #55 | closed | – → Task | – | docs: accept ADR-0029 (tool-neutral agent sources and the Claude agents target) → Accept ADR-0029 (tool-neutral agent sources and the Claude agents target) |
| #57 | closed | – → User Story | – | feat: af-pr and af-code-review skills with the af-reviewer agent → af-pr and af-code-review skills with the af-reviewer agent |
| #58 | closed | – → Task | – | docs: accept FR-14, FR-15, FR-16 and NFR-09 → Accept FR-14, FR-15, FR-16 and NFR-09 |
| #61 | closed | – → User Story | – | feat: UI review and quality gates – ui axis, visual baselines and protected e2e checks → UI review and quality gates – ui axis, visual baselines and protected e2e checks |
| #62 | closed | – → User Story | – | feat: design system foundation – Base UI catalogue, organisation tokens and managed distribution → Design system foundation – Base UI catalogue, organisation tokens and managed distribution |
| #63 | closed | – → User Story | – | feat: design system catalogue v1 and UX standard → Design system catalogue v1 and UX standard |
| #65 | closed | – → User Story | – | feat: router af-factory, factory status and bug triage → Router af-factory, factory status and bug triage |
| #66 | closed | – → Task | – | docs: accept ADR-0030, ADR-0031, ADR-0032, FR-19 and FR-20 → Accept ADR-0030, ADR-0031, ADR-0032, FR-19 and FR-20 |
| #70 | closed | – → Bug | `bug` | fix: catalogue loading and error states break UX-STATE-03 and UX-STATE-04 → Catalogue loading and error states break UX-STATE-03 and UX-STATE-04 |
| #72 | closed | – → Task | – | docs: accept ADR-0033–0037 and FR-21–24; data in another language in constitution VIII → Accept ADR-0033–0037 and FR-21–24; data in another language in constitution VIII |
| #74 | closed | – → User Story | – | feat: confirm a blocked review round before the pull request → Confirm a blocked review round before the pull request |
| #76 | closed | Bug (kept) | `bug` | fix: render step summary without screenshots, Polish baseline labels, toast over the tasks footer → Render step summary without screenshots, Polish baseline labels, toast over the tasks footer |
| #77 | closed | – → Task | – | (unchanged) |
| #79 | closed | – → Task | – | docs: accept ADR-0038 → Accept ADR-0038 |
| #85 | closed | Task (kept) | – | docs: accept ADR-0039 and ADR-0040 → Accept ADR-0039 and ADR-0040 |
| #87 | closed | Task (kept) | – | chore: neutral domain in the data model format examples → Neutral domain in the data model format examples |
| #90 | closed | – → User Story | – | (unchanged) |
| #96 | closed | Task (kept) | – | fix: PoC-readiness fixes before the formula-maker pilot → PoC-readiness fixes before the formula-maker pilot |
| #167 | closed | Task (kept) | – | docs: amend constitution principle VI – a must check lives in the stack and cites the rule ID (MINOR) → Amend constitution principle VI – a must check lives in the stack and cites the rule ID (MINOR) |
| #168 | closed | Task (kept) | – | feat: secret scanning check for GR-SEC-001 and GR-SEC-002 (CI job citing the rule IDs) → Secret scanning check for GR-SEC-001 and GR-SEC-002 (CI job citing the rule IDs) |
| #173 | closed | – → Task | – | (unchanged) |
| #180 | closed | – → Task | – | (unchanged) |
| #245 | closed | – → Bug | – | (unchanged) |
| #285 | closed | – → Task | `documentation` | (unchanged) |
| #290 | closed | – → Bug | `bug` | (unchanged) |
| #296 | closed | Bug (kept) | `bug` | (unchanged) |
| #298 | closed | – → Bug | `bug` | (unchanged) |
| #299 | closed | – → Bug | `bug` | (unchanged) |
| #307 | closed | – → Bug | `bug` | (unchanged) |
| #309 | open | – → Bug | `bug` | (unchanged) |
| #315 | open | – → Bug | – | (unchanged) |
| #316 | open | – → Bug | – | (unchanged) |
| #317 | open | – → Bug | – | (unchanged) |
| #318 | open | – → Bug | – | (unchanged) |
| #319 | closed | – → Bug | – | (unchanged) |
| #320 | closed | – → Bug | – | (unchanged) |
| #321 | closed | – → Bug | – | (unchanged) |
| #322 | closed | – → Task | – | (unchanged) |
| #323 | open | – → Task | – | (unchanged) |
| #324 | closed | – → Task | – | (unchanged) |
| #325 | open | – → Bug | – | (unchanged) |
| #326 | open | – → Bug | – | (unchanged) |
