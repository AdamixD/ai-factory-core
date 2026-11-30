# Axis `data` – is the data model consistent with the domain?

Selected when a changed path matches class `data` in
`.factory/file-classes.json` (`docs/data-model.md`, `docs/domain-model.md` and
the globs a stack adds, such as migrations). Inputs: the range and the feature's
spec, plan and tasks (or the description).

Read `docs/domain-model.md`, `docs/GLOSSARY.md`, the requirements the spec
cites, and each changed data file at the merge base and at HEAD.

Check, citing the ID:

1. **Traceability.** Every entity and attribute of the data model traces to the
   domain model, a glossary term or an FR. An entity or attribute with no trace:
   P1. A contradiction of the domain model (a cardinality, an invariant, a
   lifecycle state, a unit or precision that differs): P0 when an FR or accepted
   ADR fixes it, P1 otherwise; cite that FR or ADR.
2. **Keys and relations.** Every entity has a key; foreign keys and
   cardinalities match the domain model's relations; nullability matches what
   the domain says is required.
3. **Naming.** Names follow the glossary terms (English, singular entities);
   a synonym for a glossary term: P2.
4. **Personal data.** Attributes holding personal data are marked as such:
   unmarked, P1.
5. **Change safety.** A schema change to existing data is backward-compatible
   or comes with a migration and a note in the plan: otherwise P1. Stack rules
   (`.claude/rules/af-*` with data paths) add the stack's specifics.
6. **Both sides.** When only one of `docs/domain-model.md` and
   `docs/data-model.md` changed, check the other still agrees.

Not this axis: API shape (`contract`), whether the spec asked for the change
(`spec`).
