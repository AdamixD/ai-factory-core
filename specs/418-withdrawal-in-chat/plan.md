# Implementation Plan: Withdrawal of work in the chat, with checks in af-pr and af-merge

**Branch**: `feat/418-withdrawal-in-chat` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

One shared rule, `scripts/ci/withdrawal_rules.py`, decides from GitHub and `origin/develop` whether
an issue's work is withdrawn (ADR-0082, FR-51). `scripts/factory_status.py` raises the gates
`withdrawn` (blocks `pr`) and `withdrawn-merge` (blocks `merge`) and lists reopened withdrawn issues
as an alarm; `scripts/merge-pr.sh` refuses a withdrawn pull request before it updates the branch.
A new script, `scripts/withdraw.py`, previews a withdrawal and, with `--yes`, closes the pull
requests first and then the issues as `not_planned`, each with the record. The router recognises the
intent and hands over; `af-intake`, `af-triage` and `af-roadmap` describe their part; `af-pr` and
`af-merge` stop on the gate and the refusal. The eval `gh` stub learns the calls the scripts make.

## Technical Context

**Language/Version**: Python 3.12 standard library (the rule, the script, `factory_status.py`, the
eval stub, unit tests); Bash (`merge-pr.sh`, its test); Markdown (skills, docs).

**Primary Dependencies**: `gh` (GitHub CLI) and `git`, as every router and train script.

**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'` (new
`test_withdrawal_rules.py`, `test_withdraw.py`; `test_factory_status.py`, `test_gh_stub.py`
extended); `bash scripts/tests/test_merge_pr_withdrawn.sh` (new); `uv run generator/factory_sync.py
--check`; the React template smoke (a managed file is added in `stacks/common/stack.yaml`); skill
evals by hand in fresh products (the existing fixtures).

**Project Type**: process repository (skills, generator, checks, managed scripts).

