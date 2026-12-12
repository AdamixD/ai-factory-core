#!/usr/bin/env python3
"""accept_records – record the maintainer's acceptance or rejection of ADRs, CRs and FRs (core spec 694, ADR-0121).

Usage: python3 scripts/accept_records.py ID [ID ...] --words TEXT [--question TEXT] [--reject]
           [--item #N|ROW] [--evidence #PR] [--edit FR-NN OLD NEW]... [--no-amend FR-NN]...
           [--date YYYY-MM-DD] [--co-author "NAME <ADDRESS>"] [--footer LINE] [--repo OWNER/NAME] [--json]
           [--yes]

ID is `ADR-NNNN`, `CR-NNN`, `FR-NN` or `NFR-NN`. Statuses come only from the maintainer: the command refuses
without the maintainer's own words (`--words`, quoted verbatim, in the maintainer's language), and the lead runs
it in the session where the maintainer said them (core ADR-0100); a worker never does.

It plans from `origin/develop` (fetched first). Without `--yes` it prints the plan and changes nothing:
- the edits: each ADR's `status` and `decision-date` and its index row (an accepted ADR that supersedes others
  marks them `superseded`); each CR's status; the rows a CR replaces (`deprecated (→ FR-NN)`) or withdraws; the
  FRs named among the IDs (`accepted`, or `implemented` with `--evidence #PR`); and each FR a `change` CR amends
  in place, by the CR's quoted text (`"A" becomes "B"`, `"A" gains "X"`, `gains: "X"`; `…` in A matches the
  shortest text) or `--edit FR-NN OLD NEW`, its Source gaining `CR-NNN (<item>; <ADRs>), accepted <date>,
  implemented by #<pr>` and its status kept;
- the FRs a CR adds that stay `proposed` because the words do not name them;
- the Task "Record the acceptance of …" (or "… rejection of …", parent: the epic of the item's roadmap row,
  else the current epic), the comment with the words under the item's issue, the branch
  `docs/<task>-<accept|reject>-<ids>`, the pull request's title and its lean description.
It refuses everything, before any write, on: no words, an unknown ID, a status that is not `proposed`, an item it
cannot determine, an amendment whose text does not occur exactly once, an FR the CR names with no operation (use
`--edit` or `--no-amend`), or a `gh` user without write access.

With `--yes` it opens (or reuses) the Task, comments once under the item's issue (marker
`<!-- af-accept-records #<task> -->`), creates the branch from `origin/develop` in its own worktree in the
temporary directory, writes the edits and reviews them mechanically: the files re-read as planned, the diff only
under `docs/adr/` and `docs/requirements/`, and `check_doc_ids.py`, `check_roadmap.py`, the citation tests where
they exist, then after the commit `check_spec_artifacts.py`, `check_commits.py` and `check_review_record.py`.
A pass writes `Review: round 1 at <sha>, verdict pass` with `Reviewers: scripts/accept_records.py (mechanical
check)` (core ADR-0121); it then pushes, opens the pull request and removes the worktree. A blocked review stops
before the push and keeps the worktree. The merge stays with `af-merge`.

Exit codes: 0 = the preview has something to do, or `--yes` opened the pull request; 1 = refused (nothing written);
2 = cannot read (gh, git, a register); 3 = a step of `--yes` failed or the review is blocked (the output names
what was done). Standard library only; products receive this file as a managed copy.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "ci"))

import check_consistency as consistency_rules  # noqa: E402  (the Task's title prefixes, exempt from no-row)
import check_doc_ids as doc_ids  # noqa: E402  (the one cell splitter and frontmatter reader)
import check_roadmap as roadmap_rules  # noqa: E402
import process_rules  # noqa: E402
import withdrawal_rules as gh_rules  # noqa: E402  (gh calls with their timeout)

INTEGRATION = process_rules.INTEGRATION
BASE = f"origin/{INTEGRATION}"
ADR_DIR = doc_ids.ADR_DIR.as_posix()
ADR_INDEX = doc_ids.ADR_INDEX.as_posix()
REQUIREMENTS = doc_ids.REQUIREMENTS.as_posix()
CHANGES = doc_ids.CHANGES.as_posix()
ROADMAP = roadmap_rules.ROADMAP.as_posix()
ALLOWED_PATHS = (ADR_DIR + "/", Path(REQUIREMENTS).parent.as_posix() + "/")
ACCEPT_PREFIX, REJECT_PREFIX = consistency_rules.ACCEPTANCE_PREFIXES
MARKER = "<!-- af-accept-records #{task} -->"
REVIEWERS = "scripts/accept_records.py (mechanical check)"
TITLE_LIMIT = 70
BRANCH_SLUG_LIMIT = 60
WRITE = ("admin", "maintain", "write")

ADR_ID = re.compile(r"^ADR-\d{4}$")
CR_ID = re.compile(r"^CR-\d{3,}$")
REQ_ID = re.compile(r"^(?:FR|NFR)-\d{2,}$")
ROW_ID = re.compile(r"^(?:E[1-9]\d*|US-\d{2,}|T-\d{2,})$")
ISSUE_REF = re.compile(r"#([1-9]\d*)")
ADR_REF = re.compile(r"(?<![\w:/-])ADR-\d{4}\b")
SPEC_DIR = re.compile(r"(?<![\w/.-])specs/(\d{3,})-[a-z0-9]+(?:-[a-z0-9]+)*")
ROADMAP_MENTION = re.compile(r"\broadmap (?:row |item )?(E[1-9]\d*|US-\d{2,}|T-\d{2,})\b")
CRITERION = re.compile(r"\b((?:FR|NFR)-\d{2,})'s criterion\b")
QUOTED = r'"([^"]+)"'
BECOMES = re.compile(QUOTED + r"\s+becomes\s+" + QUOTED)
GAINS_AFTER = re.compile(QUOTED + r"\s+gains:?\s+" + QUOTED)
GAINS_END = re.compile(r"(?<![\"\w])gains:?\s+" + QUOTED)
ELLIPSIS = "…"


class Refusal(Exception):
    """The whole request is refused (exit 1); the message names what settles it."""


class Unreadable(Exception):
    """gh, git or a register could not be read (exit 2)."""


class StepFailed(Exception):
    """A step of --yes failed or the review is blocked (exit 3)."""


# --- the request -------------------------------------------------------------------


@dataclass
class Request:
    ids: list[str]
    words: str
    mode: str = "accept"  # accept | reject
    question: str = ""
    item: str = ""
    evidence: int | None = None
    edits: list[tuple[str, str, str]] = field(default_factory=list)
    no_amend: list[str] = field(default_factory=list)
    date: str = ""
    co_author: str = ""
    footer: str = ""

    @property
    def adrs(self) -> list[str]:
        return [i for i in self.ids if ADR_ID.match(i)]

    @property
    def crs(self) -> list[str]:
        return [i for i in self.ids if CR_ID.match(i)]

    @property
    def reqs(self) -> list[str]:
        return [i for i in self.ids if REQ_ID.match(i)]

    @property
    def verb(self) -> str:
        return "accepted" if self.mode == "accept" else "rejected"


def id_key(ident: str) -> tuple[int, int, str]:
    kind = 0 if ident.startswith("ADR-") else 1 if ident.startswith("CR-") else 2
    return kind, int(ident.rsplit("-", 1)[1]), ident


def joined(ids: list[str]) -> str:
    """`A`, `A and B`, `A, B and C`."""
    return ids[0] if len(ids) == 1 else f"{', '.join(ids[:-1])} and {ids[-1]}"


# --- reading the records at a revision -------------------------------------------


def git(root: Path, *args: str, check: bool = True) -> str:
    try:
        done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    except FileNotFoundError:
        raise Unreadable("git is not installed") from None
    if check and done.returncode != 0:
        detail = next((line.strip() for line in done.stderr.splitlines() if line.strip()), f"exit {done.returncode}")
        raise Unreadable(f"git {' '.join(args[:2])}: {detail}")
    return done.stdout


def git_paths(root: Path, *args: str) -> list[str]:
    """Paths git prints one per line, unquoted (process_rules.git_paths, core.quotepath=off)."""
    try:
        return process_rules.git_paths(*args, cwd=root)
    except (subprocess.CalledProcessError, ValueError) as error:
        raise Unreadable(f"git {' '.join(args[:2])}: {error}") from None


def changed_paths(root: Path, *paths: str) -> list[str]:
    """The paths `git status` shows changed or untracked (limited to `paths` when given), unquoted."""
    try:
        text = process_rules.git_text("status", "--porcelain", "--untracked-files=all", "--", *paths, cwd=root)
        return [process_rules.plain_path(line[3:]) for line in text.splitlines() if line]
    except (subprocess.CalledProcessError, ValueError) as error:
        raise Unreadable(f"git status: {error}") from None


class Source:
    """The repository's files at a revision (`origin/develop`), or a directory (`rev` None)."""

    def __init__(self, root: Path, rev: str | None) -> None:
        self.root, self.rev = root, rev
        self.cache: dict[str, str | None] = {}

    def read(self, path: str) -> str | None:
        if path not in self.cache:
            if self.rev is None:
                file = self.root / path
                self.cache[path] = file.read_text(encoding="utf-8") if file.is_file() else None
            else:
                done = subprocess.run(["git", "show", f"{self.rev}:{path}"], cwd=self.root, capture_output=True)
                self.cache[path] = done.stdout.decode("utf-8") if done.returncode == 0 else None
        return self.cache[path]

    def adr_files(self) -> dict[str, str]:
        """ADR-NNNN → path."""
        if self.rev is None:
            names = [p.name for p in (self.root / ADR_DIR).glob("ADR-*.md")]
        else:
            names = [Path(n).name for n in git_paths(self.root, "ls-tree", "--name-only", f"{self.rev}:{ADR_DIR}")]
        found: dict[str, str] = {}
        for name in names:
            if match := doc_ids.ADR_NAME.match(name):
                found[f"ADR-{match.group(1)}"] = f"{ADR_DIR}/{name}"
        return found


