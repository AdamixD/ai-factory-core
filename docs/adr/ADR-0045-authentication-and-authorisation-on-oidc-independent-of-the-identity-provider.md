---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0045 Authentication and authorisation on OIDC, independent of the identity provider

## Context and Problem Statement
Products built from core need users to sign in, roles per user and calls between
services (the formula-maker pilot has the roles technologist, reviewer and viewer and
calls report-service for a formula sheet). Core has no rule for any of this yet: no
policy under `policies/`, no module in a stack package, and the React template runs on
mocks without a user (ADR-0024, ADR-0025).

The organisation signs users in with Microsoft Entra ID today and plans to move its
applications to PingFederate. A module written against one provider's SDK and claims
(MSAL, `oid`, `scp`, managed identity, on-behalf-of) would have to be rewritten in
every product at the move. The maintainer also wants to check the whole module of a
product locally and in CI, without a connection to either provider.

How do products authenticate users and services and authorise their actions, so that
the identity provider can change without changing the products, and the module can be
tested without the provider?

## Decision Drivers
- One mechanism for every product, delivered and checked by core (ADR-0016: security
  rules are policies with checks).
- The identity provider is configuration: Entra ID now, PingFederate later, with no
  provider-specific code in a product.
- The product's own module can be tested end to end locally and in CI.
- No tokens in the browser; the least privilege for every call between services.
- Authorisation where the data is: per object, not only per endpoint (OWASP API1,
  broken object level authorisation).
- An audit trail that names the user, also in the services a product calls.

## Considered Options
1. OIDC independent of the provider: a backend for frontend (BFF), IdP profiles in
   configuration, roles in the token and per-object rules in code
2. Entra ID native: MSAL in the browser, Entra claims, managed identity and on-behalf-of
3. OIDC independent of the provider with a single-page application holding bearer tokens
4. Each product chooses its own mechanism

## Decision Outcome
Chosen option: "1", because it is the only one that survives the move to PingFederate
without changes in the products, keeps tokens out of the browser, and lets a product's
whole module run against a local OIDC server.

- **Standards only.** Products use OpenID Connect and OAuth 2 as specified: discovery
  (`/.well-known/openid-configuration`), JWKS, authorisation code with PKCE, and the
  grants below. No provider SDK in product code.
- **IdP profiles.** A profile in configuration describes one provider: issuer,
  audience, the claim paths of the subject and the roles, the scope claim (`scope` or
  `scp`), the token mode and the delegation mechanism. Entra ID and PingFederate are two
  equal profiles; a local OIDC server is a third, for development and CI only.
- **Backend for frontend.** The product's backend is the OIDC client (a confidential
  client). The browser holds only an httpOnly, `Secure`, `SameSite` session cookie and
  never sees a token; the frontend knows only the session endpoints (sign in, sign out,
  the current user and roles). The prototype on mocks (ADR-0025) mocks these endpoints
  with a user switcher.
- **Access tokens.** An API validates a JWT locally by default (signature from JWKS,
  `iss`, `aud`, `exp`, `nbf`, issuer on the allowlist). Token introspection (RFC 7662)
  is an optional mode of a profile for a provider that issues reference tokens; a
  profile without it works fully.
- **Service to service.** In a user context the caller exchanges the user's token for
  one with the callee's audience and a narrower scope: token exchange (RFC 8693) in the
  PingFederate profile, on-behalf-of in the Entra profile, behind one "delegated call"
  operation. Without a user (jobs, events, migrations) the caller uses
  `client_credentials` authenticated with `private_key_jwt` or mTLS. Forwarding a
  received token unchanged is forbidden.
- **Authorisation in two layers.** Application roles named `<Object>.<Role>` (for
  example `Formula.Author`, `Formula.Reviewer`, `Formula.Reader`) are checked per
  endpoint, deny by default; roles are assigned to groups in the provider, never read
  from a groups claim. Per-object and domain rules (ownership, state, four-eyes
  approval) live in one `authorize(principal, action, resource)` function per product,
  covered by unit tests. A policy engine (OPA, Cedar) is not adopted now.
- **IdP manifest.** A product declares in its repository what it needs from the
  provider: roles, scopes, redirect URIs, its clients and the services it calls (core
  has no such manifest yet; the implementing feature names its file and format). The
  organisation's identity team applies it in Entra ID
  or PingFederate; products hold no infrastructure code for the provider.
