#!/usr/bin/env bash
# Test `--release` of scripts/merge-pr.sh with `main` ahead of `develop` (#290, ADR-0066) with a fake
# `gh` and a local clone. The train never updates develop (no `gh pr update-branch`, no push): when
# main is ahead only by a release merge commit (it adds nothing develop lacks) the release pull
# request merges with a merge commit at the checked head; when main adds content (a hotfix that
# develop lacks) it refuses (exit 1) and merges nothing; a release pull request not behind merges.
# Usage: bash scripts/tests/test_merge_pr_release.sh   (exit 0 = all cases pass)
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
# Fake gh: the release pull request develop -> main; FAKE_MAIN and FAKE_DEVELOP are the branch tips,
# FAKE_BEHIND the compare result; `pr merge` goes to FAKE_LOG, `pr update-branch` to FAKE_UPDATE_LOG.
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json headRefOid"*) echo "$FAKE_DEVELOP" ;;
  "pr view"*) printf 'OPEN\tfalse\tmain\tdevelop\tfalse\t%s\n' "chore(release): #7 v1.2.0" ;;
  "pr update-branch"*) printf '%s\n' "$args" > "$FAKE_UPDATE_LOG" ;;
  "api repos/example/repo/commits/"*"/check-runs"*)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "push", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/main "*) echo "$FAKE_MAIN" ;;
  "api repos/example/repo/commits/develop "*) echo "$FAKE_DEVELOP" ;;
  "api repos/example/repo/compare/"*) echo "$FAKE_BEHIND" ;;
  "pr merge"*) printf '%s\n' "$args" > "$FAKE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

# A remote whose URL ends in example/repo.git. main-released: main after a release (its merge
# commit of develop, which develop never gets) plus a new develop commit; main-hotfix: a hotfix
# squashed into main that develop lacks.
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
mkdir -p "$work/example"
git init -q --bare "$work/example/repo.git"
git init -q -b main "$work/clone"
(
  cd "$work/clone"
  git remote add origin "$work/example/repo.git"
  echo a > a.txt && git add a.txt && git commit -q -m "chore: #1 seed"
  git switch -q -c develop
  echo b > b.txt && git add b.txt && git commit -q -m "feat: #2 first"
  git switch -q main
  git merge -q --no-ff --no-edit -m "chore(release): #3 v1.1.0 (#4)" develop
  git switch -q develop
  echo c > c.txt && git add c.txt && git commit -q -m "feat: #5 second"
  git switch -q -c hotfixed main
  echo fix > a.txt && git commit -q -am "fix: #6 stop the crash (#8)"
  git push -q origin main develop hotfixed
  git switch -q main
)
sha() { git -C "$work/clone" rev-parse "$1"; }

run_train() { # run_train <expected exit | dry> <description> <main ref> <behind> [train options]
  local expected="$1" name="$2" main_ref="$3" behind="$4" rc=0 merged=1
  [ "$expected" != dry ] || { expected=0 merged=0; }
  shift 4
  rm -f "$work/merge.log" "$work/update.log"
  # the remote's main is the given ref, as after a release or a hotfix
  git -C "$work/clone" push -q -f origin "$main_ref:refs/heads/main"
  (cd "$work/clone" && env PATH="$work/bin:$PATH" FAKE_LOG="$work/merge.log" FAKE_UPDATE_LOG="$work/update.log" \
    MERGE_PR_POLL_SECONDS=0 FAKE_MAIN="$(sha "$main_ref")" FAKE_DEVELOP="$(sha develop)" FAKE_BEHIND="$behind" \
    "$train" 12 --release --yes "$@") > "$work/out" 2>&1 || rc=$?
  local did_merge=0
  [ ! -f "$work/merge.log" ] || did_merge=1
  if [ "$expected" -ne 0 ]; then merged=0; fi
  if [ "$rc" -eq "$expected" ] && [ ! -f "$work/update.log" ] && [ "$did_merge" -eq "$merged" ]; then
    pass "$name"
  else
    fail "$name (exit $rc, expected $expected)"; cat "$work/out"; cat "$work/update.log" 2>/dev/null || true
  fi
}

says() { # says <description> <text>: the last run's output contains the text
  if grep -qF -- "$2" "$work/out"; then pass "$1"; else fail "$1"; cat "$work/out"; fi
}

run_train 0 "main ahead by its release merge commit: merges without an update" main 1
says "says why it does not update" "merging without an update"
if grep -q -- "--merge" "$work/merge.log" && grep -q -- "--match-head-commit $(sha develop)" "$work/merge.log"; then
  pass "the release merges with a merge commit at the checked develop head"
else
  fail "the release merges with a merge commit at the checked develop head"; cat "$work/merge.log"
fi
run_train 0 "develop not behind main: merges" main 0
run_train 1 "main ahead with content develop lacks: refused, nothing pushed" hotfixed 2
says "the refusal names the back-merge pull request" "Bring them to develop through a pull request"
says "the refusal warns against Update branch" "never 'Update branch' here"
run_train 1 "dry run with content develop lacks: refused" hotfixed 2 --dry-run
run_train dry "dry run of a release merge commit ahead: ok, nothing merged" main 1 --dry-run

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