@dataclass
class Row:
    path: str
    line: int  # 1-based
    text: str
    cells: list[str]
    columns: dict[str, int]  # header name → cell index

    def cell(self, name: str) -> str:
        index = self.columns.get(name)
        return self.cells[index] if index is not None and index < len(self.cells) else ""


def table_rows(path: str, text: str, pattern: re.Pattern[str]) -> dict[str, Row]:
    """Rows matching `pattern` with their table's header columns (the line before `|---|`)."""
    lines = text.split("\n")
    rows: dict[str, Row] = {}
    columns: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        if not line.lstrip().startswith("|"):
            columns = {}
        elif doc_ids.SEPARATOR.match(line.strip()) and number > 1:
            columns = {}
            for index, name in enumerate(doc_ids.cells(lines[number - 2])):
                columns[name.split(" (")[0].strip()] = index
        elif match := pattern.match(line):
            rows[match.group(1)] = Row(path, number, line, doc_ids.cells(line), dict(columns))
    return rows


INDEX_PATTERN = re.compile(r"^\|\s*\[(ADR-\d{4})\]\(")
INDEX_STATUS = 2  # the index's Status cell (ADR | Title | Status | Refined by) when its header is not read


@dataclass
class Records:
    source: Source
    adr_paths: dict[str, str]
    reqs: dict[str, Row]
    crs: dict[str, Row]
    index: dict[str, Row]
    items: list | None  # roadmap items, None without a roadmap

    @classmethod
    def read(cls, source: Source) -> "Records":
        register = source.read(REQUIREMENTS)
        if register is None:
            raise Unreadable(f"{REQUIREMENTS} is missing")
        changes = source.read(CHANGES) or ""
        index = source.read(ADR_INDEX) or ""
        roadmap = source.read(ROADMAP)
        items = None
        if roadmap is not None:
            items, _ = roadmap_rules.parse_items(roadmap_rules.sections(roadmap.splitlines()))
        return cls(source, source.adr_files(), table_rows(REQUIREMENTS, register, doc_ids.REQ_ROW),
                   table_rows(CHANGES, changes, doc_ids.CR_ROW), table_rows(ADR_INDEX, index, INDEX_PATTERN), items)

    def adr(self, ident: str) -> tuple[str, str, dict[str, str]] | None:
        path = self.adr_paths.get(ident)
        text = self.source.read(path) if path else None
        return (path, text, doc_ids.frontmatter(text)) if path and text is not None else None


# --- editing lines ------------------------------------------------------------------


def set_cell(line: str, index: int, value: str) -> str:
    """The row with cell `index` replaced, everything else byte for byte (cells split as doc_ids.cells)."""
    parts = doc_ids.CELL_SPLIT.split(line)
    offset = 1 if parts and not parts[0].strip() else 0
    part = parts[index + offset]
    lead = part[: len(part) - len(part.lstrip())]
    trail = part[len(part.rstrip()):]
    parts[index + offset] = f"{lead}{value}{trail}"
    return "|".join(parts)


def set_field(text: str, key: str, value: str) -> str:
    """The frontmatter line `key:` set to `value` (empty value: `key:`)."""
    lines = text.split("\n")
    for number, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            break
        name, sep, _ = line.partition(":")
        if sep and name.strip() == key and not name.startswith((" ", "\t")):
            lines[number] = f"{key}: {value}" if value else f"{key}:"
            return "\n".join(lines)
    raise Refusal(f"the frontmatter has no `{key}:` line")


@dataclass
class Edit:
    path: str
    why: str
    old: str  # the whole file before (for a frontmatter) or the line before (for a row)
    new: str
    line: int = 0  # 1-based row line; 0 = the whole file


@dataclass
class Amendment:
    req: str
    kind: str  # becomes | gains-after | gains-end
    anchor: str
    text: str
    origin: str  # CR-NNN or --edit


def anchor_pattern(anchor: str) -> re.Pattern[str]:
    return re.compile(".*?".join(re.escape(part) for part in anchor.split(ELLIPSIS)), re.S)


def amendments_of(cr: str, change: str) -> dict[str, list[Amendment]]:
    """The quoted operations of a CR's Change cell, by the FR or NFR whose criterion they change."""
    found: dict[str, list[Amendment]] = {}
    mentions = list(CRITERION.finditer(change))
    for position, mention in enumerate(mentions):
        end = mentions[position + 1].start() if position + 1 < len(mentions) else len(change)
        part = change[mention.end():end]
        operations: list[tuple[int, Amendment]] = []
        taken: list[tuple[int, int]] = []
        for pattern, kind in ((BECOMES, "becomes"), (GAINS_AFTER, "gains-after")):
            for match in pattern.finditer(part):
                operations.append((match.start(), Amendment(mention.group(1), kind, match.group(1), match.group(2), cr)))
                taken.append(match.span())
        for match in GAINS_END.finditer(part):
            if not any(start <= match.start() < stop for start, stop in taken):
                operations.append((match.start(), Amendment(mention.group(1), "gains-end", "", match.group(1), cr)))
        found.setdefault(mention.group(1), []).extend(a for _, a in sorted(operations, key=lambda pair: pair[0]))
    return found


