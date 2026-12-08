#!/usr/bin/env bash
# Test scripts/update-pr-branch.sh and .gitattributes (ADR-0003) against a throwaway bare remote.
# Usage: bash scripts/tests/test_update_branch.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
update="$repo_root/scripts/update-pr-branch.sh"
check="$repo_root/scripts/ci/check_doc_ids.py"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

REQ=docs/requirements/requirements.md
IDX=docs/adr/README.md

git init -q --bare "$work/remote.git"
git init -q -b develop "$work/clone"
cd "$work/clone"
git config user.email test@example.invalid
git config user.name test
git config core.hooksPath "$repo_root/scripts/hooks"
git remote add origin "$work/remote.git"
# Seed with this repository's real attributes, registers and ADRs.
mkdir -p docs/requirements docs/adr
cp "$repo_root/.gitattributes" .gitattributes
cp "$repo_root/$REQ" "$REQ"
cp "$repo_root/docs/requirements/changes.md" docs/requirements/changes.md  # change requests the register cites
cp "$repo_root"/docs/adr/*.md docs/adr/
echo "seed" > notes.txt
git add -A && git commit -q -m "chore: seed"
git -c core.hooksPath=/dev/null push -q origin develop
seed="$(git rev-parse HEAD)"

req() { echo "| $1 | $2 | Could | F1 | WHEN tested THE SYSTEM SHALL $2 | test | proposed |" >> "$REQ"; }
adr() {
  printf -- '---\nstatus: proposed\n---\n# ADR-%s %s\n' "$1" "$2" > "docs/adr/ADR-$1-$2.md"
  echo "| [ADR-$1](ADR-$1-$2.md) | $2 | proposed | – |" >> "$IDX"  # the index has a "Refined by" column (#354)
}
branch() {  # branch <name> <command...>: commit on a new branch from the seed and push it
  local name="$1"; shift
  git switch -q -C "$name" "$seed"
  "$@"
  git add -A && git commit -q -m "chore: $name"
  git push -q origin "$name"
}
land() {  # simulate a merged pull request: fast-forward develop on the remote
  git -c core.hooksPath=/dev/null push -q origin "$1:develop"
}
remote_sha() { git --git-dir="$work/remote.git" rev-parse "refs/heads/$1"; }
in_remote() { git --git-dir="$work/remote.git" show "refs/heads/$1:$2"; }

mk_alpha() { req NFR-90 alpha; adr 9001 alpha; }
mk_beta() { req NFR-91 beta; adr 9002 beta; }
mk_dup() { req NFR-90 gamma; adr 9001 gamma; }
mk_notes() { echo "from $1" > notes.txt; }
branch feat/1-alpha mk_alpha
branch feat/2-beta mk_beta
branch feat/3-dup mk_dup
branch feat/5-notes-b mk_notes b
git switch -q develop
land feat/1-alpha
land_tip="$(remote_sha develop)"

failures=0
ok() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }
run() {  # run <expected exit> <description> <args...>; stdout of the script in $out
  local want="$1" name="$2" rc=0; shift 2
  out="$("$update" "$@" 2>"$work/err")" || rc=$?
  if [ "$rc" = "$want" ]; then ok "$name (exit $rc)"; else fail "$name: exit $rc, want $want: $(cat "$work/err")"; fi
}

# 1. different IDs: clean, base rows first, pushed as a fast-forward of the head
before="$(remote_sha feat/2-beta)"
run 0 "different IDs update cleanly" origin develop feat/2-beta --expect-base "$land_tip" --expect-head "$before"
after="$(remote_sha feat/2-beta)"
if [ "$out" = "$after" ]; then ok "stdout is the new head"; else fail "stdout $out, remote $after"; fi
if git --git-dir="$work/remote.git" merge-base --is-ancestor "$before" "$after"; then ok "new head descends from the old head"; else fail "not a fast-forward"; fi
if git --git-dir="$work/remote.git" merge-base --is-ancestor "$land_tip" "$after"; then ok "new head contains the base tip"; else fail "base tip missing"; fi
order="$(in_remote feat/2-beta "$REQ" | grep -oE '^\| NFR-9[01] ' | tr -d '| ' | tr '\n' ' ')"
if [ "$order" = "NFR-90 NFR-91 " ]; then ok "register rows in merge order: $order"; else fail "register order: $order"; fi
order="$(in_remote feat/2-beta "$IDX" | grep -oE '^\| \[ADR-900[12]\]' | tr -d '|[] ' | tr '\n' ' ')"
if [ "$order" = "ADR-9001 ADR-9002 " ]; then ok "ADR index rows in merge order: $order"; else fail "index order: $order"; fi
rm -rf "$work/check" && mkdir "$work/check"
git --git-dir="$work/remote.git" archive "$after" | tar -x -C "$work/check"
if python3 "$check" "$work/check" >/dev/null; then ok "check_doc_ids passes on the updated head"; else fail "check_doc_ids failed"; fi

# 2. up to date: nothing pushed
run 0 "up-to-date head is left alone" origin develop feat/2-beta
if [ "$out" = "$after" ] && [ "$(remote_sha feat/2-beta)" = "$after" ]; then ok "nothing pushed"; else fail "head changed"; fi

# 3. duplicate IDs: the update succeeds, the ID check fails
run 0 "duplicate IDs update (union)" origin develop feat/3-dup
rm -rf "$work/check" && mkdir "$work/check"
git --git-dir="$work/remote.git" archive "$(remote_sha feat/3-dup)" | tar -x -C "$work/check"
if report="$(python3 "$check" "$work/check")"; then fail "check_doc_ids passed with duplicates"
else
  if grep -q "duplicate requirement ID NFR-90" <<< "$report"; then ok "check_doc_ids reports duplicate NFR-90"; else fail "no NFR-90 report: $report"; fi
  if grep -q "duplicate ADR number 9001" <<< "$report"; then ok "check_doc_ids reports duplicate ADR 9001"; else fail "no ADR report: $report"; fi
fi

# 4. conflict outside the union files: exit 3, remote head unchanged
git fetch -q origin develop
git switch -q -C feat/4-notes-a FETCH_HEAD
mk_notes a && git commit -q -am "chore: feat/4-notes-a"
land feat/4-notes-a
git switch -q develop
before="$(remote_sha feat/5-notes-b)"
run 3 "conflict in another file stops the update" origin develop feat/5-notes-b
if grep -q "notes.txt" "$work/err"; then ok "conflicting file is named"; else fail "conflict not named: $(cat "$work/err")"; fi
if [ "$(remote_sha feat/5-notes-b)" = "$before" ]; then ok "remote head unchanged after conflict"; else fail "remote head moved"; fi

# 5. refusals
run 1 "expected head mismatch is refused" origin develop feat/2-beta --expect-head "$seed"
run 1 "develop as head is refused" origin main develop
run 64 "missing arguments is a usage error" origin develop

# 6. the caller's checkout is untouched
if [ "$(git branch --show-current)" = "develop" ] && [ -z "$(git status --porcelain)" ]; then ok "caller's branch and working tree untouched"; else fail "caller's checkout changed"; fi
if [ "$(git worktree list | wc -l | tr -d ' ')" = "1" ]; then ok "temporary worktrees removed"; else fail "worktree left behind"; fi

if [ "$failures" -gt 0 ]; then echo "$failures case(s) failed"; exit 1; fi
echo "all cases passed"
