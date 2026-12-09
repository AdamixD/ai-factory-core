#!/usr/bin/env bash
# Test scripts/hooks/pre-push against a throwaway bare remote.
# Usage: bash scripts/tests/test_pre_push.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
hooks_dir="$repo_root/scripts/hooks"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git init -q --bare "$work/remote.git"
git init -q -b develop "$work/clone"
cd "$work/clone"
git config user.email test@example.invalid
git config user.name test
git config core.hooksPath "$hooks_dir"
git remote add origin "$work/remote.git"
git commit -q --allow-empty -m "chore: seed"
git branch main
git switch -q -c feat/1-test
git commit -q --allow-empty -m "feat: change"

failures=0
expect() {  # expect <accept|reject> <description> <git push args...>
  local want="$1" name="$2"; shift 2
  if git push -q origin "$@" 2>/dev/null; then got=accept; else got=reject; fi
  if [ "$got" = "$want" ]; then
    echo "ok   - $name"
  else
    echo "FAIL - $name (expected $want, got $got)"
    failures=$((failures + 1))
  fi
}

# Bootstrap: the remote has neither branch, so creating them passes (docs/runbooks/bootstrap.md).
expect accept "create develop and main on a new remote" develop main
expect reject "push to develop by name (update)" feat/1-test:develop
expect reject "push HEAD:main"                 HEAD:main
expect reject "push refs/heads/develop"        HEAD:refs/heads/develop
expect reject "force push to main"             --force HEAD:main
expect reject "delete develop"                 --delete develop
expect reject "delete main by empty refspec"   :main
expect accept "push a work branch"             feat/1-test
expect accept "push a branch named develop-x"  HEAD:develop-x

# FR-47, ADR-0076: the first push of a work branch checks its issue's type (a fake gh on PATH).
# The fetch URL names a GitHub repository; pushes go to the local bare remote.
git remote set-url origin https://github.com/example/repo.git
git remote set-url --push origin "$work/remote.git"
mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'STUB'
#!/usr/bin/env bash
echo "$*" >> "$GH_LOG"
[ -z "${GH_FAIL:-}" ] || { echo "HTTP 502" >&2; exit 1; }
case "$*" in
  *issues/7*) echo "Task" ;;
  *issues/8*) echo "Bug" ;;
  *) echo "Task" ;;
esac
STUB
chmod +x "$work/bin/gh"
export PATH="$work/bin:$PATH" GH_LOG="$work/gh.log"
: > "$GH_LOG"
git branch fix/7-wrong-type
git branch fix/8-right-type
git branch fix/9-no-github
expect reject "first push of fix/ for a Task issue"   fix/7-wrong-type
expect accept "first push of fix/ for a Bug issue"     fix/8-right-type
git commit -q --allow-empty -m "fix: more"
expect accept "push again: no new remote branch"       HEAD:fix/8-right-type
if grep -c "issues/8" "$GH_LOG" | grep -qx 1; then echo "ok   - an existing remote branch asks GitHub nothing"
else echo "FAIL - an existing remote branch asked GitHub again"; failures=$((failures + 1)); fi
GH_FAIL=1 expect accept "GitHub does not answer: warn and push" fix/9-no-github
expect accept "a branch that is no work branch"        HEAD:scratch
git remote set-url origin "$work/remote.git"

# Control: the same push passes without the hook, so the rejections above come from it.
git config core.hooksPath /dev/null
expect accept "control: push to develop without the hook" feat/1-test:develop

if [ "$failures" -ne 0 ]; then
  echo "pre-push: $failures failing"
  exit 1
fi
echo "pre-push: all cases pass"
