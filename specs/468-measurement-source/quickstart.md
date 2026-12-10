# Quickstart: measure a branch (spec 468)

Prerequisites: `python3` (3.11+), `git`, a clone of the repository.

1. Tests on the synthetic fixtures:

   ```bash
   python3 -m unittest discover -s scripts/tests -p 'test_session_sources.py' -v
   ```

   Expected: every scenario of the spec passes.

2. The fixtures through the command (no real records are read):

   ```bash
   python3 scripts/session_sources --branch feat/9-demo --claude-home scripts/tests/fixtures/session_sources/claude --copilot-home scripts/tests/fixtures/session_sources/copilot --repo-map scripts/tests/fixtures/session_sources/repo.json
   ```

   Expected: a JSON summary with `claude-code` and `copilot` `measured`, and gaps for Copilot's steps and
   subagents.

3. The current branch from this machine's own records (prints only counts, times and names):

   ```bash
   python3 scripts/session_sources
   ```

   Expected: `claude-code` `measured` for a branch worked in Claude Code here; `copilot` `unavailable` where
   no Copilot record store exists.
