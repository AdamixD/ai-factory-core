#!/usr/bin/env bash
# Test scripts/update-pr-branch.sh and .gitattributes (ADR-0003, the register driver of #360)
# against a throwaway bare remote.
# Usage: bash scripts/tests/test_update_branch.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
update="$repo_root/scripts/update-pr-branch.sh"
check="$repo_root/scripts/ci/check_doc_ids.py"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

REQ=docs/requirements/requirements.md
IDX=docs/adr/README.md
MAP=docs/roadmap.md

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
cp "$repo_root/$MAP" "$MAP"
python3 - "$MAP" <<'PY'  # the test's own roadmap rows (T-98x, T-99x), so they never collide with real items
import sys
lines = open(sys.argv[1], encoding="utf-8").read().split("\n")
end = next(i for i in range(lines.index("## Now") + 3, len(lines)) if not lines[i].startswith("|"))
lines[end:end] = [f"| T-98{n} | test item {n} | – | – | planned | – | – |" for n in range(3)]
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(lines))
PY
mkdir -p scripts && cp "$repo_root/scripts/merge_registers.py" scripts/  # for the hand merge (case 7)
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
cell() {  # cell <file> <id> <column> <value>: set one cell of the row whose first cell is <id>
  python3 - "$@" <<'PY'
import re, sys
path, key, column, value = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
lines = open(path, encoding="utf-8").read().split("\n")
for i, line in enumerate(lines):
    parts = re.split(r"(?<!\\)\|", line)
    if line.startswith("|") and re.sub(r"^\[([^\]]+)\].*$", r"\1", parts[1].strip()) == key:
        parts[column] = f" {value} "
        lines[i] = "|".join(parts)
        break
else:
    sys.exit(f"cell: no row {key} in {path}")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}
item() {  # item <id> <text>: append a planned row to the Now table of the roadmap
  python3 - "$MAP" "$1" "$2" <<'PY'
import sys
path, key, text = sys.argv[1:]
lines = open(path, encoding="utf-8").read().split("\n")
start = lines.index("## Now")
end = next(i for i in range(start + 3, len(lines)) if not lines[i].startswith("|"))
lines.insert(end, f"| {key} | {text} | – | – | planned | – | – |")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY
}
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
run 0 "duplicate IDs update (both rows kept)" origin develop feat/3-dup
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
if grep -q "error: merge conflict: other files: notes.txt; merge develop into feat/5-notes-b by hand in a clone with the register driver" "$work/err" \
  && ! grep -q "register rows" "$work/err"; then ok "an ordinary file is named under other files, with the hand-merge path"
else fail "conflict line: $(grep error: "$work/err")"; fi
if [ "$(remote_sha feat/5-notes-b)" = "$before" ]; then ok "remote head unchanged after conflict"; else fail "remote head moved"; fi

# 5. a row changed on the base next to rows appended on the head (#349, #357, #358):
#    clean, one version of each row, the base's change kept
git fetch -q origin develop
seed="$(git rev-parse FETCH_HEAD)"  # the next branches start from the current develop
first_adr="$(grep -oE '^\| \[ADR-[0-9]{4}\]' "$IDX" | head -1 | tr -d '|[] ')"
mk_status() { cell "$IDX" "$first_adr" 3 superseded; cell "$MAP" T-980 7 "status changed on the base"; item T-990 "base item"; }
mk_append() { adr 9005 epsilon; cell "$MAP" T-981 7 "notes changed on the head"; item T-991 "head item"; }
branch feat/6-status mk_status
branch feat/7-append mk_append
land feat/6-status
run 0 "changed rows next to appended rows update cleanly" origin develop feat/7-append
index="$(in_remote feat/7-append "$IDX")"
if [ "$(grep -c "^| \[$first_adr\]" <<< "$index")" = 1 ] && grep -q "^| \[$first_adr\].*| superseded |" <<< "$index"; then
  ok "one $first_adr index row, with the base's status"; else fail "stale or doubled $first_adr row: $(grep "$first_adr\]" <<< "$index")"; fi
