---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0047
---
# ADR-0075 A deploy-ready backend: one managed image, a production server, a separate migration step and readiness

## Context and Problem Statement
The `fastapi` stack package (ADR-0048) gives a product a backend that runs only on a developer's
machine: `uv run uvicorn app.main:app --reload`. It has no image, no production server
configuration, nothing that runs migrations outside the tests, and only a liveness endpoint
(`/health`). The first pilot (report-service) needed WeasyPrint, whose system libraries (Pango,
HarfBuzz, fontconfig) are not Python packages and are covered by no hook and no licence rule (#323).
The application owns the request body limit and answers every 413 as a problem document (T-30,
`specs/329-problem-responses/`), so a server or a proxy in front must never answer 413 below it.
Deployment to Azure, its registry and its ADR on the target service are US-31 (maintainer
2026-12-08); they need a platform-independent artefact to deploy. What does a backend stack package
deliver so a product is deployable on any container platform, and what must every later backend
package give in the same way?

## Decision Drivers
- One artefact for every environment, built and tested in the product's CI on every change.
- Core's fixes (a base image digest, a server setting) reach products through sync, not by hand.
- A product customises the image only through declared hooks, so a managed file stays managed.
- Migrations never race between replicas and never couple a schema change to a restart.
- Readiness keeps traffic away from replicas that can only fail, without turning an outage of a
  shared dependency into a full outage.
- The T-30 body-limit binding holds through the server.

## Considered Options
1. A managed image and server, a managed migration command and a managed readiness module in the
   stack package, checked by an image smoke in CI and by three new keys of the backend contract.
2. The same parts as template files, copied once into each product.
3. A stack-independent deployment layer in `stacks/common/` (one generic image recipe and probe
   specification), with each backend package filling in its commands.

## Decision Outcome
Chosen option: "1", because only managed files keep the image and its runtime contract maintained
by core across products, and the backend contract (ADR-0047 rule 6) is where every backend package
proves the same deployable shape. Decided by the maintainer on 2026-12-08 in the feature grilling
of US-26 (#278, Q1–Q13, relayed by the coordinating session).

1. **Image.** The package delivers a managed image definition (`api/Dockerfile`, with an allowlist
   ignore file) built from the product root, so it can include files outside the backend directory
   that the service reads (`contracts/upstreams.yaml`). The base image and the build tool are pinned
   by digest; a multi-stage build installs the locked runtime dependencies only; the runtime stage
   has no compilers, runs as a fixed non-root user and defaults to the production environment. Its
   default command starts the production server.
2. **System packages** (#323). The product lists extra operating-system packages in one product file
   (`api/system-packages.txt`), one per line with its licence and the reason it is needed. The image
   and the CI jobs that run the product's tests install the same list; a line without a licence or
   a reason fails the image smoke. The product reviews these libraries under the organisation's
   legal policy, as its Python licence exceptions; ADR-0024's Python allowlist is unchanged.
   Packages pulled in transitively are not listed; a bill of materials of the image comes with the
   registry (US-31).
3. **Production server.** The image runs a server process that sets no request body limit of its
   own, so the application's limit and its 413 problem document hold (T-30); a proxy in front may
   only have a higher limit. For `fastapi` it is Uvicorn, one process per container by default
   (replicas scale), started by a managed command that takes its settings from the environment
   (port, workers, trusted proxies, graceful shutdown) and logs through the application's JSON log
   format (GR-LOG-001).
4. **Migration step.** Migrations run as their own command of the same image, under a database lock
   so concurrent runs serialise, and never at the application's start. The platform runs the step
   once per release before the new replicas take traffic (US-31); locally a compose service does.
5. **Readiness.** `/ready` beside `/health`, outside `/v1` and the exported schema, without
   authentication: 200 when the database answers within a short timeout and its migrations are not
   behind the code (the database is at the code's head, or at a revision the code does not know, so
   replicas of the previous release stay ready after an expand migration, ADR-0039); otherwise a
   503 problem document. Readiness never checks the identity provider or another shared upstream:
   an outage there would make every replica unready at once; the validator's cached keys keep
   working, and monitoring reports the provider.
6. **CI.** The product workflow builds the image on every change that can affect it (ADR-0061),
   without publishing it, and runs an image smoke: the migration step, `/health`, `/ready` before and
   after it, an oversize body through the server, the non-root user, the system packages and the log
   format. Core's template smoke runs the same smoke. Publishing, tags, signing, a vulnerability
   scan and deployment are US-31's.
7. **Backend contract** (refines ADR-0047 rule 6). The table "The backend contract" of
   `stacks/README.md` gains `image`, `migrate-step` and `readiness`; a later backend package (for
   example `node`, ADR-0048) proves the same in its smoke.

### Consequences
- Good: one tested artefact per change; core's image and server fixes reach products through sync;
  deployment (US-31) only adds a registry and a platform.
- Good: the body-limit and log rules hold in production as in tests, proven through the server.
- Good: a native dependency is declared, reviewed and installed in one place for the image and CI.
- Bad: a product cannot edit its image freely; a need beyond the hooks is a change request to core.
- Bad: CI gets slower by one image build per change (cached), and the new check can fail a product
  that was green (a breaking change under ADR-0074; the sync runbook lists what a product does).
- Bad: package names must exist both on the image's Debian and on the runner's Ubuntu.

### Confirmation
- `generator/tests/test_backend_contract.py` fails a backend package without the three keys.
- The `fastapi` template smoke (core CI `Template smoke`) and the product job `API image` run
  `scripts/image_smoke.py`; `tests/test_serve.py` proves the body limit through the server;
  `tests/test_migrate.py` and `tests/test_readiness.py` prove the lock and the readiness rules.
- Review (axis `standards`) checks that no server or proxy setting adds a lower body limit and that
  readiness checks nothing but the database.

## Pros and Cons of the Options

### 1. Managed parts in the stack package, an image smoke and backend-contract keys
- Good: maintained centrally; proven in every product's CI; the contract makes the next backend
  match.
- Bad: products customise only through hooks; a new managed file conflicts with a product's own
  `Dockerfile` at sync.

### 2. Template files copied once
- Good: a product may change anything; no sync conflicts.
- Bad: base image security fixes and server corrections never reach existing products; every
  product's image drifts.

### 3. A stack-independent deployment layer in `stacks/common/`
- Good: one recipe for every backend.
- Bad: the image, server and migration commands are runtime-specific; a generic layer would be glue
  that names packages (forbidden by ADR-0047) or a lowest common denominator; nothing to share until
  a second backend exists.

## More Information
- Related: US-26 (#278), #323, US-31 (Azure deployment), T-30 (spec 329), ADR-0024, ADR-0039,
  ADR-0045, ADR-0047, ADR-0048, ADR-0055, ADR-0061, ADR-0074.
- Refines ADR-0047 (rule 6, the backend contract).
- Spec: `specs/278-deploy-ready-fastapi/`.
- Merged as `proposed` in #371 and accepted by the maintainer on 2026-12-08 (#374).
