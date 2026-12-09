#!/usr/bin/env bash
# Test the sync exemption of the red base in scripts/merge-pr.sh (#393, ADR-0077, ADR-0064) with a fake `gh` and
# a local clone. A product's develop can be red only because of a file core manages, and the fix
# reaches the product only through the sync pull request: the train takes such a pull request onto a
# red develop when the helper `scripts/ci/sync_exemption.py` as it is on develop finds it exempt (only
# files sync owns), its head is green and `Core sync` comes from develop's core-sync.yml. Any other
# pull request, a sync pull request that also changes a product file, a base without checks or
# without the helper is refused as before (exit 1) and nothing is merged.
# Usage: bash scripts/tests/test_merge_pr_sync_red_base.sh   (exit 0 = all cases pass)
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
# Fake gh: FAKE_BASE and FAKE_HEAD are the develop tip and the pull request head; FAKE_BRANCH the head
# branch; FAKE_BASE_STATE and FAKE_HEAD_STATE (green | red | pending | none) their checks; FAKE_CORE_SYNC
# (base | none) the Core sync check run of the head; FAKE_BASE_WORKFLOW (present | absent) whether
# develop has core-sync.yml. `pr merge` goes to FAKE_LOG.
args="$*"
checks() {
  case "$1" in
    green) echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
    red) echo '{"check_runs": [{"id": 2, "name": "API image", "status": "completed", "conclusion": "failure", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
    pending) echo '{"check_runs": [{"id": 3, "name": "ci", "status": "in_progress", "conclusion": null, "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
    *) echo '{"check_runs": []}' ;;
  esac
}
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json body"*) echo "Closes #11" ;;
  "pr view"*"--json commits"*) echo "change" ;;
  "pr view"*"--json headRefOid"*)  # FAKE_HEAD_LATER: the head from the third read on (it moved)
    reads=$(( $(cat "$FAKE_READS" 2>/dev/null || echo 0) + 1 )); echo "$reads" > "$FAKE_READS"
    if [ -n "${FAKE_HEAD_LATER:-}" ] && [ "$reads" -ge 3 ]; then echo "$FAKE_HEAD_LATER"; else echo "$FAKE_HEAD"; fi ;;
  "pr view"*) printf 'OPEN\tfalse\tdevelop\t%s\tfalse\t%s\n' "$FAKE_BRANCH" "chore: #11 sync ai-factory-core v0.3.3" ;;
  "api repos/example/repo/contents/.github/workflows/core-sync.yml?ref=develop"*)
    if [ "${FAKE_BASE_WORKFLOW:-present}" = present ]; then echo file; else echo "gh: Not Found (HTTP 404)" >&2; exit 1; fi ;;
  "api repos/example/repo/commits/"*"/check-runs?check_name=Core%20sync"*)
    [ "${FAKE_CORE_SYNC:-base}" != base ] || printf '11\tgithub-actions\t501\n' ;;
  "api repos/example/repo/commits/$FAKE_BASE/check-runs"*) checks "$FAKE_BASE_STATE" ;;
  "api repos/example/repo/commits/"*"/check-runs"*) checks "${FAKE_HEAD_STATE:-green}" ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "push", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/actions/runs?check_suite_id=501"*) printf 'pull_request_target\t.github/workflows/core-sync.yml\n' ;;
  "api repos/example/repo/commits/develop "*) echo "$FAKE_BASE" ;;
  "api repos/example/repo/compare/"*) echo 0 ;;
  "pr merge"*) printf '%s\n' "$args" > "$FAKE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

# A product clone whose remote URL ends in example/repo.git. develop: synced from core v0.3.2, with
# the helper; sync/11: a pure sync to v0.3.3; sync/12: the same sync plus a product file; feat/13: a
# product change; develop-bare: develop without the helper.
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
mkdir -p "$work/example"
git init -q --bare "$work/example/repo.git"
git init -q -b develop "$work/clone"
lock() { printf '{"schema": 1, "core": {"repository": "AdamixD/ai-factory-core", "tag": "%s"}}\n' "$1" > .factory/factory.lock; }
(
  cd "$work/clone"
  git remote add origin "$work/example/repo.git"
  mkdir -p .factory scripts/ci .github/workflows
  cp "$repo_root/scripts/ci/sync_exemption.py" scripts/ci/sync_exemption.py
  printf '{"files": {"scripts/ci/sync_exemption.py": {}, ".github/workflows/fastapi.yml": {}}}\n' > .factory/manifest.json
  lock v0.3.2
  echo "red: the managed check of v0.3.2" > .github/workflows/fastapi.yml
  echo "the product's code" > app.txt
  git add -A && git commit -q -m "chore: #1 init from core v0.3.2"
  git switch -q -c sync/11-core-v0.3.3
  echo "green: the managed check of v0.3.3" > .github/workflows/fastapi.yml
  lock v0.3.3
  git commit -q -am "chore: #11 sync ai-factory-core v0.3.3"
  git switch -q -c sync/12-core-v0.3.3
  echo "a product change" >> app.txt
  git commit -q -am "chore: #12 sync and a product change"
  git switch -q -c feat/13-change develop
  echo "a feature" >> app.txt
  git commit -q -am "feat: #13 a feature"
  git switch -q -c develop-bare develop
  git rm -q scripts/ci/sync_exemption.py
  git commit -q -m "chore: #14 drop the helper"
  git switch -q develop
  git push -q origin develop sync/11-core-v0.3.3 sync/12-core-v0.3.3 feat/13-change develop-bare
)
sha() { git -C "$work/clone" rev-parse "$1"; }

