# Feature Specification: `fastapi` problem responses from the first pilots (T-30)

**Feature Branch**: `fix/329-problem-responses`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #329 (roadmap T-30, epic E4 #277), grouping two issues from the first `fastapi`
pilot product (report-service US-01, core v0.2.1): a body that is not well-formed JSON is a 422,
and a product whose canon declares 400 had to edit both `problems.py` and its rule test (#317); a
request whose declared `Content-Length` is over the body limit gets Starlette's plain-text 413, not a
problem document (#318). The pull request closes both.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer's answers relayed by the coordinating session)

- Q (P1, #318): Where does the request body size limit live? → A: in the application. `create_app`
  passes a limit from `Settings` to `FastAPI(max_body_size=...)`, and a pure ASGI middleware turns
  every 413 response that is not `application/problem+json` (Starlette's answer to a declared
  `Content-Length` over any limit: the application's, a router's or an operation's) into a 413
  problem document. A server or a proxy in front of the application may have its own limit only if it
  is **higher** than the application's, so the application always answers. **Binding for US-26**: the
  production server US-26 chooses must not answer 413 itself below the application's limit.
- Q (P2): The default limit? → A: 10 MiB: `Settings.max_body_size = 10485760`, set by the environment
  (`MAX_BODY_SIZE`) or in code; an operation or router may set its own `max_body_size`. (Not the
  recommended 1 MiB.)
- Q (P3, #317): The status of a body that is not well-formed JSON? → A: 422 by default; a product whose
  canon declares 400 sets one constant, `MALFORMED_BODY_STATUS: Literal[400, 422] = 422`, in
  `app/core/problems.py`, and the GR-ERR-003 rule test reads the constant, so the product never edits
  the test. The body stays the same at either status (`errors[0].code == "json_invalid"`, pointer
  `""`). `af-derive-model`'s contract rules state the rule.
- Q (P4): Must the canon declare 413 and the malformed-body status on every operation with a body?
  → A: no. The contract rules describe both as default responses of every operation that takes a
  body (as 500 is of every operation); an operation lists them only when its canon does. No new CI
  check.
- Q (P5): Do `problems.py` and the body-limit part of `main.py` move to `managed:`? → A: no, both
  stay in `template/` (copied once); `stack.yaml` does not change; the release notes tell existing
  products what to copy.
- Implementation note (relayed to the coordinator, 2026-12-08): FastAPI 0.165.2 places its own
  app-level limiter outside every user middleware, and Starlette's limiter swaps the response for
  plain text in its own `send`, so a 413 from `FastAPI(max_body_size=...)` cannot be turned into a
  problem document. The application limit is therefore installed by the same middleware: it wraps
  Starlette's `RequestBodyLimitMiddleware` with `Settings.max_body_size` and rewrites every
  non-problem 413 beneath it. `FastAPI(...)` itself takes no `max_body_size`; routers and operations
  still may.
- Breaking change: none of the answers makes a product's CI stricter or changes what a product must
  do after sync (template files are not synced again; the skill change is wording), so the pull
  request title carries no `!`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - An oversize body is a problem document (Priority: P1)

A client sends a request whose body is larger than the limit. Whatever the limit (the application's
default, a router's or an operation's) and whether the size is declared in `Content-Length` or only
seen while the body streams, the client gets 413 with an RFC 9457 problem document, like every other
error (GR-ERR-003).

**Why this priority**: GR-ERR-003 is a MUST of every product with `provides: api`; today the most
common oversize case (a declared length) breaks it (#318).

**Independent Test**: in a fresh product, the rule tests send a declared-oversize body and a
streamed-oversize body at the application limit and at an operation's own lower limit, and check
status, content type and problem fields.

**Acceptance Scenarios**:

1. **Given** the default limit, **When** a request declares a `Content-Length` over it, **Then** the
   response is 413, `application/problem+json`, with `type`, `title` "Content Too Large" and
   `status` 413.
2. **Given** the default limit, **When** a chunked request streams more bytes than the limit,
   **Then** the response is the same 413 problem document.
3. **Given** an operation with its own lower `max_body_size`, **When** a request declares a
   `Content-Length` over that limit but under the application's, **Then** the response is the same
   413 problem document.
4. **Given** `MAX_BODY_SIZE` set in the environment, **When** the application starts, **Then** that
   value is the application's limit.
5. **Given** a body within the limit, **When** it is sent, **Then** the request is handled as before.

---

### User Story 2 - One malformed-body status, chosen by the canon (Priority: P1)

A client sends a body that is not well-formed JSON (a syntax error or bytes that are not UTF-8).
Every product answers with one status for both cases: 422 by default, or 400 when the product's canon
declares 400. A product that chooses 400 changes one constant, and its rule tests follow it.

**Why this priority**: the pilot had to edit core's rule test to keep its canon (#317); a rule test
a product must edit stops guarding the rule.

**Independent Test**: the rule test sends both kinds of malformed body and expects the status named by
the constant; setting the constant to 400 makes both answers 400 and the unchanged test passes.

**Acceptance Scenarios**:

1. **Given** the default constant, **When** a body with a JSON syntax error or non-UTF-8 bytes is
   sent to an operation that takes a JSON body, **Then** the response is 422 with `errors[0].code`
   `json_invalid` and pointer `""`.
2. **Given** the constant set to 400, **When** the same bodies are sent, **Then** the response is
   400 with the same body, and the unchanged rule test passes.
3. **Given** a body that is well-formed JSON but fails validation, **When** it is sent, **Then** the
   response stays 422 with one `errors[]` entry per invalid field, whatever the constant.
4. **Given** `af-derive-model`'s contract rules, **When** a product derives its canon, **Then** the
   rules say that a body that is not well-formed JSON is 422 unless the canon declares 400, and that
   413 and that status are default responses of every operation with a body.

### Edge Cases

- An empty body to an operation that requires one: a validation error (`missing`, 422), not a
  malformed body.
- A `Content-Length` that is not a number: the limit falls back to counting the streamed bytes.
- A 413 that is already a problem document (the streamed case, or a product's own 413): left as it is.
- A 413 raised by the application after it started its response: Starlette cannot replace it; the
  middleware only changes a response whose start it has not passed on yet.
- An error response other than 413 that is not a problem document: out of scope; the middleware
  changes only 413 (other statuses go through the exception handlers already).
- A server or proxy limit lower than the application's: forbidden by this spec (US-26 follows it);
  its own 413 would not be a problem document.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `Settings` MUST hold `max_body_size` (bytes, default 10485760, read from
  `MAX_BODY_SIZE`), and `create_app` MUST enforce it as the application's body limit; `FastAPI(...)`
  itself MUST NOT get a `max_body_size` (its limiter answers outside the middleware of FR-002), and
  a rule test MUST fail when it does.
- **FR-002**: `create_app` MUST install an ASGI middleware that enforces the limit of FR-001 and
  replaces every 413 response beneath it whose content type is not `application/problem+json` with a
  413 problem document (`type` `about:blank`, `title` "Content Too Large", `status` 413), before any
  byte of the original response reaches the client.
- **FR-003**: A streamed body over a limit MUST keep producing the 413 problem document through the
  exception handlers.
- **FR-004**: `app/core/problems.py` MUST define `MALFORMED_BODY_STATUS: Literal[400, 422] = 422` and
  answer a JSON syntax error and a body that is not UTF-8 with that status, `detail` "The request is
  not valid." and one `errors[]` entry (`pointer` `""`, `code` `json_invalid`).
- **FR-005**: The GR-ERR-003 rule tests MUST read `MALFORMED_BODY_STATUS` and MUST cover the
  declared-oversize, streamed-oversize and per-operation-limit cases of User Story 1.
- **FR-006**: `af-derive-model`'s contract rules MUST state the malformed-body status rule (422 by
  default, 400 only when the canon declares it, then the constant is 400) and that 413 and that status
  are default responses of every operation that takes a body, listed per operation only when the canon
  does.
- **FR-007**: `af-fastapi` MUST say where the body limit lives (the application; `MAX_BODY_SIZE`; an
  operation's own `max_body_size`), that a server or proxy limit must be higher, and how a product
  chooses 400.
- **FR-008**: The stack's documentation sections MUST record the application-owned body limit as the
  rule US-26's server choice follows.

### Key Entities

- **Body limit**: the largest request body in bytes the application accepts; the application's
  default from `Settings`, optionally lowered or raised per router or operation.
- **Malformed-body status**: the one status (422 or 400) a product answers to a body that is not
  well-formed JSON, fixed by its canon and the constant.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a fresh product, every oversize case of User Story 1 (three tests) gets a 413
  problem document; none gets `text/plain`.
- **SC-002**: Changing only `MALFORMED_BODY_STATUS` to 400 in a fresh product leaves its rule tests
  green with no other file edited.
- **SC-003**: The template smoke of the `fastapi` stack and the golden slice pass with the change.

## Assumptions

- report-service run1 is archived; the next product is made from v0.3.0, so the template change
  reaches products through `factory init`; existing products copy it by the release notes (P5).
- FastAPI 0.165.2 and Starlette as pinned in the template's `uv.lock`; Starlette's plain-text 413 for
  a declared length (`RequestBodyLimitResponder.send_with_limit`) is the behaviour the middleware
  covers. A later Starlette that answers differently keeps the middleware harmless.
- No new FR row: the issue names none (`FR: –`); GR-ERR-003 is the rule, and its text does not change.
- US-26 (production server) and US-27 (service-to-service auth) are out of scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #329 | issue body, 2026-12-08 | scope of T-30 |
| #317 | issue body | malformed-body status |
| #318 | issue body | plain-text 413 for a declared length |
| ADR-0050 | accepted | the canon, `problem_responses`, the 422 mapping |
| US-26 | `docs/roadmap.md`, E4 | follows the body-limit decision |
| https://www.rfc-editor.org/rfc/rfc9457 | RFC 9457 | Problem Details |
