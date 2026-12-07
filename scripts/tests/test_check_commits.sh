#!/usr/bin/env bash
# Test scripts/ci/check_commits.py (NFR-07) on titles and a throwaway repository.
# Usage: bash scripts/tests/test_check_commits.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
check="$repo_root/scripts/ci/check_commits.py"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# expect <exit code> <name> -- args...
expect() {
    local want="$1" name="$2" got=0
    shift 3
    python3 "$check" "$@" > "$work/out" 2>&1 || got=$?
    if [ "$got" = "$want" ]; then pass "$name"; else fail "$name: exit $got, want $want: $(cat "$work/out")"; fi
}

expect 0 "plain subject" -- --title "feat: #12 add router"
expect 0 "scope and breaking mark" -- --title "fix(ci)!: #7 drop the old flag"
expect 0 "revert type" -- --title "revert: #3 undo the router"
expect 1 "missing issue number" -- --title "feat: add router"
expect 1 "issue number not first" -- --title "feat: add router #12"
expect 1 "issue zero" -- --title "feat: #0 add router"
expect 1 "unknown type" -- --title "feature: #12 add router"
expect 1 "branch type is not a commit type" -- --title "hotfix: #12 patch"
expect 1 "missing description" -- --title "feat: #12 "
expect 1 "missing space after colon" -- --title "feat:#12 add router"
expect 1 "upper-case type" -- --title "Feat: #12 add router"
expect 2 "no arguments" --

# Branch names (GR-GIT-003)
expect 0 "work branch" -- --head-branch feat/42-formula-versions
expect 0 "release-prep branch keeps the version's dots" -- --head-branch chore/204-release-v0.2.0
expect 0 "release pull request head" -- --head-branch develop
expect 0 "sync branch sync/<issue>-core-vX.Y.Z (ADR-0064)" -- --head-branch sync/57-core-v0.2.0
expect 1 "the old sync name without an issue" -- --head-branch sync/core-v0.2.0
expect 1 "unknown branch type" -- --head-branch feature/42-formula-versions
expect 1 "padded issue number" -- --head-branch feat/042-formula-versions
expect 1 "upper case and underscore in the slug" -- --head-branch feat/42_Formula-Versions
expect 1 "no issue number" -- --head-branch feat/formula-versions
expect 1 "main is not a head" -- --head-branch main
if grep -q "GR-GIT-003" "$work/out"; then pass "a branch error cites GR-GIT-003"; else fail "a branch error cites GR-GIT-003: $(cat "$work/out")"; fi
expect 1 "valid title, bad branch" -- --title "feat: #12 add router" --head-branch Feat/12-x
expect 1 "a dot outside a version" -- --head-branch feat/42-formula.versions
expect 0 "a version without v keeps its dots" -- --head-branch chore/9-bump-node-26.13.0

git init -q -b develop "$work/repo"
cd "$work/repo"
git config user.email test@example.invalid
git config user.name test
git commit -q --allow-empty -m "seed without convention"
git switch -q -c chore/12-x
git commit -q --allow-empty -m "chore: #12 first step" -m "Co-Authored-By: Agent <agent@example.invalid>"
git commit -q --allow-empty -m "docs: #12 second step"
# A merge commit like the one the merge train's branch update creates.
git switch -q develop && git commit -q --allow-empty -m "chore: #13 parallel change"
git switch -q chore/12-x && git merge -q --no-ff --no-edit develop

expect 0 "range with valid commits, merge commit skipped" -- --range develop~1..chore/12-x
expect 0 "title and range" -- --title "chore: #12 add x" --range develop~1..chore/12-x
expect 1 "range includes a commit without convention" -- --range chore/12-x
git commit -q --allow-empty -m "wip"
expect 1 "range with a bad commit" -- --range develop..chore/12-x
if grep -q "wip" "$work/out"; then pass "error names the bad commit"; else fail "error names the bad commit: $(cat "$work/out")"; fi
expect 2 "unknown revision" -- --range nope..chore/12-x

# The sync pull request from core (spec 199 US5/1, ADR-0064): title, commit and branch as
# factory sync --pr writes them pass unchanged.
git switch -q -c sync/57-core-v0.2.0 develop
git commit -q --allow-empty -m "chore: #57 sync ai-factory-core v0.2.0"
expect 0 "sync pull request title, commit and branch" -- --title "chore: #57 sync ai-factory-core v0.2.0" \
    --range develop..sync/57-core-v0.2.0 --head-branch sync/57-core-v0.2.0
expect 1 "sync title without the issue" -- --title "chore: sync ai-factory-core v0.2.0"

echo
if [ "$failures" -eq 0 ]; then echo "all cases pass"; else echo "$failures case(s) failed"; exit 1; fi
