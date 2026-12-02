#!/usr/bin/env bash
# Test the ai-factory extension's create-feature-branch.sh (ADR-0004) in a throwaway repository.
# Usage: bash scripts/tests/test_create_feature_branch.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
script="$repo_root/speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

git init -q -b develop "$work/repo"
cd "$work/repo"
git config user.email test@example.invalid
git config user.name test
mkdir -p specs/004-parallel-doc-appends
echo seed > specs/004-parallel-doc-appends/spec.md
git add -A && git commit -q -m "chore: seed"
git branch main
git switch -q -c other && git commit -q --allow-empty -m "chore: other" && git switch -q develop

# expect_ok <name> <expected JSON> <expected current branch> <expected base> -- args...
expect_ok() {
    local name="$1" want_json="$2" want_branch="$3" want_base="$4"
    shift 5
    local out
    if ! out=$("$script" --json "$@" 2>&1); then
        fail "$name: exit non-zero: $out"; return
    fi
    [ "$out" = "$want_json" ] || { fail "$name: output $out"; return; }
    [ "$(git branch --show-current)" = "$want_branch" ] || { fail "$name: on $(git branch --show-current)"; return; }
    [ "$(git rev-parse HEAD)" = "$(git rev-parse "$want_base")" ] || { fail "$name: not based on $want_base"; return; }
    pass "$name"
}

# expect_refused <name> <exit code> <message part> -- args...
expect_refused() {
    local name="$1" want_rc="$2" want_msg="$3" rc=0 out before
    shift 4
    before="$(git branch --show-current)"
    out=$("$script" --json "$@" 2>&1) || rc=$?
    if [ "$rc" -ne "$want_rc" ]; then fail "$name: exit $rc, want $want_rc: $out"; return; fi
    case "$out" in *"$want_msg"*) ;; *) fail "$name: message: $out"; return ;; esac
    [ "$(git branch --show-current)" = "$before" ] || { fail "$name: switched branch"; return; }
    pass "$name"
}

expect_ok "dry run computes names without creating the branch" \
    '{"BRANCH_NAME":"chore/12-spec-kit-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-spec-kit-branch-template","BASE":"develop","DRY_RUN":true}' \
    develop develop -- --dry-run --type chore --issue '#12' --short-name "Spec Kit: Branch  Template!"
if git show-ref --verify --quiet refs/heads/chore/12-spec-kit-branch-template; then
    fail "dry run created a branch"
else
    pass "dry run created no branch"
fi

git switch -q other
expect_ok "feat branch is created from develop, not the current branch" \
    '{"BRANCH_NAME":"feat/12-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-branch-template","BASE":"develop","DRY_RUN":false}' \
    feat/12-branch-template develop -- --type feat --issue 12 --short-name branch-template

git switch -q develop
expect_ok "hotfix branches from main" \
    '{"BRANCH_NAME":"hotfix/1234-fix-login","FEATURE_NUM":"1234","SPECIFY_FEATURE_DIRECTORY":"specs/1234-fix-login","BASE":"main","DRY_RUN":false}' \
    hotfix/1234-fix-login main -- --type hotfix --issue 1234 --short-name fix-login

git switch -q develop
expect_ok "explicit --base wins" \
    '{"BRANCH_NAME":"docs/7-readme","FEATURE_NUM":"007","SPECIFY_FEATURE_DIRECTORY":"specs/007-readme","BASE":"other","DRY_RUN":false}' \
    docs/7-readme other -- --type docs --issue 7 --short-name readme --base other

git switch -q develop
expect_refused "unknown type" 1 "is not one of" -- --type feature --issue 13 --short-name x
expect_refused "sync is not a type (issue #96)" 1 "is not one of" -- --type sync --issue 13 --short-name core-1-0-0
expect_refused "issue zero" 1 "positive GitHub issue number" -- --type fix --issue 0 --short-name x
expect_refused "non-numeric issue" 1 "positive GitHub issue number" -- --type fix --issue abc --short-name x
expect_refused "short name empty after cleaning" 1 "empty after cleaning" -- --type fix --issue 13 --short-name '!!!'
expect_refused "spec directory for the issue exists" 1 "specs/004-parallel-doc-appends" -- --type chore --issue 4 --short-name other-name
expect_refused "branch exists" 1 "already exists" -- --type feat --issue 12 --short-name branch-template
expect_refused "base missing" 1 "does not exist locally" -- --type fix --issue 13 --short-name x --base release
expect_refused "missing argument" 2 "Usage" -- --type fix --issue 13
expect_refused "unknown argument" 2 "unknown argument" -- --type fix --issue 13 --short-name x --number 5

if [ "$failures" -gt 0 ]; then
    echo "$failures case(s) failed"
    exit 1
fi
echo "all cases passed"
