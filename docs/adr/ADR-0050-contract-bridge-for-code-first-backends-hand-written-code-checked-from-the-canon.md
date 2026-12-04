---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0050 Contract bridge for code-first backends – hand-written code, gates measured from the canon

## Context and Problem Statement
`contracts/openapi.yaml` is the only API canon (ADR-0024). It is written design-first
in P3, before the backend exists (vault:ADR-0020), and consumers of a service
build on its mock before the implementation (ADR-0011, kept by ADR-0047).

FastAPI is code-first: it produces OpenAPI from the code, and its documentation and
official skill assume the contract comes out of the application. Code is written mostly
by agents.

How does a code-first backend stay true to a design-first canon?

## Decision Drivers
- The canon wins over the code, and drift is caught before merge.
- **No gate that always passes:** a check that reads the schema from the application
  compares the code with itself.
- **Few false alarms:** a noisy gate pushes the agent to "fix" the canon to match the
  code, or into a fix loop.
- **Language-independent gates** where possible (`node`, ADR-0048).
- **CI cost.**

## Considered Options
1. Hand-written routers and schemas, checked by gates measured from the canon
   (structure, backward compatibility, behaviour), with the canon protected from
   changes made to fit the code (A′)
2. The same with a hand-written text normalisation of `app.openapi()` and no protection
   of the canon (A)
3. Pydantic models generated from the canon (datamodel-code-generator), routers by hand
4. A server skeleton generated from the canon (fastapi-code-generator, openapi-generator
   `python-fastapi`)
5. Code-first: the canon is the export of `app.openapi()`

## Decision Outcome
Chosen option: "1", because the agent writes idiomatic FastAPI it knows well while
three independent gates, all measured from the canon, catch drift. An independent
review (2026-12-04) confirmed the option and corrected two flaws of option 2.

- **Code:** routers and Pydantic schemas are written by hand. Generators may draft
  schemas once, never in CI.
- **Gates, all measured from the canon:**
  1. **Structure:** a semantic diff of the canon against the exported `app.openapi()`
     (oasdiff `diff --fail-on-diff`, excluding documentation elements). A small
     post-processing step may replace the automatic 422 with `problem+json` and take
     `operationId` from the canon. Rules that keep the export comparable:
     - Pydantic class names equal the canon's schema names;
     - `separate_input_output_schemas=False`;
     - custom types force their schema (for example `WithJsonSchema`, ADR-0051).
  2. **Backward compatibility:** `oasdiff breaking` of the canon against the pull
     request's base, from contract 1.0.0 (ADR-0039).
  3. **Behaviour:** Schemathesis loads the **canon file** and calls the application.
     Loading the schema from the application (for example `from_asgi("/openapi.json")`)
     is not a contract test. Pull requests run a bounded number of examples on the
     changed paths; the full run is nightly.
- **Protection of the canon:**
  - a check fails when `contracts/` changes without a change to the feature's spec;
  - the gate's message tells the agent to fix the code, not the canon;
  - accepted differences live in one allowlist file under review;
  - the stack skill stops after two failed attempts and escalates to the maintainer.
- **Tools, flags and versions** are chosen in the `plan.md` of the implementing
  feature (rule of design vault task F0.9); this ADR fixes the principles above.

### Consequences
- Good: idiomatic FastAPI and custom domain types without fighting a generator.
- Good: gates 2 and 3 are language-independent, and gate 1 reuses the same tool, so
  `node` gets them with only its own export.
- Good: structure, compatibility and behaviour are checked separately, and the
  behavioural gate cannot pass by comparing the code with itself.
- Bad: fields are written twice (canon and Pydantic); drift shows in CI, not in the
  editor.
- Bad: a post-processing step and an allowlist to maintain; oasdiff's handling of
  FastAPI's `anyOf` with `null` for optional fields is not verified yet.
- Bad: Schemathesis lengthens the database job; mitigated by bounded pull request runs.

### Confirmation
- In the `fastapi` package, a fixture with a field missing from the canon fails gate 1;
  a fixture with a removed required response field fails gate 2; a fixture returning a
  wrong status fails gate 3.
- A pull request changing `contracts/` without its spec fails the canon check.
- **Revisit trigger:** a spike on formula-maker's contract (custom decimal type,
  optional fields, a discriminator, `problem+json`). If the post-processing grows
  beyond about 50 lines, or the allowlist keeps growing, gate 1 becomes
  `oasdiff breaking` in both directions (additive drift accepted on purpose) through a
  new ADR.

## Pros and Cons of the Options

### 1. Hand-written code, gates from the canon, canon protected (A′)
- Good: everything in the Decision Outcome; precise gates with one tool.
- Bad: duplication and a post-processing step.

### 2. Hand-written normalisation, no protection (A)
- Good: no dependency on oasdiff for structure.
- Bad: the text normalisation is the most fragile part; false alarms push agents to
  edit the canon; the planned Schemathesis call read the schema from the application.

### 3. Models generated from the canon
- Good: one source of fields.
- Bad: does not remove the gates of option 1 (paths, statuses, errors stay manual);
  generated code changes between minor versions (0.107.0 and 0.108.0 a day apart); a
  string with a pattern does not map to a decimal type; generated code adds review
  noise and agents edit it.

### 4. Generated server skeleton
- Good: closest to pure design-first.
- Bad: fastapi-code-generator is archived; openapi-generator `python-fastapi` is beta
  without `oneOf`, `anyOf` or `allOf`; regeneration overwrites code or needs a
  generated-base pattern foreign to FastAPI and to agents.

### 5. Canon exported from the code
- Good: simplest for FastAPI, no duplication.
- Bad: contradicts ADR-0024 and vault:ADR-0020 (the contract precedes the
  backend; consumers build on a mock); the canon would depend on the backend language.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Evidence: design vault review "Standard FastAPI i jego zapewnienie – strategia
  wdrożenia w core 2026-12-03", sections D2 and its independent review (facts checked
  2026-12-04: Schemathesis 4.34.4 `from_asgi(path, app)` loads the schema from the
  application; Polar's `openapi-generate-check` regenerates a client from the server,
  that is code-first).
- Related: ADR-0024, ADR-0039, ADR-0047, ADR-0048, ADR-0051.