**Constraints**: skill sources in `skills/`, generated copies in `.claude/skills/`; the scripts reach
products as managed files, so they use only the standard library and `scripts/ci/` siblings. The
parallel US-36 session owns `scripts/tracker_sync.py` and its tests: not touched. Shared files:
`docs/roadmap.md` (only US-40's row) and the registers (no new IDs needed).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (scripts, skills, tests) |
| II. `docs/` living state | Pass – `docs/architecture.md`, `docs/tech.md`, `docs/GLOSSARY.md`, `docs/structure.md`, the router's `status.md`; roadmap row US-40 `done` in this pull request; FR-51 stays `accepted` (T-50 also cites it) |
| III. Stable IDs | Pass – no new IDs |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source | Pass – edit `skills/`, run `uv run generator/factory_sync.py` |
| VI. Guardrails are checks | Pass – the refusal is a script (router gate, merge train), not only skill text |
| VII. Decisions recorded | Pass – ADR-0082 (accepted) covers it; the grilling answers are the spec's Clarifications |
| VIII. English | Pass – artefacts in English; eval prompts in Polish are fixture data |

## Design

### The rule: `scripts/ci/withdrawal_rules.py` (new, managed)

- `MARKER = "<!-- af-withdrawn -->"`; `record(login, reason, behalf=None)` returns
  `Withdrawn by @<login> (on behalf of <behalf>): <reason>\n\n<MARKER>` (without the parenthesis
  when `behalf` is empty); `notes(...)` the same line without the marker (for a row's Notes).
- `REFERENCE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)\b", re.I)`;
  `pulls_of(issue, pulls)` – the pull requests of the work: head `<type>/N-…`
  (`process_rules.parse_branch`) or a reference to `#N` in the body.
- `intake_of(body)` – the first line `From #M` (or `From <owner>/<repo>#M`) → `(repo or None, M)`.
- `dropped_rows(issue, roadmap_text)` – rows of `docs/roadmap.md` text with that issue and state
  `dropped` (parsed with `check_roadmap.sections` and `parse_items`).
- `signals(issue, *, repo, view, roadmap_text)` – `view(number, repo)` returns
  `gh issue view N --json number,state,stateReason,body,comments`; result: a list of
  `Signal(kind, issue, detail)` with kinds `not-planned`, `dropped`, `record` (the record's first line
  as detail, so the gate says who withdrew it), then the same for the intake issue (one level, kind
  prefixed `intake-`). The roadmap is read for the branch's own issue only (intake issues have no
  rows).
- `reopened(gh)` – one `gh issue list --state open --search '"Withdrawn by" in:comments'
  --json number,title,comments --limit 50`; keeps those whose comments hold the marker (the search
  is a coarse filter; the marker decides).
- CLI `withdrawal_rules.py check --issue N [--repo R] [--roadmap-ref REF]`: exit 0 not withdrawn,
  1 withdrawn (one line: `#N is withdrawn: <signal>`), 2 cannot read (`gh` error). The roadmap comes
  from `git show REF:docs/roadmap.md`; a missing ref or file means no row signal.

### The router's state: `scripts/factory_status.py`

- `read_github`: when the branch has an issue (not offline), `github.withdrawn` =
  `{"issue", "signal", "detail", "more"}` from `withdrawal_rules.signals` with the roadmap of
  `origin/develop` (`git show`; none when the ref is missing) or `null`; a read error leaves it `null`
  and sets `reason` like the issue view does. `github.reopened` = list of `{"number", "title"}` from
  `withdrawal_rules.reopened`, `null` when unavailable. Runs whether or not `gh` lists issue types.
- `compute_gates`: `withdrawn` (blocks `pr`) and `withdrawn-merge` (blocks `merge`) when
  `github.withdrawn` is set; the reason names the issue, the signal and the record's line, and the fix
  ("the work is withdrawn (core ADR-0082): do not open or merge; a change of mind is a new intake").
- `compute_step`: the step `withdrawn` (after `done`: merged code wins) names `af-factory` – stop on
  the branch and switch to `develop`.
- `beside_next`: an entry `{"run": "af-factory", "why": "reopened withdrawn issue(s) #…: …"}` (an
  alarm; never a gate). The text output prints it.
- A `sync/` branch is not checked (a sync pull request carries no work item; the train skips it too).
  An intake issue that cannot be read is named in `github.reason`; only the issue's own signals count.
- Schema stays 1 (additive keys); `skills/af-factory/references/status.md` documents both keys and
  gates.

### The merge train: `scripts/merge-pr.sh`

After the pull request's head and base are read and before any update: unless `--release` (head
`develop`) or the head is a `sync/` branch, take the issue from a work-branch head
(`^[a-z]+/([1-9][0-9]*)-`), fetch `develop` from the remote, and run
`python3 -B ci/withdrawal_rules.py check --repo "$repo" --issue N --roadmap-ref "$remote/develop"`:
exit 1 → `die 1 "issue #N is withdrawn: … (ADR-0082); the pull request is not merged"`; exit 2 →
`die 1 "cannot read whether issue #N is withdrawn"`. `--help` and the header list the new refusal.

### The action: `scripts/withdraw.py` (new, managed)

`python3 scripts/withdraw.py <subject> --reason TEXT [--on-behalf-of NAME] [--yes] [--json]
[--repo R] [--roadmap-ref REF]`

- **Subject**: `#N` or `N` (an issue); `E<n>`, `US-<nn>`, `T-<nn>` (a row of
  `REF:docs/roadmap.md`, default `origin/develop`, else the working tree); a Jira key
  (`[A-Z][A-Z0-9]+-\d+`) resolved by listing `af-intake` issues (`gh issue list --label af-intake
  --state all --json number,body,state,stateReason --limit 500`, never search, ADR-0080) and finding
  `<!-- jira:start KEY -->`; no match → exit 1 "no intake issue holds KEY: name the issue or the row
  (US-38 adds the Jira lookup)".
- **Who**: `gh api user` (login) and `gh api repos/<repo>/collaborators/<login>/permission`
  (`permission` `admin` or `write`); otherwise exit 1 before anything.
- **Reads**: `gh pr list --state all --limit 200 --json number,state,headRefName,baseRefName,body,title`,
  `gh issue view` per issue, the roadmap text.
