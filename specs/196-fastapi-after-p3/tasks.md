# Tasks: Stack `fastapi` after P3

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Organization**: by part, so parts A, B and D can be delegated in parallel (disjoint files);
C writes CI in parallel and goes green once A and B are in. Labels: `[P]` parallel within its
part, `[A]`–`[D]` the part, `[USn]` the spec's user story. After each part: its checks, a commit
`feat: #196 …` (`docs: #196 …` for D). One `af-code-review` round on the whole branch at the end.

## Setup

- [x] T001 Roadmap row US-05 → `in progress` in `docs/roadmap.md` (plan decision 11)

## Part A – backend runner, `Percent3`, golden vectors (`stacks/fastapi/`)

- [x] T002 [P] [A] [US2] `PERCENT3_PATTERN` and `Percent3` in `stacks/fastapi/template/app/core/decimals.py`, docstring example switched to `Percent3`; tests `test_GR_API_001_*` for `Percent3` (strings, numbers, serialisation, JSON Schema, a JSON number → 422 `problem+json` through a throwaway route) in `stacks/fastapi/template/tests/rules/test_api_rules.py` (spec FR-003; plan decision 4)
- [x] T003 [P] [A] [US1] `Check`, `CheckResult`, `pydantic_check` in `stacks/fastapi/template/app/core/invariants.py`; empty registry `INVARIANTS` with a docstring example in `stacks/fastapi/template/app/invariants.py`; import-linter `forbidden` contract for `app.invariants` in `stacks/fastapi/template/pyproject.toml` (spec FR-001; plan decision 1)
- [x] T004 [A] [US1] Runner `stacks/fastapi/template/tests/vectors.py` (format with `jsonschema` against the managed schema, stem, duplicate names, parity, cases, messages like `vectors.ts`) and the product run `stacks/fastapi/template/tests/test_invariants.py` (schema present, format and parity, one parametrised test per case) (spec FR-001; plan decision 2; after T003)
- [x] T005 [A] [US1] Self-tests `stacks/fastapi/template/tests/test_vector_runner.py`: correct file, no files, wrong validity, wrong code, malformed file, code on a valid case, message instead of a code, file without entry, entry without file (spec FR-002, SC-002; plan decision 3; after T004)
- [x] T006 [A] [US1] Golden slice: `Share` → `Percent3` in `stacks/fastapi/golden/api/app/items/schemas.py`; new `stacks/fastapi/golden/api/app/invariants.py` (`share` entry), `stacks/fastapi/golden/tests/vectors/share.json`, `stacks/fastapi/golden/docs/domain-model.md` (BR-01); `stacks/fastapi/golden/golden.py`: `OVERLAY` + `tests`, check `vectors` (`check_vectors.py ..`), mutation "a wrong vector case" (pytest fails), docstring table row (spec FR-004, SC-001; plan decision 5; after T002–T005)
- [x] T007 [A] [US1] `stacks/fastapi/stack.yaml`: `vectors: {file: template/tests/vectors.py, step: uv run pytest}`, `api-paths: {file: template/app/main.py, step: uv run pytest}`; `stacks/fastapi/sections/tech.md` (vectors row, `Percent3`) and `stacks/fastapi/sections/structure.md` (registry, runner) (spec FR-009, SC-005; plan decisions 8, 11; the `api-paths` row in `stacks/README.md` is T010 – both land before the generator test runs)
- [x] T008 [A] Checks of part A:
  `d="$(mktemp -d)/api"; uv run generator/factory_init.py --product smoke --stack fastapi --skip-speckit "$d" && uv run generator/stack_smoke.py --stack fastapi "$d" && python3 stacks/fastapi/golden/golden.py run "$d"` (Docker, uv);
  `uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator` (needs T010);
  `uv run generator/factory_sync.py --check`; `uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list`; `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`

## Part B – glue `[ui, api]`, dev proxy, base URL (`stacks/common/`, `stacks/react/`, `stacks/README.md`)

