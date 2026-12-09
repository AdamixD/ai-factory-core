#!/usr/bin/env python3
"""withdraw – withdraw work asked for in the chat: preview, then close in order (core FR-51, ADR-0082).

Usage: python3 scripts/withdraw.py SUBJECT --reason TEXT [--on-behalf-of NAME] [--yes] [--json]
                                   [--repo OWNER/NAME] [--roadmap-ref REF]

SUBJECT is an issue (`#12` or `12`), a roadmap row (`E8`, `US-40`, `T-52`) or a Jira key (`ABC-12`)
that an `af-intake` issue holds in its marker `<!-- jira:start ABC-12 -->` (the Jira lookup of other
keys comes with core US-38). The router (`af-factory`) asks for the reason and on whose behalf, runs
the preview, shows it, and only after the person's confirmation runs it again with `--yes`.

Without `--yes` it prints what the withdrawal does and changes nothing:
- the open pull requests of the work to close (head `<type>/N-…`, or `Closes/Fixes/Resolves/Refs #N`),
- the issues to close as not planned (or only to record, when already closed as not planned, and for
  an intake issue that triage handed over: its derived issues, whose body starts with `From #N`, are
  withdrawn, and the intake issue only gets the record),
- the roadmap rows `af-roadmap` sets `dropped` with the record line in Notes (for an epic, its row and
  its unfinished rows; `done` rows stay),
- and what it refuses: work merged into develop, in part or in full (a pull request of the work merged
  into develop: close the work on what exists, or revert it as new work), an issue closed as completed
  (done), a row already ended.
It refuses everything when the `gh` user has no write access to the repository.

With `--yes`, it closes every open pull request first, each with the record, then the issues as not
planned with the record (or adds the record only); it stops at the first failure. It never edits
`docs/roadmap.md`: the rows go through `af-roadmap` in a small roadmap pull request merged through
`af-merge`.

The record: `Withdrawn by @<login> (on behalf of <name>): <reason>` and the marker
`<!-- af-withdrawn -->` that `scripts/ci/withdrawal_rules.py` reads (the router's gate `withdrawn`,
the merge train's refusal).

Exit codes: 0 = the preview has something to do, or `--yes` did it; 1 = refused (nothing to do,
no write access, an unknown subject); 2 = cannot read (gh, git); 3 = a step of `--yes` failed (the
output names what was done). Standard library only; products receive this file as a managed copy.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "ci"))

import check_roadmap as roadmap_rules  # noqa: E402
import process_rules  # noqa: E402
import withdrawal_rules as rules  # noqa: E402

ITEM = re.compile(r"^(?:E[1-9]\d*|US-\d{2,}|T-\d{2,})$")
ISSUE = re.compile(r"^#?([1-9]\d*)$")
JIRA_KEY = re.compile(r"^[A-Z][A-Z0-9]+-[1-9]\d*$")
INTAKE_LABEL = "af-intake"
WRITE = ("admin", "maintain", "write")
LIST_LIMIT = "500"


class Refused(Exception):
    """The whole subject is refused (exit 1)."""


@dataclass
class IssuePlan:
    number: int
    title: str
    action: str  # close | record | none
    pulls: list[int] = field(default_factory=list)
    row: str | None = None


@dataclass
class Plan:
    subject: str
    login: str
    line: str
    issues: list[IssuePlan] = field(default_factory=list)
    rows: list[dict] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    refused: list[dict] = field(default_factory=list)

    def has_work(self) -> bool:
        return bool(self.rows or any(i.action != "none" or i.pulls for i in self.issues))


# --- reading -------------------------------------------------------------------------


class GitHub:
    def __init__(self, repo: str | None) -> None:
        self.repo = repo or self.read(["repo", "view", "--json", "nameWithOwner"])["nameWithOwner"]
        self.views: dict[int, dict] = {}

    def read(self, args: list[str]):
        return rules.gh_json(args)

    def scoped(self, args: list[str]) -> list[str]:
        return [*args, "--repo", self.repo]

    def view(self, number: int) -> dict:
        if number not in self.views:
            data = self.read(self.scoped(["issue", "view", str(number), "--json", rules.VIEW_FIELDS + ",labels,title"]))
            if not isinstance(data, dict):
                raise RuntimeError(f"unexpected gh output for issue #{number}")
            self.views[number] = data
        return self.views[number]

    def login(self) -> str:
        return str(self.read(["api", "user"])["login"])

    def permission(self, login: str) -> str:
        return str(self.read(["api", f"repos/{self.repo}/collaborators/{login}/permission"]).get("permission") or "none")

    def pulls(self) -> list[dict]:
        return self.read(self.scoped(["pr", "list", "--state", "all", "--limit", "200", "--json",
                                      "number,state,headRefName,baseRefName,body,title"])) or []

    def issues(self, label: str | None = None) -> list[dict]:
        args = ["issue", "list", "--state", "all", "--limit", LIST_LIMIT, "--json", "number,title,body,state,stateReason,labels"]
        if label:
            args += ["--label", label]
        return self.read(self.scoped(args)) or []

    def run(self, args: list[str]) -> None:
        done = subprocess.run(["gh", *self.scoped(args)], capture_output=True, text=True, timeout=rules.GH_TIMEOUT)
        if done.returncode != 0:
            detail = next((line.strip() for line in done.stderr.splitlines() if line.strip()), "")
            raise RuntimeError(f"gh {' '.join(args[:3])}: {detail or f'exit {done.returncode}'}")


def roadmap_text(ref: str) -> str | None:
    text = rules.roadmap_at(ref)
    if text is None and Path(rules.ROADMAP).is_file():
        text = Path(rules.ROADMAP).read_text(encoding="utf-8")
    return text


def labels(data: dict) -> set[str]:
    return {(label or {}).get("name", "") for label in data.get("labels") or []}


def epic_members(items: list, epic) -> list:
    """The rows after an epic's row up to the next epic row of the same section (af-roadmap's layout)."""
    members, inside = [], False
    for item in items:
        if item.horizon != epic.horizon:
            continue
        if item is epic:
            inside = True
        elif inside and roadmap_rules.is_epic(item):
            break
        elif inside:
            members.append(item)
    return members


# --- planning ------------------------------------------------------------------------


class Planner:
    def __init__(self, gh: GitHub, roadmap: str | None, login: str, line: str) -> None:
        self.gh = gh
        self.items = rules.roadmap_items(roadmap)
        self.all_pulls = gh.pulls()
        self.plan = Plan("", login, line)

    def refuse(self, subject: str, reason: str) -> None:
        self.plan.refused.append({"subject": subject, "reason": reason})

    def row_of(self, issue: int):
        return next((item for item in self.items if item.issue == issue), None)

    def add_row(self, item) -> None:
        if item.id not in {row["id"] for row in self.plan.rows}:
            self.plan.rows.append({"id": item.id, "notes": self.plan.line})

    def issue(self, number: int, item=None, epic: bool = False) -> bool:
        """Plan the withdrawal of one issue (and its row); False when it is refused. An epic's own issue
        has no work of its own: its items' pull requests decide, so its references are not read."""
        data = self.gh.view(number)
        title = data.get("title") or ""
        item = item or self.row_of(number)
        name = f"#{number}" + (f" ({item.id})" if item else "")
        pulls = [] if epic else rules.pulls_of(number, self.all_pulls)
        merged = [p for p in pulls if str(p.get("state")).upper() == "MERGED" and p.get("baseRefName") == process_rules.INTEGRATION]
        if merged:
            numbers = ", ".join(f"#{p['number']}" for p in merged)
            self.refuse(name, f"work merged into {process_rules.INTEGRATION} in {numbers}: merged code wins over a "
                              "withdrawal; close the work on what exists, or revert it as new work")
            return False
        if item and item.state in roadmap_rules.ENDED and not rules.not_planned(data):
            self.refuse(name, f"the row {item.id} is already {item.state}")
            return False
        state = str(data.get("state") or "").upper()
        if state == "CLOSED" and not rules.not_planned(data):
            self.refuse(name, "closed as completed: the work is done (Done is monotonic, ADR-0081)")
            return False
        open_pulls = [int(p["number"]) for p in pulls if str(p.get("state")).upper() == "OPEN"]
        if state == "OPEN":
            action = "close"
        else:  # already closed as not planned: add the record once
            action = "none" if rules.record_line(data.get("comments")) else "record"
        self.plan.issues.append(IssuePlan(number, title, action, open_pulls, item.id if item else None))
        if item and item.state != "dropped":
            self.add_row(item)
        return True

    def item(self, item) -> None:
        if item.state in roadmap_rules.ENDED:
            raise Refused(f"the row {item.id} is already {item.state}")
        if roadmap_rules.is_epic(item):
            for member in epic_members(self.items, item):
                if member.state in roadmap_rules.ENDED:
                    self.plan.kept.append(f"{member.id} ({member.state})")
                elif member.issue:
                    self.issue(member.issue, member)
                else:
                    self.add_row(member)
        epic = roadmap_rules.is_epic(item)
        if item.issue:
            self.issue(item.issue, item, epic)
        if epic or not item.issue:  # an epic's row drops even when its issue is closed already
            self.add_row(item)

    def intake(self, number: int, data: dict) -> None:
        """An intake issue: open → itself; handed over (closed as completed) → its derived issues and the record."""
        if str(data.get("state") or "").upper() == "OPEN" or rules.not_planned(data):
            self.issue(number)
            return
        derived = [i for i in self.gh.issues() if rules.intake_of(i.get("body")) == (None, number)]
        if not derived:
            raise Refused(f"#{number} is an intake issue closed as completed with no issue starting with From #{number}: "
                          "nothing to withdraw")
        withdrawn = [self.issue(int(i["number"])) for i in sorted(derived, key=lambda i: int(i["number"]))]
        if any(withdrawn) and not rules.record_line(data.get("comments")):
            self.plan.issues.append(IssuePlan(number, data.get("title") or "", "record"))

    def subject(self, subject: str) -> Plan:
        self.plan.subject = subject
        if ITEM.match(subject):
            item = next((i for i in self.items if i.id == subject), None)
            if item is None:
                raise Refused(f"no roadmap row {subject} in {rules.ROADMAP}")
            self.item(item)
        elif ISSUE.match(subject):
            number = int(ISSUE.match(subject).group(1))
            data = self.gh.view(number)
            if INTAKE_LABEL in labels(data):
                self.intake(number, data)
            else:
                item = self.row_of(number)
                if item and roadmap_rules.is_epic(item):
                    self.item(item)
                else:
                    self.issue(number, item)
        elif JIRA_KEY.match(subject):
            marker = f"<!-- jira:start {subject} -->"
            found = [i for i in self.gh.issues(INTAKE_LABEL) if marker in (i.get("body") or "")]
            if not found:
                raise Refused(f"no {INTAKE_LABEL} issue holds {subject}: name the issue or the roadmap row "
                              "(the Jira lookup of other keys comes with US-38)")
            number = int(found[0]["number"])
            self.intake(number, self.gh.view(number))
        else:
            raise Refused(f"{subject!r} is no issue (#12), roadmap row (E8, US-40, T-52) or Jira key (ABC-12)")
        return self.plan


