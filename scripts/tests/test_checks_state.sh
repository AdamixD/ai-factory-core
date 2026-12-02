#!/usr/bin/env bash
# Test the check-run filter of scripts/merge-pr.sh (ADR-0002, ADR-0041): only the latest run of
# each check name counts, so a run cancelled by a newer run on the same commit (an edited
# description re-runs the review workflow) does not fail the train.
# Usage: bash scripts/tests/test_checks_state.sh   (exit 0 = all cases pass; needs jq)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
filter="$(sed -n "s/^CHECK_RUNS_JQ='\\(.*\\)'$/\\1/p" "$repo_root/scripts/merge-pr.sh")"
failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

[ -n "$filter" ] && pass "filter found in merge-pr.sh" || fail "no CHECK_RUNS_JQ line in merge-pr.sh"
runs='{"check_runs": [
  {"id": 11, "name": "Review record", "status": "completed", "conclusion": "cancelled"},
  {"id": 12, "name": "Review summary", "status": "completed", "conclusion": "cancelled"},
  {"id": 20, "name": "Review record", "status": "completed", "conclusion": "success"},
  {"id": 21, "name": "Review summary", "status": "in_progress", "conclusion": null},
  {"id": 5, "name": "Init smoke", "status": "completed", "conclusion": "failure"}]}'
out="$(jq -r "$filter" <<< "$runs")"
expected="$(printf 'completed\tfailure\tInit smoke\ncompleted\tsuccess\tReview record\nin_progress\tnone\tReview summary')"
if [ "$out" = "$expected" ]; then pass "latest run per name, cancelled runs superseded"; else fail "unexpected: $out"; fi

[ "$failures" -eq 0 ] && echo "all cases passed" || { echo "$failures case(s) failed"; exit 1; }
