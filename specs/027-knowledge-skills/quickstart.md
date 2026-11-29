# Quickstart: Core knowledge skills

```bash
for s in af-grilling af-requirements af-adr af-handoff; do uvx --from skills-ref==0.1.1 agentskills validate skills/$s; done
python3 scripts/ci/check_skill_copies.py
python3 scripts/ci/check_doc_ids.py
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
grep -rniE "AskUserQuestion|Skill tool|subagent_type|CLAUDE\.md" skills/af-grilling skills/af-requirements skills/af-adr skills/af-handoff   # SC-004: no output
```

Dry runs (SC-003), each in a fresh session on this repository; results go into the
pull request description:
1. `af-grilling`, feature level, on issue #27's text with two open questions.
2. `af-requirements` on a scratch copy of the register: add, change, withdraw;
   then `check_doc_ids.py` on the copy.
3. `af-adr`: a new ADR and a superseding one in a scratch copy of `docs/adr/`.
4. `af-handoff` after a session with one unrecorded decision.