run_train() { # run_train <expected exit | dry> <description> <head branch> <develop ref> [VAR=value ...] [-- train options]
  local expected="$1" name="$2" branch="$3" base_ref="$4" rc=0 merged=1 options=()
  [ "$expected" != dry ] || { expected=0 merged=0; }
  [ "$expected" -eq 0 ] || merged=0
  shift 4
  local vars=()
  while [ $# -gt 0 ] && [ "$1" != -- ]; do vars+=("$1"); shift; done
  [ $# -eq 0 ] || { shift; options=("$@"); }
  rm -f "$work/merge.log" "$work/reads"
  git -C "$work/clone" push -q -f origin "$base_ref:refs/heads/develop"
  (cd "$work/clone" && env PATH="$work/bin:$PATH" FAKE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 \
    MERGE_PR_NO_CHECKS_GRACE_SECONDS=0 FAKE_READS="$work/reads" FAKE_BASE="$(sha "$base_ref")" FAKE_HEAD="$(sha "$branch")" \
    FAKE_BRANCH="$branch" FAKE_BASE_STATE=red ${vars[@]+"${vars[@]}"} \
    "$train" 11 --yes ${options[@]+"${options[@]}"}) > "$work/out" 2>&1 || rc=$?
  local did_merge=0
  [ ! -f "$work/merge.log" ] || did_merge=1
  if [ "$rc" -eq "$expected" ] && [ "$did_merge" -eq "$merged" ]; then
    pass "$name"
  else
    fail "$name (exit $rc, expected $expected)"; cat "$work/out"
  fi
}

says() { # says <description> <text>: the last run's output contains the text
  if grep -qF -- "$2" "$work/out"; then pass "$1"; else fail "$1"; cat "$work/out"; fi
}

run_train 0 "red develop, a pure sync pull request with a green head: merges" sync/11-core-v0.3.3 develop
says "says that the sync exemption applies" "sync exemption"
if grep -q -- "--match-head-commit $(sha sync/11-core-v0.3.3)" "$work/merge.log"; then
  pass "it merges the checked head"
else
  fail "it merges the checked head"; cat "$work/merge.log" 2>/dev/null || true
fi
run_train 0 "green develop, the same sync pull request: merges as before" sync/11-core-v0.3.3 develop FAKE_BASE_STATE=green
run_train 1 "red develop, a feature pull request: refused" feat/13-change develop
says "the refusal names the red base" "develop is not green"
run_train 1 "red develop, a sync pull request that also changes a product file: refused" sync/12-core-v0.3.3 develop
says "the refusal names the file outside the sync" "app.txt"
run_train 2 "red develop, a pure sync pull request with a red head: checks failed" sync/11-core-v0.3.3 develop FAKE_HEAD_STATE=red
run_train 1 "red develop, the sync's Core sync missing: refused" sync/11-core-v0.3.3 develop FAKE_CORE_SYNC=none
says "... the refusal names the missing Core sync run" "no Core sync check run on"
run_train 1 "red develop, the head moves to a commit with a product file: refused at the merge" sync/11-core-v0.3.3 develop \
  FAKE_HEAD_LATER="$(sha sync/12-core-v0.3.3)"
says "... the refusal says that the sync exemption no longer holds" "the sync exemption no longer holds"
run_train 1 "red develop without core-sync.yml: refused" sync/11-core-v0.3.3 develop FAKE_BASE_WORKFLOW=absent
says "the refusal names Core sync" "Core sync"
run_train 1 "develop without checks: refused even for a sync pull request" sync/11-core-v0.3.3 develop FAKE_BASE_STATE=none
run_train 1 "develop pending past the timeout: refused even for a sync pull request" sync/11-core-v0.3.3 develop \
  FAKE_BASE_STATE=pending MERGE_PR_TIMEOUT_SECONDS=0
says "... the refusal names the base" "develop is not green"
run_train 1 "red develop without the helper: refused" sync/11-core-v0.3.3 develop-bare
says "the refusal names the missing helper" "scripts/ci/sync_exemption.py"
run_train dry "dry run, red develop, a pure sync pull request: ok, nothing merged" sync/11-core-v0.3.3 develop -- --dry-run
says "the dry run names the sync exemption" "sync exemption"
run_train dry "dry run, red develop, a feature pull request: reports the base as before" feat/13-change develop -- --dry-run
says "the dry run names the red check" "API image"

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
