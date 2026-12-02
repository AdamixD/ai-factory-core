# Runbook: bootstrap after `factory init`

Run once by the **maintainer**, in a repository that `factory init` has just created
(`develop` without a commit, `core.hooksPath scripts/hooks`). Until it is done,
`python3 scripts/factory_status.py` reports step `bootstrap` and names this file:
no branch, intake or grilling before it. Agents prepare the commands; the maintainer
runs the ones that create the repository, push or change settings.

1. **Review** what init wrote: `git status`, `.factory/factory.yaml` (product, `ui`,
   stacks), `.specify/memory/constitution.md`.
2. **First commit** on `develop`, then `main` from the same commit (a release
   `develop → main` needs a common history):
   ```bash
   git add -A
   git commit -m "chore: create the product with factory init"
   git branch main
   ```
3. **GitHub repository**, private, without pushing yet:
   ```bash
   gh repo create <owner>/<repository> --private --source . --remote origin
   ```
4. **First push** of both branches. The `pre-push` hook lets a push *create*
   `develop` and `main` on a remote that lacks them; every later push to them is
   refused, so changes arrive only through pull requests and `af-merge`:
   ```bash
   git push -u origin develop main
   ```
5. **Settings**: default branch `develop`, so pull requests target it by default:
   ```bash
   gh repo edit <owner>/<repository> --default-branch develop
   ```
6. **Green base**: the merge train refuses to merge into a base whose last CI run
   failed. Wait for the `ci` run on `develop` and fix a failure before anything else:
   ```bash
   gh run list --branch develop --limit 1
   gh run watch <run id>
   ```
7. **Check**: `python3 scripts/factory_status.py` no longer reports `bootstrap`;
   follow its `Next` (usually `af-intake`). Every clone after this one runs
   `git config core.hooksPath scripts/hooks` once (`AGENTS.md`, Setup).
