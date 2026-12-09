#!/usr/bin/env bash
# Test the `Core sync` source rule of scripts/merge-pr.sh (ADR-0064, spec 266 US4, #268 R4-1) with a
# fake `gh`. When the base branch has .github/workflows/core-sync.yml, every check run named
# `Core sync` on the head must come from the GitHub Actions app in a `pull_request_target` run of
# that file, and there must be one; otherwise the train refuses (exit 1) and merges nothing. A base
# without the file (core, or a product before its first sync) merges as before; a base that cannot
# be read refuses.
# Usage: bash scripts/tests/test_merge_pr_core_sync.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
train="$repo_root/scripts/merge-pr.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'GH'
#!/usr/bin/env bash
# Fake gh: FAKE_BASE_WORKFLOW (present | absent | error), FAKE_CORE_SYNC (check runs as
# "<id> <app> <suite>" lines, ";"-separated), FAKE_SUITE_<id> ("<event> <path>" of its workflow run).
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json body"*) echo "Closes #1" ;;
  "pr view"*"--json commits"*) echo "change" ;;
  "pr view"*"--json headRefOid"*) echo "1111111111111111111111111111111111111111" ;;
  "pr view"*) printf 'OPEN\tfalse\tdevelop\tsync/3-core-v0.2.0\tfalse\tchore: #3 sync ai-factory-core v0.2.0\n' ;;
  "api repos/example/repo/contents/.github/workflows/core-sync.yml?ref=develop"*)
    case "$FAKE_BASE_WORKFLOW" in
      present) echo file ;;
      absent) echo "gh: Not Found (HTTP 404)" >&2; exit 1 ;;
      *) echo "gh: Server Error (HTTP 502)" >&2; exit 1 ;;
    esac ;;
  "api repos/example/repo/commits/"*"/check-runs?check_name=Core%20sync"*)
    IFS=';' read -ra runs <<< "${FAKE_CORE_SYNC:-}"
    for run in ${runs[@]+"${runs[@]}"}; do
      read -r id app suite <<< "$run"
      printf '%s\t%s\t%s\n' "$id" "$app" "$suite"
    done ;;
  "api repos/example/repo/commits/"*"/check-runs"*)  # merge-pr.sh filters them with jq (spec 227)
    echo '{"check_runs": [{"id": 1, "name": "Core sync", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "pull_request", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/"*) echo "2222222222222222222222222222222222222222" ;;
  "api repos/example/repo/compare/"*) echo 0 ;;
  "api repos/example/repo/actions/runs?check_suite_id="*)
    suite="${args#*check_suite_id=}"; suite="${suite%%&*}"; suite="${suite%% *}"
    var="FAKE_SUITE_$suite"
    if [ -n "${!var:-}" ]; then read -r event path <<< "${!var}"; printf '%s\t%s\n' "$event" "$path"; fi ;;
  "api -H X-GitHub-Api-Version: 2026-03-10 repos/example/repo/actions/policies?"*)
    # FAKE_POLICIES: error | ";"-separated "<id> <events,…>" of active policies ("-" = no event rule)
    [ "${FAKE_POLICIES:-}" != error ] || { echo "gh: Resource not accessible (HTTP 403)" >&2; exit 1; }
    IFS=';' read -ra pols <<< "${FAKE_POLICIES:-}"
    for pol in ${pols[@]+"${pols[@]}"}; do read -r id _ <<< "$pol"; echo "$id"; done ;;
  "api -H X-GitHub-Api-Version: 2026-03-10 repos/example/repo/actions/policies/"*)
    want="${args#*actions/policies/}"; want="${want%% *}"
    [ "${FAKE_POLICY_ERROR:-}" != "$want" ] || { echo "gh: Server Error (HTTP 502)" >&2; exit 1; }
    IFS=';' read -ra pols <<< "${FAKE_POLICIES:-}"
    for pol in ${pols[@]+"${pols[@]}"}; do
      read -r id events <<< "$pol"
      [ "$id" = "$want" ] || continue
      if [ "$events" = - ]; then echo ""
      else case ",$events," in *,pull_request_target,*) echo true ;; *) echo false ;; esac; fi
    done ;;
  "api repos/example/repo --jq .visibility")
    [ "${FAKE_VISIBILITY:-public}" != error ] || { echo "gh: Server Error (HTTP 502)" >&2; exit 1; }
    echo "${FAKE_VISIBILITY:-public}" ;;
  "pr merge"*) printf '%s\n' "$args" > "$FAKE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

