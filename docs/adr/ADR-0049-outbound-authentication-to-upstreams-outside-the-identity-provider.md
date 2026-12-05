---
status: accepted
date: 2026-12-04
decision-date: 2026-12-04
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0049 Outbound authentication to upstreams – OIDC, and Basic and API key only outbound to systems outside the identity provider

## Context and Problem Statement
ADR-0045 governs user authentication and calls between **our** services registered in
the identity provider:
- token exchange or on-behalf-of with a user;
- `client_credentials` with `private_key_jwt` or mTLS without one;
- a received token is never forwarded.

AI Factory services also read from and write to **external** systems (vendors, legacy
systems) that offer only Basic authentication or an API key. ADR-0045 does not cover
them. Without a rule, an agent picks the simplest mechanism also where OIDC applies,
or exposes an API key on its own service's inbound side.

How do services authenticate to upstreams, and what do they accept inbound?

## Decision Drivers
- **One inbound model:** ADR-0045 (identity provider JWT, BFF session); the audit names
  the user.
- **Integration without OIDC:** must be possible, but confined to systems outside the
  identity provider.
- **Secrets:** never in code, logs or URLs (GR-SEC-001, GR-LOG-003).
- **Checks:** a `MUST` rule needs a CI check (ADR-0016), language-independent where
  possible because `node` comes later (ADR-0048).
- **One declaration:** the list of upstreams extends ADR-0045's identity provider
  manifest rather than adding a parallel file.

## Considered Options
1. Four outbound modes per upstream; Basic and API key only for upstreams outside the
   identity provider; inbound only ADR-0045; a list of upstreams in the product; one
   HTTP client factory per stack
2. Basic and API key in both directions (also for clients of our services)
3. No rule in core; each product integrates its own way

## Decision Outcome
Chosen option: "1", because inbound stays one model (ADR-0045) while integrations with
systems without OIDC stay possible in a narrow, checkable scope.

- **Modes per upstream:**
  - `oidc-delegated` (ADR-0045, user context);
  - `oidc-client-credentials` (ADR-0045, no user);
  - `basic`;
  - `api-key`, in a header with a configurable name. A query parameter only by
    exception, with a reason in the upstream's entry, because it reaches proxy logs.
- **Scope of the modes:**
  - `basic` and `api-key` only for upstreams with `in-idp: false`;
  - an upstream registered in the identity provider uses OIDC modes only.
- **Inbound:** services accept only ADR-0045's model. No endpoint accepts Basic
  authentication or an API key.
- **List of upstreams** in the product repository, extending ADR-0045's identity
  provider manifest; the implementing feature names the file and format. Each entry
  holds:
  - a name;
  - the variable with the base URL;
  - the mode;
  - `in-idp`;
  - `audience` and scope for OIDC;
  - the header name for `api-key`;
  - the **names** of the secret variables, never values.

  It replaces ADR-0011's `api: consumer` (ADR-0047).
- **In the `fastapi` package:** one httpx client factory per upstream, built from
  `Settings`:
  - `httpx.BasicAuth`;
  - an `ApiKeyAuth(httpx.Auth)`;
  - Authlib for the OIDC modes (ADR-0045's research);
  - mandatory timeouts;
  - `traceparent` propagation;
  - secrets as `SecretStr`;
  - HTTPS outside development hosts.

  Upstream clients live in `app/integrations/<upstream>/`. The `node` package implements
  the same list and rules.
- **Candidate `MUST` rules and their checks** (the domain and IDs are set by the policy
  feature, for example `auth-outbound` from ADR-0045's confirmation):

  | Rule | Check |
  |---|---|
  | outbound calls only through the upstream factory | import-linter `forbidden` (httpx only in the factory and `app/integrations/**`); ruff `TID251` bans `requests` and `urllib.request` |
  | `basic` and `api-key` only for `in-idp: false` | a CI script on the list of upstreams (shared by stacks) |
  | no Basic or API key inbound | ruff `TID251` bans `fastapi.security.HTTPBasic`, `APIKeyHeader`, `APIKeyQuery` and `APIKeyCookie` in application code; a test allows only OIDC, OAuth2 or bearer in the `securitySchemes` of `app.openapi()` |
  | secrets only from `Settings` as `SecretStr` | GR-SEC-001 and a test of secret field types |
  | `Authorization` and API key headers redacted in logs | the GR-LOG-003 redaction test, extended |
  | every mode tested against a fake upstream | a template test on `httpx.MockTransport` |

- **Stages:**
  - `basic` and `api-key` depend neither on P3 nor on the identity provider, so they
    come with the `fastapi` package;
  - the OIDC modes come with ADR-0045's implementation.

### Consequences
- Good: one way into our services, and an audit without exceptions.
- Good: integrations with systems without OIDC have one checked path instead of many
  ad hoc HTTP clients.
- Good: the list of upstreams shows the identity team and reviewers every dependency.
- Bad: one more declaration file in products and a CI script to maintain.
- Bad: a consumer outside the identity provider that wants to call our service with a
  key needs its own ADR (machine authentication outside the identity provider, rotation,
  audit).
- Bad: Basic credentials and API keys are long-lived secrets; their rotation depends on
  the upstream's vendor and is not automated by core.

### Confirmation
- The `fastapi` package's template smoke passes the `basic` and `api-key` tests against
  a fake upstream: the header is sent and the secret is absent from the log.
- A fixture with `HTTPBasic` or `APIKeyHeader` in application code fails lint; a
  fixture with `basic` for an `in-idp: true` upstream fails the list script.
- The `MUST` coverage script (ADR-0016) passes for the new rules.

## Pros and Cons of the Options

### 1. Outbound modes, inbound only ADR-0045
- Good: a clear boundary, checkable in CI.
- Good: consistent with ADR-0045 and its manifest.
- Bad: an extra declaration and a script.

### 2. Basic and API key in both directions
- Good: easy integration for clients without OIDC.
- Bad: two inbound models, audit without a user, long-lived secrets on our side; breaks
  ADR-0045.

### 3. No rule
- Good: no work in core.
- Bad: HTTP clients scattered through code, secrets in logs and URLs; the agent picks
  the simplest mechanism.

## More Information
- Accepted by the maintainer on 2026-12-04 ("Akceptuję wszystkie") after the decision merged
  as `proposed` in #137 (issue #136); acceptance recorded in issue #138.
- Migrated from vault:ADR-0025 (accepted by the maintainer 2026-12-04). Evidence: design
  vault review "Standard FastAPI i jego zapewnienie – strategia wdrożenia w core
  2026-12-03", section U3.
- Extends ADR-0045 (not superseded). Related: ADR-0016, ADR-0047, ADR-0048.
- Versions and licences (httpx, Authlib `client_credentials` with `private_key_jwt`)
  are checked by the implementing feature.