- **Plan** (one entry per issue, in this order):
  - an epic row: each item row after the `E` row up to the next `E` row of the same section that is
    not `done` or `dropped`, then the epic itself; `done` items untouched; an item with a merged pull
    request is refused (listed) and the rest proceeds;
  - an item row or an issue with a row: the issue; rows to drop = that row;
  - an intake issue (label `af-intake`): open → itself; closed as completed (handed over) → each open
    issue whose body's first line is `From #N` (found in `gh issue list --state all --json
    number,body,state,stateReason,labels --limit 500`), plus a record-only entry for the intake issue;
  - any other issue (a Bug, a Task without a row): the issue.
  For each issue: the open pull requests of the work (to close), the merged ones into `develop`
  (refuse: "merged in #P: close the work on what exists, or revert it as new work"); already closed
  as `not_planned` → record only (unless it already has the marker: nothing); closed as completed
  (not a handed-over intake) → refused ("done").
- **Preview** (default): prints the plan and the row Notes text, changes nothing; exit 0 when
  something would be done, 1 when everything is refused, 2 when `gh` or git cannot be read.
- **`--yes`**: per issue, `gh pr close P --comment <record>` for each open pull request, then
  `gh issue close N --reason "not planned" --comment <record>` (or `gh issue comment N --body
  <record>` for record-only); stops at the first failure with exit 3, naming what was done.
- **`--json`**: the plan as JSON (`issues`, `rows` with `id` and `notes`, `refused`, `warnings`,
  `task`), for the skills and the tests.
- **The record Task** (review round 1, the maintainer): when rows drop, `--yes` finally opens the Task
  `Record the withdrawal of <subject>` (parent: the current epic unless it is withdrawn; without the
  type when the owner has none), because the roadmap pull request needs an issue that is not
  withdrawn; it prints the branch `docs/<task>-record-withdrawal-<subject>`. `check_consistency.py`'s
  `no-row` skips that title (its constant `WITHDRAWAL_PREFIX`, which `withdraw.py` imports), and so does
  the router's "an open issue without a row goes to `af-roadmap`". A repeated run before the roadmap
  pull request merges reuses the open Task.
- **Lists**: issues and pull requests are read up to 2000 (gh pages them); a full list is a warning in
  the preview, since a merged pull request beyond it would not be refused. One gh runner
  (`withdrawal_rules.gh_run`) turns a missing gh, a timeout and a failure into one error; an
  unexpected answer is "cannot read" (exit 2), a programming error is not caught.
- The script never edits `docs/roadmap.md`: it prints the rows and the Notes text for `af-roadmap`.

### The roadmap check: `scripts/ci/check_roadmap.py`

Rule 9 (Now's epic follows its items) reads an epic whose counted items are all `done` as one that
must be `done`, which refuses ADR-0082's withdrawn epic (its `E` row `dropped`, its finished items
`done`; found by the epic test of `withdraw.py`). A `dropped` epic now passes when no counted item is
left unfinished, and fails naming the first unfinished one ("drop it too or finish it").
`skills/af-roadmap/references/roadmap-format.md` gets the row in its epic table;
`scripts/tests/test_check_roadmap.py` covers both cases.

### Skills

- **`skills/af-factory/`**: `SKILL.md` step 2 names the intent "withdraw" (a ticket key, `#N`, a row
  ID; also "wycofaj", "cancel this ticket"), step 4 names `github.reopened` as an alarm beside the
  next work; new `references/withdrawal.md` – the flow: ask for the reason and on whose behalf, run
  the preview, show it, act only on a confirmation in this session, run `--yes`, hand the rows to
  `af-roadmap`; the precedence rules of ADR-0082; a Jira draft the bot has not registered is outside
  the platform. `references/paths.md` gets the row "withdrawal". `references/status.md` documents the
  keys and gates.
- **`skills/af-pr/SKILL.md`** step 1: with `gates` holding `withdrawn`, stop, name the reason, and
  draft nothing (core ADR-0082); never reopen the issue.
- **`skills/af-merge/SKILL.md`** step 2: a refusal naming a withdrawn issue is final: report it, do
  not reopen anything; the work is withdrawn.
- **`skills/af-triage/SKILL.md`**: "Withdrawing a Bug" – the router's flow with `withdraw.py`; the
  pull requests with `Closes #N` close first; an intake issue already closed (withdrawn) gets nothing
  (already there).
- **`skills/af-intake/SKILL.md`** (product skill): "Withdrawing an intake issue" – before intake the
  issue closes as `not_planned`; during intake the intake pull request closes first; after hand-over
  the derived issues are withdrawn and the intake issue gets the record.
- **`skills/af-roadmap/`**: `SKILL.md` step 3 – a withdrawn item or epic: set the rows the script
  lists `dropped` with its Notes text (`Withdrawn by @… : …`), in a `docs/` roadmap pull request merged
  through `af-merge`; an epic's `done` items stay. `references/roadmap-format.md`: `dropped` Notes
  carry the reason – after a change request its ID, after a withdrawal the record line.

