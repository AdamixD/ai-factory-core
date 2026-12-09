#!/usr/bin/env bash
# Test scripts/ci/check_commits.py (NFR-13) on titles and a throwaway repository.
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
expect 0 "breaking mark" -- --title "fix!: #7 drop the old flag"
expect 0 "revert type without the branch" -- --title "revert: #3 undo the router"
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

# Title types tied to the head branch (GR-GIT-001, spec 380 FR-001, FR-003)
pair() { expect "$1" "$2 on $3" -- --title "$2: #12 change the thing" --head-branch "$3"; }
for t in feat fix; do pair 0 "$t" feat/12-x; done
for t in fix ci test build; do pair 0 "$t" fix/12-x; done
for t in chore ci test build; do pair 0 "$t" chore/12-x; done
pair 0 docs docs/12-x
pair 0 refactor refactor/12-x
pair 0 fix hotfix/12-x
pair 0 chore sync/12-core-v0.2.0
pair 0 chore spike/12-x
pair 1 docs feat/12-x
if grep -q "GR-GIT-001" "$work/out" && grep -q "feat/ branch: use feat, fix" "$work/out"; then
    pass "a pairing error cites GR-GIT-001 and names the allowed types"
else fail "a pairing error cites GR-GIT-001 and names the allowed types: $(cat "$work/out")"; fi
pair 1 feat fix/12-x
pair 1 docs chore/12-x
pair 1 feat docs/12-x
pair 1 perf refactor/12-x
pair 1 chore hotfix/12-x
pair 1 feat sync/12-core-v0.2.0
pair 1 feat spike/12-x
pair 1 style feat/12-x
expect 1 "feat on head develop" -- --title "feat: #409 v0.3.4" --head-branch develop
expect 0 "a breaking title on its branch" -- --title "feat!: #12 drop the old flag" --head-branch feat/12-x
expect 1 "invalid branch: one GR-GIT-003 error, no pairing error" -- --title "docs: #12 x" --head-branch Feat/12-x
if grep -q "GR-GIT-001" "$work/out"; then fail "no pairing error for an invalid branch: $(cat "$work/out")"; else pass "no pairing error for an invalid branch"; fi
expect 0 "without the branch only the syntax and the scope" -- --title "style: #12 format the code"

# The one scope: chore(release) on a release head, which requires it (spec 380 FR-002)
expect 1 "an area scope" -- --title "fix(fastapi): #403 accept a refusal" --head-branch fix/403-gate3-invariant-refusal
expect 0 "release prep" -- --title "chore(release): #409 v0.3.4" --head-branch chore/409-release-v0.3.4
expect 0 "release pull request" -- --title "chore(release): #409 v0.3.4" --head-branch develop
expect 1 "release prep without its scope" -- --title "chore: #409 v0.3.4" --head-branch chore/409-release-v0.3.4
expect 1 "release pull request without its scope" -- --title "chore: #409 v0.3.4" --head-branch develop
expect 1 "release scope off a release head" -- --title "chore(release): #30 cache uv" --head-branch chore/30-ci-cache
expect 0 "release scope without the branch" -- --title "chore(release): #409 v0.3.4"
expect 1 "an area scope without the branch" -- --title "fix(ci)!: #7 drop the old flag"
expect 1 "release scope on another type" -- --title "feat(release): #409 v0.3.4"

# A long description warns without failing (spec 380 FR-005)
d70="$(printf 'a%.0s' $(seq 70))"
expect 0 "a description of 70 characters" -- --title "feat: #12 $d70" --head-branch feat/12-x
if grep -q "::warning::" "$work/out"; then fail "no warning at 70: $(cat "$work/out")"; else pass "no warning at 70"; fi
expect 0 "a description of 71 characters" -- --title "feat: #12 ${d70}b" --head-branch feat/12-x
if [ "$(grep -c "::warning::.*71 characters.*70" "$work/out")" = 1 ]; then pass "one warning with the length and the limit"
else fail "one warning with the length and the limit: $(cat "$work/out")"; fi
expect 0 "70 characters with multibyte letters" -- --title "docs: #12 $(printf 'ż%.0s' $(seq 70))" --head-branch docs/12-x
if grep -q "::warning::" "$work/out"; then fail "characters, not bytes: $(cat "$work/out")"; else pass "characters, not bytes"; fi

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
