# Runbook – product sync from a core release

Product sync brings a core release into an `ai-factory-<product>` repository as one pull
request (FR-07, ADR-0021, ADR-0064): the managed files, the UI catalogue, the generated
agent files and indexes, the `AGENTS.md` and `.gitattributes` blocks and the Spec Kit layers of a release tag,
recorded in `.factory/manifest.json` and `.factory/factory.lock`. The core workflow
`Product sync` runs it for every listed product when a core Release is published (section 5);
the local run below stays the recovery path (ADR-0014, ADR-0021). The command, the formats
and the exit codes are in `docs/tech.md` ("Product sync").

## Before
- The release is published: an annotated tag `vX.Y.Z` on `main` and a published (not
  draft) GitHub Release (`docs/runbooks/release.md`, ADR-0060).
- A core clone and a product clone, `uv` installed, `gh` signed in with access to the
  product (issues, pushes, pull requests); the product's working tree is clean and
  `origin/develop` exists.

## 1. Sync and open the pull request
```bash
git -C <core> fetch origin main --tags
git -C <core> switch --detach vX.Y.Z
uv run <core>/generator/factory_sync.py --root <core> --product <product> --pr
```
Without `--pr` the command only writes the product's working tree, for a look first; run
`--check` to compare without writing. With `--pr` it:
1. creates the product issue `Sync ai-factory-core vX.Y.Z`, or reuses the one with exactly
   that title (open or closed), type Task when the owner has issue types
   (`docs/runbooks/issue-types.md`);
2. resets the branch `sync/<N>-core-vX.Y.Z` (N = that issue) from `origin/develop`, writes
   the files and commits `chore: #<N> sync ai-factory-core vX.Y.Z` (no commit and no pull
   request when nothing differs);
3. pushes with force-with-lease and creates, or edits, the pull request into `develop`;
   its body says `Closes #<N>`, links the Release, names the dashboard bundle and lists the
   changed, adopted, removed and conflicting files.

The dashboard bundle (US-17): when the Release lists `ai-factory-dashboard-vX.Y.Z.tar.gz`, sync
checks the download against GitHub's digest and installs it in `.factory/dashboard/` (collapsed as
generated in the pull request); the report prints `dashboard: <name> (sha256 …)` and the body
`Dashboard: <name> (sha256 …) – installed in .factory/dashboard/; …`. A release without it (before
v0.4.0, the v0.3.x line) gives `dashboard: none in vX.Y.Z` / `Dashboard: none in vX.Y.Z` and removes
an earlier bundle. The directory belongs to sync: a file there that is not in the archive is a
conflict – delete it in a product pull request. After the merge, `python3 scripts/factory_dashboard.py` serves it at
`http://127.0.0.1:8765/` – no Node needed. A public product also publishes it on Pages: section 4,
"The dashboard on Pages".

A rerun from the same tag reuses the issue, the branch and the pull request.

## 2. When it stops
| Message | Cause | What to do |
|---|---|---|
| HEAD is not an annotated tag `vX.Y.Z` | core is on a branch, a lightweight tag or another name | switch core to the release tag |
| tag not reachable from `origin/main` | the tag is not a release | use a release tag; fetch `main` |
| the core working tree is not clean | core has local changes or untracked files, so it is not exactly the release | stash or clean core, then rerun |
| `vX.Y.Z` differs from the tag on origin | the local tag is not the published one, or origin has none | fetch the release tag (`git fetch origin --tags --force`) and check it out |
| no GitHub Release `vX.Y.Z` | the tag has no Release | publish the Release (`docs/runbooks/release.md`) |
| Release `vX.Y.Z` is a draft | the Release is unpublished (ADR-0060) | publish the draft, then rerun |
| dirty working tree, missing `origin/develop` | the product clone is not ready | commit or stash; fetch `develop` |
| push rejected (force-with-lease) | someone changed the remote sync branch since the last fetch | fetch, check what changed, rerun |
| `gh` failed | not signed in or no access | fix `gh auth`, rerun: it edits or creates the pull request |
| cannot list the assets of the Release, cannot download `…/ai-factory-dashboard-…` | `gh` or the network failed | rerun; nothing was written |
| the download has sha256:…, GitHub's digest is … / refused archive | the asset is not the one the release attached | do not sync; open an issue in ai-factory-core (the Release's asset was replaced or is broken) |