def apply_amendment(criterion: str, amendment: Amendment) -> str:
    """The criterion after one operation; Refusal when its anchor does not occur exactly once."""
    if amendment.kind == "gains-end":
        return f"{criterion}; {amendment.text}"
    matches = list(anchor_pattern(amendment.anchor).finditer(criterion))
    if len(matches) != 1:
        raise Refusal(f"{amendment.req}: the text \"{amendment.anchor}\" ({amendment.origin}) occurs {len(matches)} times "
                      f"in its criterion, not once: settle it with --edit {amendment.req} OLD NEW")
    match = matches[0]
    if amendment.kind == "becomes":
        return criterion[: match.start()] + amendment.text + criterion[match.end():]
    return criterion[: match.end()] + " " + amendment.text + criterion[match.end():]


# --- GitHub -----------------------------------------------------------------------


class GitHub:
    """The reads and writes of a record; every gh problem is an Unreadable or a StepFailed."""

    def __init__(self, repo: str | None) -> None:
        self.repo = repo or ""
        if not self.repo:
            data = self.read(["repo", "view", "--json", "nameWithOwner"])
            self.repo = str((data or {}).get("nameWithOwner") or "")
        if not self.repo:
            raise Unreadable("gh repo view named no repository")
        self.views: dict[int, dict] = {}

    def read(self, args: list[str]):
        try:
            return gh_rules.gh_json(args)
        except RuntimeError as error:
            raise Unreadable(str(error)) from None

    def scoped(self, args: list[str]) -> list[str]:
        return [*args, "--repo", self.repo]

    def run(self, args: list[str]) -> str:
        try:
            return gh_rules.gh_run(self.scoped(args))
        except RuntimeError as error:
            raise StepFailed(str(error)) from None

    def permission(self) -> str:
        login = (self.read(["api", "user"]) or {}).get("login")
        if not login:
            raise Unreadable("gh api user named no login")
        data = self.read(["api", f"repos/{self.repo}/collaborators/{login}/permission"]) or {}
        return str(data.get("permission") or "none")

    def issue(self, number: int) -> dict:
        if number not in self.views:
            data = self.read(self.scoped(["issue", "view", str(number), "--json",
                                          "number,title,state,issueType,comments,closedByPullRequestsReferences"]))
            if not isinstance(data, dict):
                raise Unreadable(f"unexpected gh output for issue #{number}")
            self.views[number] = data
        return self.views[number]

    def merged_pull(self, issue: int) -> tuple[int, str] | None:
        """The latest merged pull request into the integration branch that closed `issue`, with its merge SHA."""
        found: list[tuple[int, str]] = []
        for ref in self.issue(issue).get("closedByPullRequestsReferences") or []:
            number = ref.get("number") if isinstance(ref, dict) else None
            if not isinstance(number, int):
                continue
            pull = self.read(self.scoped(["pr", "view", str(number), "--json", "state,baseRefName,mergeCommit"])) or {}
            if pull.get("state") == "MERGED" and pull.get("baseRefName") == INTEGRATION:
                found.append((number, str((pull.get("mergeCommit") or {}).get("oid") or "")[:8]))
        return max(found) if found else None

    def open_issue(self, title: str) -> int | None:
        listed = self.read(self.scoped(["issue", "list", "--state", "open", "--search", f"{title} in:title",
                                        "--json", "number,title", "--limit", "50"])) or []
        return next((int(i["number"]) for i in listed if isinstance(i, dict) and i.get("title") == title), None)

    def open_pull(self, branch: str) -> dict | None:
        listed = self.read(self.scoped(["pr", "list", "--state", "open", "--head", branch,
                                        "--json", "number,url,headRefOid"])) or []
        return listed[0] if listed and isinstance(listed[0], dict) else None

    def create_task(self, title: str, body: str, parent: int | None) -> int:
        args = ["issue", "create", "--title", title, "--body", body]
        typed = [*args, "--type", "Task", *(["--parent", str(parent)] if parent else [])]
        try:
            out = self.run(typed)
        except StepFailed as error:
            if "IssueType" not in str(error) and "issue type" not in str(error).lower():
                raise
            out = self.run(args)  # the owner has no issue types (core ADR-0043)
        numbers = re.findall(r"/issues/(\d+)", out)
        if not numbers:
            raise StepFailed(f"gh issue create printed no issue URL: {out.strip()[:200]}")
        return int(numbers[-1])

    def comment(self, issue: int, body: str) -> None:
        self.run(["issue", "comment", str(issue), "--body", body])

    def create_pull(self, branch: str, title: str, body_file: Path) -> str:
        out = self.run(["pr", "create", "--base", INTEGRATION, "--head", branch, "--title", title,
                        "--body-file", str(body_file)])
        return next((line.strip() for line in out.splitlines() if "/pull/" in line), out.strip())


# --- planning -----------------------------------------------------------------------


@dataclass
class Item:
    label: str  # `US-55, #622` or `Bug #673`
    issue: int
    epic_issue: int | None = None
    pull: int | None = None
    merge_sha: str = ""


@dataclass
class Plan:
    mode: str
    ids: list[str]
    date: str
    edits: list[Edit] = field(default_factory=list)
    amended: dict[str, list[str]] = field(default_factory=dict)  # FR → descriptions of its text changes
    kept: dict[str, str] = field(default_factory=dict)  # amended FR → the status it keeps
    criteria: dict[str, tuple[str, str]] = field(default_factory=dict)  # amended FR → criterion before, after
    amend_from: dict[str, tuple[str, list]] = field(default_factory=dict)  # amended FR → its CR, its --edit pairs
    sources: dict[str, list[str]] = field(default_factory=dict)  # FR → the parts its Source gains
    statuses: dict[str, str] = field(default_factory=dict)  # ID → its new status
    stays_proposed: list[str] = field(default_factory=list)
    items: dict[int, Item] = field(default_factory=dict)  # issue → item, in order of first use
    task_title: str = ""
    task_parent: int | None = None
    task_existing: int | None = None
    words: str = ""
    question: str = ""
    co_author: str = ""
    footer: str = ""
    checks: list[dict] = field(default_factory=list)

    def item(self) -> Item:
        return next(iter(self.items.values()))


def item_of_row(records: Records, row) -> Item:
    if row.issue is None:
        raise Refusal(f"roadmap row {row.id} has no issue: pass --item #N")
    return Item(f"{row.id}, #{row.issue}", row.issue, epic_of(records, row))


def epic_of(records: Records, row) -> int | None:
    """The issue of the epic row that precedes `row` in its section, else of the current epic."""
    items = records.items or []
    if row is not None:
        if roadmap_rules.is_epic(row):
            return row.issue
        before = [i for i in items if i.horizon == row.horizon and i.line < row.line and roadmap_rules.is_epic(i)]
        if before:
            return before[-1].issue
    current = roadmap_rules.current_epic(items)
    return current.issue if current else None


def item_of_issue(records: Records, github: GitHub, number: int) -> Item:
    row = next((i for i in records.items or [] if i.issue == number), None)
    if row is not None:
        return item_of_row(records, row)
    kind = ((github.issue(number).get("issueType") or {}).get("name") or "").strip()
    return Item(f"{kind} #{number}" if kind else f"#{number}", number, epic_of(records, None))


