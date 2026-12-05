# Axis `standards` – does the change follow the repository's rules?

Inputs: the range and the feature's spec, plan and tasks (or the description).

Read, in this order:

1. `AGENTS.md` (Rules section) and `.specify/memory/constitution.md`.
2. The rules that apply: every `.claude/rules/af-*.md` without `paths` (always
   on) and every one whose `paths` globs match a changed file. Read a changed
   file before judging it, so path-scoped rules load (core ADR-0017). In a tool
   without generated rules, read `policies/<domain>/POLICY.md` and match its
   `applies-to` classes against `.factory/file-classes.json`.
3. The changed files themselves (`git diff <range>`).

Check, citing the rule ID or principle:

1. **Rules.** A violated MUST rule (`GR-…`): P0. A violated SHOULD rule: P2.
2. **Constitution and `AGENTS.md`.** A violated principle or repository rule
   (for example an edited generated or installed file, an ADR whose status an
   agent changed, a new requirement appended out of order): P0 when the rule is
   a MUST or the constitution, P1 otherwise.
3. **Tests.** New or changed behaviour has a test that would fail without the
   change; no tautologies (a test that asserts what it just set up), no test
   that only exercises a mock. Missing or meaningless: P1.
4. **Secrets.** No secret value in code, config, tests, fixtures or docs
   (`GR-SEC-001`): P0.
5. **Language.** What the repository writes is in English (the constitution's language rule).
   Data in another language keeps its language – never report it: test material
   that stands for a source in another language (core ADR-0023), UI translations such
   as the catalogue's Polish dictionary (core ADR-0036) and the maintainer's reasons
   quoted after `overridden:` in a review record or a pull request description
   (core ADR-0037).
6. **Maintainability.** Dead code, duplicated logic, unclear names, an error
   swallowed silently: P2 (P3 for a nit).

Do not repeat what CI checks: document IDs, commit messages, spec artefacts,
generated files in sync, sources, test results. Not this axis: whether the
change matches its spec (`spec`).
