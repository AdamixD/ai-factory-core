#!/usr/bin/env bash
# Test scripts/ci/check_spec_artifacts.py (NFR-08, ADR-0019) on throwaway repositories.
# Usage: bash scripts/tests/test_check_spec_artifacts.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
check="$repo_root/scripts/ci/check_spec_artifacts.py"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# A fresh repository with develop holding docs/, scripts/ and one closed spec directory.
# Prints nothing; leaves the shell in the repository on branch "work".
new_repo() {
    rm -rf "$work/repo"
    git init -q -b develop "$work/repo"
    cd "$work/repo"
    git config user.email test@example.invalid
    git config user.name test
    mkdir -p docs/adr scripts specs/016-old
    echo a > docs/adr/ADR-0001.md
    echo a > scripts/x.sh
    for f in spec.md plan.md tasks.md; do echo a > "specs/016-old/$f"; done
    git add -A
    git commit -q -m "seed"
    git switch -q -c work
}

commit_all() { git add -A && git commit -q -m "change"; }

add_spec() { # add_spec <dir> <files...>
    local dir="$1"
    shift
    mkdir -p "specs/$dir"
    for f in "$@"; do echo a > "specs/$dir/$f"; done
}

# expect <exit code> <name> <text expected in output, or ""> [extra args...]
expect() {
    local want="$1" name="$2" text="$3" got=0
    shift 3
    python3 "$check" --base develop "$@" > "$work/out" 2>&1 || got=$?
    if [ "$got" != "$want" ]; then
        fail "$name: exit $got, want $want: $(cat "$work/out")"
    elif [ -n "$text" ] && ! grep -qF -- "$text" "$work/out"; then
        fail "$name: output lacks '$text': $(cat "$work/out")"
    else
        pass "$name"
    fi
}

new_repo; echo b > scripts/x.sh; commit_all
expect 1 "behaviour change without specs" "scripts/x.sh"

new_repo; echo b > scripts/x.sh; add_spec 030-x spec.md tasks.md; commit_all
expect 1 "incomplete spec directory" "specs/030-x: missing plan.md"

new_repo; echo b > scripts/x.sh; add_spec 030-x spec.md plan.md tasks.md; commit_all
expect 0 "complete spec directory" "full path (specs/030-x)"

new_repo; add_spec 030-x spec.md plan.md tasks.md; commit_all
expect 0 "spec directory without other changes" "full path (specs/030-x)"

new_repo; echo b > scripts/x.sh; add_spec 030-x spec.md plan.md tasks.md; add_spec 031-y spec.md plan.md tasks.md; commit_all
expect 1 "two new spec directories" "more than one new spec directory"

new_repo; echo b > docs/adr/ADR-0001.md; echo c > docs/adr/ADR-0002.md; commit_all
expect 0 "docs only" "lean path"

new_repo; echo b > specs/016-old/spec.md; commit_all
expect 1 "edit of an existing spec directory" "specs/016-old/spec.md"

new_repo; echo b > docs/adr/ADR-0001.md; add_spec 016-old notes.md; add_spec 030-x spec.md plan.md tasks.md; commit_all
expect 1 "new file in an existing spec directory" "spec directory exists on the base"

new_repo; mkdir -p tools; git mv docs/adr/ADR-0001.md tools/ADR-0001.md; commit_all
expect 1 "rename out of docs/" "tools/ADR-0001.md"

new_repo; mkdir -p docs-old; echo a > docs-old/x.md; commit_all
expect 1 "docs-old/ is not docs/" "docs-old/x.md"

new_repo; echo a > specs/README.md; commit_all
expect 1 "file directly in specs/" "not in a spec directory"

new_repo; echo b > scripts/x.sh; commit_all
expect 0 "target main is skipped" "skipped" --target-branch main
expect 0 "sync/ head is skipped" "skipped" --head-branch sync/core-1.2.0
expect 2 "unknown base revision" "" --head no-such-revision

new_repo
expect 0 "no changes" "lean path"

cd "$repo_root"
got=0
python3 "$check" > "$work/out" 2>&1 || got=$?
if [ "$got" = 2 ]; then pass "missing --base"; else fail "missing --base: exit $got, want 2"; fi

if [ "$failures" -ne 0 ]; then
    echo "$failures case(s) failed"
    exit 1
fi
echo "all cases passed"
