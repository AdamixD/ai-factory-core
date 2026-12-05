# Quickstart: validating F1.10

## Offline (any clone)
```bash
bash scripts/tests/test_update_branch.sh
python3 scripts/ci/check_doc_ids.py
shellcheck scripts/merge-pr.sh scripts/update-pr-branch.sh scripts/hooks/pre-push scripts/tests/*.sh
```
Expected: the test prints `ok` for: different IDs update cleanly with base rows
first; a duplicate ID updates and `check_doc_ids.py` fails; a conflict outside the
two files exits 3 and leaves the remote head unchanged; an up-to-date head pushes
nothing; the caller's branch is unchanged.

## On GitHub
- `scripts/merge-pr.sh <pr> --dry-run` names the local update for a pull request
  into `develop` that is behind.
- Repeating the PoC (`research.md`, Setup): GitHub's `update-branch` reports a
  conflict; `scripts/update-pr-branch.sh origin <base> <head>` updates the branch
  and the pull request turns `MERGEABLE`.
- The F1.10 pull request itself lands through `scripts/merge-pr.sh`.
