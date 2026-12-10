# Quickstart: validate that core runs the managed review.yml

1. The copy is generated and equal:
   ```bash
   uv run generator/factory_sync.py --check
   cmp .github/workflows/review.yml stacks/common/managed/review.yml && echo equal
   ```
   Expected: `--check` passes; `equal`.
2. A hand edit is caught and restored:
   ```bash
   echo '# edit' >> .github/workflows/review.yml
   uv run generator/factory_sync.py --check   # fails: review.yml differs (managed copy of stacks/common/managed/review.yml …)
   uv run generator/factory_sync.py           # restores the copy
   ```
3. The register driver is found from a copy (FR-003, FR-004):
   ```bash
   python3 -m unittest scripts.tests.test_check_review_record -k register
   ```
   Expected: the copy-run test and the in-place test pass; on the code before the change the copy-run
   test fails with "resolves conflicts".
4. The whole suites:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_*.py'
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   ```
5. On the pull request: `Review record` and `Review summary` pass on the head (SC-003).
