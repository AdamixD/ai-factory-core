# Tasks: `policies/README.md` – guardrails explained for people and agents

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `policies/README.md` (spec FR-001, FR-002, FR-003; plan decisions 1–3)
- [x] T002 `docs/structure.md`, roadmap T-03 (spec FR-004; plan decision 4)
- [x] T003 `docs/tech.md` records the version rule the README cites (spec Clarifications)
- [x] T004 Check the acceptance scenarios and SC-001 against `policies/README.md` alone (results below)

## Check of the acceptance scenarios (T004)

| Scenario | Answered by the README section | Result |
|---|---|---|
| AC US1/1 | "Anatomy of a rule" (ID, level, scope note, sentence, example, rationale), "IDs" (prefix), "Checks and coverage" and "Lifecycle" / "Add a rule" (the check named with the ID in each layer) | pass |
| AC US1/2 | "Levels": a rule that cannot be checked deterministically is a `SHOULD` | pass |
| AC US2/1 | "Levels" / "Advisory review": cites the ID, P0, blocks until fixed or overridden, never the guarantee | pass |
| AC US3/1 | "Exceptions": a product ADR; managed rules and checks are not edited in the product | pass |
| SC-001 | `uv run generator/factory_sync.py --check` passes with the README in `policies/` | pass |
