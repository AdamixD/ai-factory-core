# Quickstart: the execution record (spec 238)

1. Tests: `python3 -m unittest scripts.tests.test_execution_record scripts.tests.test_check_review_record`
   from the repository root (or `discover -s scripts/tests -p 'test_*.py'`). Expected: pass.
2. On this branch: `python3 scripts/execution_record.py line --base origin/develop` prints one `Usage:` line;
   Claude Code `measured` when the branch was worked in Claude Code on this machine.
3. At `af-pr`: `python3 scripts/execution_record.py write --base origin/develop` writes
   `specs/238-execution-record/usage.json` and prints the line; `python3 scripts/execution_record.py check
   specs/238-execution-record/usage.json` exits 0; commit the file alone
   (`chore: #238 record the execution record`); `python3 scripts/ci/check_review_record.py --base
   origin/develop --head-branch feat/238-execution-record` still passes.
4. On `develop`: `python3 scripts/execution_record.py write` exits 2 and writes nothing.
5. Products: the init smoke (`AGENTS.md` "Checks") creates a product whose `scripts/execution_record.py
   --help` runs.
