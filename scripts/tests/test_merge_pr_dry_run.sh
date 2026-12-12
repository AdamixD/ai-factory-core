#!/usr/bin/env bash
# Test the prediction of `scripts/merge-pr.sh --dry-run` (spec 693 FR-006, contracts/merge-pr-dry-run.md) with a
# fake `gh` and a stub `update-pr-branch.sh` beside a copy of the train: a head behind its base is predicted
# with `update-pr-branch.sh --dry-run` and the expected SHAs; a clean prediction ends the dry run with 0, a
# predicted conflict with 3, a refused prediction with 1; a dry run never merges.
# Usage: bash scripts/tests/test_merge_pr_dry_run.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# A copy of the train with its helpers, and a stub update script that logs its arguments.
mkdir -p "$work/scripts"
cp "$repo_root/scripts/merge-pr.sh" "$repo_root/scripts/squash_body.py" "$work/scripts/"
cp -R "$repo_root/scripts/ci" "$work/scripts/ci"
cat > "$work/scripts/update-pr-branch.sh" <<'STUB'
#!/usr/bin/env bash
printf '%s\n' "$*" > "$FAKE_UPDATE_LOG"
case "$FAKE_PREDICT" in
  clean) echo "update-pr-branch: would merge cleanly" >&2; echo clean ;;
  up-to-date) echo "up-to-date 1111111111111111111111111111111111111111" ;;
  conflict) echo "update-pr-branch: error: merge conflict: register rows the driver cannot merge: docs/roadmap.md (T-1: both sides changed State); merge develop into feat/1-change by hand" >&2
            echo conflict; exit 3 ;;
  refused) echo "update-pr-branch: error: develop is at 3333333, expected 2222222" >&2; exit 1 ;;
  fetch-failed) echo "update-pr-branch: error: cannot fetch develop and feat/1-change from origin" >&2; exit 3 ;;
esac
STUB
chmod +x "$work/scripts/update-pr-branch.sh"

mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'GH'
#!/usr/bin/env bash
# Fake gh: a pull request feat/1-change -> develop behind by FAKE_BEHIND, green checks; logs `pr merge`.
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;
  "pr view"*"--json headRefOid"*) echo "1111111111111111111111111111111111111111" ;;
  "pr view"*) printf 'OPEN\tfalse\tdevelop\tfeat/1-change\tfalse\tfeat: #1 change\n' ;;
  "api repos/example/repo/contents/.github/workflows/core-sync.yml"*) echo "gh: Not Found (HTTP 404)" >&2; exit 1 ;;
  "api repos/example/repo/commits/"*"/check-runs"*)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "pull_request", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/"*) echo "2222222222222222222222222222222222222222" ;;
  "api repos/example/repo/compare/"*) echo "$FAKE_BEHIND" ;;
  "pr merge"*) echo merged > "$FAKE_MERGE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

git init -q -b develop "$work/clone"
git -C "$work/clone" remote add origin https://github.com/example/repo.git

dry_run() { # dry_run <behind> <prediction>; leaves the output in $work/out and the exit code in $rc
  rc=0
  rm -f "$work/update.log"  # merge.log stays: no dry run may write it
  (cd "$work/clone" && PATH="$work/bin:$PATH" FAKE_BEHIND="$1" FAKE_PREDICT="$2" FAKE_UPDATE_LOG="$work/update.log" \
    FAKE_MERGE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 "$work/scripts/merge-pr.sh" 7 --dry-run) > "$work/out" 2>&1 || rc=$?
}
check() { # check <description> <condition...>
  local name="$1"; shift
  if "$@"; then pass "$name"; else fail "$name (exit $rc)"; cat "$work/out"; fi
}

dry_run 1 clean
check "a clean prediction ends the dry run with 0" test "$rc" -eq 0
check "the prediction gets the base, the head, the expected SHAs and --dry-run" \
  grep -qx "origin develop feat/1-change --expect-base 2222222222222222222222222222222222222222 --expect-head 1111111111111111111111111111111111111111 --dry-run" "$work/update.log"
check "the clean line is printed" grep -q "dry run: the update of feat/1-change with develop would merge cleanly (register rows merged by the driver)" "$work/out"
check "the dry run still reports what it would do next" grep -q "dry run: no changes made" "$work/out"

dry_run 1 conflict
check "a predicted conflict ends the dry run with 3" test "$rc" -eq 3
check "the prediction's conflict line is shown" grep -q "register rows the driver cannot merge: docs/roadmap.md (T-1" "$work/out"
check "the stop line says nothing was pushed" grep -q "error: dry run: the update of feat/1-change with develop would stop on a conflict (see above); nothing was pushed" "$work/out"

dry_run 1 up-to-date
check "an up-to-date prediction ends the dry run with 0" test "$rc" -eq 0
check "the up-to-date line is printed" grep -q "dry run: feat/1-change already contains develop" "$work/out"

dry_run 1 refused
check "a refused prediction ends the dry run with 1" test "$rc" -eq 1
check "the refusal is named" grep -q "error: dry run: could not predict the update (a branch moved, or a fetch failed; see above)" "$work/out"

dry_run 1 fetch-failed
check "an exit 3 without a conflict is not reported as one" test "$rc" -eq 1
check "a failed fetch says the prediction could not run" grep -q "error: dry run: could not predict the update (a branch moved, or a fetch failed; see above)" "$work/out"

dry_run 0 clean
check "a head that is not behind is not predicted" test ! -f "$work/update.log"
check "and the dry run passes" test "$rc" -eq 0

check "a dry run never merges" test ! -f "$work/merge.log"

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
