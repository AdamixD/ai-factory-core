#!/usr/bin/env bash
# Test `--release` of scripts/merge-pr.sh with `main` ahead of `develop` (#290, ADR-0066) with a fake
# `gh` and a local clone. The train never updates develop (no `gh pr update-branch`, no push): when
# main is ahead only by a release merge commit (it adds nothing develop lacks) the release pull
# request merges with a merge commit at the checked head; when main adds content (a hotfix that
# develop lacks) it refuses (exit 1) and merges nothing; a release pull request not behind merges.
# A release branch chore/<R>-release-vX.Y.Z (#635: develop's tip plus a merge of main with develop's
# tree) merges with a merge commit when main's hotfix has its twin on develop, and is refused when its
# title, develop, main or the proof does not fit.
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
# FAKE_BEHIND the compare result; FAKE_HEAD, FAKE_HEAD_REF and FAKE_TITLE the pull request's head (default
# develop); `pr merge` goes to FAKE_LOG, `pr update-branch` to FAKE_UPDATE_LOG; FAKE_MOVE_DEVELOP, when set,
# moves develop on FAKE_REMOTE the first time the train reads develop's tip from GitHub.
args="$*"
case "$args" in
  "repo view"*) echo "example/repo" ;;
  "issue view"*) echo '{"number": 1, "state": "OPEN", "stateReason": null, "body": "", "comments": []}' ;;  # not withdrawn (test_merge_pr_withdrawn.sh)
  "pr view"*"--json headRefOid"*) echo "${FAKE_HEAD:-$FAKE_DEVELOP}" ;;
  "pr view"*) printf 'OPEN\tfalse\tmain\t%s\tfalse\t%s\n' "${FAKE_HEAD_REF:-develop}" "${FAKE_TITLE:-chore(release): #7 v1.2.0}" ;;
  "pr update-branch"*) printf '%s\n' "$args" > "$FAKE_UPDATE_LOG" ;;
  "api repos/example/repo/commits/"*"/check-runs"*)
    echo '{"check_runs": [{"id": 1, "name": "ci", "status": "completed", "conclusion": "success", "app": {"slug": "github-actions"}, "check_suite": {"id": 1}}]}' ;;
  "api repos/example/repo/actions/runs?head_sha="*) echo '{"workflow_runs": [{"check_suite_id": 1, "event": "push", "path": ".github/workflows/ci.yml"}]}' ;;
  "api repos/example/repo/commits/main "*) echo "$FAKE_MAIN" ;;
  "api repos/example/repo/commits/develop "*)  # FAKE_MOVE_DEVELOP: develop moves on the remote while the train waits
    if [ -n "${FAKE_MOVE_DEVELOP:-}" ]; then
      git --git-dir="$FAKE_REMOTE" update-ref refs/heads/develop "$FAKE_MOVE_DEVELOP"
      echo "$FAKE_MOVE_DEVELOP"
    else
      echo "$FAKE_DEVELOP"
    fi ;;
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
  # #635: after a release, a hotfix whose twin reached develop first, then develop changed its lines again
  stamp() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -am "$2"; }
  git switch -q -c develop-x develop
  echo fixed > a.txt && stamp 2026-01-03T00:00:00Z "fix: #20 stop the loop (#21)"
  git switch -q -c main-x main
  echo fixed > a.txt && stamp 2026-01-04T00:00:00Z "fix: #20 stop the loop (#22)"
  git switch -q develop-x
  printf 'fixed\nand checked\n' > a.txt && stamp 2026-01-05T00:00:00Z "feat: #23 check the loop (#24)"
  git switch -q -c develop-y develop-x
  echo d > d.txt && git add d.txt && stamp 2026-01-06T00:00:00Z "feat: #25 later (#26)"
  git branch release-x "$(git commit-tree "develop-x^{tree}" -p develop-x -p main-x -m "chore: #7 merge main into the release v1.2.0")"
  git branch release-nofix "$(git commit-tree "develop^{tree}" -p develop -p hotfixed -m "chore: #7 merge main into the release v1.2.0")"
  git push -q origin main-x develop-x develop-y release-x release-nofix
  git switch -q main
)
sha() { git -C "$work/clone" rev-parse "$1"; }