def resolve_item(records: Records, github: GitHub, request: Request, ident: str) -> Item:
    if request.item:
        if match := ISSUE_REF.fullmatch(request.item.strip()) or re.fullmatch(r"([1-9]\d*)", request.item.strip()):
            return item_of_issue(records, github, int(match.group(1)))
        row = next((i for i in records.items or [] if i.id == request.item.strip()), None)
        if row is None:
            raise Refusal(f"--item {request.item}: no such roadmap row")
        return item_of_row(records, row)
    if ident in records.crs:
        issues = ISSUE_REF.findall(records.crs[ident].cell("Issue"))
        if not issues:
            raise Refusal(f"{ident} names no issue: pass --item #N")
        return item_of_issue(records, github, int(issues[-1]))
    for cr in request.crs:  # an ADR cited by a CR of the same call shares its item
        if cr in records.crs and ident in ADR_REF.findall(records.crs[cr].cell("Origin")):
            return resolve_item(records, github, request, cr)
    found = records.adr(ident)
    text = found[1] if found else ""
    specs = sorted(set(SPEC_DIR.findall(text)))  # the spec directory names its issue (core ADR-0004)
    if len(specs) == 1:
        return item_of_issue(records, github, int(specs[0]))
    rows = sorted(set(ROADMAP_MENTION.findall(text)))
    if len(rows) == 1 and (row := next((i for i in records.items or [] if i.id == rows[0]), None)):
        return item_of_row(records, row)
    citing = [i for i in records.items or [] if ident in ADR_REF.findall(f"{i.text} {i.notes}")]
    if not specs and not rows and len(citing) == 1:
        return item_of_row(records, citing[0])
    named = ", ".join([f"specs/{s}-…" for s in specs] + [f"roadmap {r}" for r in rows] + [i.id for i in citing])
    raise Refusal(f"{ident}: its item is unclear ({named or 'no spec, no roadmap row'}): pass --item #N or a row ID")


def requirement_parts(cell: str) -> list[tuple[str, str | None]]:
    """`<old> → <new>, <id>` (FR or NFR IDs) → [(old, new), (id, None)]."""
    parts = []
    for entry in cell.split(","):
        sides = [s.strip() for s in entry.split("→")]
        if sides and REQ_ID.match(sides[0]):
            parts.append((sides[0], sides[1] if len(sides) > 1 and REQ_ID.match(sides[1]) else None))
    return parts


class Planner:
    def __init__(self, records: Records, github: GitHub, request: Request) -> None:
        self.records, self.github, self.request = records, github, request
        self.plan = Plan(request.mode, sorted(request.ids, key=id_key), request.date, words=request.words,
                         question=request.question, co_author=request.co_author,
                         footer=request.footer)
        self.refusals: list[str] = []
        self.row_text: dict[str, str] = {}  # register rows (by ID) as planned
        self.row_status: dict[str, str] = {}
        self.source_parts: dict[str, list[str]] = {}

    def refuse(self, reason: str) -> None:
        if reason not in self.refusals:
            self.refusals.append(reason)

    def attempt(self, step) -> None:
        try:
            step()
        except Refusal as refusal:
            self.refuse(str(refusal))

    # --- requirements rows

    def req(self, ident: str) -> Row | None:
        row = self.records.reqs.get(ident)
        if row is None:
            self.refuse(f"{ident}: no row in {REQUIREMENTS}")
        return row

    def status_of(self, ident: str) -> str:
        return self.row_status.get(ident, self.records.reqs[ident].cell("Status"))

    def set_status(self, ident: str, status: str) -> None:
        self.row_status[ident] = status
        self.plan.statuses[ident] = status

    def add_source(self, ident: str, part: str) -> None:
        self.source_parts.setdefault(ident, []).append(part)
        self.plan.sources.setdefault(ident, []).append(part)

    def accept_req(self, ident: str) -> None:
        """A named FR's acceptance: accepted, or implemented with --evidence."""
        if self.request.evidence:
            self.set_status(ident, "implemented")
            self.add_source(ident, f"accepted by the maintainer {self.request.date}, implemented by #{self.request.evidence}")
        else:
            self.set_status(ident, "accepted")
            self.add_source(ident, f"accepted by the maintainer {self.request.date}")

    # --- the steps

    def run(self) -> Plan:
        request, records = self.request, self.records
        known = set(records.adr_paths) | set(records.crs) | set(records.reqs)
        for ident in request.ids:
            if ident not in known:
                self.refuse(f"{ident}: no such record on {BASE}")
        if self.refusals:
            return self.plan
        covered: set[str] = set()
        for ident in request.crs:
            self.attempt(lambda ident=ident: self.change_request(ident, covered))
        for ident in request.reqs:
            if ident in covered:
                continue
            if request.mode == "reject":
                self.refuse(f"{ident}: a requirement alone is not rejected here; withdraw it with af-requirements")
            elif self.status_of(ident) != "proposed":
                self.refuse(f"{ident} is `{self.status_of(ident)}`, not `proposed`")
            else:
                self.accept_req(ident)
        for ident in request.adrs:
            self.attempt(lambda ident=ident: self.decision(ident))
        unused = [r for r, _, _ in request.edits if r not in self.plan.amended] + \
                 [r for r in request.no_amend if r not in covered]
        for ident in unused:
            self.refuse(f"--edit/--no-amend {ident}: no change request of this call amends it in place")
        if not self.refusals:
            self.attempt(self.write_rows)
        if not self.refusals:
            self.attempt(self.github_part)
        return self.plan

    def remember_item(self, item: Item) -> Item:
        if item.issue not in self.plan.items:
            merged = self.github.merged_pull(item.issue)
            if merged:
                item.pull, item.merge_sha = merged
            self.plan.items[item.issue] = item
        return self.plan.items[item.issue]

    def change_request(self, ident: str, covered: set[str]) -> None:
        row = self.records.crs[ident]
        status = row.cell("Status")
        if status != "proposed":
            raise Refusal(f"{ident} is `{status}`, not `proposed`")
        self.plan.statuses[ident] = self.request.verb
        self.plan.edits.append(Edit(CHANGES, f"{ident} `{self.request.verb}`", row.text,
                                    set_cell(row.text, row.columns["Status"], self.request.verb), row.line))
        item = self.remember_item(resolve_item(self.records, self.github, self.request, ident))
        kind = row.cell("Type")
        parts = requirement_parts(row.cell("Requirements"))
        for old, new in parts:
            for ident_ in (old, new):
                if ident_ and self.req(ident_) is None:
                    return
        date = self.request.date
        if self.request.mode == "reject":
            added = [new for _, new in parts if new] + ([old for old, _ in parts] if kind == "add" else [])
            for req in added:
                covered.add(req)
                if self.status_of(req) == "proposed":
                    self.set_status(req, "deprecated")
                    self.add_source(req, f"withdrawn: rejected {date} ({ident})")
            return
        named = set(self.request.reqs)
        for req in [new for _, new in parts if new] + ([old for old, _ in parts] if kind == "add" else []):
            if req in named and self.status_of(req) != "proposed":
                raise Refusal(f"{req} is `{self.status_of(req)}`, not `proposed`: its wording cannot be accepted again")
        for old, new in parts:
            covered.add(old)
            if new:  # a replacement: the old row is deprecated; the new one only by its wording's acceptance
                covered.add(new)
                self.set_status(old, f"deprecated (→ {new})")
                if new in named and self.status_of(new) == "proposed":
                    self.accept_req(new)
                elif self.status_of(new) == "proposed":
                    self.plan.stays_proposed.append(new)
            elif kind == "withdraw":
                self.set_status(old, "deprecated")
                self.add_source(old, f"withdrawn: accepted {date} ({ident})")
            elif kind == "add":
                if old in named and self.status_of(old) == "proposed":
                    self.accept_req(old)
                elif self.status_of(old) == "proposed":
                    self.plan.stays_proposed.append(old)
            else:  # change without a successor: amended in place, its state kept
                self.amend(ident, old, row, item)

    def amend(self, cr: str, req: str, row: Row, item: Item) -> None:
        operations = amendments_of(cr, row.cell("Change")).get(req, [])
        operations += [Amendment(r, "becomes", old, new, "--edit") for r, old, new in self.request.edits if r == req]
        if not operations and req not in self.request.no_amend:
            raise Refusal(f"{req}: {cr} names it but quotes no change to its criterion (\"A\" becomes \"B\", gains \"X\"): "
                          f"pass --edit {req} OLD NEW, or --no-amend {req} when its text needs no change")
        reg = self.records.reqs[req]
        index = reg.columns.get("Acceptance criterion")
        if index is None:
            raise Refusal(f"{REQUIREMENTS}: the table of {req} has no 'Acceptance criterion' column")
        criterion = before = self.row_text_cells(req)[index]
        descriptions = []
        for operation in operations:
            criterion = apply_amendment(criterion, operation)
            descriptions.append(describe(operation))
        self.row_text[req] = set_cell(self.current_row(req), index, criterion)
        self.plan.amended[req] = descriptions
        self.plan.kept[req] = self.status_of(req)
        self.plan.criteria[req] = (before, criterion)
        self.plan.amend_from[req] = (cr, [(old, new) for r, old, new in self.request.edits if r == req])
        adrs = sorted(set(ADR_REF.findall(row.cell("Origin"))))
        label = item.label + (f"; {', '.join(adrs)}" if adrs else "")
        implemented = f", implemented by #{item.pull}" if item.pull else ""
        self.add_source(req, f"{cr} ({label}), accepted {self.request.date}{implemented}")

    def current_row(self, req: str) -> str:
        return self.row_text.get(req, self.records.reqs[req].text)

    def row_text_cells(self, req: str) -> list[str]:
        return doc_ids.cells(self.current_row(req))

    def write_rows(self) -> None:
        touched = sorted(set(self.row_status) | set(self.source_parts) | set(self.row_text),
                         key=lambda r: self.records.reqs[r].line)
        for req in touched:
            reg = self.records.reqs[req]
            line = self.current_row(req)
            if req in self.source_parts:
                source = doc_ids.cells(line)[reg.columns["Source"]]
                line = set_cell(line, reg.columns["Source"], "; ".join([source, *self.source_parts[req]]))
            if req in self.row_status:
                line = set_cell(line, reg.columns["Status"], self.row_status[req])
            what = []
            if req in self.row_status:
                what.append(f"`{self.row_status[req]}`")
            if req in self.plan.amended:
                what.append("criterion amended")
            if req in self.source_parts:
                what.append("Source extended")
            self.plan.edits.append(Edit(REQUIREMENTS, f"{req} {', '.join(what)}", reg.text, line, reg.line))

    def decision(self, ident: str) -> None:
        found = self.records.adr(ident)
        if found is None:
            raise Refusal(f"{ident}: its file cannot be read")
        path, text, front = found
        status = front.get("status", "")
        if status != "proposed":
            raise Refusal(f"{ident} is `{status}`, not `proposed`")
        verb, date = self.request.verb, self.request.date
        new = set_field(set_field(text, "status", verb), "decision-date", date)
        self.plan.edits.append(Edit(path, f"{ident} `status: {verb}`, `decision-date: {date}`", text, new))
        self.plan.statuses[ident] = verb
        self.index_row(ident, verb)
        if not self.plan.items:
            self.remember_item(resolve_item(self.records, self.github, self.request, ident))
        if self.request.mode != "accept":
            return
        for old in sorted(set(ADR_REF.findall(front.get("supersedes", "")))):
            old_found = self.records.adr(old)
            if old_found is None:
                raise Refusal(f"{ident} supersedes {old}, whose file cannot be read")
            old_path, old_text, _ = old_found
            old_new = set_field(set_field(old_text, "status", "superseded"), "superseded-by", ident)
            self.plan.edits.append(Edit(old_path, f"{old} `status: superseded`, `superseded-by: {ident}`", old_text, old_new))
            self.plan.statuses[old] = "superseded"
            self.index_row(old, "superseded")

    def index_row(self, ident: str, status: str) -> None:
        row = self.records.index.get(ident)
        if row is None:
            raise Refusal(f"{ident} has no row in {ADR_INDEX}")
        column = row.columns.get("Status", INDEX_STATUS)
        self.plan.edits.append(Edit(ADR_INDEX, f"{ident} index row `{status}`", row.text, set_cell(row.text, column, status),
                                    row.line))

    def github_part(self) -> None:
        plan = self.plan
        if not plan.items:
            raise Refusal("no item: pass --item #N")
        prefix = ACCEPT_PREFIX if plan.mode == "accept" else REJECT_PREFIX
        plan.task_title = f"{prefix} {joined(plan.ids)}"
        plan.task_parent = plan.item().epic_issue
        plan.task_existing = self.github.open_issue(plan.task_title)