git init -q -b develop "$work/clone"
git -C "$work/clone" remote add origin https://github.com/example/repo.git

run_train() { # run_train <expected exit> <description> [VAR=value ...]; extra args after --
  local expected="$1" name="$2" rc=0
  shift 2
  rm -f "$work/merge.log"
  (cd "$work/clone" && env PATH="$work/bin:$PATH" FAKE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 "$@" \
    "$train" 3 --yes) > "$work/out" 2>&1 || rc=$?
  if [ "$rc" -eq "$expected" ] && { [ "$expected" -ne 0 ] || [ -f "$work/merge.log" ]; } \
    && { [ "$expected" -eq 0 ] || [ ! -f "$work/merge.log" ]; }; then
    pass "$name"
  else
    fail "$name (exit $rc, expected $expected)"; cat "$work/out"
  fi
}

PRT="pull_request_target .github/workflows/core-sync.yml"

run_train 0 "base without core-sync.yml: merges as before" FAKE_BASE_WORKFLOW=absent
run_train 0 "Core sync from the base's pull_request_target run: merges" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="11 github-actions 501" FAKE_SUITE_501="$PRT"
run_train 0 "a path with an @ref suffix counts as the workflow file" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="11 github-actions 501" \
  FAKE_SUITE_501="pull_request_target .github/workflows/core-sync.yml@refs/heads/develop"
run_train 1 "Core sync job from a pull_request run of ci.yml: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="12 github-actions 502" FAKE_SUITE_502="pull_request .github/workflows/ci.yml"
if grep -q "Core sync" "$work/out" && grep -q "pull_request_target" "$work/out"; then
  pass "the refusal names the check and the expected event"
else
  fail "the refusal names the check and the expected event"; cat "$work/out"
fi
run_train 1 "Core sync from pull_request_target of another workflow file: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="13 github-actions 503" FAKE_SUITE_503="pull_request_target .github/workflows/review.yml"
run_train 1 "a second Core sync check run from another app: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="11 github-actions 501;14 some-app 504" FAKE_SUITE_501="$PRT"
run_train 1 "a Core sync check suite without a workflow run: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="15 github-actions 505"
run_train 1 "no Core sync check run on the head: refused" FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC=""
run_train 1 "the base cannot be read: refused" FAKE_BASE_WORKFLOW=error

# #307, spec 327 US2: a missing Core sync run names the Actions policy; the refusal stays.
expect_out() { # expect_out <description> <grep -E pattern> [absent]
  local found=no
  if grep -Eq "$2" "$work/out"; then found=yes; fi
  if { [ "$found" = yes ] && [ "${3:-}" != absent ]; } || { [ "$found" = no ] && [ "${3:-}" = absent ]; }; then
    pass "$1"
  else
    fail "$1"; cat "$work/out"
  fi
}
ALL="push,pull_request,pull_request_target,schedule,workflow_dispatch"
run_train 1 "no Core sync run, public, no policy: refused" FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES=""
expect_out "... names the missing policy and core's runbook" "no Actions policy that allows pull_request_target.*ai-factory-core docs/runbooks/product-sync.md section 4"
run_train 1 "no Core sync run, a policy without pull_request_target: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES="7 push,pull_request"
expect_out "... names the policy that blocks it" "Actions policy 7 of example/repo does not allow pull_request_target"
run_train 1 "no Core sync run, a policy that allows it: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES="8 $ALL;9 -"
expect_out "... without blaming the policy" "Actions polic" absent
run_train 1 "no Core sync run, private, no policy: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES="" FAKE_VISIBILITY=private
expect_out "... no default policy on a private repository" "Actions polic" absent
run_train 1 "no Core sync run, the policies cannot be read: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES=error
expect_out "... says the policies could not be read" "Actions policies of example/repo could not be read.*product-sync.md section 4"
run_train 1 "no Core sync run, one policy cannot be read: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES="8 $ALL;9 push" FAKE_POLICY_ERROR=9
expect_out "... names the unread policy" "Actions policy 9 of example/repo could not be read"
run_train 1 "no Core sync run, no policy, the visibility cannot be read: refused" \
  FAKE_BASE_WORKFLOW=present FAKE_CORE_SYNC="" FAKE_POLICIES="" FAKE_VISIBILITY=error
expect_out "... says the visibility could not be read" "visibility of example/repo could not be read"

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
