---
status: accepted
date: 2026-12-05
decision-date: 2026-12-05
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0016, ADR-0030, ADR-0041
---
# ADR-0058 Guardrail compliance – cited in review, checked by ID, scoped per rule and indexed in products

## Context and Problem Statement
ADR-0016 keeps `policies/` small, one `POLICY.md` per domain, and requires a check
that cites the ID for every `MUST`. The formula-maker pilot (vault F1.11; core
`develop` @ `1156238`, product `develop` @ `aebb989`) shows how far that holds:
- `policies/` has 13 `MUST` rules. Only GR-SEC-001 and GR-SEC-002 have a check that
  cites the ID (job `Secrets`, ADR-0057). GR-ERR-001 and GR-ERR-002 are enforced by
  ESLint `no-empty` and `preserve-caught-error` through `js.configs.recommended`
  (`stacks/react/template/eslint.config.js`) without the ID. GR-LOG-001..003 have
  no check, and the React template has no logger to satisfy them. The coverage
  script is still open (#167).
- The pilot's 13 review records hold 115 `standards` findings; none cites a
  `GR-…` rule (85 cite `–`). `axis-standards.md` rates a violated MUST as P0
  (item 1) but "an error swallowed silently" as P2 (item 6), so `.catch(() => null)`
  got P2 or P3 without a citation, although it breaks GR-ERR-001. CI `Review
  record` does not read `Cites`, and the example in `review-record.md` cites
  GR-LOG-002, a MUST, as P2.
- ADR-0016, ADR-0030 and ADR-0041 call AI review "advisory", yet a P0 found by the
  model blocks until it is fixed or overridden (ADR-0041), and #167 plans the
  wording "a model review only warns". The term has two readings.
- Products receive only `.claude/rules/af-<domain>.md`, without the rationale
  (ADR-0017). `af-logging.md` points to `log-entry.schema.json`, which is not
  shipped; `axis-standards.md` falls back to `policies/<domain>/POLICY.md`, which
  products do not have; GR-ERR-003 and GR-ERR-004 apply only to services, but their
  scope is a free-text note in the sentence (``(scope: type `service`)``), so React
  products receive them.
- The maintainer asked whether to replace the layout with a top-level document and
  one file per guardrail, which a guardrail could later grow into.

How is compliance with guardrails shown and enforced – in review, in CI and in
products – and does the policy source change its layout?

## Decision Drivers
- one meaning of "advisory" for review findings on `MUST` rules
- a `MUST` is guaranteed by a deterministic check (constitution VI); the model
  judges the intent the check cannot see
- the maintainer keeps the final word on every block
- compliance is visible by ID in the record and checked by CI
- the writing agent's context does not grow (ADR-0017)
- one source for Claude Code and GitHub Copilot (ADR-0008, F2.5)
- no restructuring without a gain at four to six rules per domain

## Considered Options
1. Settle the review rule, check cited IDs, scope per rule in the current format,
   a generated policies index in products, a top-level `policies/README.md`;
   one file per rule deferred
2. Findings of the model on `MUST` rules only warn (at most P2)
3. A new level "MUST (review)" for rules that only the model can judge
4. Option 1, and split the source into one file per rule now
5. A guardrail as a directory (`README.md` and attachments)

## Decision Outcome
Chosen option: "1", because it removes the cause of the uncited findings and the
gaps in products without new machinery, and keeps the source layout until a domain
outgrows it.

- **Review.** A `standards` finding that matches a `GR-…` rule cites its ID. A
  violated `MUST` is P0 and a violated `SHOULD` P2, whichever item of
  `axis-standards.md` found it: item 6 (maintainability) defers to item 1 when a
  rule applies. The example in `review-record.md` cites a rule of the matching level.
- **"Advisory"** in ADR-0016, ADR-0030 and ADR-0041 means: the review is never the
  guarantee of a `MUST`, and the maintainer has the final word through
  `overridden: <reason>`. It does not mean that a finding only warns: an open P0 or
  P1 blocks as ADR-0041 decides. The constitution VI amendment of #167 uses this
  meaning.
- **Cited IDs.** CI `Review record` rejects a `Cites` value of the form
  `GR-<DOM>-NNN` that no policy defines (in core from `policies/`, in products from
  the index below).
- **Coverage evidence (#167).** A check covers a `MUST` when a CI step or test named
  with the ID verifies the effective tool configuration or the behaviour (for
  example `eslint --print-config`, the ruff settings, a logger test); a comment with
  the ID is not evidence, which narrows ADR-0016's example of a check citing a rule
  (``# GR-LOG-001``). The rule sentence states what the check catches; the rest
  of the intent stays in the rationale for review. #167 also decides between a
  logger in the React template and a narrower scope for GR-LOG-001..003.
- **Per-rule scope.** The note uses the selector grammar of `generator/factory/scope.py`
  (`**MUST** (scope: type:service) – …`); the generator filters rules by it in the
  step shared by all targets, so a product receives only the rules that apply.
- **Policies index in products.** `factory sync` (and init until F2.3) writes a
  generated, managed `.factory/policies.md`: ID, level, sentence, rationale and the
  checks that cite the ID, for the rules that apply to the product. The policies'
  artefacts (`log-entry.schema.json`) are managed files. `axis-standards.md` reads
  the index in a tool without generated rules. Existing products receive both with
  product sync (F2.3, ADR-0021).
- **`policies/README.md`** explains guardrails for people and agents: what a
  guardrail is, the levels, IDs, scope, lifecycle and exceptions (a product ADR,
  ADR-0016). It is not a policy.
- **Source layout.** One `POLICY.md` per domain stays (ADR-0016). The split into one
  file per rule – a domain directory with `README.md` (domain frontmatter) and
  `GR-<DOM>-NNN.md` files, IDs and generated output unchanged (ADR-0017) – returns
  when a domain exceeds ten rules or a rule needs metadata beyond level and scope.
  A guardrail never becomes a directory: know-how goes to stack skills and
  templates (ADR-0016).

### Consequences
- Good: one rule for findings on `MUST` rules; every block stays the maintainer's
  decision.
- Good: compliance is visible by ID in the review record and checked by CI.
- Good: products and Copilot get the rationale and the artefacts without the
  writing agent's context growing.
- Good: no new level and no migration of the source.
- Bad: a model may find a `MUST` violation in one round and miss it in another;
  only the deterministic check is the guarantee.
- Bad: the index is one more managed file; products created before F2.3 get it only
  with product sync.
- Bad: the scope note stays inside the rule's first line until the split.

### Confirmation
- An `af-code-review` eval: a swallowed error (`.catch(() => null)`) is P0 citing
  GR-ERR-001.
- CI `Review record` tests: `Cites: GR-ERR-999` fails; `Cites: GR-ERR-001` passes.
- Generator tests: a React profile receives no GR-ERR-003 or GR-ERR-004;
  `.factory/policies.md` lists every rule that applies with its checks.
- The coverage script of #167 fails on a `MUST` without a check in a stack where
  it applies and accepts no comment as evidence.

## Pros and Cons of the Options

### 1. Settle review, check IDs, scope per rule, index; split deferred
- Good: fixes the causes the pilot showed; small changes in existing parts.
- Good: keeps ADR-0016's layout and ADR-0017's output.
- Bad: the model's judgement still varies between rounds.

### 2. Findings on `MUST` rules only warn
- Good: matches the literal "always advisory"; no nondeterministic block.
- Bad: a violation only the model can see (`.catch(() => null)`) is deferred as a
  remark, as in the pilot.

### 3. A level "MUST (review)"
- Good: names rules that only the model can judge.
- Bad: a third level next to RFC 2119; contradicts constitution VI ("a rule that
  cannot be checked is guidance"); the same block is already reached by option 1.

### 4. Split into one file per rule now
- Good: ID equals the file name; history and diffs per rule; frontmatter instead of
  a note.
- Bad: a new parser, about 25 generator tests and the docs change for four to six
  rules per domain; nothing changes for agents or products.

### 5. A guardrail as a directory
- Good: room for examples per stack and fixtures.
- Bad: turns policies into the know-how carrier that ADR-0016 rejected (its
  option 3); paths change when a file becomes a directory.

## More Information
- Refines ADR-0016 ("Policies", "Enforcement"), ADR-0030 and ADR-0041; related:
  ADR-0010, ADR-0017, ADR-0021, ADR-0057; issues #167 and #178; constitution VI.
- Evidence and the review of the options: design vault, review "Guardrails w core –
  egzekwowanie i układ policies 2026-12-05" (Polish).
- Accepted by the maintainer on 2026-12-05 ("Akceptuję ADR-0058") after the decision merged as
  `proposed` in #179 (issue #178); acceptance recorded in issue #180.
