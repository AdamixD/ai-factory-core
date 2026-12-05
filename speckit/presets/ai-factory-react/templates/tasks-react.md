
## Stack react: tasks per user story

<!--
  ACTION REQUIRED when a story changes the web user interface: include these
  tasks in the story's phase above (with real paths and IDs), then delete this
  section. Order inside a story: schema, mock, feature, end-to-end.
-->

- [ ] T### [US#] Zod schema(s) in `web/src/domain/<name>.ts` with unit tests (cite the FR or `SRC-NN@vN`)
- [ ] T### [US#] MSW handler(s) in `web/src/mocks/` returning data parsed by the schema
- [ ] T### [US#] API client call(s) in `web/src/api/` (and the contract draft in `specs/<feature>/contracts/` with `contracts/openapi.yaml` when the API changes)
- [ ] T### [US#] Feature screens and components in `web/src/features/<feature>/` (shadcn/ui components, theme tokens only)
- [ ] T### [US#] End-to-end test `web/e2e/<story>.spec.ts` ending with the axe scan
- [ ] T### [US#] `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` and `npm run e2e` green in `web/`
- [ ] T### [US#] Prototype stories (stage P1): update the demo script (`af-prototype`)
