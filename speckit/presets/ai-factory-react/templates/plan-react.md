
## Stack react (`web/`)

<!--
  ACTION REQUIRED when the feature changes the web user interface; otherwise
  replace this section with: Not affected – <reason>.
  Conventions: docs/tech.md and docs/structure.md, section "Stack react";
  ai-factory-core ADR-0024. Each item names the concrete files.
-->

- **Feature directory**: `web/src/features/<feature>/` – screens, routes and
  components of this feature; no import from another feature or from `app/`.
- **Schemas**: Zod schemas in `web/src/domain/` shared by the API client, the
  mocks and the tests; list each new or changed schema and the requirement or
  source it comes from.
- **API and mocks**: client calls in `web/src/api/`; an MSW handler in
  `web/src/mocks/` for every endpoint the feature uses, returning data parsed by
  the schema. Stages P1–P2 (prototype, acceptance): the mocks are not a contract –
  no `specs/<feature>/contracts/` and no change to `contracts/openapi.yaml`; the
  contract starts at P3 (`af-derive-model`). From P3 on, an API change also changes
  the draft in `specs/<feature>/contracts/` and `contracts/openapi.yaml`
  (constitution, One API Canon).
- **Components and tokens**: `web/src/components/ui/` (shadcn/ui) and theme
  classes only; no colour literals, arbitrary values or inline styles.
- **Tests**: unit tests next to the code; one end-to-end test per user story in
  `web/e2e/`, each ending with the axe scan (WCAG 2.1 A and AA).
- **Checks**: `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`,
  `npm run e2e` in `web/` (CI `Web`).
