---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0026 Skills selected per repository profile

## Context and Problem Statement
`factory sync` v0 (ADR-0020) copies every `af-*` skill into every repository.
Policies are already selected per profile by their `scope` (`org`, `stack:<x>`,
`type:<y>`, ADR-0017). With the product stage skills (`af-intake`, `af-roadmap`,
`af-prototype`, `af-derive-model`) core would carry skills it never uses, and a
product without a UI would load a prototype skill into every session, against
ADR-0011.

How does a skill declare which repositories get it?

## Decision Drivers
- One selection rule for everything sync distributes.
- A new skill is added in one place.
- Only standard Agent Skills frontmatter, so both agents read the skill unchanged
  (ADR-0008).
- Errors at generation time, not silent omissions.

## Considered Options
1. `metadata.scope` in SKILL.md with the selector grammar of policy `scope`,
   extended by `kind:`
2. A `skills:` list in each `stack.yaml`, skills outside any list everywhere
3. Free keys such as `kinds` and `ui` in the skill's metadata

## Decision Outcome
Chosen option: "1", because policies and skills then share one grammar and one
function, and the rule lives with the skill.

- **Grammar.** A scope is one or more space-separated selectors; any match
  selects: `org` (every repository), `kind:<core|product>`, `stack:<name>` (a
  stack package in `stacks/`, never `common`), `type:<name>` (the profile's
  product type). A skill without `metadata.scope` is `org`. Policy `scope` accepts
  the same grammar.
- **Validation.** An unknown kind, an unknown stack or a malformed selector fails
  sync with the file and the selector named; nothing is written.
- **Assignment.** `af-intake`, `af-roadmap`, `af-derive-model`: `kind:product`;
  `af-prototype`: `stack:react`; process skills (`af-adr`, `af-grilling`,
  `af-handoff`, `af-merge`, `af-requirements`): `org`. Core (`kind: core`, no
  stacks) gets only `org` skills; a skill dropped from a repository's selection is
  removed as an orphan.
- **Evals** stay in core and are never distributed (unchanged).

### Consequences
- Good: products and core carry only the skills their profile uses; less context
  per session.
- Good: stack skills of F2.1 (`af-fastapi`, `af-node`) need only a scope line.
- Bad: `metadata` values are strings, so a list of selectors is a space-separated
  string.
- Bad: core maintainers do not get product skills as active skills in core; they
  test them through evals in fresh products.

### Confirmation
- `generator/tests/test_sync.py` (`SkillSelection`) and `test_policies.py`.
- `uv run generator/factory_sync.py --check` in core CI; `Init smoke` checks a
  product skill in a fresh product.

## Pros and Cons of the Options

### 1. `metadata.scope` with the policy grammar
- Good: one grammar, one function, one place per skill.
- Bad: selectors in a string.

### 2. `skills:` in `stack.yaml`
- Good: a stack brings its skills next to its template.
- Bad: two places to look; core and products cannot be told apart without another
  list; changes the stack package contract (ADR-0024).

### 3. Free keys
- Good: readable.
- Bad: a third grammar beside policy scope and the profile.

## More Information
- Related: FR-03, FR-11; ADR-0008, ADR-0011, ADR-0017, ADR-0020, ADR-0024,
  ADR-0025; roadmap F1.6 (PR 3 of 5), F2.1.