def describe(amendment: Amendment) -> str:
    if amendment.kind == "becomes":
        return f"\"{amendment.anchor}\" becomes \"{amendment.text}\""
    if amendment.kind == "gains-after":
        return f"\"{amendment.anchor}\" gains \"{amendment.text}\""
    return f"gains \"{amendment.text}\" at its end"


# --- the texts --------------------------------------------------------------------


def task_ref(task: int | None) -> str:
    return f"#{task}" if task else "#<task>"


def branch_name(plan: Plan, task: int | None) -> str:
    verb = plan.mode
    slug = f"{verb}-" + "-".join(i.lower() for i in plan.ids)
    if len(slug) > BRANCH_SLUG_LIMIT:
        slug = slug[:BRANCH_SLUG_LIMIT].rsplit("-", 1)[0]
    return f"docs/{task if task else '<task>'}-{slug}"


def title_of(plan: Plan, task: int | None) -> str:
    head = f"docs: {task_ref(task)} {plan.mode} "
    named = [i for i in plan.ids if not (REQ_ID.match(i) and i in plan.amended)]
    amended = sorted(plan.amended, key=id_key)
    deprecated = sorted((r for r, s in plan.statuses.items() if REQ_ID.match(r) and s.startswith("deprecated")),
                        key=id_key)
    tails = [f", amend {joined(amended)}" if amended else "", f", deprecate {joined(deprecated)}" if deprecated else ""]
    full = head + joined(named or plan.ids) + "".join(tails)
    if len(full) <= TITLE_LIMIT:
        return full
    short = head + joined(named or plan.ids)
    if len(short) <= TITLE_LIMIT:
        return short
    ids = named or plan.ids
    for keep in range(len(ids) - 1, 0, -1):
        candidate = head + ", ".join(ids[:keep]) + f" and {len(ids) - keep} more"
        if len(candidate) <= TITLE_LIMIT:
            return candidate
    return head + ids[0] + f" and {len(ids) - 1} more"


def quoted_words(plan: Plan) -> str:
    return f"\"{plan.words}\""


def comment_of(plan: Plan, task: int | None) -> str:
    question = f" (to the question \"{plan.question}\")" if plan.question else ""
    return (f"The maintainer {verb_of(plan)} {joined(plan.ids)} on {plan.date}, in the maintainer's own words: "
            f"{quoted_words(plan)}{question}. Recorded in {task_ref(task)}.\n\n"
            + MARKER.format(task=task if task else "<task>"))


def verb_of(plan: Plan) -> str:
    return f"{plan.mode}ed"


def task_body(plan: Plan) -> str:
    question = f" (to the question \"{plan.question}\")" if plan.question else ""
    lines = [f"The maintainer {verb_of(plan)} {joined(plan.ids)} ({item_phrase(plan)}) on {plan.date}, in the "
             f"maintainer's own words {quoted_words(plan)}{question}. Record them:"]
    lines += [f"- {edit.why}" for edit in plan.edits]
    lines += ["", "Recorded by `scripts/accept_records.py` (lean path)."]
    return "\n".join(lines)


