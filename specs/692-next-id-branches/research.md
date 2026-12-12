# Research: next_id.py also reserves the IDs taken on branches and worktrees (#692)

## R1 – Why did the 2026-12-12 clashes happen?

- Decision: the missing sources are local branches and other worktrees of the clone, not open pull requests.
- Rationale: `next_id.py` already read open pull request heads (ADR-0069). US-55 (#622) committed ADR-0117 and
  CR-031 on its branch at 08:13 (`13b938c4`) and opened #680 at 09:40; Bug #673 took the same numbers at 08:33
  (`fdad837e`) and renumbered at 08:38 (`ceaaa1a5`). Both sessions worked in worktrees of one clone, so the first
  branch was readable there all along.
- Alternatives considered: only remote branches (`git ls-remote`): misses the case, the branch was not pushed.

## R2 – Live list of remote branches

- Decision: `gh api --paginate repos/{owner}/{repo}/branches` online; the fetched `refs/remotes/origin/*`,
  `--no-merged=<base>`, when GitHub cannot be read.
- Rationale: `gh` is already the script's way to GitHub and the test stub covers it; `git ls-remote` needs the
  remote's credentials and cannot be stubbed as simply. A head not in the clone is read through
  `gh api …/compare/develop...<sha>` (its changed paths) and `…/contents` (a changed register), as pull request
  heads are today. The script never fetches: it stays read-only.
- Alternatives considered: `git fetch` inside the script (writes refs); reading every remote branch through the
  API (slow, needless when the head is fetched).

## R3 – Which branches hold no one's new IDs?

- Decision: skip `develop`, `main`, branches merged into the base, local branches whose upstream is `[gone]` and
  detached worktrees other than the current one.
- Rationale: core's clone has about 60 local branches; 30 are not merged into `origin/develop` (squash merges) and
  most of those have a gone upstream: their pull request ended. A detached worktree is a review or scratch checkout
  that cannot be pushed as a branch. Measured on core: the remaining set reads in 1.7 s.
- Alternatives considered: asking GitHub which branches' pull requests are closed (one call per branch); an age
  limit (arbitrary).

## R4 – When is an ID on two places a clash?

- Decision: places are one piece of work when they share the commit holding the ID: the same head, or a merge base
  that has the ID (a branch made from another, a branch renamed on the same commit). Otherwise it is a clash.
- Rationale: on core's clone `claude/agitated-dhawan-7b08ac` and `feat/687-plan-board-by-state` point at one commit
  holding CR-033; listing both is right, warning is not. The shared commit must hold the ID: two worktrees on
  one `develop` tip that each wrote it uncommitted share a head without sharing the ID (review round 1).
- Alternatives considered: any two places (false alarms as above); comparing row text (the same ID with the same
  text can still be separate work only by accident; history is the evidence).

## R5 – Reading only what a branch changes

- Decision: `git diff --name-only --no-renames <base>...<sha> -- docs/adr <registers>`; read a register only when it
  changed. Cache by commit SHA.
- Rationale: the same rule as the pull request path (its `files`), and it keeps a stale squash-merged branch cheap.
  A branch's highest ID among the registers it changes includes the base's rows at its fork point, which never
  exceed the base's highest.

## R6 – Output shape

- Decision: keep the text line per kind and add `  <ID> taken on <places>` lines; JSON adds `taken` and
  `remote_branches`; the clash warning goes to stderr in both modes and opens the text output (`clash: …`, the
  coordinator's note of 2026-12-12). Exit 0.
- Rationale: callers (skills, evals) read the first line per kind and the JSON keys `next`, `highest`, `source`;
  none of those change. The warning is information for the session that has to renumber (the maintainer's decision
  Q3: the script stays informational).
