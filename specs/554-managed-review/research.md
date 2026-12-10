# Research: Core runs the managed review.yml

## R1 – What breaks when the checks run from a copy

- **Decision**: only `REGISTER_DRIVER` of `check_review_record.py` needs a change.
- **Rationale**: the managed workflow copies `check_roadmap.py` with `check_doc_ids.py` and
  `process_rules.py`, and `check_review_record.py` (with `review_summary.py`) with `process_rules.py`
  and the merge base's `sync_exemption.py`. Their top-level imports are those siblings only;
  `check_doc_ids.changed_specs` imports `process_rules` from its own directory, which holds the copy.
  The one path resolved from a file's own location is `REGISTER_DRIVER =
  Path(__file__).resolve().parents[1] / "merge_registers.py"`: from `$RUNNER_TEMP/checks/` it is
  `$RUNNER_TEMP/merge_registers.py`, which does not exist, so `driver_config()` returns no driver and
  `git merge-tree` falls back to the text merge for `merge=register` files.
- **Alternatives considered**: copying `merge_registers.py` to `$RUNNER_TEMP/` in the workflow (couples
  the workflow to the check's directory arithmetic; rejected in the grilling).

## R2 – Where the driver comes from

- **Decision**: `scripts/merge_registers.py` under `git rev-parse --show-toplevel` of the working
  directory; when git gives no root or the file is missing, no driver.
- **Rationale**: every other git call of the check runs in the working directory, so this is the
  repository it checks; the driver is the head's, like the check (no new trust boundary). In place
  (`scripts/ci/` of core or a product) it is the same file as before. Computed only when a merge is
  re-merged.
- **Alternatives considered**: the driver at the merge base, like `sync_exemption.py` (protects against a
  pull request loosening its own rule, but the head's check already runs; more code for no gain);
  keeping the old lookup as a fallback (two rules for one file; the copy case would still pick the
  wrong one first if `$RUNNER_TEMP` ever held a stray driver).

## R3 – What proves the switch

- **Decision**: the switching pull request itself, plus `factory sync --check` and the regression test.
- **Rationale**: a `pull_request` workflow runs as it is on the head, so the pull request that makes
  core's `review.yml` the managed one runs the managed `Review record` and `Review summary` on itself;
  `ci_scope.py` comes from the base branch in both variants.

## R4 – Tests and guards that read core's `review.yml`

- `scripts/tests/test_ci_scope.py` (`REVIEWS`) asserts properties on both files; with equal files one
  entry suffices (the managed source, which products get).
- `scripts/tests/test_core_sync_job.py` reads only the managed file; unchanged.
- `.github/workflows/ci.yml` greps core's `review.yml` for `name: Review summary` and the rule-6 call;
  both are in the managed text.
- `generator/tests/test_managed_copies.py::CoreProfile` pins the profile to the bot's workflow only;
  it now lists both paths.
- `scripts/tests/test_tracker_sync_workflow.py` asserts the profile lists `tracker-sync.yml` right
  after the key; the new path goes after it.
- The Jira guard skips `tracker-sync.yml` by its path only; `review.yml` calls no tracker.

## R5 – What a product sees

- **Decision**: a fix of a managed script, not breaking (ADR-0074): the review record accepts train
  update merges the register driver resolved; nothing else of products changes (the managed
  `review.yml` is unchanged).