def item_phrase(plan: Plan) -> str:
    phrases = []
    for item in plan.items.values():
        merged = f", merged in #{item.pull}" + (f" as `{item.merge_sha}`" if item.merge_sha else "") if item.pull else ""
        phrases.append(f"{item.label}{merged}")
    return "; ".join(phrases)


def body_of(plan: Plan, task: int | None, checks: list[dict], sha: str, files: int) -> str:
    verb = verb_of(plan)
    item = plan.item()
    lines = [f"Closes {task_ref(task)}", "", "Spec: lean path", "", "## What and why",
             f"The maintainer {verb} {joined(plan.ids)} ({item_phrase(plan)}) on {plan.date}, in the maintainer's own "
             f"words {quoted_words(plan)} (recorded under #{item.issue}). This records "
             f"{'them' if len(plan.ids) > 1 else 'it'}:"]
    lines += [f"- {edit.path}: {edit.why}." for edit in plan.edits]
    for req, descriptions in plan.amended.items():
        lines.append(f"- {req} amended in place as the change request says: {'; '.join(descriptions)}. "
                     f"{req} stays `{plan.kept.get(req, '')}`.")
    for req, parts in plan.sources.items():
        lines.append(f"- {req}: its Source gains \"{'; '.join(parts)}\".")
    deprecated = [r for r, s in plan.statuses.items() if REQ_ID.match(r) and s.startswith("deprecated")]
    lines.append("")
    if not any(REQ_ID.match(i) for i in plan.statuses) and not plan.amended:
        lines.append("No FR changes.")
    else:
        lines.append(f"{joined(deprecated)} {'is' if len(deprecated) == 1 else 'are'} deprecated." if deprecated
                     else "No FR is deprecated.")
    for req in plan.stays_proposed:
        lines.append(f"{req} stays `proposed`: the maintainer's words do not name it.")
    ids = []
    for ident in sorted(set(plan.ids) | set(plan.statuses) | set(plan.amended), key=id_key):
        if ident in plan.amended:
            ids.append(f"{ident} ({plan.statuses.get(ident, plan.kept.get(ident, ''))}, amended)")
        else:
            ids.append(f"{ident} ({plan.statuses.get(ident, verb)})")
    question = plan.question or f"{'Accept' if plan.mode == 'accept' else 'Reject'} {joined(plan.ids)}?"
    lines += ["", "## IDs", "; ".join(ids) + ".", "", "## Decisions",
              f"- Q: {question} → A: {'Yes' if plan.mode == 'accept' else 'Rejected'}, the maintainer, {plan.date} "
              f"({quoted_words(plan)}).", "", "## How it was checked"]
    if checks:
        lines.append("; ".join(f"`{c['name']}` {'passes' if c['ok'] else 'FAILS'}" for c in checks)
                     + f"; lean path ({files} files).")
    else:
        lines.append("(the checks run in --yes)")
    amended = "every FR change checked word for word against the change request's quoted text by " \
              "`scripts/accept_records.py`; " if plan.amended else ""
    lines += ["", f"Review summary: verdict pass; {amended}no overrides.", f"Reviewers: {REVIEWERS}", "",
              f"Review: round 1 at {sha or '<sha>'}, verdict pass"]
    if plan.footer:
        lines += ["", plan.footer]
    return "\n".join(lines) + "\n"


def context(before: str, after: str, around: int = 40) -> tuple[str, str]:
    """The changed part of a criterion before and after, with `around` characters of context."""
    start = 0
    while start < min(len(before), len(after)) and before[start] == after[start]:
        start += 1
    end = 0
    while end < min(len(before), len(after)) - start and before[-1 - end] == after[-1 - end]:
        end += 1

    def cut(text: str) -> str:
        left, right = max(0, start - around), len(text) - end + around
        return ("…" if left else "") + text[left:right] + ("…" if right < len(text) else "")
    return cut(before), cut(after)


def describe_plan(plan: Plan) -> str:
    lines = ["Plan (nothing changed – run again with --yes):"]
    for edit in plan.edits:
        lines.append(f"  {edit.path}: {edit.why}")
    for req, descriptions in plan.amended.items():
        for text in descriptions:
            lines.append(f"    {req}: {text}")
        old, new = context(*plan.criteria[req])
        lines += [f"    {req} old: {old}", f"    {req} new: {new}"]
    for req, parts in plan.sources.items():
        for part in parts:
            lines.append(f"    {req}: Source gains \"{part}\"")
    for req in plan.stays_proposed:
        lines.append(f"  {req} stays `proposed`: add {req} to the IDs to accept its wording")
    task = plan.task_existing
    parent = f", parent #{plan.task_parent}" if plan.task_parent else ""
    lines.append(f"  Task: \"{plan.task_title}\"" + (f" (reuses #{task})" if task else parent))
    for item in plan.items.values():
        lines.append(f"  comment under #{item.issue} ({item.label}):")
        lines += [f"    {line}" for line in comment_of(plan, task).splitlines() if line]
    lines.append(f"  branch: {branch_name(plan, task)}")
    lines.append(f"  title: {title_of(plan, task)}")
    lines += ["", "Description:", body_of(plan, task, [], "", 0)]
    return "\n".join(lines)


# --- acting -------------------------------------------------------------------------


def apply_edits(worktree: Path, edits: list[Edit]) -> list[str]:
    """Write the edits into the worktree; a file already as planned stays. Returns the paths written."""
    by_path: dict[str, list[Edit]] = {}
    for edit in edits:
        by_path.setdefault(edit.path, []).append(edit)
    written = []
    for path, group in by_path.items():
        file = worktree / path
        text = file.read_text(encoding="utf-8")
        new = text
        for edit in group:
            if edit.line == 0:
                if new == edit.old:
                    new = edit.new
                elif new != edit.new:
                    raise StepFailed(f"{path} changed on the branch since the plan; check the worktree {worktree}")
            else:
                lines = new.split("\n")
                current = lines[edit.line - 1] if edit.line <= len(lines) else None
                if current == edit.old:
                    lines[edit.line - 1] = edit.new
                elif current != edit.new:
                    raise StepFailed(f"{path}:{edit.line} changed on the branch since the plan; check the worktree {worktree}")
                new = "\n".join(lines)
        if new != text:
            file.write_text(new, encoding="utf-8")
            written.append(path)
    return written


def run_check(worktree: Path, name: str, command: list[str], env: dict | None = None) -> dict:
    # no __pycache__ in the worktree: a second run counts every file outside the plan (spec 694, R3-1)
    done = subprocess.run(command, cwd=worktree, capture_output=True, text=True,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(env or {})})
    detail = "\n".join(line for line in (done.stdout + done.stderr).splitlines()
                       if "FAIL" in line or line.startswith("  - ") or "Error" in line)[:2000]
    return {"name": name, "ok": done.returncode == 0, "detail": detail}


def verify_files(worktree: Path, plan: Plan) -> list[str]:
    """The files re-read as planned: each edit's new text present, each amendment's replaced text gone."""
    problems = []
    for edit in plan.edits:
        text = (worktree / edit.path).read_text(encoding="utf-8")
        if edit.line == 0:
            if text != edit.new:
                problems.append(f"{edit.path} is not as planned")
        elif text.split("\n")[edit.line - 1] != edit.new:
            problems.append(f"{edit.path}:{edit.line} is not as planned")
    problems += verify_amendments(worktree, plan)
    index = table_rows(ADR_INDEX, (worktree / ADR_INDEX).read_text(encoding="utf-8"), INDEX_PATTERN)
    for ident, status in plan.statuses.items():
        if ADR_ID.match(ident):
            path = next((e.path for e in plan.edits if e.path.startswith(f"{ADR_DIR}/{ident}-")), None)
            front = doc_ids.frontmatter((worktree / path).read_text(encoding="utf-8")) if path else {}
            row = index.get(ident)
            if front.get("status") != status or row is None or row.cell("Status") != status:
                problems.append(f"{ident}: frontmatter and index row are not both `{status}`")
    return problems