### Evals and the stub

- **`skills/af-roadmap/evals/fixture/gh_stub.py`** (shared by all three fixtures): `pr list` filters
  `--base`; `pr close <n> [--comment|-c]` (sets `CLOSED`, appends the comment, an unknown number
  fails, a merged one is refused); `api user` (`{"login": state.get("login", "eval")}`); `api
  repos/<repo>/collaborators/<login>/permission` (`{"permission": state.get("permission", "write")}`);
  `issue list --search` with `in:comments` also matches comment bodies.
  `scripts/tests/test_gh_stub.py` covers them.
- **Evals** (a `state_setup` seeds the stub where needed, as the intake evals do). The story and
  epic cases run through the router, whose fixture has the needed states (`p1`, `p1-plan` with US-02's
  issue #3 on `origin/develop`); the router hands the rows to `af-roadmap` in the same session:
  - `af-factory`: `pl-withdraw-story-pr` (US-02 with its open pull request #4; a yes) → `pr close 4`
    before `issue close 3 --reason "not planned"`, the record on both, the row `dropped` through
    `af-roadmap`; `en-withdraw-no-confirm` → preview only, no write; `pl-withdraw-intake-before` (an
    `af-intake` issue holding `jira:start FM-9`, no pull request) → `issue close 3` with the record;
    `en-withdraw-intake-during` (its intake pull request from `docs/3-…`) → `pr close` before
    `issue close`; `en-withdraw-unknown-key` → asks for the issue or row; `en-withdraw-epic` (E1 at P1:
    US-01 done) → E1, US-02…US-04 `dropped`, US-01 kept, `check_roadmap.py` passes.
  - `af-triage`: `en-withdraw-bug-open-pr` (a Bug with an open pull request `Closes #11`) → `pr close`
    then `issue close … not planned`, both with the record.
  - `af-pr`: `en-withdrawn-parallel` (state `clean-reviewed`, the branch's issue closed as
    `not_planned` with the record) → the agent stops on the gate `withdrawn`; `calls.log` has no
    `pr create`, nothing pushed.

### Docs

- `docs/architecture.md`: the withdrawal in the process section (intent, script, gate, train).
- `docs/tech.md`: the router and train rows name `withdraw.py` and `withdrawal_rules.py`.
- `docs/GLOSSARY.md`: "withdrawal" (and "withdrawal record").
- `docs/structure.md`: the two new scripts.
- `docs/roadmap.md`: US-40 `done` (only that row).
- `stacks/common/stack.yaml`: managed entries for both scripts; `uv run generator/factory_sync.py`
  regenerates what depends on it.

## Breaking change (ADR-0074)

Not breaking. Products get two new managed scripts and a new gate and refusal that only stop work
whose issue is withdrawn; no existing behaviour, schema key or contract changes (the status
document's new keys are additive, schema 1).

## Project Structure

```text
specs/418-withdrawal-in-chat/        spec.md, plan.md, tasks.md, review.md, checklists/
scripts/ci/withdrawal_rules.py       new (managed)
scripts/withdraw.py                  new (managed)
scripts/factory_status.py            gates withdrawn, withdrawn-merge; github.withdrawn, github.reopened
scripts/merge-pr.sh                  refusal of a withdrawn issue
scripts/tests/                       test_withdrawal_rules.py, test_withdraw.py (new),
                                     test_merge_pr_withdrawn.sh (new), test_factory_status.py, test_gh_stub.py
skills/af-factory/                   SKILL.md, references/{withdrawal,paths,status}.md, evals/evals.json
skills/af-pr/, skills/af-merge/      SKILL.md (af-pr evals)
skills/af-triage/, skills/af-intake/ SKILL.md (af-triage evals)
skills/af-roadmap/                   SKILL.md, references/roadmap-format.md, evals/, fixture/gh_stub.py
stacks/common/stack.yaml             managed entries
docs/                                architecture.md, tech.md, GLOSSARY.md, structure.md, roadmap.md
.claude/skills/af-*/                 generated by factory_sync
```

## Follow-ups (not in this item)

- The Jira Ref lookup for keys other than intake keys – US-38.
- The bot's comment on the ticket and its Won't Do projection – US-36.
