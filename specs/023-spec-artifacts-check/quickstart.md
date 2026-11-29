# Quickstart: Spec artefacts check

```bash
bash scripts/tests/test_check_spec_artifacts.sh
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
python3 scripts/ci/check_spec_artifacts.py --base 1047f07 --head 3a70cee   # PR #22: lean, exit 0
python3 scripts/ci/check_spec_artifacts.py --base 2094d1f --head 8f94bba   # PR #18: missing plan.md, exit 1
```

On this branch the second command reports `full path (specs/023-spec-artifacts-check)`.
