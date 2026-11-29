# Contract: `scripts/update-pr-branch.sh`

```text
scripts/update-pr-branch.sh <remote> <base> <head> [--expect-base SHA] [--expect-head SHA]
```

Updates the pull request branch `<head>` with the tip of `<base>` **locally**, so
that `.gitattributes` merge drivers (`merge=union`, ADR-0003) apply – GitHub's
server-side update ignores them (research R1).

| Step | Behaviour |
|---|---|
| fetch | `git fetch <remote> <base> <head>`; with `--expect-*`, the fetched tips must equal the given SHAs |
| up to date | if the head already contains the base tip: print the head SHA, exit 0, push nothing |
| merge | in a temporary detached worktree at the base tip: `git merge --no-ff --no-edit <head>` (message `Merge <head> into <base>`); the base is the first parent, so its rows come first |
| push | `git push <remote> HEAD:refs/heads/<head>` – never forced; the result is a descendant of the head |
| clean-up | the temporary worktree is always removed; the caller's working tree and branch are untouched |

Refuses `<head>` equal to `main` or `develop`.

| Exit code | Meaning |
|---|---|
| 0 | updated (new SHA on stdout) or already up to date (head SHA on stdout) |
| 1 | an expected SHA did not match, or a protected head |
| 3 | merge conflict (files listed on stderr) or push rejected |
| 64 | usage error |

Output: progress lines on stderr prefixed `update-pr-branch:`; stdout carries only the resulting SHA.
