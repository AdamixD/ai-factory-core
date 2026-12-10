# Contract: `scripts/hooks/agent_guard.py`

```text
python3 scripts/hooks/agent_guard.py --format claude|copilot [--list FILE] < hook-input.json
```

- Reads one hook input object from stdin (data-model.md GuardInput), the deny list from `--list` (default:
  `agent_guard.json` beside the script).
- Writes the decision in the shape of `--format` (data-model.md GuardDecision); exit code 0 in every case.
- No decision for: input without a command, a command it cannot parse, a broken list, a git call that fails
  while resolving the current branch (a bare push then has no known destination), any exception.
- Deny for the first rule (list order) that matches any simple command of the command.
- Matching (research R6):

| Command | Decision |
|---|---|
| `git push origin develop`, `git push origin HEAD:main`, `git push origin x:refs/heads/develop` | deny `push-protected` |
| `git push` / `git push origin` / `git push origin HEAD` on `develop` (or upstream `origin/develop`) | deny `push-protected` |
| `git push --all origin` with a local `main` or `develop` | deny `push-protected` |
| `git push -u origin develop main` on a configured `origin` that has neither yet (no `refs/remotes/origin/develop`, `…/main`: the bootstrap's first push, ADR-0042) | none; once they exist there, deny `push-protected` |
| `git push origin :develop`, `git push origin --delete main`, `git push -d origin develop` | deny `delete-protected` |
| `git push --force …`, `-f`, `-uf`, `--force-with-lease`, `--force-with-lease=x` | deny `force-push` |
| `git push origin +feat/1-a` | deny `plus-refspec` |
| `git push --no-verify …` | deny `no-verify-push` |
| `git -c core.hooksPath=/dev/null push …`, `git --config-env=core.hooksPath=X status`, `git config core.hooksPath /tmp`, `git config --unset core.hooksPath` | deny `hooks-path` |
| `git config --file .git/config core.hooksPath /tmp`, `git config --type path core.hooksPath /tmp`, `git config set core.hooksPath /tmp`, `git config unset core.hooksPath` | deny `hooks-path` |
| `git push --force-w …`, `git push --no-verif …`, `git push origin --del develop` (unique abbreviations of long options) | deny (the option's rule) |
| `gh pr merge 12 --squash` | deny `gh-pr-merge` |
| `git push -u origin feat/464-session-start-guards`, `git config core.hooksPath scripts/hooks`, `git commit --no-verify -m x`, `gh pr create …`, `git status` | none |
| `cd sub && git push --force origin feat/1-a`, `bash -c "git push origin develop"`, `env A=1 git push origin develop` | deny (the inner command's rule) |
| `git push origin "unbalanced` | none (unparseable) |
