#!/usr/bin/env bash
# Test the ai-factory extension's create-feature-branch.sh (ADR-0004) in a throwaway repository.
# A stub gh first on PATH records the claim (ADR-0109) and keeps the test from ever reaching GitHub.
# Usage: bash scripts/tests/test_create_feature_branch.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
script="$repo_root/speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# The stub gh: logs its arguments to $GH_LOG; exits $GH_STUB_EXIT (default 0) after printing $GH_STUB_ERROR.
mkdir -p "$work/bin"
cat > "$work/bin/gh" <<'STUB'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$GH_LOG"
if [ "${GH_STUB_EXIT:-0}" -ne 0 ]; then printf '%s\n' "${GH_STUB_ERROR:-}" >&2; exit "$GH_STUB_EXIT"; fi
echo "https://github.com/demo/app/issues/${3:-0}"
STUB
chmod +x "$work/bin/gh"
export PATH="$work/bin:$PATH"
export GH_LOG="$work/gh.log"
: > "$GH_LOG"
# expect_claims <name> <expected gh lines, newline-separated, empty for none>: the calls since the last check
expect_claims() {
    local name="$1" want="$2" got
    got="$(cat "$GH_LOG")"
    : > "$GH_LOG"
    [ "$got" = "$want" ] || { fail "$name: gh calls: '$got', want '$want'"; return; }
    pass "$name"
}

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
    '{"BRANCH_NAME":"chore/12-spec-kit-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-spec-kit-branch-template","BASE":"develop","DRY_RUN":true,"CLAIMED":false}' \
    develop develop -- --dry-run --type chore --issue '#12' --short-name "Spec Kit: Branch  Template!"
expect_claims "dry run claims nothing" ""
if git show-ref --verify --quiet refs/heads/chore/12-spec-kit-branch-template; then
    fail "dry run created a branch"
else
    pass "dry run created no branch"
fi

git switch -q other
expect_ok "feat branch is created from develop, not the current branch" \
    '{"BRANCH_NAME":"feat/12-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-branch-template","BASE":"develop","DRY_RUN":false,"CLAIMED":true}' \
    feat/12-branch-template develop -- --type feat --issue 12 --short-name branch-template
expect_claims "the new branch claims its issue (ADR-0109)" "issue edit 12 --add-assignee @me"

git switch -q develop
expect_ok "hotfix branches from main" \
    '{"BRANCH_NAME":"hotfix/1234-fix-login","FEATURE_NUM":"1234","SPECIFY_FEATURE_DIRECTORY":"specs/1234-fix-login","BASE":"main","DRY_RUN":false,"CLAIMED":true}' \
    hotfix/1234-fix-login main -- --type hotfix --issue 1234 --short-name fix-login
expect_claims "a hotfix claims too" "issue edit 1234 --add-assignee @me"

git switch -q develop
expect_ok "explicit --base wins" \
    '{"BRANCH_NAME":"docs/7-readme","FEATURE_NUM":"007","SPECIFY_FEATURE_DIRECTORY":"specs/007-readme","BASE":"other","DRY_RUN":false,"CLAIMED":true}' \
    docs/7-readme other -- --type docs --issue 7 --short-name readme --base other
expect_claims "a lean docs branch claims too" "issue edit 7 --add-assignee @me"

# A failed claim keeps the branch, warns with the reason and the command, and exits 0 (spec 593 FR-004).
git switch -q develop
rc=0
out=$(GH_STUB_EXIT=1 GH_STUB_ERROR="HTTP 404: Not Found" "$script" --json --type fix --issue 21 --short-name refused 2>"$work/err") || rc=$?
err="$(cat "$work/err")"
if [ "$rc" -ne 0 ]; then fail "refused claim: exit $rc: $err"
elif [ "$out" != '{"BRANCH_NAME":"fix/21-refused","FEATURE_NUM":"021","SPECIFY_FEATURE_DIRECTORY":"specs/021-refused","BASE":"develop","DRY_RUN":false,"CLAIMED":false}' ]; then fail "refused claim: output $out"
elif [ "$(git branch --show-current)" != fix/21-refused ]; then fail "refused claim: on $(git branch --show-current)"
elif [ "$err" != "Warning: branch fix/21-refused is created, but issue #21 is not claimed: HTTP 404: Not Found. Claim it with: gh issue edit 21 --add-assignee @me" ]; then fail "refused claim: warning $err"
else pass "a refused claim keeps the branch and warns"
fi
expect_claims "the refused claim was tried once" "issue edit 21 --add-assignee @me"

# Without gh on PATH: the same, with the reason "gh is not installed".
nogh="$work/nogh"
mkdir -p "$nogh"
for tool in bash git sed tr cat; do ln -s "$(command -v "$tool")" "$nogh/$tool"; done
git switch -q develop
rc=0
out=$(PATH="$nogh" "$script" --type fix --issue 22 --short-name no-gh 2>"$work/err") || rc=$?
err="$(cat "$work/err")"
case "$out" in *"CLAIMED: no"*) ok_text=1 ;; *) ok_text=0 ;; esac
if [ "$rc" -ne 0 ] || [ "$ok_text" -ne 1 ] || [ "$(git branch --show-current)" != fix/22-no-gh ]; then fail "no gh: exit $rc, output $out"
elif [ "$err" != "Warning: branch fix/22-no-gh is created, but issue #22 is not claimed: gh is not installed. Claim it with: gh issue edit 22 --add-assignee @me" ]; then fail "no gh: warning $err"
else pass "without gh the branch is created and the claim is named"
fi
expect_claims "no gh, no call" ""

# The text output names the claim.
git switch -q develop
out=$("$script" --type refactor --issue 23 --short-name text 2>&1)
case "$out" in *"CLAIMED: @me"*) pass "the text output names the claim" ;; *) fail "text output: $out" ;; esac
expect_claims "the text run claims" "issue edit 23 --add-assignee @me"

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
expect_claims "a refusal claims nothing" ""

if [ "$failures" -gt 0 ]; then
    echo "$failures case(s) failed"
    exit 1
fi
echo "all cases passed"
