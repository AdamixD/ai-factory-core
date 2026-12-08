# Implementation Plan: Product sync, merge train and bootstrap fixes from the first pilots

**Branch**: `chore/327-sync-train-pilot-fixes` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

The first pilot products needed hand steps that no document named: a hand merge of the first
sync (#298), a manual `.gitignore` commit (#299), an Actions events policy for `Core sync`
(#307), coordinator knowledge for the sync list and the release order (#322), and a dispatch
after the bootstrap push (#320). Sync now names required product changes. The merge train
names the Actions policy when `Core sync` is missing, and on an init commit it counts the
dispatched runs. The runbooks name every step. ADR-0070 drops the check override that
ADR-0064 promised.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `generator/`, `stacks/`); the lean boundary is unchanged (D4 B) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/runbooks/product-sync.md`, `sync-app.md`, `merge-train.md`, ADR-0070, the roadmap |
| III. Stable IDs | Pass – ADR-0070 (allocated by the coordinating session); no new FR, NFR or CR |
| VI. `MUST` rules have checks | Pass – GR-SEC-002 keeps its check (CI `Secrets`); GR-GIT-005: the train still refuses a red base or head |
| VIII. English | Pass |

## Design

- `generator/factory/product.py`: `Report.required`; `ProductSync.required_changes()` runs
  `git check-ignore -q --no-index .env` in the product tree after `apply` (the test of
  `scripts/ci/check_env_files.py`) and returns the GR-SEC-002 line when `.env` is not ignored.
  `print_report` prints `required product change: …`; `body` adds `### Required product
  changes (n)` with a checklist and the note that sync never writes them. The first-sync note
  of the body says such a product has no supported sync path and needs a core issue (ADR-0070). `.gitignore` is never written. The call is
  appended at the end of `apply`, away from US-29's package-regeneration call site.
- `scripts/merge-pr.sh`:
  - `event_policy_note` reads `GET repos/{repo}/actions/policies?has_parents=true` (API
    version 2026-03-10), then each active policy's `restrict_action_events` rules. It names a
    policy whose rule omits `pull_request_target`, or, on a public repository with none that
    allows it, the policy to create, or a read that failed. `core_sync_source` appends it to
    the "no Core sync check run" refusal. The refusal itself does not change (ADR-0064).
  - `CHECK_RUNS_JQ` takes `$dispatch`. When it is true and the commit has no `push`,
    `pull_request` or `pull_request_target` workflow run, `workflow_dispatch` runs count.
    `checks_state <sha> base` and `wait_for_checks … base` set it for the base tip only; the
    head and the dry run of the head keep #227's rule.
- `stacks/common/template/docs/runbooks/bootstrap.md`: step 2 chooses `sshUrl` or `url` by
  `gh config get git_protocol` (with `gh auth setup-git` for HTTPS) and sets the Actions
  events policy before the push. Step 7 dispatches every workflow with `workflow_dispatch` on
  `develop` and waits. The visibility bullets of step 2 are track D's (T-22) and are not
  touched.
- Runbooks: `product-sync.md` section 4 gets "Core sync on a public repository" and "Required
  product changes", and its first sync of an older product names no supported path (ADR-0070).
  `sync-app.md` section 4 names the policy, the full path for the list entry, and the dispatch
  with the current tag (dry run, then real). `merge-train.md` names the base exception.
- ADR-0070 `proposed` and its index row; `docs/tech.md` (sync output and body, train, init and
  bootstrap); roadmap T-28 and T-32.
- Not changed: `scripts/ci/sync_exemption.py` (track A), `scripts/ci/check_spec_artifacts.py`
  (D4 B), the sync App's permissions, `core-sync.yml`.

## Research

See the spec, "Research (2026-12-08)": the events policy does not explain the missing push
runs (no `startup_failure` run on either init commit), so the dispatch and the train's base
exception carry #320.

## Tests

- `generator/tests/test_product_sync.py`: missing env rules → listed and `.gitignore` unchanged
  on the sync branch; rules present through a broader pattern → nothing listed; the first-sync
  body names ADR-0070.
- `scripts/tests/test_merge_pr_core_sync.sh`: no `Core sync` run with no policy (public), a
  blocking policy, an allowing policy, a private repository, and unreadable policies.
- `scripts/tests/test_checks_state.sh`: dispatched runs count on a base without other runs,
  not on a head, and not on a base with a push run.
