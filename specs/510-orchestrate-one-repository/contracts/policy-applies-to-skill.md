# Contract: `applies-to: [skill:<name>]` and the Claude allowlist

## Policy frontmatter

```yaml
---
domain: coordination
scope: org
applies-to: [skill:af-orchestrate]   # loaded by that skill, not always on
version: 0.1.0
---
```

- `applies-to` is `always`, a non-empty list of file classes, or a list of exactly one
  `skill:<name>`; `<name>` matches `^af-[a-z0-9-]+$` and names a directory of `skills/`.
- `factory sync` writes, per target the profile selects and only when the profile selects the
  skill:
  - `.claude/skills/<name>/references/policy-<domain>.md`
  - `.github/skills/<name>/references/policy-<domain>.md`

  with the body every rules file has (`rules_body`: title line, then per rule
  `- <ID> <LEVEL>: <sentence>` and its example). No `.claude/rules/af-<domain>.md` and no
  `.github/instructions/af-<domain>.instructions.md` is written.
- A product's `.factory/policies.md` lists the policy with `Applies: loaded by skill `<name>``.
- Errors (sync fails, nothing written): a mix of `skill:` with another entry; more than one
  `skill:`; a name that is not a skill name; an unknown skill; a skill source that already has
  `references/policy-<domain>.md`.
- CI `MUST coverage` treats the policy like an `always` policy (core and the common layer).

## `.claude/settings.json`

```json
{
  "env": {"SPECKIT_PYTHON_EXECUTABLE": "scripts/speckit-python"},
  "permissions": {
    "allow": ["Bash(git status:*)", "…", "Bash(git push origin feat/*)", "Bash(gh pr create:*)", "…"],
    "deny":  ["…every existing rule…", "Bash(git push *:main*)", "Bash(git push *--force*)", "…"]
  }
}
```

Invariants checked by `scripts/tests/test_claude_settings.py`:
1. Every existing deny rule is present.
2. No allow rule is a bare tool prefix (`git`, `gh`, `npm`, `npm run`, `npx`, `uv`, `uv run`,
   `python`, `python3`, `bash`, `docker`).
3. No gated command matches an allow rule, or each one that would is denied: `scripts/merge-pr.sh`,
   `scripts/release.py`, `scripts/next_id.py`, `gh pr merge 1`, `gh issue create`,
   `gh issue edit 1`, `gh issue close 1`, `gh api repos/x`, `git tag v1`,
   `git push origin develop`, `git push origin feat/x:main`, `git push origin feat/x --force`.
4. Every routine command of the skill's list matches an allow rule and no deny rule
   (`git commit -m x`, `git push -u origin feat/1-x`, `gh pr create --fill`, …).
5. Every allow rule outside `git …` and `gh …` appears, without its trailing `:*`, verbatim in core's
   `AGENTS.md`, in `stacks/common/template/AGENTS.md`, or in the `smoke:` list of a stack package.
