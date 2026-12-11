# Quickstart: check #601

Prerequisites: Python 3.14, `uv`, Node 26, `gh` signed in (for the last step only).

1. Contract tests (the `gh` stub, limits patched small):

   ```bash
   python3 -m unittest scripts.tests.test_factory_dashboard -k cut -k truncated
   ```

   Expected: exactly at each limit, no cut; one above, the list is cut and the extra record is not
   shown; a pull request with more files than listed gets all of them; a failing full read names it.

2. Application tests and build:

   ```bash
   npm --prefix dashboard ci && npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
   ```

   Expected: the live read at exactly 100 is not cut and at 101 is; the overlay keeps the cut files of
   open pull requests; the notice shows one line per cut list, none when nothing is cut.

3. Against the real repository (read-only; output to a scratch file):

   ```bash
   python3 scripts/factory_dashboard.py --json > "$TMPDIR/dashboard.json"
   python3 -c 'import json,os; g=json.load(open(os.environ["TMPDIR"]+"/dashboard.json"))["github"]; print(g["truncated"], g["cut"], {p["number"]: len(p["files"]) for p in g["pull_requests"]})'
   ```

   Expected: with no list over its limit, `truncated` is false and `cut` is empty; a pull request
   GitHub counts over 100 files lists all of them.
