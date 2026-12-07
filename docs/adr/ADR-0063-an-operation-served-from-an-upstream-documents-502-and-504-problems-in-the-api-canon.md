---
status: accepted
date: 2026-12-06
decision-date: 2026-12-07
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0063 An operation served from an upstream documents 502 and 504 problems in the API canon

## Context and Problem Statement
ADR-0049 gives each upstream one client factory with its timeouts
(`contracts/upstreams.yaml`, `app/core/upstream.py`), and ADR-0050 makes the API canon
decide every status an operation returns: gate 3 fails on a status the canon does not
document. No rule says what an operation returns when its upstream fails. Three cases
happen:
- the upstream times out;
- the upstream answers 5xx, refuses the connection or answers with a status the
  integration does not expect;
- the upstream answers with a payload that `parse_source` rejects (`SourceRejected`).

The evals of `af-fastapi` (US-04, batch `en-catalog-upstream`, issue #246) showed the
gap: every run mapped an upstream 404 to the canon's 404, left the other failures to the
generic 500 handler because the canon listed only 401, 404 and 422, and one run invented
a 502 the canon did not allow. `af-derive-model` writes the canon and has no rule for
operations served from an upstream; `af-fastapi` tells agents to keep 500 "until the canon
names it".

Which status does a backend give for a failing upstream, and who documents it?

## Decision Drivers
- A client must tell a failing dependency, which it may retry later, from a defect in
  our service, which it may not.
- The canon decides statuses and gate 3 checks them (ADR-0050); the rule must be
  writable into the canon at P3, before the backend exists.
- Problems follow GR-ERR-003 and GR-ERR-004; nothing of the upstream's answer leaks to
  the client.
- One rule for every product and every agent, so evals stop inventing statuses.

## Considered Options
1. Gateway statuses: an operation served from an upstream documents `502` and `504`
   problems.
2. Keep `500`: a failing upstream is an unexpected server error, documented in
   `af-fastapi` only.

## Decision Outcome
Chosen option: "1", because the status then says where the failure is, which a client
needs to decide on a retry, and the canon still decides every status.

- **Canon.** An operation whose handler calls an upstream (ADR-0049) documents, besides
  its own statuses:
  - `502` (problem+json): the upstream failed – a 5xx answer, a refused connection, a
    status the integration does not map, or a payload `parse_source` rejects;
  - `504` (problem+json): the upstream did not answer within its timeout.
  `af-derive-model` adds both to every such operation when it writes the canon at P3.
- **Upstream answers that mean something in the domain** keep the canon's own status:
  an upstream 404 for the requested resource is the canon's 404, and so on. Only answers
  the canon has no meaning for become 502.
- **Backend.** `af-fastapi` maps the timeout of the upstream client to 504 and
  `UpstreamError` and `SourceRejected` to 502, in one place of the common problem
  handling (`app/core/`), never per route. The problem names the upstream by its key in
  `contracts/upstreams.yaml` and carries nothing of the upstream's answer (body, headers,
  URL with credentials).
- **Everything else** that fails on the server stays the generic 500 problem.

### Consequences
- Good: a client and a dashboard tell a dependency outage from a defect; gate 3 covers
  the new statuses because the canon documents them.
- Good: evals have one expected answer; an invented status stays a gate-3 failure.
- Bad: every operation served from an upstream carries two more responses in the canon.
- Bad: existing canons need the statuses added when their backend first calls an
  upstream; adding a response is not a breaking change for gate 2, so no version bump.

### Confirmation
- The golden slice of `stacks/fastapi` has an operation served from an upstream with
  `502` and `504` in its canon; `golden.py run` passes all gates, and a mutation that
  drops the mapping fails gate 3.
- `af-derive-model` and `af-fastapi` cite this ADR; the `af-fastapi` eval
  `en-catalog-upstream` expects 502 and 504.
- Implementation: roadmap item US-24 (issue #246 moves there).

## Pros and Cons of the Options

### 1. Gateway statuses (502 and 504)
- Good: the meaning HTTP gives these statuses (RFC 9110 §15.6.3, §15.6.5); clients,
  gateways and monitoring already treat them as retryable dependency failures.
- Good: the canon stays the single source of statuses (ADR-0050).
- Bad: more responses per operation; `af-derive-model` needs to know which operations
  call an upstream.

### 2. Keep 500
- Good: nothing changes in canons, gates or skills; the generic handler covers it.
- Bad: a client cannot tell an outage of a dependency from our defect, so it retries
  defects or gives up on outages.
- Bad: the rule lives only in a skill, so agents keep guessing (the eval that invented
  a 502).

## More Information
- Related: ADR-0049 (upstreams), ADR-0050 (gates), GR-ERR-003, GR-ERR-004, issue #246,
  roadmap item US-24.
