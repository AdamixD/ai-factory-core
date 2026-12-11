# Quickstart: validate the verified Copilot source (#495)

Prerequisites: Python 3.11+, the repository root as the working directory.

1. Adapter and summary tests on the rebuilt synthetic fixture:
   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_session_sources.py'
   python3 -m unittest discover -s scripts/tests -p 'test_execution_record.py'
   python3 -m unittest discover -s scripts/tests -p 'test_record_rules.py'
   ```
   Expected: all pass; the Copilot tests show the models, tokens, requests, the subagent share and the steps
   of the fixture ([data-model.md](data-model.md)).

2. The summary on the fixture prints no session text:
   ```bash
   python3 scripts/session_sources --branch feat/9-demo --repo-map scripts/tests/fixtures/session_sources/repo.json \
     --tool copilot --copilot-home scripts/tests/fixtures/session_sources/copilot --now 2026-12-04T00:00:00Z
   ```
   Expected: Copilot `measured`, `steps` with the fixture's steps, no `steps` or `subagents` gap, and no
   `SENTINEL` in the output.

3. The fixture holds no "assumed format" label and no value of the real skeleton beyond field names, types and
   model names:
   ```bash
   grep -ri "assumed" scripts/tests/fixtures/session_sources/ scripts/session_sources/copilot.py   # no output
   ```

4. All of core's checks of `AGENTS.md` ("Checks") pass, `uv run generator/factory_sync.py --check` included
   (the `af-pr` skill source changes).
