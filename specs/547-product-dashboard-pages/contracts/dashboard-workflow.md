# Contract: the product workflow `dashboard`

Source `stacks/common/managed/dashboard.yml`; product path `.github/workflows/dashboard.yml`
(`factory init`, then product sync; ADR-0021). Header: the managed-file notice of the other managed
workflows ("Do not edit here: change stacks/common/managed/dashboard.yml in core").

## Triggers

```yaml
on:
  pull_request:
    branches: [develop, main]
    types: [opened, synchronize, reopened, closed]
  push:
    branches: [develop, main]
  workflow_dispatch:
```

No `pull_request_target`, no `workflow_run`, no `paths:` filter. Top-level `permissions: contents: read`.

## Job `snapshot` – `Dashboard snapshot`

- `runs-on: ubuntu-latest`; permissions `actions`, `contents`, `issues`, `pull-requests`, `pages`:
  read; concurrency `dashboard-snapshot-<pull request number or ref>`, cancel in progress;
  output `publish` from step `decide`.
- Steps, in order:
  1. checkout: `develop` unless the event is a pull request (then its merge ref); `fetch-depth: 0`;
     `persist-credentials: false`.
  2. `Assemble the site`: `$RUNNER_TEMP/site`; the bundle copied when
     `.factory/dashboard/index.html` exists; then `python3 scripts/factory_dashboard.py --mode
     snapshot --output "$RUNNER_TEMP/site/dashboard.json"` with `GH_TOKEN` (GitHub unavailable is
     data, FR-60).
  3. `Decide the publication` (id `decide`): the decision of [data-model.md](../data-model.md); notices:
     - no bundle: "No dashboard bundle in .factory/dashboard: nothing to publish. Sync from a core
       release that ships the dashboard (core docs/runbooks/product-sync.md)."
     - private: "A private repository never publishes to Pages (core ADR-0062): the snapshot is this
       run's artefact dashboard-snapshot."
     - another branch: "Only develop publishes to Pages: this run of <ref> keeps the snapshot as its
       artefact."
     - Pages off (HTTP 404): "Pages is off: nothing published. Run the setup step pages (core
       docs/runbooks/product-sync.md#the-dashboard-on-pages)."
     - another build type: "Pages builds from a branch, not GitHub Actions: nothing published. Run
       the setup step pages (…)."
     - the read failed: "Pages could not be read (<first line of gh's error>): nothing published. If it
       persists, check the setup step pages (…)."
  4. upload artefact `dashboard-snapshot` (the site, 7 days) – always.
  5. upload the Pages artefact (the site) – only `if: steps.decide.outputs.publish == 'true'`.

## Job `pages` – `Dashboard on Pages`

- `needs: snapshot`; `if: needs.snapshot.outputs.publish == 'true' && github.event_name !=
  'pull_request' && !github.event.repository.private`; permissions `pages: write`, `id-token:
  write`; concurrency `dashboard-pages`, not cancelled; environment `github-pages` with the page URL.
- Steps: configure-pages; deploy-pages (id `deploy`); `Name the setup step` with `if: failure()`:
  `::error title=Dashboard on Pages::` naming the setup step `pages` and the fix "add develop to the
  deployment branches of the environment github-pages (Settings → Environments)", and core's runbook
  section.

## Required checks (ADR-0089)

`setup_rulesets.py` derives `Dashboard snapshot` and `Dashboard on Pages` for `develop` and `main`.
A skipped Pages job reports and passes.
