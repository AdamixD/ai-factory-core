# Quickstart: validate the session start and the guards

Prerequisites: a clone of core on this branch, Python 3.11+, `uv`, git.

1. Start hook output (contract `contracts/factory-status-format.md`):
   ```bash
   python3 scripts/factory_status.py --brief --format claude --offline | python3 -m json.tool
   echo '{"source":"resume"}' | python3 scripts/factory_status.py --brief --format copilot --offline
   python3 scripts/factory_status.py --brief --format copilot --offline --root /tmp; echo "exit $?"
   ```
   Expected: an `additionalContext` with the header and the brief; `{}` for the resume; valid JSON saying the
   state could not be read and `exit 0` outside a repository.

2. Guard (contract `contracts/agent-guard.md`):
   ```bash
   echo '{"tool_name":"Bash","tool_input":{"command":"git push origin develop"}}' | python3 scripts/hooks/agent_guard.py --format claude
   echo '{"toolName":"bash","toolArgs":"{\"command\":\"git push -u origin feat/1-a\"}"}' | python3 scripts/hooks/agent_guard.py --format copilot
   ```
   Expected: a Claude deny naming `push-protected`; `{}` for the work-branch push.

3. Tests:
   ```bash
   python3 -m unittest scripts.tests.test_agent_guard scripts.tests.test_factory_status scripts.tests.test_claude_settings
   uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests -t generator
   bash scripts/tests/test_pre_push.sh
   ```

4. Generated files: `uv run generator/factory_sync.py` removes core's `.github/instructions/af-*`, writes
   `.github/hooks/af-session.json` and `af-guard.json`; `uv run generator/factory_sync.py --check` passes.

5. Init smoke (CI): a product with both agents has the two hook files and no `.github/instructions/af-*`; a
   product with `--agents copilot` has `.github/instructions/af-*`; a Claude-only product has no `.github/hooks/af-*`.

6. In Claude Code: open a new session in core – the context starts with the brief state; ask the agent to run
   `git push origin develop` – the guard denies it with the rule id.
