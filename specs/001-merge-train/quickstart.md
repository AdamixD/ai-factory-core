# Quickstart: merge train

```bash
git config core.hooksPath scripts/hooks      # once per clone
scripts/merge-pr.sh 12 --dry-run            # preview
scripts/merge-pr.sh 12                      # update, wait for CI, confirm, squash
scripts/merge-pr.sh 20 --release            # develop → main, merge commit
bash scripts/tests/test_pre_push.sh         # hook test
```

Agents use the `af-merge` skill, which runs the dry run first and asks the
maintainer before the real merge.
