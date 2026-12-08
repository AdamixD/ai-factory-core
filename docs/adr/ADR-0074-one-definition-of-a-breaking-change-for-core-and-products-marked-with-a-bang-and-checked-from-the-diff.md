---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0060, ADR-0064, ADR-0068
---
# ADR-0074 One definition of a breaking change for core and products, marked with `!` and checked from the diff

## Context and Problem Statement
Conventional Commits mark a breaking change with `!` after the type (`feat!: #12 …`), and
git-cliff turns such a commit into a **Breaking:** line under Changed and raises the version
(ADR-0060). Nothing says what counts as breaking, and nothing checks the mark:

- ADR-0068 point 6 names one case, "a DDL change is breaking": a core change that changes the
  generated `schema.sql` is marked as breaking and the product takes that sync on the full path
  with a migration. Its Confirmation has no check for it (review finding R4-2 of #313).
- `scripts/ci/check_commits.py` (NFR-07, GR-GIT-001) accepts `!` but never asks for it. A
  breaking change without `!` lands in the changelog as Added or Fixed, raises only what a
  feature or a fix raises, and products get no warning at sync.
- Products have the same gap for their own consumers. The `fastapi` gate `oasdiff breaking`
  fails a breaking contract change from contract 1.0.0 only (ADR-0039, ADR-0050), and a
  migration that drops a column is not marked anywhere.
- `docs/runbooks/product-sync.md` §4 and a consequence of ADR-0064 put a product change after a
  breaking core change in a separate pull request after the sync, while ADR-0068 point 6 takes a
  DDL change on the full path in the sync pull request itself (finding R4-3 of #313).
- ADR-0060's 0.y.z rule raises the minor version for a breaking change, so a DDL fix after
  `v0.3.0` would be released as `v0.4.0`, the version the roadmap names for epic E7 (R4-2).

The maintainer asked on 2026-12-08 (issue #332) for one definition and a check, applied in core
and in products alike. What is a breaking change, and how is it marked, checked and versioned?

## Decision Drivers
- One definition, cited by core and products, not one case per ADR.
- A check that fails only on what a script can see for certain; judgement stays with the author
  and review.
- Products read patch versus minor (ADR-0060): a breaking change never rides a patch release.
- Standard library only, the same script in core and products (managed, ADR-0021).

## Considered Options
1. A new ADR holds the definition; `policies/git` carries it to products as a SHOULD and a
   MUST; one managed script reads the diff for signals chosen by the repository's kind.
2. The definition and the check in `policies/git` only, as one MUST rule.
3. The definition in core's ADR only, with core-only signals in a core script.

## Decision Outcome
Chosen option: "1", because the definition is a decision that both kinds of repository share,
products receive it only through a policy, and a MUST must be one deterministic check
(ADR-0058), which only the signals are. Decided by the maintainer on 2026-12-08 in the feature
grilling of #332 (Q1–Q6, F1–F4, relayed by the coordinating session).

1. **Definition.** A change is breaking when a consumer that worked before it needs a change of
   its own to keep working. The consumer depends on the repository:
   - **Core's consumers are the products that sync it.** A core change is breaking when a
     product that was green before the sync, without a change of its own, fails a check after
     it or loses something it relies on:
     1. a managed or generated file is removed, renamed or moved;
     2. a key of `.factory/factory.yaml` is removed, renamed, newly required or changes its
        meaning;
     3. a format the product writes (the data model, the API canon, a format a check reads)
        gains a required element or loses an accepted one;
     4. generated output of the product's unchanged input changes so that the product needs a
        change: a change of the generated DDL needs a migration (ADR-0068 point 6);
     5. a check the product's CI runs gets stricter: a new error or `MUST`, the end of a legacy
        mode;
     6. a skill or command the product's process calls is removed or renamed, or its required
        inputs change;
     7. a capability goes from a stack package's `provides:`, or a tool pin rises by a major
        version that the product's own code uses.
   - **A product's consumers are its API clients and the services that call it, its data in
     production and its operators.** A product change is breaking when it removes or renames an
     operation, a field, a parameter or an enum value of the contract, makes a request field
     required, narrows a type, changes a status or an authorisation requirement; when it changes
     the database outside expand/contract (ADR-0039: a dropped or renamed table or column, a type
     change, NOT NULL on an existing column); or when it removes or renames an environment
     variable that operators set. This holds from the first day, before contract 1.0.0 and before
     production; ADR-0039's rule that a breaking contract change raises the contract's major
     version from 1.0.0 is unchanged.
   - Not breaking: new optional keys, new files, skills or commands, a new warning (WARN),
     documentation.
2. **Mark.** A breaking pull request carries `!` in its title (`feat!: #12 …`); the merge train
   makes the title the squash subject, so git-cliff sees it. The description says why it is
   breaking and what a consumer does about it. Policy `git` carries the rule to products:
   GR-GIT-008 (SHOULD, judgement against this definition) and GR-GIT-009 (MUST, the signals
   below).
3. **Check** (NFR-12). `scripts/ci/check_breaking.py`, standard library only and managed in
   products (`stacks/common/stack.yaml`), runs in the `Commit messages` job of core and of
   products on every pull request into `develop` (a pull request into `main` carries changes
   already checked). It reads the diff from the merge base and chooses the signals by `kind:` of
   `.factory/factory.yaml`:
   - core, FAIL: S1 the expected DDL of an unchanged model changes (a generator fixture
     `<dir>/expected/schema.sql` or a golden `<dir>/docs/generated/schema.sql`); S2 a `to:` of a
     `managed:` list or a policy domain goes; S3 a skill or an agent goes; S4 a capability goes
     from `provides:`;
   - core, WARN: W1 a workflow or check products run changes; W2 a schema products validate
     against changes; W3 a policy gains a `MUST`; W4 the reading of `.factory/factory.yaml`
     changes; W5 an expected DDL changes together with its model;
   - product, FAIL: P1 `docs/generated/schema.sql` drops a table or a column, changes a column's
     type, makes an existing column NOT NULL or adds a NOT NULL column without a default to an
     existing table;
   - product, WARN: P2 the API canon changes; P3 a variable goes from `.env.example`.

   A title with `!` passes and lists the signals as notices. Without `!`, a FAIL signal fails the
   check unless the description has a line `Not breaking: <reason>`; review weighs the reason. A
   WARN is an annotation that asks the author to judge against point 1. `!` without a signal
   passes. `check_commits.py` keeps checking the syntax only.
4. **Version** (refines ADR-0060). In `0.y.z` a breaking change always raises the minor version,
   a fix included; it never rides a patch release (`cliff.toml` unchanged, with a comment). A
   version the roadmap names for an epic means the release that ships it: when a breaking fix
   takes the next minor first, the epic ships in the minor after it, as ADR-0060 already reads a
   stage gate's number.
5. **Sync of a breaking core change** (refines ADR-0064 and ADR-0068 point 6). A breaking core
   change that the product must answer in the same merge (a DDL change needs a migration; a check
   now fails) is taken on the full path in the sync pull request itself: the product's change is
   added to that branch, the exemption ends, and the pull request gets its spec and review. Other
   product changes that follow a breaking change stay in separate pull requests after the sync
   (`docs/runbooks/product-sync.md` §4). This replaces ADR-0064's consequence "the fix goes into a
   separate `feat/` or `fix/` pull request after it" for such changes.

### Consequences
- Good: one definition for core and products; the changelog, the version and the sync pull
  request agree on what is breaking.
- Good: the DDL case of ADR-0068 has a check (S1), and a product's destructive migration cannot
  land unmarked (P1).
- Good: false alarms have a recorded way out (`Not breaking:`) instead of a wrong `!`.
- Bad: the signals see only part of the definition; categories 2, 3, 5, 6 and 7 rest on warnings
  and on the author's and the reviewer's judgement.
- Bad: P1 parses the generated DDL of the data model convention; a hand-written `schema.sql`
  outside that format is not read.
- Bad: this change is breaking itself (category 5): after the sync, a product pull request with a
  destructive DDL change and no `!` fails.

### Confirmation
- `scripts/tests/test_check_breaking.py` has a test for every signal, for `!`, for the
  `Not breaking:` line and for a product that runs no core signal.
- CI `Commit messages` runs the step "A breaking change carries ! in the title (GR-GIT-009, …)" in
  core and in the managed `ci.yml` of products; CI `MUST coverage` finds GR-GIT-009 in both.
- Review checks the `!` against point 1 for what the signals cannot see, and the reason of a
  `Not breaking:` line.

## Pros and Cons of the Options

### 1. ADR, policy rules and one managed script with signals by kind
- Good: products receive the rule as an always-on policy and the check as a managed file.
- Good: the MUST is exactly the deterministic part; the SHOULD keeps the whole definition.
- Bad: two rules and one ADR to keep in step.

### 2. Policy only, one MUST
- Good: one place.
- Bad: a MUST must be one deterministic check; the definition is not, so the rule would either
  shrink to the signals or break ADR-0058.

### 3. Core ADR and a core-only check
- Good: no change in products.
- Bad: the maintainer wants the rule in products too ("to ma być stosowane zarówno w core jak i
  products", 2026-12-08); products' consumers stay unprotected.

## More Information
- Related: NFR-07, NFR-12, FR-32, CR-013, ADR-0039, ADR-0050, ADR-0058, ADR-0060, ADR-0064,
  ADR-0068, GR-GIT-001, GR-GIT-008, GR-GIT-009; issue #332 (findings R4-2 and R4-3 of #313, the
  scope added on 2026-12-08); spec `specs/332-breaking-change/`.
- Merged as `proposed` in #365 and accepted by the maintainer on 2026-12-08 with NFR-12 and CR-013 (#374).