These stop with exit 2 (refused: guard, git state, a failed Spec Kit install, push or `gh`
failure); the product is switched back to its original branch with nothing staged, and a
pushed sync branch stays: a rerun continues. `--unreleased` (no guard) is only for core CI and
cannot open a pull request.

## 3. Conflicts
A managed file the product changed by hand (its hash differs from the manifest) is not
overwritten: sync keeps it, lists it as a conflict in the pull request body and exits 1;
the pull request is still opened and its `Core sync` check stays red (ADR-0013). The same
holds for a hand edit inside the `AGENTS.md` or `.gitattributes` block and for a file core dropped but the
product changed. Resolve each conflict in one of two ways:
- **Take core's version**: in a normal product pull request, restore the content of the
  last sync (the file as it is at that sync's merge commit, whose hash the manifest holds:
  `git checkout <last sync commit> -- <path>`), merge it, then rerun the sync: an unchanged
  file is written with the tag's version. Do not delete the file instead: `develop` would then
  miss a managed file of the locked tag and that pull request's `Core sync` would be red.
- **Keep the change**: request it in core (an issue in ai-factory-core, filed as in
  `docs/runbooks/issue-types.md`, "Filing an issue"); the product keeps
  the conflict, and its sync pull request waits, until a core release carries the change.

### A product file that core now manages
A file core starts to manage (a new `managed:` entry) that the product already holds from the
template is a conflict ("exists and is not from core") unless its content is one the entry's
`adopts:` lists – an earlier version core itself shipped (`stacks/README.md`). Then sync
takes it over and writes core's version. Example: v0.3.0 manages `api/app/core/auth.py` (core
US-15, spec 303) and adopts its v0.2.0 template stub; a product that edited the stub resolves
the conflict as above.

**Stack `fastapi`, first sync to v0.3.0 or later** (a product made from v0.2.0, such as
report-service). Sync brings the OIDC module (`api/app/core/auth.py`, `api/app/core/oidc.py`,
`api/scripts/dev_token.py`, its tests and the service `idp` of `api/compose.yaml`); the
template files stay the product's, so in the same pull request:
- The licence gate (core spec 330): sync takes over `api/scripts/check_licenses.py` when it is
  the v0.2.x template file, and adds `api/tests/test_check_licenses.py`. Exceptions now live in
  the product's own `api/licence-exceptions.toml`, which sync never writes, and a missing file
  means no exceptions. The v0.2.x check carried the certifi exception, so add the file in the
  same sync pull request: copy core's `stacks/fastapi/template/licence-exceptions.toml` (the
  certifi entry; check the version against `api/uv.lock`), or `API lint` fails on certifi. When
  the product added exceptions to the old check, sync reports it as a conflict. Then move each
  entry of its `EXCEPTIONS` to an `[[exception]]` of the new file, with the chosen licence, the
  reason, the evidence link to that version's LICENSE, who accepted it and when. Restore the
  old check to core's v0.2.x content (`git -C <core> show v0.2.1:stacks/fastapi/template/scripts/check_licenses.py`)
  and rerun the sync. In `api/tests/test_scripts.py` delete the two licence tests and the
  `check_licenses` import: their copies are in the managed test file.
- `api/pyproject.toml`: the dependency `"joserfc==1.8.0"`; in the import-linter contract
  `GR-AUTH-001 …` the ignore `"app.core.oidc -> httpx2"`; the ruff bans of `msal`,
  `azure.identity` and `fastapi_azure_auth` (GR-AUTH-006); then `uv lock`.
