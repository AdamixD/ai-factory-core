#!/usr/bin/env bash
# Test the check-run filter of scripts/merge-pr.sh (ADR-0002, ADR-0041, spec 227): of the runs of
# one check (app, workflow file, event, name) only the newest counts, so a superseded failed or
# cancelled run does not fail the train (#227: a job rerun, or a review run after an edited
# description); GitHub Actions runs of events other than push, pull_request and
# pull_request_target (a manual workflow_dispatch dry run on develop, 2026-12-07; schedule;
# release) do not count; a check of the same name from another workflow, event or app still counts.
# The base branch only (#320, spec 327): a commit with no push, pull_request or pull_request_target
# run at all (the init commit) counts its workflow_dispatch runs.
# Usage: bash scripts/tests/test_checks_state.sh   (exit 0 = all cases pass; needs jq)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
filter="$(sed -n "s/^CHECK_RUNS_JQ='\\(.*\\)'$/\\1/p" "$repo_root/scripts/merge-pr.sh")"
failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# check <description> <check runs JSON> <workflow runs JSON> <expected lines, ";"-separated> [dispatch]
check() {
  local out expected
  out="$(jq -r --argjson wf "$3" --argjson dispatch "${5:-false}" "$filter" <<< "$2" | sort)"
  expected="$(tr ';' '\n' <<< "$4" | sed 's/|/\t/g' | sort)"
  if [ "$out" = "$expected" ]; then pass "$1"; else fail "$1: got [$(tr '\t\n' '|;' <<< "$out")]"; fi
}
# run <id> <name> <status> <conclusion|null> <suite> [app]
run() { printf '{"id": %s, "name": "%s", "status": "%s", "conclusion": %s, "check_suite": {"id": %s}, "app": {"slug": "%s"}}' \
  "$1" "$2" "$3" "$4" "$5" "${6:-github-actions}"; }
# wfrun <suite> <event> <path>
wfrun() { printf '{"check_suite_id": %s, "event": "%s", "path": "%s"}' "$1" "$2" "$3"; }

if [ -n "$filter" ]; then pass "filter found in merge-pr.sh"; else fail "no CHECK_RUNS_JQ line in merge-pr.sh"; fi

wf="{\"workflow_runs\": [$(wfrun 1 pull_request .github/workflows/review.yml), $(wfrun 2 pull_request .github/workflows/review.yml), \
$(wfrun 3 pull_request .github/workflows/ci.yml), $(wfrun 4 push .github/workflows/ci.yml), \
$(wfrun 5 workflow_dispatch .github/workflows/product-sync.yml), $(wfrun 6 schedule .github/workflows/ci.yml), \
$(wfrun 7 pull_request_target .github/workflows/core-sync.yml@refs/heads/develop), $(wfrun 8 pull_request .github/workflows/dashboard.yml)]}"

# #227 on #225: Review record failed, the edited description re-ran review.yml and it passed.
check "a superseded failed run of a newer event of the same kind does not count" \
  "{\"check_runs\": [$(run 11 'Review record' completed '"failure"' 1), $(run 20 'Review record' completed '"success"' 2)]}" "$wf" \
  "completed|success|Review record"
check "a superseded cancelled run does not count, a newer pending run makes it pending" \
  "{\"check_runs\": [$(run 12 'Review summary' completed '"cancelled"' 1), $(run 21 'Review summary' in_progress null 2)]}" "$wf" \
  "in_progress|none|Review summary"
check "a job rerun in the same suite supersedes the failed attempt" \
  "{\"check_runs\": [$(run 30 test completed '"failure"' 3), $(run 31 test completed '"success"' 3)]}" "$wf" \
  "completed|success|test"
check "a newer failure is not hidden by an older success" \
  "{\"check_runs\": [$(run 30 test completed '"success"' 3), $(run 31 test completed '"failure"' 3)]}" "$wf" \
  "completed|failure|test"
check "a lone failed or cancelled run counts" \
  "{\"check_runs\": [$(run 5 'Init smoke' completed '"failure"' 3), $(run 40 Lint completed '"cancelled"' 3)]}" "$wf" \
  "completed|failure|Init smoke;completed|cancelled|Lint"
# 2026-12-07: a dispatched dry run of product-sync.yml on develop's head blocked every merge.
check "workflow_dispatch, schedule and release runs do not count" \
  "{\"check_runs\": [$(run 50 'Sync AdamixD/ai-factory-formula-maker' completed '"failure"' 5), $(run 51 'Init smoke' completed '"failure"' 6), $(run 52 'Init smoke' completed '"success"' 4)]}" "$wf" \
  "completed|success|Init smoke"
check "the same check name from another workflow still counts (R8-1)" \
  "{\"check_runs\": [$(run 60 test completed '"failure"' 8), $(run 61 test completed '"success"' 3)]}" "$wf" \
  "completed|failure|test;completed|success|test"
check "the same check of another event still counts (a newer push run does not hide a pull_request failure)" \
  "{\"check_runs\": [$(run 62 test completed '"failure"' 3), $(run 63 test completed '"skipped"' 4)]}" "$wf" \
  "completed|failure|test;completed|skipped|test"
check "the same name from another app still counts" \
  "{\"check_runs\": [$(run 70 test completed '"failure"' 90 other-ci), $(run 71 test completed '"success"' 3)]}" "$wf" \
  "completed|failure|test;completed|success|test"
check "a pull_request_target run counts; a workflow path with @ref is the same workflow" \
  "{\"check_runs\": [$(run 80 'Core sync' completed '"success"' 7)]}" "$wf" \
  "completed|success|Core sync"
check "a GitHub Actions run with no workflow run listed still counts" \
  "{\"check_runs\": [$(run 90 orphan completed '"failure"' 99)]}" "$wf" \
  "completed|failure|orphan"
check "no workflow runs at all: every run counts by app and name" \
  "{\"check_runs\": [$(run 91 test completed '"failure"' 3)]}" '{"workflow_runs": []}' \
  "completed|failure|test"
check "no check runs" '{"check_runs": []}' "$wf" ""

# #320, spec 327: the init commit's first push starts no workflow; step 7 of the bootstrap dispatches.
init="{\"workflow_runs\": [$(wfrun 101 workflow_dispatch .github/workflows/ci.yml), $(wfrun 102 workflow_dispatch .github/workflows/react.yml)]}"
check "base, dispatched runs only: they count" \
  "{\"check_runs\": [$(run 100 'Init smoke' completed '"success"' 101), $(run 103 Web completed '"failure"' 102)]}" "$init" \
  "completed|success|Init smoke;completed|failure|Web" true
check "head, dispatched runs only: they do not count" \
  "{\"check_runs\": [$(run 100 'Init smoke' completed '"success"' 101)]}" "$init" "" false
check "base with a push run: dispatched runs still do not count (#227)" \
  "{\"check_runs\": [$(run 50 'Sync AdamixD/ai-factory-formula-maker' completed '"failure"' 5), $(run 52 'Init smoke' completed '"success"' 4)]}" "$wf" \
  "completed|success|Init smoke" true

if [ "$failures" -eq 0 ]; then echo "all cases passed"; else echo "$failures case(s) failed"; exit 1; fi
