---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0010
---
# ADR-0016 Implementation standards – know-how, small policies and their verification

## Context and Problem Statement
Roadmap task F0.6 had to choose the format of the organisation's rules. The first
analysis proposed per-domain "contracts" with atomic guardrails, `warn` / `block`
levels, a self-test from examples and a report in the pull request. On 2026-11-29
this direction was rejected as the main standard:
- **Name collision.** Spec Kit creates `specs/<feature>/contracts/` (constitution
  IV forbids changing it), and "contract" also means the API contract.
- **No transfer of know-how.** A guardrail says *what*, not *how*. The pilot
  applications share recurring design problems – domain rule validation, versions
  and variants, rules stored as data, roles, asynchronous jobs, versioned
  contracts – that no rule catalogue solves.
- **Good collections work differently.** The ones read at source (vercel-labs
  `react-best-practices`, shadcn, the FastAPI skill, Anthropic, mattpocock) pair a
  short rule with an Incorrect / Correct example, reference code and a tool or an
  evaluation. An instruction is context, not enforcement.
- **Mixed evidence.** "Evaluating AGENTS.md" reports +20 % cost without better
  results; SkillsBench reports no gain from model-generated skills. Both numbers
  are still to be checked in the full texts.
- **GitHub Free private limits.** No rulesets or required checks (ADR-0002), no
  GHAS or SARIF.
- **P3 (prototype → model → contract) has no precedent.** No tool was found that
  derives OpenAPI from MSW.
- **Future:** Databricks products (type "data").

## Decision Drivers
- the agent gets know-how in its strongest form: working code, a procedure with a
  completion criterion, or a pair of examples
- a `MUST` rule has an automated check (constitution VI) and does not point to
  scripts (a standard is not its implementation)
- one source for Claude Code and GitHub Copilot at a low context cost
  (constitution V)
- little technical debt in a local, non-production pilot – but the template is
  what products are actually built from
- test the riskiest step (prototype → model) first
- the model fits future stacks (Node, React, Databricks) without changing the rules

## Considered Options
1. Know-how as the main standard + small `policies/` (rules with IDs only when they
   are machine-checkable or about security)
2. Know-how only, no rules with IDs
3. Guardrails as the main standard (atomic files, `verification`, self-test from
   Markdown, aggregator, exception register)

## Decision Outcome
Chosen option: "1", because it transfers know-how in forms that work elsewhere,
keeps the hard guarantee of constitution VI for what can be checked, and needs no
own machinery (runner, aggregator, fixture extractor) before the first product.

### Hierarchy of knowledge forms
From the strongest:
1. **Executable:** template / skeleton, tool configuration, architecture tests.
2. **Procedure in a skill** with "Done when" and a validator.
3. **Reference code by path + an Incorrect / Correct pair** for known mistakes.
4. **A principle in prose:** only when 1–3 are impossible.

A skill **points to code paths; it does not copy the code**.

### Where knowledge lives
| Knowledge | Carrier |
|---|---|
| skeleton and cross-cutting mechanisms | `stacks/<stack>/template/`, runnable locally, with one small reference slice (skippable by a flag at generation) |
| stack golden path | skill `af-<stack>`: `SKILL.md` under 500 lines, `references/` one level deep, recipes with an Incorrect / Correct pair |
| library knowledge | the skill shipped with the library, pinned to its version (for example FastAPI `.agents/skills`), not written by core |
| lifecycle steps | process skills with "Done when" and a validator (`af-prototype`, `af-derive-model`) |
| application patterns (versions, rules as data, invariants, RBAC, async jobs) | not designed up front; they come from the first real implementation in the pilot and improve with each application; place and format are decided when the first one exists |
| machine-checkable or security rules | `policies/<domain>/` |

### Policies
- **Directory `policies/<domain>/`.** A "policy" is a domain; a "guardrail" is a
  rule with the ID `GR-<DOM>-NNN`.
- **Rule content:** ID, `MUST` / `SHOULD` (RFC 2119), one sentence, a good / bad
  example pair, rationale. **No pointers to checks.** The arrow goes from the check
  to the rule: the check cites the ID (`# GR-LOG-001`), as at Zalando and in Google
  AIP.
- **Rule scope:** the whole organisation, a product type or a stack. A product
  selects the matching policies through its profile (ADR-0011,
  `.factory/factory.yaml`).
  - Sets for a similar area per stack are allowed (for example `python-code` and
    `typescript-code`).
  - The same principle never appears in two places; if it reads the same in several
    stacks, it moves up a level.
  - Type "data" and stack `databricks` fit this model; Databricks content comes
    later (F4.3).
- **Severity:**
  - `MUST`: every stack where the rule applies has a check citing the ID; its
    failure means red CI.
  - `SHOULD`: guidance without a required check.
  - A rule that cannot be checked can only be `SHOULD`.
  - No separate `warn` / `block` or `impact` fields.
- **One `POLICY.md` per domain** (sections `### GR-…`); the domain directory holds
  artefacts next to it (for example the JSON schema of a log entry). With 5–10
  rules per domain atomic files add nothing; splitting later keeps the IDs.

### Enforcement (refines ADR-0010)
- **`MUST` coverage:** a core CI script (modelled on `check_doc_ids.py`) checks
  that IDs are unique and that every `MUST` is cited by a check in every stack
  where it applies.
- **Checks** are ordinary stack tools: linter, test, `validate`, architecture test.
  The stack's own tests test them.