- `api/.env.example` and `api/.env`: `OIDC_PROFILE`, `OIDC_ISSUER`, `OIDC_AUDIENCE` and
  `IDP_PORT` (copy them from core's `stacks/fastapi/template/.env.example`).
- `api/idp/local.json`: the personas and their roles `<Object>.<Role>` (start from core's
  template).
- `api/app/main.py`: `auth.configure(app)` after `problems.install(app)`, so a forbidden
  configuration refuses to start (without it the first request refuses).
- `api/app/authz.py` and `api/tests/test_authz.py` from core's template, and a role
  `require_role("<Object>.<Role>")` on every `/v1` operation (GR-AUTH-004; the rule tests fail
  until each has one); gate 3's `tests/contract/conftest.py` gives the test token every
  declared role (core's template).
- The contract gates (core T-29, spec 328): sync takes over `api/scripts/gates.py`,
  `api/scripts/schema_compare.py`, `api/tests/contract/conftest.py` and
  `api/tests/contract/test_canon.py` when each is the v0.2.x template file, and adds
  `api/tests/test_gates.py`. A product that edited one resolves the conflict as above: fakes of
  upstreams for gate 3 move from `conftest.py` to the product's own
  `api/tests/contract/overrides.py` (`def apply(app: FastAPI) -> None`); the
  `api/contract-allowlist.yaml` stays the product's. In `api/tests/test_scripts.py` delete the
  gate and identity tests and the `gates, schema_compare` imports: their copies are in the
  managed test file.
- The security scheme (core T-29, GR-AUTH-004): `auth.py` now exports the `oauth2` scheme with
  each operation's role as its scope instead of `bearer`. In the same pull request the canon
  declares `components.securitySchemes.oauth2` (a `clientCredentials` flow with the identity
  provider's `tokenUrl`, the roles as `scopes`) and `security: [{oauth2: [<role>]}]` on every
  operation (`af-derive-model`'s contract rules), and the allowlist entries for
  `securitySchemes` and `security` go.
- Service-to-service authentication (core US-27, spec 304, ADR-0045, ADR-0049): sync takes over
  `api/app/core/upstream.py` and `api/tests/test_upstream.py` when each is the v0.2.x template
  file (or the develop template before US-27), and adds `api/app/core/oidc_client.py`, its test,
  `api/tests/test_idp_manifest.py`, `api/tests/test_oidc_matrix.py`, the GR-AUTH-007 fixtures,
  `.factory/schemas/idp.schema.json` and the runbook `docs/runbooks/idp-compatibility-matrix.md`. A product that changed its `upstream.py` resolves the
  conflict as above: its own code moves to `api/app/integrations/<upstream>/`. In the same pull
  request:
  - `api/pyproject.toml`: the dependency `"authlib==1.9.11"`; in the import-linter contract
    `GR-AUTH-001 …` the ignore `"app.core.oidc_client -> httpx2"`; then `uv lock`.
  - `api/.env.example` and `api/.env`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_KEY`, `OIDC_CLIENT_KEY_ID` and
    the commented `OIDC_TOKEN_MODE` (copy them from core's `stacks/fastapi/template/.env.example`;
    a local key: `uv run python -m scripts.dev_token --new-client-key .env`).
  - `contracts/idp.yaml` when the API requires roles or calls an upstream in the identity provider
    (`tests/test_idp_manifest.py` fails until it exists): the application and its audience, every
    role of a `require_role` with its members, the delegated scopes, `redirect-uris: []` and the
    client (`authentication: private_key_jwt`, `key-ids`); start from core's
    `stacks/fastapi/golden/contracts/idp.yaml`.
  - `contracts/upstreams.yaml`: an OIDC upstream (`oidc-client-credentials`, `oidc-delegated`)
    needs `in-idp: true` and `audience`, and no `secrets` (`client-id` and `client-secret` are
    refused, GR-AUTH-008); the CI step of `check_upstreams.py` fails until then.

**Stack `fastapi`, the deploy-ready service (core US-26, ADR-0075; a breaking change).** Sync adds
the image (`api/Dockerfile`, `api/Dockerfile.dockerignore`), the production server
(`api/scripts/serve.py`, `api/scripts/http_probe.py`), the migration step (`api/scripts/migrate.py`),
the readiness module (`api/app/core/readiness.py`), the image smoke (`api/scripts/image_smoke.py`),
`api/scripts/system_packages.py`, their tests, the services `migrate` and `app` of
`api/compose.yaml` and the job `API image` of `.github/workflows/fastapi.yml`. In the same pull
request:
- `api/system-packages.txt`: copy core's `stacks/fastapi/template/system-packages.txt` and add every
  operating-system library the product loads at runtime, one per line with its licence and the
  reason (`<package>  # <licence> – <reason>`); review the licences under the organisation's legal
  policy. report-service (WeasyPrint): the packages WeasyPrint's installation guide names for
  Debian and Ubuntu (`libpango-1.0-0`, `libpangoft2-1.0-0`, `libharfbuzz-subset0`) and a font
  package such as `fonts-dejavu-core`; check each licence on its Debian package page. Without the file the image builds without them, and
  the image smoke or the test jobs fail where the code loads a library at import.
- `api/app/main.py`: `from app.core import readiness` and `app.include_router(readiness.router)`
  beside `/health`, as in core's template, so `/ready` exists (the image smoke fails without it).
- A product that already has its own `api/Dockerfile` (or `api/Dockerfile.dockerignore`) gets a
  conflict ("exists and is not from core"): move what its file adds to `api/system-packages.txt`,
  or request a hook in core for anything else, then delete the file and rerun the sync.
- `api/.env.example`: the commented server variables (`PORT`, `WEB_CONCURRENCY`,
  `FORWARDED_ALLOW_IPS`, `GRACEFUL_SHUTDOWN_TIMEOUT`) from core's template, for operators.
- The template's body-limit fix (core #370): copy `body_too_large` and its use in `_unexpected` of
  `api/app/core/problems.py`, the `body_too_large` branch of the `trace` middleware of
  `api/app/main.py` and the raw-read tests of `api/tests/rules/test_error_rules.py` from core's
  template, so an endpoint that reads the raw body answers an oversize body with the 413 problem.
- If the product's branch protection lists required checks, add `API image`.

Local customisation lives in `.factory/local/` and outside the `AGENTS.md` and
`.gitattributes` blocks; sync never touches either. The first sync with the `.gitattributes`
block (core ADR-0073) appends it after the product's own lines; its older `merge=union` lines
for the registers and the roadmap are then overridden (a later line wins) and listed in the
pull request body under "`.gitattributes` lines the block overrides": delete them in a separate
product pull request if you like. Each clone enables the driver once:
`git config merge.register.driver 'python3 scripts/merge_registers.py %O %A %B %P'`. Spec Kit files edited by hand are replaced, not reported; template
changes go through `.specify/templates/overrides/` (constitution IV).

### A data model the package script rejects
After the managed files, sync runs the product's `scripts/data_model_package.py`, then
`scripts/data_model_diagram.py`, and regenerates `docs/generated/data-model/` with its ER
diagrams (core ADR-0068 points 6 and 9). When a script rejects `docs/data-model.md` – a broken
GR-DATA rule, a model still in the format before the data model convention, or a diagram the
placement file `docs/data-model-layout.json` makes unroutable (GR-DATA-019) – sync lists the conflict `docs/generated/data-model` with the script's
findings and exits 1. Neither way above applies: fix the model in a normal product pull request
(`af-derive-model`), or, for a model in the earlier format, add the line
`Format: legacy – migrating in #<issue>` under its header paragraph in a documentation-only pull
request, merge it, then rerun the sync; the product migrates its model, contract and package
later on the full path and removes the line (core FR-42). Sync never writes the line itself.

## 4. Merge
The pull request skips `Spec artefacts`, `Review record` and `Catalogue` when its diff
stays within the manifest's files (a file core dropped only as a deletion), the manifest,
the lock and the Spec Kit paths, and `AGENTS.md` and `.gitattributes` change only inside
their blocks (ADR-0064, ADR-0073);
`Commit messages`, `Core sync` and every other check run. The three checks use the exemption
helper of the release being synced: core's `scripts/ci/sync_exemption.py` at the tag `vX.Y.Z` of the
branch, downloaded from public core without a token, when `develop` has `core-sync.yml` (when the
download fails, a warning and the merge base's helper; Bug #640, ADR-0112). Each step logs `Sync exemption helper: <source>`. `Core sync`
(workflow `core-sync.yml`) runs on `pull_request_target`, that is, as it is on `develop`, and proves
that the pull request's workflows and helper are the tag's: the pull request cannot change either
for itself. `Core sync` downloads the dashboard archive of the lock's tag again and fails when a
file of `.factory/dashboard/` or the lock's `assets` differs from it, or when the download fails
(rerun the check). Any other file on the
branch removes the exemption. A breaking core change (the release notes mark it **Breaking:**,
core ADR-0074) that the product must answer in the same merge – a change of the generated
DDL needs a migration (core ADR-0068), a check that now fails needs a fix – is taken on the
full path in the sync pull request itself: add the product's change to the sync branch, write
its spec, review it, and give the title `!` when the change is breaking for the product's own
consumers (GR-GIT-008, GR-GIT-009). Other product changes after a breaking core change go in a
separate `feat/` or `fix/` pull request after the sync. Merge with `af-merge` when every
check is green. Because branch protection is not enforced (ADR-0002), the merge train
carries the rule: when `develop` has `.github/workflows/core-sync.yml`, it refuses (exit 1) a
pull request whose `Core sync` check run is missing or does not come from a
`pull_request_target` run of that file, or that has another check run named `Core sync` from
another workflow or app (ADR-0064; #268 R4-1).

### Core sync on a public repository
GitHub blocks `pull_request_target` on a public repository that has no Actions event policy
(its default policy for public repositories, enforced since 2026-12-02), so `Core sync`
never starts: its run ends in `startup_failure` and the merge train refuses the pull request
for a missing `Core sync` run (#307). Every public product needs one repository Actions
policy, created once by the owner (it is a repository setting, never changed by an agent):
Settings → Actions → **Policies** → New policy, name `allowed-events`, enforcement **Active**,
target all workflows, rule **Restrict events** allowing `push`, `pull_request`,
`pull_request_target`, `schedule` and `workflow_dispatch` (the events of the workflows core
ships). Check it with
`gh api -H "X-GitHub-Api-Version: 2026-03-10" "repos/<owner>/<repository>/actions/policies?has_parents=true"`.
After creating it, close and reopen the sync pull request (or push to it) to start `Core sync`.
When `Core sync` is missing, the train reads the policies and names this section if none
allows the event. A private repository has no default policy; an event rule there must not
leave `pull_request_target` out either.

### The dashboard on Pages
The managed workflow `.github/workflows/dashboard.yml` (spec 547; FR-33, ADR-0062) needs no Node.
Its job `Dashboard snapshot` builds `dashboard.json` of `develop` (a pull request: its merge state)
with `scripts/factory_dashboard.py`, puts it beside the installed bundle of `.factory/dashboard/` and
keeps the site as the run's artefact `dashboard-snapshot` (7 days) on every pull request into
`develop` or `main`, every push to them and every dispatch. `Dashboard on Pages` publishes the site
only for a push to `develop` or a dispatch on `develop`, of a public repository, with the bundle
installed and Pages building from GitHub Actions; the address is the run's environment URL
(`https://<owner>.github.io/<repository>/`), and on it the open pull requests are read live
(FR-54).

- **A private (or internal) repository never publishes**, whatever its plan (ADR-0062: on Pro and
  Team a private repository's Pages site is public). Its snapshot is the artefact and
  `factory dashboard`; the setup step `pages` reads `n/a`.
- **The setting** (the setup step `pages`, actor agent; the wizard `af-setup` runs it after the yes
  of the person in its session, ADR-0100):
  `gh api --method POST repos/<owner>/<repository>/pages -f build_type=workflow`, or with
  `--method PUT` when Pages already builds from a branch. GitHub then creates the environment
  `github-pages` with the default branch (`develop`) allowed. Check:
  `gh api repos/<owner>/<repository>/pages --jq .build_type` prints `workflow`.
- **The run's notices** (it passes in each case and publishes nothing): "No dashboard bundle in
  .factory/dashboard" – the lock's release has no dashboard asset; sync from one that ships it.
  "Pages is off" or "Pages builds from a branch" – run the setting above. "Pages could not be read"
  – the cause follows; the next push tries again, and when it persists the setup step `pages` names
  what to fix. "Only develop publishes" – a push to `main` or a
  dispatch on another branch. "A private repository never publishes" – as above.
- **The one red case**: an environment `github-pages` changed by hand so that `develop` may not
  deploy fails the job `Dashboard on Pages`; its error names the setup step `pages`. Add `develop`
  to the environment's deployment branches (Settings → Environments → `github-pages`), then
  dispatch the workflow on `develop`.
- **Required checks**: the workflow adds the checks `Dashboard snapshot` and `Dashboard on Pages`;
  they become required only when the administrator runs `scripts/setup_rulesets.py` again
  (`docs/runbooks/merge-train.md#rulesets`, ADR-0089). A skipped Pages job passes.
- A product that already had a file `.github/workflows/dashboard.yml` of its own gets a conflict
  (section 3): rename its own workflow in a product pull request first.

### Required product changes
Some core rules need a change in a file the product owns, which sync never writes: a file
outside the sync would end the exemption above. The sync pull request lists them under
"Required product changes" (and `factory sync` prints them). Today this is GR-SEC-002: when
`.gitignore` does not ignore `.env`, add `.env`, `.env.*` and `!.env.example` (#299). Make
each change in a separate product pull request (a `fix/` branch), merge it, then merge the
sync pull request; the train updates the sync branch with `develop` first.

**The chart dependencies of the catalogue** (a sync of stack `react` from a release before the catalogue's `chart`
and `sparkline`, to the release that brings them; core #643, ADR-0074, a breaking change). Sync copies the catalogue
files but never changes `web/package.json`, which the product owns, so the synced `chart.tsx` and `sparkline.tsx`
fail the product's typecheck until the product installs what they import. Before merging the sync pull request,
add the two pins of core's `stacks/react/template/package.json` to the `dependencies` of `web/package.json` – today
`"react-is": "19.3.1"` and `"recharts": "3.8.0"` – run `npm install` in `web/` and commit both files with
`web/package-lock.json` in a separate product pull request, as above (a `fix/` branch); its `Licences` check
passes (MIT). Then the sync pull request's checks pass unchanged.

**The catch-up of ended requirements** (a sync from a release without the consistency guard,
`v0.3.x`, to `v0.4.0` or later; FR-47, ADR-0076, #641). The guard arrives with the sync, so the
sync pull request's `Roadmap` fails on every `accepted` FR whose roadmap items have all ended
(`done` or `dropped`, one `done`), though their work merged long ago; the sync does not list
these. Run `af-requirements` step 6, its catch-up case, in one product pull request (the lean
path: a Task issue and a `docs/` branch) that sets those rows `implemented` and lists, per row,
its items and each `done` item's merged pull request; a row with a `done` item and no merged
pull request stays `accepted` until that is settled. Before the sync merges, check the branch
with the release's guard, from a temporary worktree of the sync branch (the script needs its
neighbours), in the clone on the catch-up branch:

```bash
git fetch origin
git worktree add --detach ../sync-guard "origin/sync/<N>-core-vX.Y.Z"
python3 ../sync-guard/scripts/ci/check_roadmap.py .   # [ok] Roadmap
git worktree remove ../sync-guard
```

Then merge it and the sync pull request as above. Example:
`AdamixD/ai-factory-report-service#67` set 17 FRs `implemented` before its sync to `v0.4.0`.

### A red develop that the sync fixes
A managed file can turn the product's `develop` red, as v0.3.0's image smoke did (#382), and its
fix reaches the product only through the sync. The merge train refuses every pull request onto a
red base, but from core v0.3.3 it takes a sync pull request whose diff is exempt (above) onto a
red `develop` (#393, ADR-0077): its head must be green and its `Core sync` must come from the
base's `core-sync.yml`. `scripts/merge-pr.sh <pr> --dry-run` says whether the exemption holds; a
pull request that also carries a product change is refused, so move that change to its own
pull request after the sync. When the sync needs the product's change in the same merge (a
breaking core change, section 4), the exemption cannot hold: open an issue in ai-factory-core
first. Never merge outside the train.

**One-off recovery** for a product whose own train predates v0.3.3 (its `scripts/merge-pr.sh`
has no `SYNC_BRANCH_RE`): the train that knows the exemption arrives with the sync itself, so run
the train of the sync branch once, from a temporary worktree of the clone. When the sync's
`Core sync` is green, that file is core's at the sync's tag.

```bash
git fetch origin
git worktree add --detach ../sync-train "origin/sync/<N>-core-vX.Y.Z"
../sync-train/scripts/merge-pr.sh <pr> --dry-run   # names the sync exemption of the red base
../sync-train/scripts/merge-pr.sh <pr>             # after the maintainer's yes (af-merge)
git worktree remove ../sync-train
```

Run the commands in the clone's directory, as above. After the merge, `develop` has the new
train, and every later sync uses it.

### A product on an older core, and a sync pull request that stays red
GitHub runs a pull request's `ci.yml`, `review.yml` and `tracker-sync.yml` from the pull request itself,
so a sync pull request brings the release's own rules: from core `v0.4.1` on, a product on any `v0.3.x`
or `v0.4.0` gets an exempt sync pull request even when its `develop` predates the release's Spec Kit
paths, and `Relay` passes with a notice while `develop` has no `scripts/tracker_sync.py` (Bug #640).
A sync pull request opened by an older release keeps that release's workflows: the `v0.4.0` sync pull
requests of products on `v0.3.x` fail `Spec artefacts`, `Catalogue`, `Review record` and `Relay` for
good. Do not fix them by hand and do not merge them: close the pull request and its issue (comment
"replaced by the sync to vX.Y.Z") once `Product sync` of the newer release has opened its own, or run
section 1 for the newer tag. The newer sync carries every change of the skipped release.

### First sync of a product created before US-13
Such a product has no manifest and no lock, and its merge base has no exemption helper and no
`core-sync.yml`. Without `core-sync.yml` at the merge base no `Core sync` would prove the pull
request's files, so the checks never download core's helper there (ADR-0112) and take none from the
merge base: its first sync pull request is not exempt. `Catalogue` (which runs as it is at the
merge base) fails, and so may `Spec artefacts` and `Review record`. The merge train never
overrides a failing check and nothing is merged with red checks (GR-GIT-005, ADR-0070), so such
a product has no supported sync path. None remains: formula-maker's first sync is merged, and
`factory init` gives every new product the helper, the workflow and the lock from the start.
Should one appear, do not merge its sync pull request: open an issue in ai-factory-core first
(a Bug, `docs/runbooks/issue-types.md`, "Filing an issue").

### Not synced yet
`Core sync` in a product without `.factory/factory.lock`, or with `tag: null` (made by init
from an untagged core), passes with the notice "not synced yet" until the first sync. It
always checks against `AdamixD/ai-factory-core`; the lock's `repository` is not used by CI.

## 5. Automatic sync on a core release
Core's workflow `.github/workflows/product-sync.yml` (`Product sync`, spec 266, ADR-0021)
runs section 1 in CI for every product of `.github/sync-products.json`, with installation
tokens of the sync GitHub App (`docs/runbooks/sync-app.md`).
- **Trigger**: a published core Release (`release: published`; not the tag push, because
  `scripts/release.py publish` pushes the tag before it publishes the Release, ADR-0060). A
  prerelease, a draft or a tag that is not `vX.Y.Z` stops the run. Also `workflow_dispatch`
  with `tag`, `dry_run` and `product`.
- **Preflight**: checks the list and that the App is installed on every listed repository;
  otherwise the whole run fails before any sync and names each missing one.
- **One job per product** (a failure does not stop the others): core at the tag, the product's
  `develop`, `factory sync --pr` as the App's bot user with a token for that product only.
  The job summary shows the pull request line and the sync output.
- **Dry run**: a dispatch is a dry run unless `dry_run` is false: sync writes only the
  runner's product checkout, nothing is pushed, no issue or pull request is made, and the
  summary shows the diff stat. Use it after setting up the App or adding a product. A failed
  dispatch run on `develop` does not block the merge train (`docs/runbooks/merge-train.md`).
- **Failures**: exit 1 (conflicts, or invalid sources) fails the job with an annotation naming
  the product; with `--pr` the pull request is still opened – resolve per section 3. Exit 2
  (refused) fails the job naming the product; the causes are in section 2 (for the App: a
  missing installation or permission, see `docs/runbooks/sync-app.md`). The job summary of a
  failed sync links this runbook; the preflight and a product job that failed before the sync
  (for example its App token step) still write a summary naming the cause's runbook.
- **Rerun**: rerun the failed job, or dispatch with the tag, `dry_run` false and `product`; the
  sync reuses the issue, the branch and the pull request. The local run of section 1 stays
  the fallback.

## 6. Adding a stack after a sync
A product grows by a stack package (e.g. `[react]` → `[react, fastapi]`, ADR-0047 rule 7) in
its own feature branch, from a core checkout at the tag its `.factory/factory.lock` names
(sync to the latest release first, step 1, and merge that):
```bash
git -C <core> checkout vX.Y.Z   # the lock's tag
uv run <core>/generator/factory_stack.py add fastapi --root <core> --product <product>
```
It refuses, writing nothing, when the lock names another tag ("sync it to vX.Y.Z first"),
the product differs from its lock, or a file it would write exists. Nothing is committed:
review the working tree and commit it in the feature's pull request, which is checked like
any `feat/` change (not a sync pull request). After a failure that names written files,
`git checkout -- . && git clean -fd` restores the product. Details: `docs/tech.md`
("Adding a stack to a product").