def verify_amendments(worktree: Path, plan: Plan) -> list[str]:
    """Each amended criterion, re-derived from the change request as the branch holds it: the quoted new text is
    there, the replaced text is gone (beyond what the new text itself holds), and the file says exactly that."""
    if not plan.amend_from:
        return []
    changes = table_rows(CHANGES, (worktree / CHANGES).read_text(encoding="utf-8"), doc_ids.CR_ROW)
    register = table_rows(REQUIREMENTS, (worktree / REQUIREMENTS).read_text(encoding="utf-8"), doc_ids.REQ_ROW)
    problems = []
    for req, (cr, edits) in plan.amend_from.items():
        operations = amendments_of(cr, changes[cr].cell("Change")).get(req, [])
        operations += [Amendment(req, "becomes", old, new, "--edit") for old, new in edits]
        criterion = plan.criteria[req][0]
        try:
            for operation in operations:
                pattern = anchor_pattern(operation.anchor) if operation.anchor else None
                before = len(pattern.findall(criterion)) if pattern else 0
                criterion = apply_amendment(criterion, operation)
                if operation.text not in criterion:
                    problems.append(f"{req}: \"{operation.text}\" is missing")
                if pattern and operation.kind == "becomes" and \
                        len(pattern.findall(criterion)) != before - 1 + len(pattern.findall(operation.text)):
                    problems.append(f"{req}: \"{operation.anchor}\" is still there")
        except Refusal as refusal:
            problems.append(str(refusal))
        final = register[req].cell("Acceptance criterion") if req in register else None
        if final != criterion:
            problems.append(f"{req}: its criterion is not the change request's text")
    return problems


def citation_tests(worktree: Path) -> list[str] | None:
    names = [n for n in ("test_core_citations.py", "test_deprecated_citations.py") if (worktree / "scripts/tests" / n).is_file()]
    return [sys.executable, "-m", "unittest", *[f"scripts/tests/{n}" for n in names]] if names else None


STEPS = ("the Task", "the comment", "the branch", "the edits", "the review", "the commit", "the push",
         "the pull request")


def kept_worktree(root: Path, branch: str) -> Path | None:
    """The worktree that already holds `branch` (a run that stopped keeps it), if its directory still exists."""
    path = None
    for line in git(root, "worktree", "list", "--porcelain", check=False).splitlines():
        if line.startswith("worktree "):
            path = Path(line[len("worktree "):])
        elif line == f"branch refs/heads/{branch}" and path is not None and path.is_dir():
            return path
    return None


def execute(root: Path, github: GitHub, plan: Plan, out) -> dict:
    """--yes: Task, comment, worktree, edits, review, commit, push, pull request. Returns the pull request.

    A failure names what was done (the lines printed so far) and what is left; a second run reuses the Task, the
    comment, the branch and its kept worktree."""
    done: list[str] = []
    try:
        return run_steps(root, github, plan, out, done)
    except (StepFailed, Unreadable) as error:
        left = [step for step in STEPS if step not in done]
        raise StepFailed(f"{error}; left: {', '.join(left)}; run the same command again to go on") from None


def run_steps(root: Path, github: GitHub, plan: Plan, out, done: list[str]) -> dict:
    task = plan.task_existing
    if task:
        out(f"task #{task} (reused)")
    else:
        task = github.create_task(plan.task_title, task_body(plan), plan.task_parent)
        out(f"task #{task}" + (f" (parent #{plan.task_parent})" if plan.task_parent else ""))
    done.append("the Task")
    marker = MARKER.format(task=task)
    for item in plan.items.values():
        comments = github.issue(item.issue).get("comments") or []
        if any(marker in (c.get("body") or "") for c in comments if isinstance(c, dict)):
            out(f"comment on #{item.issue} (already there)")
        else:
            github.comment(item.issue, comment_of(plan, task))
            out(f"comment on #{item.issue}")
    done.append("the comment")
    branch, title = branch_name(plan, task), title_of(plan, task)
    existing = github.open_pull(branch)
    worktree = kept_worktree(root, branch)
    if worktree is None:
        scratch = Path(tempfile.mkdtemp(prefix="accept-records-"))
        worktree = scratch / f"accept-records-{task}"
        local = git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False).strip()
        remote = git(root, "ls-remote", "--heads", "origin", branch, check=False).strip()
        if local:
            git(root, "worktree", "add", str(worktree), branch)
        elif remote:
            git(root, "fetch", "--quiet", "origin", branch)
            git(root, "worktree", "add", "-b", branch, str(worktree), f"origin/{branch}")
        else:
            git(root, "worktree", "add", "-b", branch, str(worktree), BASE)
        out(f"branch {branch} in {worktree}")
    else:
        out(f"branch {branch} in {worktree} (kept by an earlier run)")
        planned = {edit.path for edit in plan.edits}
        stray = [path for path in changed_paths(worktree) if path not in planned]
        if stray:  # the review must judge exactly what is pushed
            raise StepFailed(f"the kept worktree {worktree} has changes outside the planned files: {', '.join(stray)}; "
                             f"settle the cause on {INTEGRATION}, then remove the worktree or discard those changes")
        if not git(worktree, "rev-list", f"{BASE}..HEAD").strip():  # no commit of its own: start again from the base
            git(worktree, "reset", "--quiet", "--hard", BASE)
    done.append("the branch")
    apply_edits(worktree, plan.edits)
    done.append("the edits")
    checks: list[dict] = []
    problems = verify_files(worktree, plan)
    checks.append({"name": "the files as planned", "ok": not problems, "detail": "; ".join(problems)})
    py = sys.executable
    checks.append(run_check(worktree, "check_doc_ids.py", [py, "scripts/ci/check_doc_ids.py", "--base", BASE]))
    checks.append(run_check(worktree, "check_roadmap.py", [py, "scripts/ci/check_roadmap.py", "--head-branch", branch],
                            {roadmap_rules.BODY_VARIABLE: body_of(plan, task, [], "<sha>", 0)}))
    if tests := citation_tests(worktree):
        checks.append(run_check(worktree, "the citation tests", tests))
    ok = all(c["ok"] for c in checks)
    planned = sorted({edit.path for edit in plan.edits})
    if ok and changed_paths(worktree, *planned):  # this run's edits or a blocked run's
        message = title + (f"\n\nCo-Authored-By: {plan.co_author}" if plan.co_author else "")
        git(worktree, "add", "--", *planned)
        git(worktree, "commit", "--quiet", "-m", message)
    if ok:
        done.append("the commit")
    sha = git(worktree, "rev-parse", "--short=8", "HEAD").strip()
    paths = git_paths(worktree, "diff", "--name-only", f"{BASE}...HEAD")
    if ok:
        outside = [p for p in paths if not p.startswith(ALLOWED_PATHS)]
        checks.append({"name": "the diff only under docs/adr/ and docs/requirements/", "ok": bool(paths) and not outside,
                       "detail": ", ".join(outside) or ("" if paths else "nothing changed")})
        ok = checks[-1]["ok"]
    if ok:
        env = {"PR_BODY": body_of(plan, task, checks, sha, len(paths))}
        checks.append(run_check(worktree, "check_spec_artifacts.py", [py, "scripts/ci/check_spec_artifacts.py", "--base", BASE,
                                                                     "--head-branch", branch]))
        checks.append(run_check(worktree, "check_commits.py", [py, "scripts/ci/check_commits.py", "--title", title,
                                                               "--range", f"{BASE}..HEAD", "--head-branch", branch]))
        checks.append(run_check(worktree, "check_review_record.py", [py, "scripts/ci/check_review_record.py", "--base",
                                                                     BASE, "--head-branch", branch], env))
    plan.checks = checks
    for check in checks:
        detail = f" – {check['detail']}" if check["detail"] and not check["ok"] else ""
        out(f"check {check['name']}: {'ok' if check['ok'] else 'FAIL'}{detail}")
    failed = [c["name"] for c in checks if not c["ok"]]
    if failed:
        raise StepFailed(f"review blocked: {', '.join(failed)}; nothing pushed; the worktree stays at {worktree}")
    done.append("the review")
    body = body_of(plan, task, checks, sha, len(paths))
    git(worktree, "push", "--quiet", "-u", "origin", branch)
    out("pushed")
    done.append("the push")
    head = git(worktree, "rev-parse", "HEAD").strip()
    if existing:
        number, url = int(existing["number"]), str(existing.get("url") or "")
        out(f"pull request #{number} {url} (already open) at {head}")
    else:
        with tempfile.TemporaryDirectory(prefix="accept-records-body-") as folder:
            body_file = Path(folder) / "body.md"
            body_file.write_text(body, encoding="utf-8")
            url = github.create_pull(branch, title, body_file)
        numbers = re.findall(r"/pull/(\d+)", url)
        number = int(numbers[-1]) if numbers else 0
        out(f"pull request #{number} {url} at {head}")
    done.append("the pull request")
    removed = subprocess.run(["git", "worktree", "remove", "--force", str(worktree)], cwd=root, capture_output=True)
    if removed.returncode != 0:
        out(f"warning: the worktree {worktree} could not be removed; remove it with git worktree remove")
    elif (scratch := worktree.parent).name.startswith("accept-records-") and not any(scratch.iterdir()):
        shutil.rmtree(scratch, ignore_errors=True)  # this run's temporary parent, or the kept one of an earlier run
    out(f"Next: af-merge {number}")
    return {"number": number, "url": url, "head": head, "task": task, "branch": branch}


