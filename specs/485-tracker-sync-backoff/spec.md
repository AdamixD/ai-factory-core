# Feature Specification: tracker-sync rides out short gateway incidents and names the cause (#485)

**Feature Branch**: `fix/485-tracker-sync-backoff`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Bug #485: `tracker-sync` gives up after about 14 seconds of 5xx answers from the Jira gateway and says only
"answered 503 4 times; giving up", so a short Atlassian incident fails a whole run and the cause is not visible. Found
in the local dry-run of core's trial (T-70, #480) on 2026-12-10, while Atlassian reported degraded performance in its
EU region. The issue's Expected, Scope and Acceptance are the specification.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A short incident does not fail the run (Priority: P1)

A maintainer runs `tracker-sync`, or its workflow does, while the Jira gateway answers 503 for half a minute.

**Why this priority**: a failed run leaves the Jira project behind the repository and, in a trial, blocks the overlay.

**Independent Test**: a fake Jira that answers 503 for 30 seconds of the injected clock, then 200.

**Acceptance Scenarios**:

1. **Given** a gateway that answers 503 for 30 s and then 200, **When** a run starts, **Then** it finishes, with the
   waits at their shortest as well as at their longest.
2. **Given** an answer with `Retry-After`, **When** the bot retries, **Then** it waits that long, at most 60 s.

### User Story 2 - A failure names its cause (Priority: P1)

A maintainer whose run did fail reads why from the message, and can quote it to Atlassian's support.

**Independent Test**: a fake Jira that answers 503 for ever, with a trace id and an error body.

**Acceptance Scenarios**:

1. **Given** a permanent 503, **When** the bot gives up, **Then** the message names the request, the status, the number
   of attempts, `ATL-TraceId` or `X-Request-Id`, `Retry-After` and Jira's error text cut to 200 characters.
2. **Given** a token in the environment, **When** any run fails, **Then** no output holds the token or a request header.
3. **Given** a refusal that is not retried and ends the run (for example 401 on a read), **When** the bot stops,
   **Then** its message carries the same diagnostics.

### Edge Cases

- The gateway answers with an HTML error page: the message has the status and the identifiers, no error text.
- A network error (no answer): the message names the error type, as now; there is nothing else to quote.
- Jira's error text holds line breaks: they become spaces, so no line of it can read as a workflow command.
- An error body that repeats the credential: the credential is removed before the text is cut.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A request answered 429 or 5xx, or failing on the network, MUST be tried 6 times in all. The wait before
  retry *n* is 2ⁿ seconds times a random factor from 0.7 to 1.3, at most 60 s.
- **FR-002**: A numeric `Retry-After` MUST be waited as given, at most 60 s, instead of FR-001's wait.
- **FR-003**: The message of a run that ends on a non-2xx answer MUST name, when the answer has them, `ATL-TraceId`,
  `X-Request-Id`, `Retry-After` and the body's `message` and `errorMessages`, the text cut to 200 characters.
- **FR-004**: The text of FR-003 MUST take nothing from the request, and the credential MUST be removed from what it
  quotes of the answer (GR-SEC-004).
- **FR-005**: Tests MUST NOT sleep: the sleep stays injected.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An incident of 30 seconds does not fail a run.
- **SC-002**: A permanent 503 ends a request after at most 5 waits, about 1 minute (43 to 81 s without `Retry-After`).
- **SC-003**: No test output holds the fake token.

## Assumptions

- The retry loop is shared with the bot's GitHub requests and with `tracker_read.py`; they get the same waits.
- Out of scope: the alarms of refused per-ticket writes (they already quote Jira's text), the bootstrap's gap list,
  the retry of writes (unchanged in kind) and `Retry-After` given as a date.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #485 | issue body, 2026-12-10 | expected behaviour, scope, acceptance |
| FR-49, ADR-0078 | `docs/requirements/requirements.md`, accepted | the bot and its gateway client |
| `docs/tech.md` | "Bot `tracker-sync`" | the retry behaviour to change |
