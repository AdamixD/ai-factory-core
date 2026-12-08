# Runbook – the sync GitHub App

Core's workflow `Product sync` (`.github/workflows/product-sync.yml`,
`docs/runbooks/product-sync.md` section 5) opens the sync pull requests in the products with
short-lived installation tokens of a GitHub App owned by the maintainer (ADR-0021,
"Credentials"). Pull requests opened with an App token start product CI normally, unlike
those opened with `GITHUB_TOKEN`. Registering the App, its private key and the repository
settings are done by the owner, never by an agent.

## 1. Register the App (owner, once)
A personal account can register a GitHub App
([registering a GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app),
checked 2026-12-06). Settings → Developer settings → GitHub Apps → New GitHub App:
- Name `ai-factory-sync`; homepage: the core repository; webhook off.
- Repository permissions: **Contents** read and write, **Pull requests** read and write,
  **Issues** read and write (each sync creates or reuses the product's sync issue,
  ADR-0064), **Workflows** read and write (a sync that changes a file in the product's
  `.github/workflows/` is pushed only with it; the first sync of `v0.2.0` failed without
  it, #290), **Metadata** read. No other permission.
- Where can it be installed: only on this account.

Then generate one private key (a `.pem` file) and note the **Client ID**.

## 2. Install it on the products only
Install App → the owner account → **Only select repositories** → every product repository of
`.github/sync-products.json`. Never install it on `ai-factory-core`: core holds the key, the
products hold no credentials. After a permission change on the App, accept the new
permissions on the installation (Settings → Applications → Installed GitHub Apps).

## 3. Core settings
In `AdamixD/ai-factory-core` → Settings → Secrets and variables → Actions:
- variable `SYNC_APP_CLIENT_ID` = the Client ID (not secret);
- secret `SYNC_APP_PRIVATE_KEY` = the content of the `.pem` file; delete the local file after.

The workflow uses the key only in its two token steps (`actions/create-github-app-token`):
one for the installation's repository list (metadata read) and one per product, scoped to that
repository with contents, pull requests, issues and workflows write. Commits are authored by the App's
bot user (`<slug>[bot]`).

## 4. Add a product
1. Install the App on the new repository (section 2).
2. A public product needs the repository Actions policy that allows `pull_request_target`,
   or its `Core sync` never starts (`docs/runbooks/product-sync.md` section 4, "Core sync on a
   public repository"; #307). The product's `docs/runbooks/bootstrap.md` (step 2) creates it for a new product.
3. A core pull request adds `{"repository": "<owner>/ai-factory-<name>"}` to
   `.github/sync-products.json` (one owner for all entries; CI `Sources` checks the format).
   The change is outside `docs/`, so it takes the full Spec Kit path with a minimal spec: a
   Task issue and a `chore/<issue>-<slug>` branch (constitution principle I, NFR-10; #322).
4. After the merge, give the product the current release (also for a product created from an
   older tag, which the next release would otherwise be the first to reach): dispatch
   `Product sync` with the current release tag, `product` = the new repository and `dry_run`
   true; check the summary, then, on the maintainer's yes, dispatch again with `dry_run` false.
   The local sync (`docs/runbooks/product-sync.md` section 1) stays the fallback. A product
   created by `factory init` from the current tag has nothing to sync: the dry run shows no
   difference.

A listed repository without the installation fails the whole run in its preflight, naming it.

## 5. Rotate or revoke
- Rotate: generate a new private key on the App, replace `SYNC_APP_PRIVATE_KEY`, then delete
  the old key on the App.
- Revoke access to one product: remove the repository from the installation and its entry
  from the list in the same change; a leftover entry fails the preflight.

## 6. When the token steps fail
| Message | Cause | What to do |
|---|---|---|
| the App is not installed on `<repo>` (preflight) | the installation lacks a listed product | install the App there, or remove the entry |
| token step: permission not granted (`issues`, `contents`, `pull_requests`, `workflows`) | the App or its installation lacks a permission of section 1 | add it on the App and accept it on the installation |
| token step: bad credentials or missing key | `SYNC_APP_CLIENT_ID` or `SYNC_APP_PRIVATE_KEY` is wrong or empty | correct the variable or secret (section 3) |
| sync refused: no GitHub Release | the Release is not published yet | publish it (`docs/runbooks/release.md`); `Product sync` then runs by itself |
