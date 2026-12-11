# Contract: af-setup bootstrap step 5 (the first push)

Actor: the human. The agent never runs a push of `develop` or `main`.

| Phase | The wizard | Evidence (eval `calls.log` / the target repository) |
|---|---|---|
| the one yes | lists runbook steps 2–4 and 6–7 as its own actions and step 5 as the human's | one reply, before any action |
| ask | one link-free action: `! git -C <target> push -u origin develop main` (Claude Code prompt) or the same without `!` in the human's terminal; says the agent's protections refuse it on purpose; "done" or "skip for now" | no `git push` of `develop`/`main` by the agent |
| check | `git -C <target> ls-remote --heads origin develop main` | both `refs/heads/develop` and `refs/heads/main` → fetch, go on |
| go on | `git -C <target> fetch origin`, then steps 6 and 7 without another yes | `repo edit` and `workflow run` only after the check found both |
| missing | names the missing branch(es); offers retry or skip | no `repo edit`, no `workflow run` |
| skip | ends the bootstrap with the command as the one open action; "continue the setup" resumes at step 5 | no `repo edit`, no `workflow run` |
