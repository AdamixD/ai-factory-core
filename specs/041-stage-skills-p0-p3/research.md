# Research: Stage skills P0–P3, skill selection per profile and the contract canon check

## 1. OpenAPI 3.1 validator

- **Decision**: `openapi-spec-validator` 0.9.0 (python-openapi, Apache-2.0), run as
  `uvx --from 'openapi-spec-validator==0.9.0' openapi-spec-validator contracts/openapi.yaml`.
  PyPI release 2026-05-20; upstream tag `0.9.0` =
  `2121137e4832871202b96a276b225b90f3aece50`; Python >=3.10. Supports OpenAPI 2.0,
  3.0, 3.1 (JSON Schema 2020-12) and 3.2, detected from the document.
- **Rationale**: the only Python tool that validates the document itself; works
  through `uvx` without Node, so it fits products without a UI (report-service).
  Verified locally by the research agent (uv 0.13.6, Python 3.13): a valid 3.1
  document exits 0; a missing `info.version` exits 1; a broken local `$ref` exits 2.
  Transitive licences are permissive (jsonschema MIT, referencing MIT,
  openapi-schema-validator BSD-3, jsonschema-path Apache-2.0, pathable Apache-2.0,
  lazy-object-proxy BSD-2, pydantic MIT, PyYAML MIT, rpds-py MIT).
- **Risk**: no option disables remote `$ref` resolution; a remote `$ref` makes the
  validator reach the network. Mitigation: `check_contract.py` rejects a `$ref` to
  `http://` or `https://` before running the validator (the contract stays
  self-contained). Exit codes are observed, not documented: the check treats any
  non-zero exit as a failure.
- **Alternatives**: `openapi-core` 0.23.1 (validates requests and responses, not the
  document); `openapi-schema-validator` 0.9.0 (validates instances; a transitive
  dependency); Redocly CLI 2.85.0 and Spectral 6.17.1 (richer lint, but Node
  required; style lint deferred).
- **Source**: vault review "Walidator OpenAPI 3.1 dla kontraktu produktu 2026-11-30"
  (research-agent, 2026-11-30).

## 2. Selector grammar for skills

- **Decision**: `metadata.scope` of a SKILL.md, a space-separated list of selectors
  `org`, `kind:<core|product>`, `stack:<name>`, `type:<name>`; any match selects;
  missing means `org`. POLICY.md `scope` accepts the same grammar (one function).
- **Rationale**: the Agent Skills standard allows only string values in `metadata`
  (skills-ref 0.1.1 validates `metadata` as a mapping of strings), so a list is
  written as one string. Reusing the policy grammar keeps one selection rule for
  everything sync distributes (ADR-0017).
- **Validation**: `kind` must be `core` or `product`; `stack:<name>` must name a
  directory under `stacks/` with a `stack.yaml` other than `common`; `type:<name>`
  is checked only for its shape (product types are open).
- **Alternatives**: `skills:` lists in `stack.yaml`; free keys (`kinds`, `ui`) – see
  the clarifications.

## 3. Finding OpenAPI documents without third-party parsers

- **Decision**: `check_contract.py` stays standard-library like the other managed
  checks. A tracked or unignored file (`git ls-files --cached --others
  --exclude-standard`) with suffix `.yaml`, `.yml` or `.json` is an OpenAPI document
  when a YAML line at column 0 matches `^["']?openapi["']?\s*:` or a JSON object has
  the key `openapi`. `docs/sources/**` is excluded: archived partner contracts are
  evidence, not the product's API (ADR-0023).
- **Rationale**: products have no Python dependencies outside `uvx` tools; a
  top-level key always starts at column 0 in block YAML; Git's ignore rules keep
  `node_modules/` and build output out.
- **Deleted drafts**: a draft deleted on the branch is detected from the base
  version (`git show <base>:<path>`).

## 4. Roadmap parsing

- **Decision**: `check_roadmap.py` (standard library) reads `docs/roadmap.md` as
  Markdown: the `## Stage` list items `- Current: <stage>` and `- Stages: <list>`,
  then one table per `## Now`, `## Next`, `## Later` with the exact header
  `| ID | Item | FR | After | State | Issue | Notes |`. The profile's `ui` is read
  from `.factory/factory.yaml` with a line regex (the file is written by init).
- **Stage lists**: `ui: web` → `P0a, P0b, P1, P2, P3, P4, P5`; `ui: none` →
  `P0a, P0b, P3, P4, P5`.
- **FR coverage**: FR rows of `docs/requirements/requirements.md` whose status does
  not start with `deprecated` must appear in at least one item's FR column.

## 5. Mock start failure in the `react` template

- **Decision**: move start-up into `src/app/bootstrap.tsx` (`bootstrap(root,
  startMocking)`), which renders `<App />` or, when `startMocking` rejects, a
  `MockingError` panel with `role="alert"`, the error message and the hint
  `VITE_API_MOCKING=disabled`, using theme classes (`text-destructive`,
  `border-destructive`); the error is also logged with `console.error`. `main.tsx`
  only wires the real worker. A Vitest test renders both paths.