- **The pull request** shows ordinary check runs and the job summary.
- **AI review** is always advisory (a subagent before the pull request).
- **Merge:** blocking works through `scripts/merge-pr.sh` (the convention of
  ADR-0002). L6 "required checks + CODEOWNERS" does not exist on the Free plan.
- **Deferred until after the pilot**, with a return condition (the first product
  with legacy code, the first false block, the need for a scorecard): fixture
  extraction from Markdown; an aggregator and report by ID, sticky comment; an
  exception register with expiry dates; baseline / ratchet; AI review in CI. Until
  then an exception to a rule is a product ADR.
- **Constitution VI amendment (MINOR):** the check lives in the stack and cites the
  rule ID.

### Generator for two agents (F1.5)
- **Scoped rules:** one file per domain per agent:
  `.claude/rules/af-<domain>.md` with `paths`,
  `.github/instructions/af-<domain>.instructions.md` with `applyTo`; globs from the
  common subset of both syntaxes.
- **Always-on rules:** `AGENTS.md` (canonical), `CLAUDE.md` with `@AGENTS.md`,
  `.github/copilot-instructions.md`.
- **The agent receives** only the rule sentence and the example pair; the rationale
  stays in the source.
- **Skills:** whether one location is enough (Copilot also reads `.claude/skills`)
  is settled by PoC F1.2.

### Prototype → model → contract (complements vault:ADR-0020)
- **P1, rules for writing the prototype (`af-prototype`):** data shapes only as
  schemas in `src/domain/`; invariants as pure functions with JSON test vectors;
  data access only through `src/api/`; MSW validates payloads with the schema; one
  e2e test per EARS criterion.
- **P3 (`af-derive-model`):** domain model; a short grilling on persistence
  (history, audit, deletion, concurrency); relational model (an invariant is a DB
  constraint or a service rule); `contracts/openapi.yaml` 0.x; a validator (every
  field and operation of the prototype has a counterpart, every invariant has
  vectors); human approval.
- **Source of truth switches after P3:** from then on it is `openapi.yaml` +
  migrations, and front-end types are generated.
- **P4:** the backend passes the same vectors as the prototype.
- **Conversion tools** (TS → JSON Schema, OpenAPI → validation schemas / Pydantic,
  vector runner) are evaluated in PoC F1.11, without assumptions.

### Templates and order
- **Middle ground:** a template runnable locally; one CI job "template smoke"
  (generates a product as `factory init` would and runs lint and tests) on changes
  in `stacks/<stack>/`; pinned versions (lockfile).
- **Not included:** Dependabot, cross-cutting libraries, `copier update`, deployment
  in the template. Pilot drift from the template is accepted. Libraries return when
  the first product leaves the pilot.
- **Order, riskiest first:** F1.6 template `react-prototype` + `af-prototype` +
  `af-derive-model` v0; F1.11 PoC P0–P3 on formula-maker (locally); F2.1 FastAPI and
  Node templates, designed for the contract from the PoC; F2.2 the full UI set.
- **Evaluating know-how:** templates and the slice pass core CI; every core skill
  has `evals.json` (2–3 tasks), measured by hand in the pilot (with and without the
  skill); evals are automated only after the pilot.

### Consequences
- Good: the agent gets code, procedures and examples instead of a list of
  prohibitions, and "how" standards update with core (ADR-0014).
- Good: `policies/` stays small and every `MUST` has a checkable check without an
  own runner.
- Good: the riskiest step (P1–P3) is tested in F1, before the backend templates.
- Good: Databricks and further stacks fit the model (rule scope + stack package).
- Bad: milestone KM2 gets longer (React template, PoC F1.11); the FastAPI template
  arrives only in F2.1.
- Bad: application patterns are not available before the first application; the
  agent in the first pilot designs them with grilling.
- Bad: on Free private, blocking is a convention (merge only through `merge-pr.sh`).
- Bad: pilots drift from the template (accepted).

### Confirmation
- F1.11: from the formula-maker prototype the validator derives `openapi.yaml`
  without manual field fixes; the invariant vectors pass on the front end.
- F2.1 / pilot: the backend passes the same vectors; the "template smoke" job is
  green; the coverage script rejects a `MUST` without a check in a stack;
  `evals.json` show a difference with and without the skill.

## Pros and Cons of the Options

### 1. Know-how + small policies
- Good: the strongest knowledge forms for the agent; the constitution VI guarantee
  where it can be given.
- Good: no own machinery before the pilot.
- Bad: two carriers (skill / template and policies) need a rule for what goes where.

### 2. Know-how only
- Good: simplest.
- Bad: constitution VI loses its anchor; shared principles (log format, secrets) are
  copied across stacks and drift.

### 3. Guardrails as the main standard
- Good: full traceability and a report by ID.
- Bad: does not transfer know-how; much own code (runner, aggregator, an extractor
  without precedent, register) before the first product; a guardrail that points to
  scripts mixes the standard with its implementation.

## More Information
- Migrated from vault:ADR-0022 (accepted 2026-11-29). It supersedes
  vault:ADR-0004 (standards as Markdown with YAML frontmatter), which was never
  adopted in this repository.
- Refined by ADR-0017 (Claude target of the generator, from PoC F1.2).
- Research behind it (design vault, Polish): rules, review and CI strategy;
  know-how forms for agents; standards and compliance patterns in repositories;
  Copilot and Claude instruction formats; the first contracts and guardrails
  analysis.
- Related: constitution V and VI; ADR-0002 (merge train), ADR-0008 (one skill set),
  ADR-0010 (layered enforcement), ADR-0011 (product profile), ADR-0014 (install
  from HEAD); vault:ADR-0010 (stack standards, still proposed).
