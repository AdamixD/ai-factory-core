# Implementation Plan: `fastapi` problem responses from the first pilots (T-30)

**Branch**: `fix/329-problem-responses` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

#318: the application owns the request body limit (`Settings.max_body_size`, 10 MiB,
`MAX_BODY_SIZE`); one ASGI middleware in `create_app` enforces it with Starlette's own limiter and
turns every 413 beneath it that is not a problem document into one. #317: one constant
`MALFORMED_BODY_STATUS` (422 by default, 400 when the canon declares it) for every body that is not
well-formed JSON; the rule tests read it. `af-derive-model` and `af-fastapi` state both rules; the
stack's tech section records the body-limit rule US-26 follows.

## Technical Context

**Language**: Python 3.14 (the `fastapi` template), Markdown (skills, stack sections).
**Dependencies**: none new; FastAPI 0.165.2 and Starlette as locked in `stacks/fastapi/template/uv.lock`.
**Testing**: the template's `tests/rules/test_error_rules.py` in the template smoke (`stack.yaml`
`smoke:`); the golden slice (`stacks/fastapi/golden/golden.py run`); core's script and generator tests.
**Constraints**: files owned by other sessions stay untouched (`upstream.py`, `adapters.py`, the
managed `auth.py`/`oidc.py`, `stack.yaml`, `pyproject.toml`, `uv.lock`, `compose.yaml`,
`managed/fastapi.yml`, `scripts/ci/**`, `policies/git/**`). The template is copied once
(`stack.yaml`, P5): no managed file changes.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – spec, plan, tasks; the grilling's P1–P5 in the spec's Clarifications |
| II. `docs/` is the living state | Pass – the stack's `sections/tech.md` (copied into products' `docs/tech.md`) and the skills in this pull request |
| VII. Decisions are recorded | Pass – the grilling's answers in the spec; no new ADR (the maintainer decided P1–P5 in the item's grilling; the body-limit rule is recorded in the stack's tech section for US-26) |
| VIII. English | Pass |

## Design decisions

1. **Where the middleware sits.** FastAPI 0.165.2 builds `ServerErrorMiddleware →
   ExceptionTelemetryMiddleware → AppBodyLimitMiddleware → user middleware → ExceptionMiddleware →
   router`. Starlette's `RequestBodyLimitResponder.send_with_limit` replaces a started response with
   `PlainTextResponse("Content Too Large")` whenever the declared `Content-Length` is over its limit,
   in its own `send`. A user middleware therefore cannot repair a 413 from `FastAPI(max_body_size=…)`
   (prototype, 2026-12-08). So `create_app` passes no `max_body_size` to `FastAPI`, and the middleware
   `problems.BodyLimit(app, max_body_size)` wraps `RequestBodyLimitMiddleware(inner, max_body_size)`
   itself: the application limit's own replacement and every router or operation limit's replacement
   happen beneath it.
2. **The rewrite.** `BodyLimit` wraps `send`: on `http.response.start` with status 413 and a content
   type other than `application/problem+json`, it sends `problem(413)` (start and body) instead and
   drops the original's body messages; every other message passes through. A 413 problem document
   (the streamed case through `_http_error`, or a product's own) passes unchanged. Only 413 is
   rewritten (spec, edge cases).
3. **Order.** `BodyLimit` is added after the trace middleware, so it is the outermost user
   middleware (`add_middleware` prepends): its 413 needs no `trace_id` (4xx).
4. **Guard.** A rule test asserts `create_app().max_body_size is None` and that the middleware is
   installed with `Settings.max_body_size`, so a product that moves the limit to `FastAPI(...)` fails
   GR-ERR-003 with the reason in its message.
5. **Malformed body.** FastAPI 0.165.2 reports a JSON syntax error and non-UTF-8 bytes as one
   `RequestValidationError` entry of type `json_invalid` with `loc ("body", <offset>)`; the 400
   `UNPARSABLE_BODY` path stays for other decoding failures. `_validation_error` answers any error
   list containing `json_invalid` with `MALFORMED_BODY_STATUS` and the single entry `{pointer: "",
   code: "json_invalid", detail: "The body is not valid JSON."}`; `_http_error` uses the same
   helper. The pointer was `/<offset>` before: an offset is not a JSON Pointer.
6. **Tests read the constant** (`from app.core.problems import MALFORMED_BODY_STATUS`). A second test
   patches the constant to 400 (monkeypatch on the module) and checks the answers, proving the
   switch works without editing the test.
7. **Skills and docs.** `af-derive-model` contract rules, row Errors: the malformed-body rule and the
   two default responses. `af-fastapi`: replace "Limit request bodies with `max_body_size` on the app,
   a router or an operation" with the application limit, the router/operation limits, the higher
   server/proxy limit, and how to choose 400. `stacks/fastapi/sections/tech.md` row Errors: the same,
   as the rule US-26 follows. Generated copies: `uv run generator/factory_sync.py` (the product skills
   keep no core copy, ADR-0026; run anyway for the check).
8. **Golden slice.** No change expected: it carries no body-limit or malformed-body behaviour of its
   own; run it to prove it (SC-003).

## Files

- `stacks/fastapi/template/app/core/problems.py` – `MALFORMED_BODY_STATUS`, `BodyLimit`, the
  malformed-body helper.
- `stacks/fastapi/template/app/core/settings.py` – `max_body_size` (one field; the file is the
  template's settings module, not in another session's list).
- `stacks/fastapi/template/app/main.py` – install `BodyLimit` (the error and body-limit part only).
- `stacks/fastapi/template/.env.example` – `MAX_BODY_SIZE` if the file lists the settings.
- `stacks/fastapi/template/tests/rules/test_error_rules.py` – the tests of the spec.
- `skills/af-derive-model/references/contract-rules.md`, `skills/af-derive-model/SKILL.md` (step 6
  sentence), `skills/af-fastapi/SKILL.md` (the error lines), `stacks/fastapi/sections/tech.md` (the
  Errors row and a new "Body limit" row), `stacks/fastapi/sections/structure.md` (`main.py` line).
- `docs/roadmap.md` – T-30 status `in-progress`.

## Existing products (P5, for the release notes)

The template is copied once, so a product made before this change copies, from
`stacks/fastapi/template/` of the release: `app/core/problems.py` (`MALFORMED_BODY_STATUS`,
`malformed_body`, `BodyLimit`), the `max_body_size` field of `app/core/settings.py`, the
`BodyLimit` line of `app/main.py`, the `MAX_BODY_SIZE` comment of `.env.example` and
`tests/rules/test_error_rules.py`; a product whose canon declares 400 then sets
`MALFORMED_BODY_STATUS = 400` and drops its own edits of the rule test. The pull request
description carries the same list.
