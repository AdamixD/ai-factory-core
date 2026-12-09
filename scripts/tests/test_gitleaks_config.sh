#!/usr/bin/env bash
# Test the managed `.gitleaks.toml` (CI `Secrets`, GR-SEC-001, ADR-0057, ADR-0067) with the real
# gitleaks through scripts/ci/scan_secrets.sh: the file digests of `.factory/manifest.json` pass,
# also for paths with `secret` or `token` in their name (#296), and nothing else is allowed.
# Secret-shaped values are assembled at run time, so none is committed to core.
# Usage: GITLEAKS=<path to the pinned gitleaks> bash scripts/tests/test_gitleaks_config.sh
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
scan="$repo_root/scripts/ci/scan_secrets.sh"
gitleaks="${GITLEAKS:?GITLEAKS must name the gitleaks binary}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

random() { python3 -c "import secrets, sys; print(''.join(secrets.choice(sys.argv[1]) for _ in range(int(sys.argv[2]))))" "$1" "$2"; }
digest() { random 0123456789abcdef 64; }
# A value gitleaks' generic-api-key rule always reports: 20 distinct letters and every digit twice,
# alternating. No two letters touch, so it holds none of the rule's stop words ("md5", "vpn", …),
# which a random value of 40 letters and digits held in about 1% of runs, and its entropy is a
# fixed ~4.8, above the rule's 3.5 (#398).
unwordy() {
  python3 -c "import random, secrets, string; r = random.Random(secrets.randbits(64)); letters = r.sample(string.ascii_uppercase, 20); digits = list(string.digits * 2); r.shuffle(digits); print(''.join(a + b for a, b in zip(letters, digits)))"
}

# scan <name> <want exit> <want rule or "-"> <path> <content>: commit <content> at <path> in a
# fresh repository with core's `.gitleaks.toml`, run the scan of a manual run and compare.
scan() {
  local name="$1" want_exit="$2" want_rule="$3" path="$4" content="$5" repo got=0
  repo="$work/$(random abcdefghij 12)"
  git init -q "$repo"
  cp "$repo_root/.gitleaks.toml" "$repo/.gitleaks.toml"
  mkdir -p "$repo/$(dirname "$path")"
  printf '%s\n' "$content" > "$repo/$path"
  git -C "$repo" add -A
  git -C "$repo" -c user.name=test -c user.email=test@example.invalid commit -q -m test
  (cd "$repo" && env -i PATH="$PATH" HOME="$HOME" GITLEAKS="$gitleaks" EVENT=workflow_dispatch bash "$scan") \
    > "$work/out" 2>&1 || got=$?
  if [ "$got" != "$want_exit" ]; then
    fail "$name: exit $got, want $want_exit: $(cat "$work/out")"
    return
  fi
  if [ "$want_rule" != - ] && ! grep -Eq "RuleID: +$want_rule" "$work/out"; then
    fail "$name: no finding of rule $want_rule: $(cat "$work/out")"
    return
  fi
  pass "$name"
}

manifest="$(cat <<JSON
{
  "schema": 1,
  "files": {
    ".claude/rules/af-secrets.md": "$(digest)",
    "design/tokens/dark.tokens.json": "$(digest)",
    "scripts/ci/scan_secrets.sh": "$(digest)",
    "web/src/styles/tokens.css": "$(digest)"
  }
}
JSON
)"
key="AKIA$(random ABCDEFGHIJKLMNOPQRSTUVWXYZ234567 16)"

scan "manifest digests of secret and token paths pass" 0 - .factory/manifest.json "$manifest"
scan "the same lines in another file fail" 1 generic-api-key config/files.json "$manifest"
scan "a manifest value that is not a digest fails" 1 generic-api-key .factory/manifest.json \
  "{\"files\": {\"scripts/ci/scan_secrets.sh\": \"$(unwordy)\"}}"
scan "a committed key fails" 1 aws-access-token config.ini "aws_access_key_id = $key"
if grep -qF "$key" "$work/out"; then fail "the key is not printed"; else pass "the key is not printed"; fi
scan "a key in the manifest fails" 1 aws-access-token .factory/manifest.json "{\"files\": {\"a\": \"$key\"}}"

if [ "$failures" -gt 0 ]; then
  echo "$failures case(s) failed"
  exit 1
fi
echo "all cases pass"
