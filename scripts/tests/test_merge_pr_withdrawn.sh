#!/usr/bin/env bash
# Test that scripts/merge-pr.sh refuses withdrawn work (FR-51, ADR-0082; spec 418 AC US1/5) with a fake `gh`.
# The issue of a work-branch head closed as not planned, carrying the withdrawal record, or with its
# roadmap row dropped on develop (not on the head) stops the train with exit 1 before any update or
# merge; an issue that cannot be read stops it too; an issue without a signal merges; a release
# (head develop) has no issue and is not checked.
# Usage: bash scripts/tests/test_merge_pr_withdrawn.sh   (exit 0 = all cases pass)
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
# Fake gh: answers the reads of merge-pr.sh from FAKE_* variables and logs `pr merge`.
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) [ "${FAKE_ISSUE_FAILS:-0}" = 1 ] && { echo "HTTP 502: Bad Gateway" >&2; exit 1; }; cat "$FAKE_ISSUE" ;;
  "pr view"*"--json body"*) echo "Closes #1" ;;
  "pr view"*"--json commits"*) printf 'change\n' ;;
  "pr view"*"--json headRefOid"*) echo "1111111111111111111111111111111111111111" ;;
  "pr view"*) printf 'OPEN\tfalse\t%s\t%s\tfalse\t%s\n' "$FAKE_BASE" "$FAKE_HEAD" "${FAKE_TITLE:-feat: #1 change}" ;;
  "api repos/example/repo/contents/.github/workflows/core-sync.yml"*) echo "gh: Not Found (HTTP 404)" >&2; exit 1 ;;
  "api repos/example/repo/commits/"*"/check-runs"*)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "pull_request", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/"*) echo "2222222222222222222222222222222222222222" ;;
  "api repos/example/repo/compare/"*) echo 0 ;;
  "pr merge"*) printf '%s\n' "$args" > "$FAKE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

# A bare origin whose path ends in example/repo (merge-pr.sh finds the remote by the repository's
# name), with develop holding the roadmap; the clone's own copy of the roadmap is never read.
table='| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n'
roadmap() { # roadmap <state of US-01>
  printf "# Roadmap\n\n## Stage\n- Current: P1\n\n## Now\n${table}| E1 | Prototype | – | – | in-progress | #2 | – |\n| US-01 | Change | – | – | %s | #1 | %s |\n\n## Next\n${table}\n## Later\n${table}" \
    "$1" "$([ "$1" = dropped ] && echo 'Withdrawn by @m: cancelled' || echo –)"
}
git init -q --bare "$work/origin/example/repo"
git init -q -b develop "$work/clone"
git -C "$work/clone" remote add origin "$work/origin/example/repo"
mkdir -p "$work/clone/docs"
publish_develop() { # publish_develop <state of US-01>
  roadmap "$1" > "$work/clone/docs/roadmap.md"
  git -C "$work/clone" add -A
  git -C "$work/clone" -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m "roadmap $1"
  git -C "$work/clone" push -q -f origin develop
}
publish_develop in-progress

open_issue='{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}'
issue() { printf '%s\n' "$1" > "$work/issue.json"; }

run_train() { # run_train <base> <head> <extra args...>; leaves output in $work/out
  local base="$1" head="$2"
  shift 2
  rm -f "$work/merge.log"
  (cd "$work/clone" && PATH="$work/bin:$PATH" FAKE_BASE="$base" FAKE_HEAD="$head" FAKE_ISSUE="$work/issue.json" \
    FAKE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 "$train" 7 --yes "$@") > "$work/out" 2>&1
}

refused() { # refused <case> <text expected in the output>
  local rc=0
  run_train develop feat/1-change || rc=$?
  if [ "$rc" -eq 1 ] && [ ! -f "$work/merge.log" ] && grep -q -- "$2" "$work/out" && ! grep -q "round 1" "$work/out"; then
    pass "$1"
  else
    fail "$1 (exit $rc)"; cat "$work/out"
  fi
}

issue '{"number": 1, "state": "CLOSED", "stateReason": "NOT_PLANNED", "body": "", "comments": []}'
refused "an issue closed as not planned stops the train before any update" \
  "#1 is withdrawn: #1 is closed as not planned; the work is withdrawn, so #7 is not merged"

issue '{"number": 1, "state": "OPEN", "stateReason": "REOPENED", "body": "", "comments": [{"body": "Withdrawn by @m: cancelled\n\n<!-- af-withdrawn -->"}]}'
refused "a reopened issue with the withdrawal record stays withdrawn" "carries the withdrawal record (Withdrawn by @m: cancelled)"

issue "$open_issue"
publish_develop dropped
roadmap in-progress > "$work/clone/docs/roadmap.md"  # the head's (and the clone's) copy is not read
refused "a row dropped on develop stops the train" "the roadmap row US-01 of #1 is dropped on develop"
publish_develop in-progress

FAKE_ISSUE_FAILS=1 refused "an issue that cannot be read stops the train" "cannot read whether the work on issue #1 is withdrawn"

issue "$open_issue"
if run_train develop feat/1-change && grep -q -- "--squash" "$work/merge.log"; then
  pass "an issue without a signal merges"
else
  fail "an issue without a signal merges"; cat "$work/out"
fi

if FAKE_ISSUE_FAILS=1 run_train main develop --release && grep -q -- "--merge" "$work/merge.log"; then
  pass "a release (head develop) is not checked"
else
  fail "a release (head develop) is not checked"; cat "$work/out"
fi

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