- **Local and CI.** A local OIDC server in a container issues tokens with each
  profile's claim shapes and supports the flows above, so sign-in, token validation,
  roles, per-object rules, delegation and `client_credentials` run in tests and
  end-to-end runs. The issuer allowlist of production configuration contains only the
  real providers, and the development mode refuses to start in production.
- **Compatibility matrix.** One test suite of the module runs against the local server
  in every CI run and against an Entra ID test tenant and a PingFederate staging
  environment before a release; differences between providers go into the profile,
  never into product code.
- **Out of scope here.** The choice of libraries for Node and FastAPI and of the local
  OIDC server, the manifest's format, the policies and their checks, and where the
  module lives (stack packages, catalogue block for the session) are decided by the
  implementing feature, after research. The implementation is needed before the first
  product calls another service with a user (report-service) and before the
  `node-react` and `fastapi-react` presets ship a backend.

### Consequences
- Good: moving from Entra ID to PingFederate changes configuration and the identity
  team's setup, not product code.
- Good: everything the product builds (sign-in, session, validation, roles, per-object
  rules, delegation) is testable locally and in CI; only the provider's own
  configuration (MFA, conditional access, client registration) needs a real tenant.
- Good: services authorise per user and their audit names the user; a token is valid
  only for the service it was issued to.
- Good: no tokens in the browser; the frontend has no OIDC client.
- Bad: every product with a UI needs a backend for its session, also a thin one; the
  prototype on mocks only simulates it.
- Bad: two delegation mechanisms (RFC 8693 and on-behalf-of) and an optional
  introspection mode to maintain and test in the matrix.
- Bad: every called service needs its own per-user rules; a call costs one extra
  request to the provider until the exchanged token is cached.
- Bad: the identity team applies the manifest by hand until an automated path exists.

### Confirmation
- At implementation: policies for inbound and outbound authentication under
  `policies/` with checks in CI (ADR-0016); a test that production configuration
  allows only the profiles' real issuers; the module's test suite passes against the
  local OIDC server in CI.
- Before a product's first release: the same suite passes against the Entra ID test
  tenant, and against PingFederate staging once it exists.
- A review finds no provider SDK and no provider-specific claim name in product code
  outside the IdP profile.

## Pros and Cons of the Options

### 1. OIDC independent of the provider, BFF, profiles, two-layer authorisation
- Good: survives the change of provider; tokens stay on the server; fully testable
  locally.
- Bad: a backend per UI product; more moving parts (profiles, two delegation
  mechanisms).

### 2. Entra ID native
- Good: the best documented path today; managed identity needs no secrets.
- Bad: every product is rewritten at the move to PingFederate; MSAL, managed identity
  and on-behalf-of cannot run without Entra, so the module is not testable locally.

### 3. OIDC independent of the provider with a single-page application
- Good: simpler; one bearer format for users and services; works without a backend.
- Bad: tokens in the browser (the OAuth 2 for browser-based apps guidance prefers a
  BFF); an OIDC client in every frontend; signing out and token refresh in the browser.

### 4. Each product chooses
- Good: no central work now.
- Bad: as many security models as products; no common policy, check or test suite;
  the move to PingFederate is planned product by product.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #125 (issue #124); acceptance recorded in issue #129.
- Decision of the maintainer on 2026-12-02 after a grilling round: BFF, JWT by default
  with optional introspection, Entra ID and PingFederate as two IdP profiles, delegated
  calls by token exchange in a user context and `client_credentials` without a user,
  roles named `<Object>.<Role>`, the IdP manifest in the product's repository; issue #124.
- Resolves the design vault's deferred decision F0.7 (AuthN/AuthZ).
- Standards: OpenID Connect Core and Discovery 1.0; RFC 6749 (OAuth 2), RFC 7636
  (PKCE), RFC 7662 (introspection), RFC 8693 (token exchange), RFC 7523
  (`private_key_jwt`), RFC 8705 (mTLS); OAuth 2.0 for Browser-Based Applications
  (IETF draft, BFF pattern); OWASP API Security Top 10 2023, API1.
- Related: ADR-0011, ADR-0016, ADR-0024, ADR-0025.