roadmap="$(in_remote feat/7-append "$MAP")"
order="$(grep -oE '^\| T-99[01] ' <<< "$roadmap" | tr -d '| ' | tr '\n' ' ')"
if [ "$order" = "T-990 T-991 " ]; then ok "roadmap rows of both sides, base first: $order"; else fail "roadmap order: $order"; fi
if grep -q "status changed on the base" <<< "$roadmap" && grep -q "notes changed on the head" <<< "$roadmap"; then
  ok "roadmap changes of both sides kept"; else fail "a roadmap change is missing"; fi

# 6. the same cell changed differently on both sides: exit 3 naming the ID, nothing pushed
git fetch -q origin develop
seed="$(git rev-parse FETCH_HEAD)"
mk_state_a() { cell "$MAP" T-982 5 dropped; }
mk_state_b() { cell "$MAP" T-982 5 ready; }
branch feat/8-state-a mk_state_a
branch feat/9-state-b mk_state_b
land feat/8-state-a
before="$(remote_sha feat/9-state-b)"
run 3 "same cell changed on both sides stops the update" origin develop feat/9-state-b
if grep -q "conflict on T-982" "$work/err" && grep -q "$MAP" "$work/err"; then ok "conflict names the file and T-982"; else fail "T-982 not named: $(cat "$work/err")"; fi
if grep -q "error: merge conflict: register rows the driver cannot merge: $MAP (T-982: both sides changed State);" "$work/err" \
  && ! grep -q "other files" "$work/err" && grep -q "Kind: technical – base merge" "$work/err"; then ok "a register row is named under register rows, with its ID"
else fail "conflict line: $(grep error: "$work/err")"; fi
if [ "$(remote_sha feat/9-state-b)" = "$before" ]; then ok "remote head unchanged after the row conflict"; else fail "remote head moved"; fi

# 7. a merge by hand in a clone with the setup line of AGENTS.md (from a subdirectory)
git config merge.register.driver 'python3 scripts/merge_registers.py %O %A %B %P'
git fetch -q origin
git switch -q -C feat/7-append origin/feat/7-append^2  # the head before the train updated it
mkdir -p docs/sub && rc=0
(cd docs/sub && git merge -q --no-edit origin/feat/7-append^1 >/dev/null 2>"$work/err") || rc=$?
# The same rows as the train's result; the order is the branch's (it is the first parent here).
if [ "$rc" = 0 ] && [ "$(git show HEAD:"$MAP" | sort)" = "$(sort <<< "$roadmap")" ]; then
  ok "hand merge with the setup line merges the roadmap by ID"
else fail "hand merge: exit $rc, $(cat "$work/err") $(diff <(git show HEAD:"$MAP" | sort) <(sort <<< "$roadmap"))"; git merge --abort 2>/dev/null || true; fi
git config --unset merge.register.driver
git switch -q develop

# 7b. both sides add an ID to the same "Refined by" list (#680, #685; spec 693, ADR-0120): clean, the union
git fetch -q origin develop
seed="$(git rev-parse FETCH_HEAD)"
git switch -q --detach "$seed"
refined_adr="$(python3 - "$IDX" "[$first_adr]" <<'PY2'
import re, sys
for line in open(sys.argv[1], encoding="utf-8"):
    parts = line.split("|")
    if line.startswith("| [ADR-") and len(parts) > 5 and parts[4].strip() == "–" and sys.argv[2] not in line:
        print(re.match(r"\[(ADR-\d+)\]", parts[1].strip()).group(1)); break