run_train() { # run_train <expected exit | dry> <description> <main ref> <behind> [train options]
  # env: DEVELOP_REF (the remote's develop, default develop); HEAD_REF, HEAD_REF_LOCAL and TITLE (the head);
  # MOVE_DEVELOP (develop moves there while the train waits for the head's checks)
  local expected="$1" name="$2" main_ref="$3" behind="$4" rc=0 merged=1 develop_ref="${DEVELOP_REF:-develop}"
  [ "$expected" != dry ] || { expected=0 merged=0; }
  shift 4
  rm -f "$work/merge.log" "$work/update.log"
  # the remote's main is the given ref, as after a release or a hotfix
  git -C "$work/clone" push -q -f origin "$main_ref:refs/heads/main" "$develop_ref:refs/heads/develop"
  (cd "$work/clone" && env PATH="$work/bin:$PATH" FAKE_LOG="$work/merge.log" FAKE_UPDATE_LOG="$work/update.log" \
    MERGE_PR_POLL_SECONDS=0 FAKE_MAIN="$(sha "$main_ref")" FAKE_DEVELOP="$(sha "$develop_ref")" FAKE_BEHIND="$behind" \
    FAKE_HEAD="$(sha "${HEAD_REF_LOCAL:-$develop_ref}")" FAKE_HEAD_REF="${HEAD_REF:-develop}" FAKE_TITLE="${TITLE:-}" \
    FAKE_MOVE_DEVELOP="${MOVE_DEVELOP:+$(sha "${MOVE_DEVELOP:-develop}")}" FAKE_REMOTE="$work/example/repo.git" \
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

# #635: the release branch
DEVELOP_REF=develop-x run_train 1 "develop -> main with a twin develop changed again: refused" main-x 1
says "the refusal names the release branch with the title's issue and version" \
  "scripts/release.py release-branch --issue 7 --version 1.2.0"
DEVELOP_REF=develop-x HEAD_REF=chore/7-release-v1.2.0 HEAD_REF_LOCAL=release-x \
  run_train 0 "the release branch merges with a merge commit, never updated" main-x 0
if grep -q -- "--merge" "$work/merge.log" && grep -q -- "--match-head-commit $(sha release-x)" "$work/merge.log"; then
  pass "the release branch merges at the checked head"
else
  fail "the release branch merges at the checked head"; cat "$work/merge.log"
fi
says "says main adds nothing develop lacks" "main adds nothing develop lacks"
DEVELOP_REF=develop-x HEAD_REF=chore/7-release-v1.2.0 HEAD_REF_LOCAL=release-x TITLE="chore(release): #9 v1.2.0" \
  run_train 1 "a release branch titled for another issue: refused" main-x 0
says "names the title the branch needs" "is titled 'chore(release): #7 v1.2.0'"
DEVELOP_REF=develop-y HEAD_REF=chore/7-release-v1.2.0 HEAD_REF_LOCAL=release-x \
  run_train 1 "a release branch after develop moved: refused" main-x 0
says "says develop moved" "develop moved"
DEVELOP_REF=develop-x HEAD_REF=chore/7-release-v1.2.0 HEAD_REF_LOCAL=release-x MOVE_DEVELOP=develop-y \
  run_train 1 "a release branch whose develop moved while the train waited: a new round refuses it" main-x 0
says "starts a new round when develop moved" "main, develop or head moved while waiting; starting a new round"
says "the new round refuses the stale branch" "develop moved"
HEAD_REF=chore/7-release-v1.2.0 HEAD_REF_LOCAL=release-nofix \
  run_train 1 "a release branch while main holds a hotfix without twin: refused" hotfixed 0
says "names the missing twin" "has no twin 'fix: #6"
HEAD_REF=feat/7-x HEAD_REF_LOCAL=release-x run_train 1 "--release from another head: refused" main-x 0
says "names the two release heads" "--release is only for develop -> main or chore/<R>-release-vX.Y.Z -> main"

[ "$failures" -eq 0 ] || { echo "$failures case(s) failed"; exit 1; }
echo "all cases passed"
