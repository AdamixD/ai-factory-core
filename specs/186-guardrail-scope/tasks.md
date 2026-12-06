# Tasks: Per-rule scope of guardrail rules in the generator

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [ ] T001 Parse and validate the scope note into `Rule.scope` (spec FR-001; plan decision 1)
- [ ] T002 `Profile.policies` and `build()` select rules before the targets (spec FR-002; plan decision 2)
- [ ] T003 Claude target renders the line without the note (spec FR-003; plan decision 3)
- [ ] T004 Generator tests (spec SC-001; plan decision 4)
- [ ] T005 `policies/README.md`, `docs/tech.md`, roadmap (spec FR-004; plan decision 5)
- [ ] T006 `factory_sync`, `--check` and the CI scripts (spec SC-002; plan decision 6)