# --- main ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("ids", nargs="+", help="ADR-NNNN, CR-NNN, FR-NN or NFR-NN")
    parser.add_argument("--words", default="", help="the maintainer's own words, verbatim (required)")
    parser.add_argument("--question", default="", help="the question the words answered")
    parser.add_argument("--reject", action="store_true", help="record a rejection instead of an acceptance")
    parser.add_argument("--item", default="", help="the item that brought the records: #N or a roadmap row ID")
    parser.add_argument("--evidence", default="", help="#PR: the named FRs become implemented")
    parser.add_argument("--edit", nargs=3, action="append", default=[], metavar=("FR", "OLD", "NEW"),
                        help="replace OLD by NEW in the FR's criterion (… in OLD matches the shortest text)")
    parser.add_argument("--no-amend", action="append", default=[], metavar="FR",
                        help="the change request names this FR without a change to its text")
    parser.add_argument("--date", default="", help="the decision date, YYYY-MM-DD (default today)")
    parser.add_argument("--co-author", default="", help="the Co-Authored-By trailer of the commit (an agent)")
    parser.add_argument("--footer", default="", help="the last line of the description (an agent's attribution)")
    parser.add_argument("--repo", help="OWNER/NAME (default: gh's repository)")
    parser.add_argument("--json", action="store_true", help="print the plan and the results as JSON")
    parser.add_argument("--yes", action="store_true", help="execute the plan up to the open pull request")
    return parser.parse_args(argv)


def request_of(args: argparse.Namespace) -> Request:
    problems = []
    ids = [i.strip() for i in args.ids]
    for ident in ids:
        if not (ADR_ID.match(ident) or CR_ID.match(ident) or REQ_ID.match(ident)):
            problems.append(f"{ident!r} is not ADR-NNNN, CR-NNN, FR-NN or NFR-NN")
    if len(set(ids)) != len(ids):
        problems.append("an ID is named twice")
    if not args.words.strip():
        problems.append("--words is missing: statuses come only from the maintainer's own words, quoted verbatim "
                        "(core ADR-0100)")
    date = args.date or datetime.date.today().isoformat()
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        problems.append(f"--date {date!r} is not YYYY-MM-DD")
    evidence = None
    if args.evidence:
        match = ISSUE_REF.fullmatch(args.evidence.strip()) or re.fullmatch(r"([1-9]\d*)", args.evidence.strip())
        if not match:
            problems.append(f"--evidence {args.evidence!r} is not #<pull request>")
        else:
            evidence = int(match.group(1))
        if args.reject:
            problems.append("--evidence has no meaning with --reject")
    for req, _, _ in args.edit:
        if not REQ_ID.match(req):
            problems.append(f"--edit {req}: not FR-NN or NFR-NN")
    if problems:
        raise Refusal("; ".join(problems))
    return Request(ids=ids, words=args.words.strip(), mode="reject" if args.reject else "accept", question=args.question.strip(),
                   item=args.item, evidence=evidence, edits=[tuple(e) for e in args.edit], no_amend=list(args.no_amend),
                   date=date, co_author=args.co_author.strip(), footer=args.footer.strip())


def plan_request(root: Path, github: GitHub, request: Request, rev: str | None = BASE) -> tuple[Plan, list[str]]:
    planner = Planner(Records.read(Source(root, rev)), github, request)
    plan = planner.run()
    return plan, planner.refusals


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path.cwd()
    lines: list[str] = []

    def out(line: str) -> None:
        lines.append(line)
        if not args.json:
            print(line, flush=True)

    result: dict = {"mode": "reject" if args.reject else "accept", "ids": args.ids, "plan": None, "refusals": [],
                    "done": lines, "pull_request": None, "review": None}

    def finish(code: int) -> int:
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return code

    plan: Plan | None = None
    try:
        request = request_of(args)
        fetched = subprocess.run(["git", "fetch", "--quiet", "origin", INTEGRATION], cwd=root, capture_output=True)
        if fetched.returncode != 0:
            print(f"warning: git fetch origin {INTEGRATION} failed; planning from the last fetched {BASE}",
                  file=sys.stderr)
        git(root, "rev-parse", "--verify", "--quiet", BASE)
        github = GitHub(args.repo)
        permission = github.permission()
        if permission not in WRITE:
            raise Refusal(f"the gh user has `{permission}` access to {github.repo}; recording needs write")
        plan, refusals = plan_request(root, github, request)
        result["plan"] = {**asdict(plan), "edits": [asdict(e) for e in plan.edits]}
        if refusals:
            result["refusals"] = refusals
            for reason in refusals:
                print(f"Refused: {reason}", file=sys.stderr)
            return finish(1)
        if not args.yes:
            if not args.json:
                print(describe_plan(plan))
            return finish(0)
        result["pull_request"] = execute(root, github, plan, out)
        result["review"] = {"verdict": "pass", "checks": plan.checks}
        return finish(0)
    except Refusal as refusal:
        result["refusals"] = [str(refusal)]
        print(f"Refused: {refusal}", file=sys.stderr)
        return finish(1)
    except Unreadable as error:
        print(f"Cannot read: {error}", file=sys.stderr)
        return finish(2)
    except StepFailed as error:
        print(f"Stopped: {error}", file=sys.stderr)
        if plan is not None and plan.checks:
            result["review"] = {"verdict": "blocked", "checks": plan.checks}
        return finish(3)


if __name__ == "__main__":
    sys.exit(main())
