---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0048 One backend stack package in the pilot – `fastapi` first, `node` later as a package

## Context and Problem Statement
`docs/roadmap.md` and the "Out of scope" part of ADR-0045 plan three presets at once:
`fastapi`, `fastapi-react` and `node-react`. Since ADR-0024, stacks are packages that
a product composes in `stacks:`, not presets (ADR-0047).

The pilot products plan:
- formula-maker: `node-react` in the design vault, `stacks: [react]` in its repository,
  a backend from P4;
- blade-maker: `fastapi-react`;
- report-service: `fastapi`.

How many backend stack packages does core build for the pilot, and which one does
formula-maker use?

## Decision Drivers
- Every backend package doubles the session backend module (ADR-0045), skills, evals,
  CI and the template smoke matrix.
- The GitHub Actions budget is limited.
- `contracts/openapi.yaml` is the API canon (ADR-0024). After P3 the frontend's Zod is
  generated from it, which weakens "Node shares Zod with the prototype".
- Node must stay addable later without process changes (ADR-0047).

## Considered Options
1. One backend package, `fastapi`, in the pilot; `node` later as its own package;
   formula-maker `[react]` up to P3, `[react, fastapi]` from P4
2. `fastapi` and `node` side by side now (the original plan)
3. `node` only, formula-maker on `[react, node]`

## Decision Outcome
Chosen option: "1", because all three pilot products run on one backend. One backend
language also gives a real test of the contract bridge: FastAPI is code-first while
the canon is design-first (ADR-0050). A second package adds nothing the pilot
milestones need.

- **Core packages:** `stacks/react` (exists) and `stacks/fastapi`. `stacks/node` comes
  with the first product that needs it, for example a JavaScript-only library or a
  Node team. It then meets the same backend stack contract (ADR-0047).
- **Pilot products:**
  - formula-maker: `[react]` up to P3, `[react, fastapi]` from P4;
  - blade-maker: `[react, fastapi]`;
  - report-service: `[fastapi]`.
- **Wording:**
  - `docs/roadmap.md` speaks of stack packages, not presets;
  - the preset names in ADR-0045 "Out of scope" read as the packages `fastapi` and
    `node` (ADR-0045 is not rewritten).
- **Milestone:** the `fastapi` package is phase F2 work (KM3), after formula-maker reaches
  stage P3 in the pilot, as
  in the design vault's task F2.1; F1 delivered the `react` package. `docs/roadmap.md`
  moves `fastapi` from F1 to F2 accordingly.

### Consequences
- Good: one session backend module and one stack skill to maintain; a smaller CI
  matrix.
- Good: the pilot exercises the design-first canon against a code-first backend in all
  three products.
- Bad: interchangeability of backend packages is shown on one backend only; the first
  Node product proves it.
- Bad: formula-maker cannot share TypeScript domain code between prototype and backend.
  The invariant vectors (ADR-0016) carry the domain rules across instead.

### Confirmation
- `factory init --stacks react,fastapi` and `--stacks fastapi` give green CI.
- formula-maker's backend passes the prototype's invariant vectors in P4.
- No `stacks/node` exists in core until a product needs it.

## Pros and Cons of the Options

### 1. `fastapi` now, `node` later as a package
- Good: lowest cost; one backend language in the pilot.
- Good: a real test of the contract bridge.
- Bad: the building-block model is not proven on a second backend.

### 2. `fastapi` and `node` side by side
- Good: interchangeability proven at once.
- Bad: double authentication module, skills, evals and CI; no pilot product needs Node.

### 3. `node` only
- Good: one language with the React prototype; a certified OIDC client library.
- Bad: report-service and blade-maker are planned on FastAPI; the shared-Zod argument
  fades after P3.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Migrated from vault:ADR-0024 (accepted by the maintainer 2026-12-04). Evidence: design
  vault review "Standard FastAPI i jego zapewnienie – strategia wdrożenia w core
  2026-12-03", critical review points 4–6.
- Related: ADR-0016, ADR-0024, ADR-0045, ADR-0047, ADR-0050.
