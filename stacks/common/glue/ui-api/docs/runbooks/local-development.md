# Runbook: local development of the UI and the API

The product provides a UI (`{{ui.directory}}/`) and an API (`{{api.directory}}/`). `factory init`
wrote the root `compose.yaml`, the root `.env.example` and this runbook from the common glue
`[ui, api]` of ai-factory-core (ADR-0047, ADR-0055).

1. **Environment files**, once (only `.env.example` files are committed, GR-SEC-002):
   ```bash
   cp .env.example .env                                         # API_ORIGIN for the UI's dev proxy
   cp {{api.directory}}/.env.example {{api.directory}}/.env     # then set DB_PASSWORD
   ```
2. **Database** (Docker Compose 2.20 or newer, for `include`):
   ```bash
   docker compose up -d --wait db      # stop with: docker compose down
   ```
3. **API** on port {{api.dev-port}}, in `{{api.directory}}/` – the command is in the API's section of
   `docs/tech.md`.
4. **UI** dev server in `{{ui.directory}}/` – the command is in the UI's section of `docs/tech.md`
   (port 5173).

## What the dev proxy sends where

The UI's dev server reads `API_ORIGIN` and `API_PATHS` from the root `.env` (only variables with
the prefix `API_`; none of them reaches the UI bundle). When `API_ORIGIN` is set, every request
whose path starts with a prefix of `API_PATHS` (comma-separated, default `/v1`) goes to
`API_ORIGIN`; the browser stays on one origin, so the API needs no CORS for development. Without
`API_ORIGIN` the dev server proxies nothing and the UI runs on its mocks.

Check: `curl -si http://localhost:5173/v1/proxy-check` answers the API's
`application/problem+json` 404, not the dev server's HTML.

## Another origin

When the UI is served from another origin than the API (for example in production), set
`VITE_API_BASE_URL` in `{{ui.directory}}/`'s own environment at build time; the API client prefixes
every request with it. Leave it empty in development: the mocks match same-origin paths only.

## Sign-in

The API validates bearer tokens (ai-factory-core US-15, ADR-0045). The local OIDC issuer is the
service `idp` of `api/compose.yaml`, included by the root `compose.yaml`; a persona's token:
`cd api && uv run python -m scripts.dev_token viewer` (personas in `api/idp/local.json`). Sign-in
in the browser through a backend for frontend arrives with ai-factory-core US-28.
