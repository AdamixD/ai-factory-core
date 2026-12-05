---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes: ADR-0009
superseded-by:
---
# ADR-0018 Commit message check in CI without an attribution check

## Context and Problem Statement
ADR-0009 keeps AI attribution on (`Co-Authored-By` on commits made with an agent,
a pull request footer naming the tool) and says that commitlint checks the policy
in CI (roadmap F1.8). Implementing F1.8 (issue #16) showed two problems:
- whether an agent contributed to a commit cannot be read from the commit, so a
  machine check of "`Co-Authored-By` when an agent contributed" can only check
  that some trailer is present or well formed, not that the policy is followed;
- commitlint brings Node, `package.json` and a lockfile into core, whose other
  checks are standard-library Python scripts (`docs/tech.md`).

The roadmap task also named semantic-release on `main`.

## Decision Drivers
- a check must verify the rule it claims to verify
- keep core's toolchain small (Python standard library for checks)
- protection of `main` by convention (ADR-0002)

## Considered Options
1. Python check of the subject format only; attribution stays a convention
2. npm commitlint with config-conventional and a rule for the issue number
3. Python check that requires `Co-Authored-By` or an explicit opt-out trailer
   (`Agent: none`) on every commit

## Decision Outcome
Chosen option: "1". The attribution policy of ADR-0009 is unchanged: commits made
with an agent carry `Co-Authored-By`, pull requests carry the footer. CI
`Commit messages` (`scripts/ci/check_commits.py`, NFR-07) checks that the pull
request title and the subjects of its non-merge commits follow
`<type>[(scope)][!]: #<issue> <description>`. `Co-Authored-By` is not checked.
semantic-release on `main` is deferred until core has releases.

### Consequences
- Good: the check tests exactly what it claims; no Node in core.
- Good: the title is checked, and the merge train makes it the squash subject on
  `develop`.
- Bad: attribution is followed by convention only (Claude Code adds the trailer;
  GitHub carries branch commits' trailers into the squash commit).
- Bad: no automated release versioning yet; it is a separate roadmap task that
  depends on how core is distributed to products. A release bot pushing to `main`
  would also break protection by convention (ADR-0002).

### Confirmation
`bash scripts/tests/test_check_commits.sh` passes in CI `Shell scripts`, and the
`Commit messages` job runs on every pull request.

## Pros and Cons of the Options

### 1. Python subject check, attribution by convention
- Good: small, consistent with `scripts/ci/`, honest about what is checked.
- Bad: attribution is not enforced.

### 2. npm commitlint
- Good: a known tool with many rules.
- Bad: Node toolchain for one regular expression; attribution still not knowable.

### 3. Required trailer or opt-out
- Good: forces an explicit statement on every commit.
- Bad: friction for every human commit, and the statement can still be wrong.

## More Information
- Supersedes ADR-0009 (accepted by the maintainer 2026-11-29, issue #19).
- Related: constitution VIII; ADR-0006 (Conventional Commits with the issue
  number); issue #16; `specs/016-commit-message-check/spec.md`.
