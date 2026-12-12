#!/usr/bin/env bash
# Update a pull request branch with the tip of its base, locally (ADR-0003).
#
#   scripts/update-pr-branch.sh <remote> <base> <head> [--expect-base SHA] [--expect-head SHA] [--dry-run]
#
# SHA values are full 40-character commit IDs. --dry-run predicts the update (spec 693): the same
# merge, then no push; nothing is pushed and no ref, branch or worktree is left behind.
#
# GitHub's server-side update (gh pr update-branch, "Update branch") ignores
# .gitattributes merge drivers, so the register driver (merge=register: table rows
# merged by ID, scripts/merge_registers.py, core #360) only works when the merge is done
# by local git. The head is merged INTO the base tip in a temporary worktree (base =
# first parent, so the base's new rows come first) with the driver passed by -c (no
# change to the clone's config), and the result, a descendant of the head, is pushed
# without force. A conflict names the register rows the driver cannot merge (merge=register files,
# with the driver's IDs) apart from the other files, and the way to merge by hand.
#
# Contract: specs/004-parallel-doc-appends/contracts/update-pr-branch-cli.md and
# specs/693-train-register-lists/contracts/update-pr-branch-cli.md
# stdout: the resulting head SHA; with --dry-run `up-to-date <SHA>`, `clean` or `conflict`.
# Exit codes: 0 updated, up to date or (--dry-run) clean, 1 refused (SHA mismatch, protected
# head), 3 conflict or push rejected, 64 usage.
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
log() { echo "update-pr-branch: $*" >&2; }
die() { local code="$1"; shift; echo "update-pr-branch: error: $*" >&2; exit "$code"; }
usage() { sed -n '2,22p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 64; }

remote="" base="" head="" expect_base="" expect_head="" dry_run=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) dry_run=1 ;;
    --expect-base) shift; expect_base="${1:-}"; [ -n "$expect_base" ] || usage ;;
    --expect-head) shift; expect_head="${1:-}"; [ -n "$expect_head" ] || usage ;;
    -h|--help) usage ;;
    -*) echo "update-pr-branch: unknown option $1" >&2; usage ;;
    *)
      if [ -z "$remote" ]; then remote="$1"
      elif [ -z "$base" ]; then base="$1"
      elif [ -z "$head" ]; then head="$1"
      else usage
      fi ;;
  esac
  shift
done
[ -n "$head" ] || usage
case "$head" in
  main|develop) die 1 "refusing to update $head (ADR-0002: no pushes to main or develop)" ;;
esac

git fetch --quiet --no-write-fetch-head --refmap= "$remote" "+refs/heads/$base:refs/update-pr-branch/base" \
  "+refs/heads/$head:refs/update-pr-branch/head" || die 3 "cannot fetch $base and $head from $remote"
base_sha="$(git rev-parse refs/update-pr-branch/base)"
head_sha="$(git rev-parse refs/update-pr-branch/head)"
cleanup_refs() { git update-ref -d refs/update-pr-branch/base 2>/dev/null || true
                 git update-ref -d refs/update-pr-branch/head 2>/dev/null || true; }
trap cleanup_refs EXIT

if [ -n "$expect_base" ] && [ "$base_sha" != "$expect_base" ]; then
  die 1 "$base is at ${base_sha:0:7}, expected ${expect_base:0:7}"
fi
if [ -n "$expect_head" ] && [ "$head_sha" != "$expect_head" ]; then
  die 1 "$head is at ${head_sha:0:7}, expected ${expect_head:0:7}"
fi

if git merge-base --is-ancestor "$base_sha" "$head_sha"; then
  log "$head ${head_sha:0:7} already contains $base ${base_sha:0:7}"
  if [ "$dry_run" -eq 1 ]; then echo "up-to-date $head_sha"; else echo "$head_sha"; fi
  exit 0
fi

work="$(mktemp -d "${TMPDIR:-/tmp}/update-pr-branch.XXXXXX")"
cleanup() {
  git worktree remove --force "$work" >/dev/null 2>&1 || rm -rf "$work"
  git worktree prune >/dev/null 2>&1 || true
  rm -f "$work.out"
  cleanup_refs
}
trap cleanup EXIT
git worktree add --quiet --detach "$work" "$base_sha"

# The register driver of this script's own checkout (core #360); without it git falls back to
# its text merge for merge=register files.
driver=()
if [ -f "$script_dir/merge_registers.py" ]; then
  driver=(-c "merge.register.name=register tables merged by ID"
          -c "merge.register.driver=python3 '$script_dir/merge_registers.py' %O %A %B %P")
fi
# The conflict line (spec 693 FR-005): register rows the driver cannot merge – files whose merge
# attribute is `register`, with the IDs of the driver's messages – apart from the other files.
conflict_line() { # conflict_line <merge output file>
  local path attr ids registers="" others="" sep
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    attr="$(git -C "$work" check-attr merge -- "$path" | sed 's/^.*: merge: //')"
    if [ "$attr" = register ]; then
      ids="$(awk -v lead="merge-registers: $path: conflict on " 'index($0, lead) == 1 {
          rest = substr($0, length(lead) + 1); id = substr(rest, 1, index(rest, " ") - 1)
          why = rest; at = index(why, "\047: "); while (at > 0) { why = substr(why, at + 3); at = index(why, "\047: ") }
          printf "%s%s: %s", (n++ ? "; " : ""), id, why }' "$1")"
      registers="$registers${registers:+, }$path (${ids:-text outside the tables})"
    else
      others="$others${others:+ }$path"
    fi
  done < <(git -C "$work" -c core.quotepath=off diff --name-only --diff-filter=U)
  sep=""
  printf 'merge conflict: '
  if [ -n "$registers" ]; then printf 'register rows the driver cannot merge: %s' "$registers"; sep="; "; fi
  if [ -n "$others" ]; then printf '%sother files: %s' "$sep" "$others"; sep="; "; fi
  [ -n "$sep" ] || printf 'unknown files; '
  printf "%smerge %s into %s by hand in a clone with the register driver (AGENTS.md setup), then review the resolution in a round 'Kind: technical – base merge: …' (ADR-0071)" \
    "$sep" "$base" "$head"
}
log "merging $head ${head_sha:0:7} into $base ${base_sha:0:7}$([ "$dry_run" -eq 0 ] || echo ' (dry run: no push)')"
merge_out="$work.out"
if ! git -C "$work" ${driver[@]+"${driver[@]}"} merge --quiet --no-ff --no-edit -m "Merge $head into $base" "$head_sha" >"$merge_out" 2>&1; then
  cat "$merge_out" >&2
  line="$(conflict_line "$merge_out")"
  git -C "$work" merge --abort >/dev/null 2>&1 || true
  rm -f "$merge_out"
  [ "$dry_run" -eq 0 ] || echo conflict
  die 3 "$line"
fi
cat "$merge_out" >&2
rm -f "$merge_out"
new_sha="$(git -C "$work" rev-parse HEAD)"
git merge-base --is-ancestor "$head_sha" "$new_sha" || die 3 "internal: result does not contain the head"
if [ "$dry_run" -eq 1 ]; then
  log "the update of $head with $base would merge cleanly (register rows merged by the driver); nothing pushed"
  echo clean
  exit 0
fi

log "pushing ${new_sha:0:7} to $remote $head"
git -C "$work" push --quiet "$remote" "$new_sha:refs/heads/$head" >&2 \
  || die 3 "push to $head rejected (did the branch move?)"
echo "$new_sha"