# --- output and actions ------------------------------------------------------------------


def describe(plan: Plan) -> str:
    lines = [f"Withdrawal of {plan.subject}: {plan.line}"]
    pulls = [(issue.number, pull) for issue in plan.issues for pull in issue.pulls]
    for number, pull in pulls:
        lines.append(f"  close pull request #{pull} (work of #{number}) with the record")
    for issue in plan.issues:
        if issue.action == "close":
            lines.append(f"  then close issue #{issue.number} ({issue.title}) as not planned with the record")
        elif issue.action == "record":
            lines.append(f"  then add the record to issue #{issue.number} ({issue.title}), which stays closed")
    for row in plan.rows:
        lines.append(f"  af-roadmap: set the row {row['id']} dropped with Notes \"{row['notes']}\" "
                     "(a docs/ roadmap pull request merged through af-merge)")
    lines += [f"  kept: {kept}" for kept in plan.kept]
    lines += [f"  refused: {entry['subject']}: {entry['reason']}" for entry in plan.refused]
    if not plan.has_work():
        lines.append("Nothing to withdraw.")
    return "\n".join(lines)


def execute(gh: GitHub, plan: Plan, comment: str) -> list[str]:
    """Pull requests first, then the issues; raises RuntimeError naming what was done."""
    done: list[str] = []
    try:
        for issue in plan.issues:
            for pull in issue.pulls:
                gh.run(["pr", "close", str(pull), "--comment", comment])
                done.append(f"closed pull request #{pull}")
        for issue in plan.issues:
            if issue.action == "close":
                gh.run(["issue", "close", str(issue.number), "--reason", "not planned", "--comment", comment])
                done.append(f"closed issue #{issue.number} as not planned")
            elif issue.action == "record":
                gh.run(["issue", "comment", str(issue.number), "--body", comment])
                done.append(f"recorded the withdrawal on issue #{issue.number}")
    except RuntimeError as error:
        raise RuntimeError(f"{error}; done before the failure: {', '.join(done) or 'nothing'}") from None
    return done


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="withdraw work asked for in the chat (core FR-51, ADR-0082)")
    parser.add_argument("subject", help="#12, E8, US-40, T-52 or a Jira key held by an af-intake issue")
    parser.add_argument("--reason", required=True)
    parser.add_argument("--on-behalf-of", default=None, help="who asked for the withdrawal, when not the gh user")
    parser.add_argument("--yes", action="store_true", help="carry it out (only after the person's confirmation)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--repo", default=None, help="OWNER/NAME (default: the current repository)")
    parser.add_argument("--roadmap-ref", default=rules.DEFAULT_REF, help=f"where the roadmap is read (default {rules.DEFAULT_REF})")
    args = parser.parse_args(argv)
    if not args.reason.strip():
        print("withdraw: --reason is empty: ask for the reason", file=sys.stderr)
        return 1
    try:
        gh = GitHub(args.repo)
        login = gh.login()
        permission = gh.permission(login)
        if permission not in WRITE:
            raise Refused(f"@{login} has {permission} access to {gh.repo}; a withdrawal needs write access (ADR-0082)")
        line = rules.notes(login, args.reason, args.on_behalf_of)
        plan = Planner(gh, roadmap_text(args.roadmap_ref), login, line).subject(args.subject.strip())
    except Refused as refusal:
        print(f"withdraw: refused: {refusal}", file=sys.stderr)
        return 1
    except (RuntimeError, KeyError, TypeError, AttributeError) as error:
        print(f"withdraw: cannot read: {error}", file=sys.stderr)
        return 2
    print(json.dumps(asdict(plan), indent=2) if args.json else describe(plan))
    if not plan.has_work():
        return 1
    if not args.yes:
        if not args.json:
            print("Nothing changed: run it again with --yes after the person confirms.")
        return 0
    try:
        done = execute(gh, plan, rules.record(login, args.reason, args.on_behalf_of))
    except RuntimeError as error:
        print(f"withdraw: stopped: {error}", file=sys.stderr)
        return 3
    print("Done: " + "; ".join(done or ["nothing on GitHub"]) + (
        f". Next: af-roadmap sets {', '.join(r['id'] for r in plan.rows)} dropped." if plan.rows else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
