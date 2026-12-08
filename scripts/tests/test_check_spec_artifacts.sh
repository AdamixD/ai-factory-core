#!/usr/bin/env bash
# Test scripts/ci/check_spec_artifacts.py (NFR-10, ADR-0019, ADR-0027, ADR-0060) on throwaway repositories.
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

# A spec.md whose Sources section is valid.
SPEC_OK='# Spec

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #30 | issue body | scope |
'

add_spec() { # add_spec <dir> <files...>; spec.md gets a valid Sources section
    local dir="$1"
    shift
    mkdir -p "specs/$dir"
    for f in "$@"; do
        if [ "$f" = spec.md ]; then printf '%s' "$SPEC_OK" > "specs/$dir/$f"; else echo a > "specs/$dir/$f"; fi
    done
}

spec_with() { # spec_with <spec.md text>: a complete new spec directory 030-x with that spec
    add_spec 030-x plan.md tasks.md
    printf '%s' "$1" > specs/030-x/spec.md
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

# A non-ASCII name is read as written (core.quotepath=off, #203 E-3, spec 352), whatever the repository's setting.
new_repo; git config core.quotepath true; mkdir -p docs/sources; echo b > "docs/sources/Wymagania – wersja ł.md"; commit_all
expect 0 "non-ASCII name under docs/" "lean path"

new_repo; mkdir -p "narzędzia"; echo b > "narzędzia/zażółć.sh"; commit_all
expect 1 "non-ASCII name outside docs/, named as written" "narzędzia/zażółć.sh"

new_repo; echo b > 'docs/a"b.md'; commit_all
expect 2 "a name git still quotes fails closed" 'quoted path "docs/a\"b.md"'

# The root CHANGELOG.md is lean (NFR-10, ADR-0060); a CHANGELOG.md elsewhere is not.
new_repo; echo '# Changelog' > CHANGELOG.md; commit_all
expect 0 "root CHANGELOG.md only" "lean path"

new_repo; echo '# Changelog' > CHANGELOG.md; echo b > docs/adr/ADR-0001.md; commit_all
expect 0 "root CHANGELOG.md and docs/" "lean path"

new_repo; echo '# Changelog' > CHANGELOG.md; echo b > scripts/x.sh; commit_all
expect 1 "root CHANGELOG.md and code without a spec" "scripts/x.sh"

new_repo; mkdir -p stacks/x; echo '# Changelog' > stacks/x/CHANGELOG.md; commit_all
expect 1 "CHANGELOG.md below the root is not lean" "stacks/x/CHANGELOG.md"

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
expect 1 "sync/ head is checked (issue #96)" "need a new spec directory" --head-branch sync/12-core-v1.2.0
expect 2 "unknown base revision" "" --head no-such-revision

# Sync pull request from core (ADR-0064): exempt only on sync/<issue>-core-vX.Y.Z with the
# lock's tag and changes limited to the manifest's files, the manifest, the lock and Spec Kit.
sync_commit() { # sync_commit <lock tag> [extra paths...]: a sync commit changing scripts/x.sh
    local tag="$1"
    shift
    mkdir -p .factory .specify/scripts
    printf '{"schema": 1, "core": {"tag": "%s", "commit": "%s"}, "files": {"scripts/x.sh": "%s"}}\n' \
        "$tag" "$(printf '0%.0s' {1..40})" "$(printf 'a%.0s' {1..64})" > .factory/manifest.json
    printf '{"schema": 1, "core": {"repository": "o/ai-factory-core", "tag": "%s", "commit": "%s"}}\n' \
        "$tag" "$(printf '0%.0s' {1..40})" > .factory/factory.lock
    echo b > scripts/x.sh
    echo b > .specify/scripts/a.sh
    for f in "$@"; do mkdir -p "$(dirname "$f")"; echo b > "$f"; done
    commit_all
}

new_repo; sync_commit v0.2.0
expect 0 "exempt sync pull request is skipped" "skipped (sync pull request from core, ADR-0064)" --head-branch sync/57-core-v0.2.0
expect 1 "same change on another sync/ head is checked" "need a new spec directory" --head-branch sync/57-x
expect 1 "same change on a feat/ head is checked" "need a new spec directory" --head-branch feat/57-core-v0.2.0
expect 0 "sync pull request into main is skipped for the target" "skipped (target main)" --target-branch main --head-branch sync/57-core-v0.2.0

# R2-5: product CI copies the merge base's helper next to the check (and the head's process_rules.py,
# ADR-0065); without a helper nothing is exempt
mkdir -p "$work/alone" && cp "$check" "$(dirname "$check")/process_rules.py" "$work/alone/"
got=0
python3 "$work/alone/check_spec_artifacts.py" --base develop --head-branch sync/57-core-v0.2.0 > "$work/out" 2>&1 || got=$?
if [ "$got" = 1 ] && grep -qF "need a new spec directory" "$work/out"; then pass "copy without a helper exempts nothing"
else fail "copy without a helper exempts nothing: exit $got: $(cat "$work/out")"; fi

new_repo; sync_commit v0.2.0 src/app.py
expect 1 "sync pull request with an extra file is checked" "src/app.py" --head-branch sync/57-core-v0.2.0

new_repo; sync_commit v0.3.0
expect 1 "sync pull request whose lock names another tag is checked" "need a new spec directory" --head-branch sync/57-core-v0.2.0

new_repo
expect 0 "no changes" "lean path"

# Sources section (ADR-0027)
new_repo; spec_with '# Spec

## Assumptions

- none
'; commit_all
expect 1 "spec without a Sources section" "specs/030-x/spec.md: no '## Sources' section"

new_repo; spec_with '# Spec

## Sources *(mandatory)*

<!-- list sources -->

| Source | Reference | Used for |
|---|---|---|
| [SRC-NN@vN, #N, FR-NN, ADR-NNNN or URL] | [section, version, SHA or date] | [what this spec takes from it] |
'; commit_all
expect 1 "Sources still the placeholder" "empty or still the template placeholder"

new_repo; spec_with '# Spec

## Sources

<!--
| #1 | x | y |
-->

## Notes
'; commit_all
expect 1 "Sources with only a comment" "empty or still the template placeholder"

new_repo; spec_with '# Spec

## Sources

None – 
'; commit_all
expect 1 "None without a reason" "empty or still the template placeholder"

new_repo; spec_with '# Spec

## Sources

None – the feature only renames a script; the issue is the whole input.
'; commit_all
expect 0 "None with a reason" "full path (specs/030-x)"

new_repo; spec_with '# Spec

## Sources

| Source | Reference | Used for |
|---|---|---|
| SRC-01@v2 | §3 | units |

## Appendix
'; commit_all
expect 0 "Sources row followed by another section" "full path (specs/030-x)"

new_repo; echo b > docs/adr/ADR-0001.md; commit_all
expect 0 "old spec without Sources is not checked" "lean path"

cd "$repo_root"
got=0
python3 "$check" > "$work/out" 2>&1 || got=$?
if [ "$got" = 2 ]; then pass "missing --base"; else fail "missing --base: exit $got, want 2"; fi

if [ "$failures" -ne 0 ]; then
    echo "$failures case(s) failed"
    exit 1
fi
echo "all cases passed"
