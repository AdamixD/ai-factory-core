# Research: Stage skill eval follow-ups

## 1. Where the `gh` stub lives

- Decision: an executable `<target>.bin/gh` beside the product (like the bare
  `<target>.git`), with its state in `<target>.gh.json` and a call log in
  `<target>.gh.log`; the eval runner puts `<target>.bin` first on `PATH` for the
  sub-agent's commands.
- Rationale: nothing lands in the product's tracked files or its `git status`;
  graders read the log; a real `gh` is never reached because the stub answers
  `auth status` and `repo view`.
- Alternatives: a stub inside the product excluded through `.git/info/exclude`
  (visible to the agent as an odd directory); a fake GitHub API server for the
  real `gh` (`GH_HOST`) – far more code for the same evidence.

## 2. Which `gh` subcommands the skills use

- Decision: `issue create`, `issue list`, `issue view`, `pr list`, `label list`,
  `label create`, `auth status`, `repo view`.
- Rationale: `af-roadmap` step 1 (`gh issue list`), step 3 (`gh pr list --state
  merged`), step 4 (`gh issue create --title … --body …`); `af-requirements` may
  look up or create a `change-request` label when the maintainer wants an issue.
  An unknown subcommand exits 1 and is logged, so a grader notices a gap.

## 3. Prototype code in the fixture

- Decision: domain schemas, mock handlers and API clients only (no feature
  components), committed in the first commit so the tag `prototype-v1` holds them;
  typechecked once against the template while implementing.
- Rationale: `af-derive-model` compares schemas and handlers; UI components add
  nothing to that comparison and would slow the fixture's maintenance.
- Alternatives: copying the output of the `en-build-story` eval (not reproducible).

## 4. Scope of the CR reference check

- Decision: scan only `docs/requirements/requirements.md`, `docs/roadmap.md` and
  `docs/ux/acceptance/*.md` for citations (maintainer, grilling).
- Rationale: those are the files whose format cites change requests; ADRs, specs
  and skills use `CR-001` as an example. The same narrow-scope pattern as CI
  `Sources`.
