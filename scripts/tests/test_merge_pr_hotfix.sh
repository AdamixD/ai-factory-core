#!/usr/bin/env bash
# Test `--hotfix` of scripts/merge-pr.sh (ADR-0006, ADR-0065; spec 203 US3, FR-006) with a fake `gh`
# and a local clone. A pull request hotfix/<N>-<slug> -> main titled `fix: #N ...` merges (squash)
# only after a pull request of issue N into develop is merged and when its head holds no commit
# of develop that main lacks; every other case refuses (exit 1) and merges nothing. --release and
# --hotfix exclude each other (exit 64); a pull request into main without an option names both.
# Usage: bash scripts/tests/test_merge_pr_hotfix.sh   (exit 0 = all cases pass)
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
# Fake gh: the pull request from FAKE_BASE, FAKE_HEAD, FAKE_TITLE; FAKE_PRS lists pull requests into
# develop as "<number> <state> <head>" lines, ";"-separated; `pr merge` is logged to FAKE_LOG.
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json body"*) echo "Refs #9" ;;
  "pr view"*"--json commits"*) echo "change" ;;
  "pr view"*"--json headRefOid"*) echo "1111111111111111111111111111111111111111" ;;
  "pr view"*) printf 'OPEN\tfalse\t%s\t%s\tfalse\t%s\n' "$FAKE_BASE" "$FAKE_HEAD" "$FAKE_TITLE" ;;
  "pr list"*"--base develop"*"--state merged"*)
    [ "${FAKE_LIST_FAILS:-0}" = 1 ] && { echo "gh: Server Error (HTTP 502)" >&2; exit 1; }
    IFS=';' read -ra prs <<< "${FAKE_PRS:-}"
    out="" sep=""
    for entry in ${prs[@]+"${prs[@]}"}; do
      read -r number state name <<< "$entry"
      [ "$state" = merged ] && { out="$out$sep{\"number\": $number, \"headRefName\": \"$name\"}"; sep=", "; }
    done
    echo "[$out]"
    exit 0 ;;
  "api repos/example/repo/contents/"*) echo "fake gh: Core sync is not read for a pull request into main" >&2; exit 1 ;;
  "api repos/example/repo/commits/"*"/check-runs"*)  # merge-pr.sh filters them with jq (spec 227)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "pull_request", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/"*) echo "2222222222222222222222222222222222222222" ;;
  "api repos/example/repo/compare/"*) echo 0 ;;
  "pr merge"*) printf '%s\n' "$args" > "$FAKE_LOG" ;;
  *) echo "fake gh: unexpected: $args" >&2; exit 1 ;;
esac
GH
chmod +x "$work/bin/gh"

# A remote whose URL ends in example/repo.git: main, develop with a develop-only commit, a clean
# hotfix branch from main and one that merged develop.
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
mkdir -p "$work/example"
git init -q --bare "$work/example/repo.git"
git init -q -b main "$work/clone"
(
  cd "$work/clone"
  git remote add origin "$work/example/repo.git"
  echo a > a.txt && git add a.txt && git commit -q -m "chore: #1 seed"
  git switch -q -c develop
  echo b > b.txt && git add b.txt && git commit -q -m "feat: #2 develop only"
  git switch -q -c hotfix/9-crash main
  echo fix > a.txt && git commit -q -am "fix: #9 stop the crash"
  git switch -q -c hotfix/9-dirty
  git merge -q --no-edit develop
  git push -q origin main develop hotfix/9-crash hotfix/9-dirty
  git switch -q main
)

run_train() { # run_train <expected exit> <description> [VAR=value ...] -- [train options]
  local expected="$1" name="$2" rc=0
  shift 2
  local vars=()
  while [ $# -gt 0 ] && [ "$1" != "--" ]; do vars+=("$1"); shift; done
  [ $# -eq 0 ] || shift
  rm -f "$work/merge.log"
  (cd "$work/clone" && env PATH="$work/bin:$PATH" FAKE_LOG="$work/merge.log" MERGE_PR_POLL_SECONDS=0 \
    FAKE_BASE=main FAKE_HEAD=hotfix/9-crash FAKE_TITLE="fix: #9 stop the crash" \
    FAKE_PRS="41 merged fix/9-crash" ${vars[@]+"${vars[@]}"} "$train" 3 --yes "$@") > "$work/out" 2>&1 || rc=$?
  if [ "$rc" -eq "$expected" ] && { [ "$expected" -ne 0 ] || [ -f "$work/merge.log" ]; } \
    && { [ "$expected" -eq 0 ] || [ ! -f "$work/merge.log" ]; }; then
    pass "$name"
  else
    fail "$name (exit $rc, expected $expected)"; cat "$work/out"
  fi
}

says() { # says <description> <text>: the last run's output contains the text
  if grep -qF -- "$2" "$work/out"; then pass "$1"; else fail "$1"; cat "$work/out"; fi
}

run_train 0 "merged develop pull request and a clean head: merges" -- --hotfix
if grep -q -- "--squash" "$work/merge.log" && grep -q -- "--match-head-commit" "$work/merge.log"; then
  pass "a hotfix merges with squash at the checked head"
else
  fail "a hotfix merges with squash at the checked head"; cat "$work/merge.log"
fi
says "names the develop pull request" "#41 (fix/9-crash)"
run_train 0 "another head of the same issue counts" FAKE_PRS="40 merged feat/9-other" -- --hotfix
run_train 0 "a scoped title counts" FAKE_TITLE="fix(train)!: #9 stop the crash" -- --hotfix

run_train 1 "no pull request into develop: refused" FAKE_PRS="" -- --hotfix
says "the refusal names the missing step" "merge fix/9-<slug> into develop first"
run_train 1 "only an open pull request into develop: refused" FAKE_PRS="41 open fix/9-crash" -- --hotfix
run_train 1 "only a closed pull request into develop: refused" FAKE_PRS="41 closed fix/9-crash" -- --hotfix
run_train 1 "a merged pull request of another issue: refused" FAKE_PRS="41 merged fix/10-crash;42 merged fix/90-crash" -- --hotfix

run_train 1 "the merged pull requests cannot be read: refused" FAKE_LIST_FAILS=1 -- --hotfix
says "the refusal names the gh error" "HTTP 502"
run_train 1 "a head that is not hotfix/<N>-<slug>: refused" FAKE_HEAD=fix/9-crash -- --hotfix
run_train 1 "a base that is not main: refused" FAKE_BASE=develop -- --hotfix
run_train 1 "a title that is not fix: refused" FAKE_TITLE="feat: #9 stop the crash" -- --hotfix
run_train 1 "a title of another issue: refused" FAKE_TITLE="fix: #10 stop the crash" -- --hotfix
run_train 1 "a head that contains develop: refused" FAKE_HEAD=hotfix/9-dirty -- --hotfix
says "the refusal says develop belongs on fix/" "develop belongs on fix/9-<slug>"

run_train 64 "--release with --hotfix is a usage error" -- --release --hotfix
run_train 1 "a pull request into main without an option: refused" --
says "the refusal names --release" "--release"
says "the refusal names --hotfix" "--hotfix"

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