- [x] T009 [P] [B] [US3] `glue:` entry and header comment in `stacks/common/stack.yaml`; `stacks/common/glue/ui-api/compose.yaml` (include `{{api.directory}}/compose.yaml`, OIDC comment slot), `stacks/common/glue/ui-api/.env.example` (`API_ORIGIN=http://localhost:{{api.dev-port}}`, commented `API_PATHS`), `stacks/common/glue/ui-api/docs/runbooks/local-development.md`; no package name in any of them (spec FR-005, FR-007; plan decision 6)
- [x] T010 [P] [B] [US3] `stacks/README.md`: rule 3 (the glue's variables, the UI's optional base URL, "arrives with US-05" dropped), backend contract row `api-paths`, `vectors` proof wording (spec FR-009; plan decision 8)
- [x] T011 [P] [B] [US3] `stacks/react/template/vite.config.ts` (`loadEnv` on `..` with prefix `API_`, `server.proxy` for `API_PATHS` default `/v1` when `API_ORIGIN` is set), `stacks/react/template/src/api/client.ts` (`VITE_API_BASE_URL` prefix), `stacks/react/template/src/vite-env.d.ts`; a vitest test of the prefix and the same-origin default next to `client.ts` (`stacks/react/template/src/api/client.test.ts`); the proxy map built by an exported function of `vite.config.ts` and tested in `stacks/react/template/proxy.rules.test.ts` (several paths, no origin → no proxy); `stacks/react/sections/tech.md` (proxy, base URL) (spec FR-006; plan decision 7)
- [x] T012 [B] Checks of part B:
  `d="$(mktemp -d)/react"; uv run generator/factory_init.py --product smoke --stack react --skip-speckit "$d" && uv run generator/stack_smoke.py --stack react "$d" && test ! -e "$d/compose.yaml" && test ! -e "$d/.env.example"` (Node 26);
  `d="$(mktemp -d)/both"; uv run generator/factory_init.py --product smoke --stack react --stack fastapi --skip-speckit "$d" && (cd "$d" && cp api/.env.example api/.env && docker compose config --services | grep -qx db && grep -qx 'API_ORIGIN=http://localhost:8000' .env.example)`;
  `uv run generator/factory_sync.py --check` (name check); the generator tests (T008's command); `python3 scripts/ci/check_env_files.py`

## Part C – core CI (`.github/workflows/ci.yml`)

- [x] T013 [P] [C] [US3] `template-smoke-api`: `actions/setup-node` (react job's pinned SHA, `.nvmrc`, npm cache) when the matrix entry has `react`; after the fastapi smoke, the react smoke on the combined product (no `AF_BASELINES`); step "The [ui, api] glue": files present, `API_ORIGIN` value, `docker compose config --services` has `db`, API on 8000 and `npm run dev` in `web/` in the background, `curl` of `http://localhost:5173/v1/proxy-check` answers `application/problem+json`; `npm run build` with the root `.env` present leaves no `API_ORIGIN` value in `web/dist`; for the `fastapi` entry `test ! -e compose.yaml && test ! -e .env.example` (spec FR-008, SC-003; plan decision 9)
- [x] T014 [C] [US4] `template-smoke-api`, `react` entry, after the golden run: write `web/src/domain/invariants.ts` with the `share` entry (heredoc, pattern equal to `PERCENT3_PATTERN`, codes `share-format`, `share-type`) and run `npm test -- --run src/domain/invariants.test.ts` in `web/`; `template-smoke` (react): `test ! -e "$RUNNER_TEMP/react-smoke/compose.yaml" && test ! -e "$RUNNER_TEMP/react-smoke/.env.example"` (spec FR-008, SC-001; plan decision 9; after T013)
- [ ] T015 [C] Checks of part C: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (workflow pin and step tests); the steps of T013–T014 run by hand on a product from T012's second command after parts A and B; CI `Template smoke (fastapi)` green on the pull request

## Part D – skill, docs, register (`skills/af-fastapi/`, `docs/`)

- [ ] T016 [P] [D] [US5] `skills/af-fastapi/SKILL.md`: decimals pair with `Percent3`, section "Invariant vectors" (registry entry with `pydantic_check`, codes not messages, cases only in the vector file), the upstream-failure line cites core ADR-0063 (proposed) and US-24 #246; under 500 lines; `uv run generator/factory_sync.py` (spec FR-010; plan decision 10)
- [ ] T017 [D] [US5] Eval task `en-percent-vector` and its fixture in `skills/af-fastapi/evals/evals.json` and `skills/af-fastapi/evals/fixture/`; run the `af-fastapi` arm 3 times after part A and record `specs/196-fastapi-after-p3/evals.md` (spec FR-010; plan decision 10; after T006, T016)
- [ ] T018 [P] [D] `docs/tech.md` ("Invariant vectors": the backend runner; init step 3 and the stack table: the `[ui, api]` glue), `docs/structure.md` (`stacks/common/glue/ui-api/`, the template's runner and registry) (spec FR-011; plan decision 11)
- [ ] T019 [D] FR-29 status → `implemented` in `docs/requirements/requirements.md`; roadmap row US-05 → `done` in `docs/roadmap.md` (last commit before the pull request) (spec FR-011, SC-005; plan decision 11; after A–C are green)
- [ ] T020 [D] Checks of part D: `uv run generator/factory_sync.py --check`; `python3 scripts/ci/check_doc_ids.py`; `python3 scripts/ci/check_sources.py`; `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`

## Final

- [ ] T021 Run every check of `AGENTS.md` "Checks" (including `check_commits.py`, `check_spec_artifacts.py`, `check_review_record.py`), the template smoke for `[react]`, `[fastapi]`, `[react, fastapi]` and the golden mutations; then `af-code-review` (round in `specs/196-fastapi-after-p3/review.md`) and `af-pr` (spec SC-004)

## Dependencies

- Setup T001 first. A, B, D (T016, T018) start together; C (T013–T014) can be written at once
  but goes green only with A and B.
- Inside A: T002 and T003 in parallel → T004 → T005 → T006 → T007 → T008.
- Inside B: T009, T010, T011 in parallel → T012.
- T007's `api-paths` key and T010's README row must both be in before the generator test.
- T017 after T006 (the eval runs on the golden slice); T019 after A–C are green; T021 last.

## Task count per part

| Part | Tasks |
|---|---|
| Setup | 1 (T001) |
| A | 7 (T002–T008) |
| B | 4 (T009–T012) |
| C | 3 (T013–T015) |
| D | 5 (T016–T020) |
| Final | 1 (T021) |
