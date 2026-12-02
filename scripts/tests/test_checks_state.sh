#!/usr/bin/env bash
# Test the check-run filter of scripts/merge-pr.sh (ADR-0002, ADR-0041): only the latest run of
# a cancelled run that a newer run of the same name supersedes is dropped (an edited
# description re-runs the review workflow), so it does not fail the train; every other run,
# also a failure of another check with the same name, still counts.
# Usage: bash scripts/tests/test_checks_state.sh   (exit 0 = all cases pass; needs jq)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
filter="$(sed -n "s/^CHECK_RUNS_JQ='\\(.*\\)'$/\\1/p" "$repo_root/scripts/merge-pr.sh")"
failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

if [ -n "$filter" ]; then pass "filter found in merge-pr.sh"; else fail "no CHECK_RUNS_JQ line in merge-pr.sh"; fi
runs='{"check_runs": [
  {"id": 11, "name": "Review record", "status": "completed", "conclusion": "cancelled"},
  {"id": 12, "name": "Review summary", "status": "completed", "conclusion": "cancelled"},
  {"id": 20, "name": "Review record", "status": "completed", "conclusion": "success"},
  {"id": 21, "name": "Review summary", "status": "in_progress", "conclusion": null},
  {"id": 5, "name": "Init smoke", "status": "completed", "conclusion": "failure"},
  {"id": 30, "name": "test", "status": "completed", "conclusion": "failure"},
  {"id": 31, "name": "test", "status": "completed", "conclusion": "success"},
  {"id": 40, "name": "Lint", "status": "completed", "conclusion": "cancelled"}]}'
out="$(jq -r "$filter" <<< "$runs" | sort)"
expected="$(printf 'completed\tcancelled\tLint\ncompleted\tfailure\tInit smoke\ncompleted\tfailure\ttest\ncompleted\tsuccess\tReview record\ncompleted\tsuccess\ttest\nin_progress\tnone\tReview summary' | sort)"
if [ "$out" = "$expected" ]; then pass "superseded cancelled runs dropped; failures and a lone cancelled run kept"; else fail "unexpected: $out"; fi

if [ "$failures" -eq 0 ]; then echo "all cases passed"; else echo "$failures case(s) failed"; exit 1; fi
