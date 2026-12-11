# Runbook: bootstrap after `factory init`

Run once by the **maintainer**, in a repository that `factory init` has just created
(`develop` without a commit, `core.hooksPath scripts/hooks`). Until it is done,
`python3 scripts/factory_status.py` reports step `bootstrap` and names this file:
no branch, intake or grilling before it. Agents prepare the commands; the maintainer
runs the ones that create the repository or change settings, or lets an agent run them
(`af-setup`, after the maintainer's yes). The first push (step 5) is always the
maintainer's own: it is the only direct change to `develop` and `main` (GR-GIT-004,
ai-factory-core ADR-0042), and no agent runs it (ai-factory-core #568).

1. **Review** what init wrote: `git status`, `.factory/factory.yaml` (product, `ui`,
   stacks), `.specify/memory/constitution.md`.
2. **GitHub repository**, empty, as the remote `origin`. Choose the visibility first
   (ai-factory-core ADR-0046): **ask the maintainer**, do not assume – no product file
   records it yet; product grilling writes the answer under Constraints in
   `docs/product.md` at P0b.
   - `--public`: a pilot, which holds fictitious data only (no real customer, supplier,
     recipe or personal data in sources, fixtures or issues). Public repositories run
     GitHub Actions without a monthly cap.
   - `--private`: every other product (a real product decides on its own; ADR-0046 does
     not apply). Private repositories of a free account share a monthly quota of
     Actions minutes.
   ```bash
   gh repo create <owner>/<repository> --public    # pilot, fictitious data only
   gh repo create <owner>/<repository> --private   # any other product
   ```
   Do not give it the name of a repository that was renamed away the same day: GitHub
   redirects the old name to the renamed repository until a new one takes the name, and taking
   it over may add to the delay of step 7 (suspected in one pilot, ai-factory-core #394).
   Choose another name, or wait a day after the rename.
   Add the remote with the protocol `gh` is set up for, so the first push works on a machine
   without SSH keys for GitHub (#320):
   ```bash
   if [ "$(gh config get git_protocol -h github.com)" = ssh ]; then field=sshUrl; else field=url; gh auth setup-git; fi
   git remote add origin "$(gh repo view <owner>/<repository> --json "$field" --jq ".$field")"
   ```
   The repository is empty; the history that step 5 pushes is only the first commit of
   `factory init`, so there is nothing older to scan (ADR-0046). **Secret scanning** (ai-factory-core ADR-0057): a
   public repository turns on secret scanning and push protection before any push, so
   GitHub refuses a push that carries a known provider key. A private repository on
   GitHub Free has neither; the CI job `Secrets` (GR-SEC-001, GR-SEC-002) is then its only
   check.
   ```bash
   gh api -X PATCH repos/<owner>/<repository> --input - <<'JSON'
   {"security_and_analysis": {"secret_scanning": {"status": "enabled"}, "secret_scanning_push_protection": {"status": "enabled"}}}
   JSON
   gh repo view <owner>/<repository> --json visibility --jq .visibility   # PUBLIC for a pilot
   ```
   **Actions events policy**, before the first push (ai-factory-core #307): GitHub blocks
   `pull_request_target` on a public repository without one, so `Core sync` would never start
   and the merge train would refuse every pull request. In the repository: Settings →
   Actions → **Policies** → New policy, name `allowed-events`, enforcement **Active**, all
   workflows, rule **Restrict events** allowing `push`, `pull_request`, `pull_request_target`,
   `schedule` and `workflow_dispatch`. Check it:
   ```bash
   gh api -H "X-GitHub-Api-Version: 2026-03-10" "repos/<owner>/<repository>/actions/policies?has_parents=true" --jq '.policies[] | [.name, .enforcement] | @tsv'
   ```
3. **Bootstrap issue**, so the first commit carries an issue number (GR-GIT-001):
   ```bash
   gh issue create --repo <owner>/<repository> --type Task --title "Bootstrap the repository" \
     --body "First commit from factory init, main and develop, default branch."
   ```
   The kind of an issue is its type, never a label (GR-GIT-007). Only when `gh` refuses the
   type because the owner has no issue types: the same command without `--type` (core
   `docs/runbooks/issue-types.md`, "Filing an issue").
4. **First commit** on `develop`, then `main` from the same commit (a release
   `develop → main` needs a common history); `<n>` is the issue of step 3:
   ```bash
   git add -A
   git commit -m "chore: #<n> create the product with factory init"
   git branch main
   ```
5. **First push** of both branches, by the **maintainer** – an agent never runs it
   (ai-factory-core #568): Claude Code's deny rules refuse `git push … develop main`, but
   the agent guard lets this creation through in Claude Code and Copilot alike, so
   `af-setup` hands it to you. In Claude Code type it in the prompt with a leading `!` (it runs as you, not as the
   agent); elsewhere in your own terminal. The `pre-push` hook lets a push *create* `develop` and `main` on a
   remote that lacks them; every later push to them is refused, so changes arrive only
   through pull requests and `af-merge`:
   ```bash
   git push -u origin develop main
   git ls-remote --heads origin develop main   # check: both branches listed
   ```
   Until `origin/develop` exists, `python3 scripts/factory_status.py` stays in step
   `bootstrap` and names this step; steps 6 and 7 need both branches on GitHub.
6. **Settings**: default branch `develop`, so pull requests target it by default; GitHub
   deletes the head branch of a merged pull request ("Automatically delete head branches";
   `develop` stays, it is the default branch; the router's gate `consistency` reports the
   setting off, ai-factory-core ADR-0076); close the bootstrap issue:
   ```bash
   gh repo edit <owner>/<repository> --default-branch develop --delete-branch-on-merge
   gh issue close <n> --repo <owner>/<repository> --comment "Bootstrapped."
   ```
   **Rulesets** (ai-factory-core ADR-0089), by the repository administrator, now that the first push has
   created both branches: GitHub then refuses a direct push, a force push or a deletion of `develop` and `main`,
   and a merge before the checks pass, for every agent and human. The script derives the required checks from
   `.github/workflows/`, creates `ai-factory: develop` (squash, head up to date) and `ai-factory: main` (merge
   commit and squash), and changes nothing when they already match; run it again whenever a workflow adds,
   renames or removes a job. Agents prepare it and run only the dry run:
   ```bash
   uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --dry-run   # read only
   uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py
   ```
   A private repository on GitHub Free has no rulesets: the script says so and exits 0, and the convention
   applies (merge train, `pre-push` hook, CI `Through a pull request`). Check: a second run prints both
   rulesets `unchanged`. Details: ai-factory-core `docs/runbooks/merge-train.md`, section Rulesets.
7. **Green base**: the merge train refuses to merge into a base whose CI is not green, and
   the first push starts no workflow (seen on every product so far, #320). Start every
   workflow that has `workflow_dispatch` once on `develop`, wait for each and fix a failure
   before anything else; on this commit only, the train counts these dispatched runs
   (ai-factory-core spec 327):
   ```bash
   for wf in .github/workflows/*.yml; do
     if grep -q '^  workflow_dispatch:' "$wf"; then gh workflow run "${wf##*/}" --ref develop; fi
   done
   gh run list --branch develop --event workflow_dispatch
   gh run watch <run id>   # each run of the list
   ```
   Event-triggered workflows (`push`, `pull_request`, `pull_request_target`) may start only
   hours after the repository was created; only `workflow_dispatch` runs meanwhile
   (ai-factory-core #394: in two pilot repositories the first ones came 2 h 09 min and about
   8.5 h after creation). The dispatched runs above cover `develop` until then. A pull request
   opened meanwhile may get no checks, and the merge train stops at "no checks" (exit 4): once
   the runs below appear, push to the pull request (or close and reopen it) and run the train
   again. The cause is not the Actions events policy, the webhooks, the rulesets or the
   Actions settings (all ruled out in the first of those pilots); do not change them for it.
   See whether event-triggered runs start:
   ```bash
   gh run list --repo <owner>/<repository> --event push --limit 5
   gh run list --repo <owner>/<repository> --event pull_request --limit 5
   ```
8. **Check**: `python3 scripts/factory_status.py` no longer reports `bootstrap`;
   follow its `Next` (usually `af-intake`). Every clone after this one runs
   `git config core.hooksPath scripts/hooks` once (`AGENTS.md`, Setup).
9. **VS Code with Copilot** (skip when `agents:` in `.factory/factory.yaml` lacks `copilot`):
   each human who works with GitHub Copilot in VS Code does the one-time VS Code step on
   their own machine – Manual permissions and an allowlist of read-only and local `git` and
   `gh` commands in the VS Code **user** settings, which the repository cannot ship
   (ai-factory-core ADR-0091). Follow ai-factory-core `docs/runbooks/vscode-copilot.md`; the
   setup list's step `vscode` reads the result on that machine and never blocks new work.

## Emergency: disable a ruleset
The rulesets of step 6 have no bypass actor. When something only a direct push or a merge outside the merge
train can fix, the administrator disables a ruleset for the shortest time and leaves a record:
1. Open an issue (type Task) with the reason and the start time.
2. Disable the ruleset of that branch (both without a branch):
   ```bash
   uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --disable develop
   ```
3. Do the one thing the issue names; nothing else.
4. Enable again with a plain run (`uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py`),
   check that a second run prints `unchanged`, and close the issue with the end time.