PY2
)"
git switch -q develop
refining() {  # refining <number>: an ADR that refines $refined_adr, and its ID in that ADR's "Refined by"
  adr "$1" "refines-$1"
  printf -- '---\nstatus: proposed\nrefines: %s\n---\n# ADR-%s refines-%s\n' "$refined_adr" "$1" "$1" > "docs/adr/ADR-$1-refines-$1.md"
  cell "$IDX" "$refined_adr" 4 "ADR-$1"
}
mk_refine_a() { refining 9010; }
mk_refine_b() { refining 9011; }
branch feat/10-refine-a mk_refine_a
branch feat/11-refine-b mk_refine_b
land feat/10-refine-a
run 0 "both sides adding to one Refined by list update cleanly" origin develop feat/11-refine-b
row="$(in_remote feat/11-refine-b "$IDX" | grep "^| \[$refined_adr\]")"
if grep -q "| ADR-9010, ADR-9011 |\$" <<< "$row"; then ok "$refined_adr is refined by both, in order"; else fail "Refined by of $refined_adr: $row"; fi
rm -rf "$work/check" && mkdir "$work/check"
git --git-dir="$work/remote.git" archive "$(remote_sha feat/11-refine-b)" | tar -x -C "$work/check"
# Case 5 left a status for check_doc_ids to report on develop; only the rows of this case must be clean.
report="$(python3 "$check" "$work/check" 2>&1 || true)"
if ! grep -E "$refined_adr|ADR-901[01]" <<< "$report"; then ok "check_doc_ids reports nothing on $refined_adr and its two refining ADRs"
else fail "check_doc_ids on the refined head: $(grep -E "$refined_adr|ADR-901[01]" <<< "$report")"; fi
git switch -q develop

# 7c. the prediction (--dry-run, spec 693 FR-004): the update's own merge, no push, nothing changed
snapshot() {  # the remote's refs, the clone's refs, branch, status and worktrees
  git --git-dir="$work/remote.git" for-each-ref
  git for-each-ref; git branch --show-current; git status --porcelain; git worktree list --porcelain
}
predict() {  # predict <expected exit> <description> <head>: run the prediction and check nothing changed
  local before
  # a stale tracking ref of the base and none of the head: a fetch must not refresh or create them (R1-1)
  git update-ref refs/remotes/origin/develop "$(git rev-parse refs/remotes/origin/develop~1)"
  git update-ref -d "refs/remotes/origin/$3" 2>/dev/null || true
  before="$(snapshot)"
  run "$1" "$2" origin develop "$3" --dry-run
  if [ "$(snapshot)" = "$before" ]; then ok "nothing changed after: $2"; else fail "refs or checkout changed after: $2"; fi
}
predict 0 "prediction on an up-to-date head" feat/11-refine-b
if [ "$out" = "up-to-date $(remote_sha feat/11-refine-b)" ]; then ok "prediction says up-to-date"; else fail "prediction stdout: $out"; fi
git fetch -q origin develop
seed="$(git rev-parse FETCH_HEAD~1)"  # a branch one commit behind develop
mk_gamma() { req NFR-92 gamma; adr 9012 gamma; item T-992 "gamma item"; }
branch feat/12-gamma mk_gamma
git switch -q develop
predict 0 "prediction of a clean update with register rows" feat/12-gamma
if [ "$out" = clean ]; then ok "prediction says clean"; else fail "prediction stdout: $out"; fi
predict 3 "prediction of a register row conflict" feat/9-state-b
if [ "$out" = conflict ] && grep -q "register rows the driver cannot merge: $MAP (T-982: both sides changed State)" "$work/err"; then
  ok "prediction names the register row"; else fail "prediction: $out $(grep error: "$work/err")"; fi
predict 3 "prediction of a conflict in another file" feat/5-notes-b
if [ "$out" = conflict ] && grep -q "other files: notes.txt" "$work/err"; then ok "prediction names the other file"
else fail "prediction: $out $(grep error: "$work/err")"; fi
if ! grep -q "pushing" "$work/err"; then ok "a prediction never pushes"; else fail "prediction pushed: $(cat "$work/err")"; fi

run 1 "expected head mismatch is refused" origin develop feat/2-beta --expect-head "$seed"
run 1 "develop as head is refused" origin main develop
run 64 "missing arguments is a usage error" origin develop

# 9. the caller's checkout is untouched
if [ "$(git branch --show-current)" = "develop" ] && [ -z "$(git status --porcelain)" ]; then ok "caller's branch and working tree untouched"; else fail "caller's checkout changed"; fi
if [ "$(git worktree list | wc -l | tr -d ' ')" = "1" ]; then ok "temporary worktrees removed"; else fail "worktree left behind"; fi

if [ "$failures" -gt 0 ]; then echo "$failures case(s) failed"; exit 1; fi
echo "all cases passed"
