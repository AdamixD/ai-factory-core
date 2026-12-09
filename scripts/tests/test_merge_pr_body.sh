#!/usr/bin/env bash
# Test the squash commit body of scripts/merge-pr.sh (FR-48, ADR-0030; spec 057 US3) with a fake `gh`.
# A squash merge passes the description without HTML comments as --body-file; a release
# (--release, develop -> main) passes no body and names the tag and Release step (ADR-0060); a body
# that cannot be read stops the train (exit 3).
# Usage: bash scripts/tests/test_merge_pr_body.sh   (exit 0 = all cases pass)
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
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json body"*) [ "${FAKE_BODY_FAILS:-0}" = 1 ] && exit 1; cat "$FAKE_BODY" ;;
  "pr view"*"--json commits"*) printf 'change\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n' ;;
  "pr view"*"--json headRefOid"*) echo "1111111111111111111111111111111111111111" ;;
  "pr view"*) printf 'OPEN\tfalse\t%s\t%s\tfalse\t%s\n' "$FAKE_BASE" "$FAKE_HEAD" "${FAKE_TITLE:-feat: #1 change}" ;;
  "api repos/example/repo/contents/.github/workflows/core-sync.yml"*) echo "gh: Not Found (HTTP 404)" >&2; exit 1 ;;  # no Core sync rule (test_merge_pr_core_sync.sh)
  "api repos/example/repo/commits/"*"/check-runs"*)  # merge-pr.sh filters them with jq (spec 227)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "pull_request", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/"*) echo "2222222222222222222222222222222222222222" ;;
  "api repos/example/repo/compare/"*) echo 0 ;;
  "pr merge"*)
    printf '%s\n' "$args" > "$FAKE_LOG"
    prev=""
    for a in "$@"; do
      [ "$prev" = "--body-file" ] && cp "$a" "$FAKE_LOG.body"
      prev="$a"
    done ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

git init -q -b develop "$work/clone"
git -C "$work/clone" remote add origin https://github.com/example/repo.git
printf 'Closes #1\n\n<!-- Title hint -->\n\nSpec: lean path\n\n## Decisions\n<!-- Q -> A -->\nNone\n' > "$work/body.md"

run_train() { # run_train <base> <head> <extra args...>; leaves output in $work/out
  local base="$1" head="$2"
  shift 2
  rm -f "$work/merge.log" "$work/merge.log.body"
  (cd "$work/clone" && PATH="$work/bin:$PATH" FAKE_BASE="$base" FAKE_HEAD="$head" FAKE_BODY="$work/body.md" \
    FAKE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 "$train" 7 --yes "$@") > "$work/out" 2>&1
}

if run_train develop feat/1-change && grep -q -- "--squash" "$work/merge.log" \
  && grep -q -- "--body-file" "$work/merge.log" \
  && [ "$(cat "$work/merge.log.body")" = "$(printf 'Closes #1\n\nSpec: lean path\n\n## Decisions\n\nNone\n\nCo-Authored-By: Claude <noreply@anthropic.com>')" ]; then
  pass "squash merge: description without HTML comments, then the commits' trailers"
else
  fail "squash merge: description without HTML comments, then the commits' trailers"; cat "$work/out"
fi

if run_train main develop --release && grep -q -- "--merge" "$work/merge.log" \
  && ! grep -q -- "--body-file" "$work/merge.log"; then
  pass "release: merge commit without a body (unchanged)"
else
  fail "release: merge commit without a body (unchanged)"; cat "$work/out"
fi

if FAKE_TITLE="chore(release): #204 v0.2.0" run_train main develop --release \
  && grep -q "next, on the maintainer's yes: scripts/release.py publish --version 0.2.0" "$work/out"; then
  pass "release: the last line names the tag and Release step (FR-32, ADR-0060)"
else
  fail "release: the last line names the tag and Release step (FR-32, ADR-0060)"; cat "$work/out"
fi

rc=0
FAKE_BODY_FAILS=1 run_train develop feat/1-change || rc=$?
if [ "$rc" -eq 3 ] && [ ! -f "$work/merge.log" ] && grep -q "squash commit body" "$work/out"; then
  pass "unreadable description stops the train before merging"
else
  fail "unreadable description stops the train before merging (exit $rc)"; cat "$work/out"
fi

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
