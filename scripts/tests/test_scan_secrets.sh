#!/usr/bin/env bash
# Test scripts/ci/scan_secrets.sh (CI `Secrets`, GR-SEC-001, ADR-0057): the range it scans for
# each event, and its exit code and message, with a stub in place of gitleaks.
# Usage: bash scripts/tests/test_scan_secrets.sh   (exit 0 = all cases pass)
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
scan="$repo_root/scripts/ci/scan_secrets.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failures=0
pass() { echo "ok   - $1"; }
fail() { echo "FAIL - $1"; failures=$((failures + 1)); }

# The stub records its arguments, one per line, and exits with $STUB_EXIT.
cat > "$work/gitleaks" <<'STUB'
#!/usr/bin/env bash
printf '%s\n' "$@" > "$STUB_ARGS"
exit "${STUB_EXIT:-0}"
STUB
chmod +x "$work/gitleaks"

git init -q "$work/repo"
cd "$work/repo"
git config user.email test@example.invalid
git config user.name test
touch .gitleaks.toml   # the managed configuration the scan requires (ADR-0067)
git commit -q --allow-empty -m one
first="$(git rev-parse HEAD)"
git commit -q --allow-empty -m two
second="$(git rev-parse HEAD)"
zeros=0000000000000000000000000000000000000000

# run <name> <want exit> <want log-opts or "none"> -- VAR=value...
run() {
  local name="$1" want_exit="$2" want_range="$3" got=0
  shift 4
  rm -f "$work/args"
  env -i PATH="$PATH" HOME="$HOME" GITLEAKS="$work/gitleaks" STUB_ARGS="$work/args" "$@" \
    bash "$scan" > "$work/out" 2>&1 || got=$?
  if [ "$got" != "$want_exit" ]; then
    fail "$name: exit $got, want $want_exit: $(cat "$work/out")"
    return
  fi
  if [ "$want_range" = none ]; then
    if grep -q -- '--log-opts' "$work/args"; then fail "$name: scanned a range, want the whole history"; return; fi
  elif ! grep -qx -- "--log-opts=$want_range" "$work/args"; then
    fail "$name: args $(tr '\n' ' ' < "$work/args"), want --log-opts=$want_range"
    return
  fi
  pass "$name"
}

run "pull request scans base..head" 0 "$first..$second" -- EVENT=pull_request BASE_SHA="$first" HEAD_SHA="$second"
run "push scans before..sha" 0 "$first..$second" -- EVENT=push BEFORE="$first" GITHUB_SHA="$second"
run "new branch scans the whole history" 0 none -- EVENT=push BEFORE="$zeros" GITHUB_SHA="$second"
run "unknown before scans the whole history" 0 none -- EVENT=push BEFORE=1234567890123456789012345678901234567890 GITHUB_SHA="$second"
run "manual run scans the whole history" 0 none -- EVENT=workflow_dispatch
run "empty event scans the whole history" 0 none --
run "a finding fails" 1 none -- EVENT=workflow_dispatch STUB_EXIT=1

if grep -qF '::error::GR-SEC-001' "$work/out"; then pass "a finding cites GR-SEC-001"; else fail "a finding cites GR-SEC-001: $(cat "$work/out")"; fi
if grep -qx -- '--redact' "$work/args"; then pass "values are redacted"; else fail "values are redacted: $(tr '\n' ' ' < "$work/args")"; fi
if grep -qx -- '--config=.gitleaks.toml' "$work/args"; then pass "the managed configuration is used"; else fail "the managed configuration is used: $(tr '\n' ' ' < "$work/args")"; fi

mv .gitleaks.toml "$work/saved.toml"
got=0
env -i PATH="$PATH" HOME="$HOME" GITLEAKS="$work/gitleaks" STUB_ARGS="$work/args" EVENT=workflow_dispatch bash "$scan" > "$work/out" 2>&1 || got=$?
if [ "$got" != 0 ] && grep -q '.gitleaks.toml is missing' "$work/out"; then pass "missing configuration fails"; else fail "missing configuration fails: exit $got"; fi
mv "$work/saved.toml" .gitleaks.toml

got=0
env -i PATH="$PATH" HOME="$HOME" EVENT=workflow_dispatch bash "$scan" > "$work/out" 2>&1 || got=$?
if [ "$got" != 0 ] && grep -q 'GITLEAKS must name' "$work/out"; then pass "missing binary fails"; else fail "missing binary fails: exit $got"; fi

got=0
env -i PATH="$PATH" HOME="$HOME" GITLEAKS="$work/gitleaks" STUB_ARGS="$work/args" EVENT=pull_request bash "$scan" > "$work/out" 2>&1 || got=$?
if [ "$got" != 0 ] && grep -q 'BASE_SHA is required' "$work/out"; then pass "pull request without SHAs fails"; else fail "pull request without SHAs fails: exit $got"; fi

if [ "$failures" -gt 0 ]; then
  echo "$failures case(s) failed"
  exit 1
fi
echo "all cases pass"
