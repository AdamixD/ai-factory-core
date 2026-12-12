# Quickstart: validating accept_records.py (#694)

## Prerequisites

Python 3.12 and git. The tests use a fake `gh` and local bare repositories, so no network is needed.

## 1. Unit and scenario tests

```bash
python3 -m unittest scripts/tests/test_accept_records.py scripts/tests/test_check_consistency.py -v
```

Expected: every case passes. The cases cover:
- the preview writes nothing;
- each refusal of spec User Story 2;
- acceptance with `becomes`, `gains`, `gains:` and `--edit`;
- rejection;
- replacement with and without the new FR among the IDs;
- superseding;
- the re-run that reuses the Task and skips the comment;
- the blocked review before the push;
- the replays of #678, #682 and #684 (spec SC-001; skipped on a shallow clone).

## 2. Whole suite and checks

```bash
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
uv run generator/factory_sync.py --check
python3 scripts/ci/check_doc_ids.py --base origin/develop
```

## 3. A real preview (no write)

```bash
python3 scripts/accept_records.py ADR-0115 --words "<words>"
```

ADR-0115 is `proposed` on `develop`. Expected:
- the plan: ADR-0115 `accepted`, its index row, the Task "Record the acceptance of ADR-0115" under the epic of
  the row that cites it, the branch, the title and the description;
- exit 0;
- `git status` clean;
- no `gh` write.

Without `--words` the command refuses, with exit 1.
