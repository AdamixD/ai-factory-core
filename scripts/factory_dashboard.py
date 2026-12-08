#!/usr/bin/env python3
"""factory dashboard – the dashboard contract `dashboard.json` (FR-33, FR-34, ADR-0062).

Usage: python3 scripts/factory_dashboard.py [--json | --output FILE] [--offline] [--root DIR]
                                            [--mode local|snapshot] [--port N] [--app DIR]

Without --json or --output it is `factory dashboard`, the local mode (US-21): a standard-library
server on 127.0.0.1 serves the built application (dashboard/dist, `npm run build` in dashboard/)
and builds `dashboard.json` on every request – the page asks every 5 s while it is visible –
with GitHub read at most once a minute (GitHubCache). It refuses to start when the application
is not built and prints the build command.

Builds one versioned document (schema 1, described by dashboard/dashboard.schema.json) from
what the repository holds and, through `gh`, from GitHub:
- `status`: the state document of scripts/factory_status.py of the same run (FR-22);
- the stage, the roadmap items with their horizons and pull requests, the registers (FR and
  NFR, ADR, CR), the spec directories with their artefacts, tasks and review rounds;
- the merged changes of the integration branch (squash subjects of the merge train) and the
  latest release tag with the changes since it;
- with GitHub: the open pull requests (CI state, review verdict from the `af-review` comment,
  files, Spec Kit artefacts), the open deferred-findings issues and bugs, the repository's URL
  and visibility; without it `github.available` is false with the reason (FR-22);
- the collisions of open pull requests (`conflict`, `union`, `same-item`);
- the knowledge graph: typed nodes and the edges computed from the IDs the documents cite
  (FR-34).

Never writes in the repository (`--output` writes the named file only). Deterministic apart from
`generated.at` (`SOURCE_DATE_EPOCH` fixes it). Exit code 0 when the state was read, 2 when DIR is
not a git repository with a profile. Standard library only. `build()` takes a `GitHubCache` so a
caller that rebuilds every few seconds (the local mode of US-21) calls `gh` at most once a
minute.
"""

from __future__ import annotations

import argparse
import fnmatch
import functools
import threading
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ci"))

import check_review_record as review_rules  # noqa: E402
import check_roadmap as roadmap_rules  # noqa: E402
import check_spec_artifacts as path_rules  # noqa: E402
import factory_status as status_rules  # noqa: E402
import process_rules  # noqa: E402  (paths from git: core.quotepath=off, #203 E-3)
import review_summary  # noqa: E402

SCHEMA = 1
MODES = ("local", "snapshot")
INTEGRATION = "develop"
ADR_DIR = Path("docs/adr")
CHANGES = Path("docs/requirements/changes.md")
SPECS = Path("specs")
GITATTRIBUTES = Path(".gitattributes")
SINCE_LIMIT = 100
PR_LIMIT = 100
ISSUE_LIMIT = 200
FILES_LIMIT = 100  # gh lists at most 100 files of a pull request
GITHUB_TTL = 60.0  # seconds (ADR-0062: GitHub data at most every 60 s)
GH_TIMEOUT = status_rules.GH_TIMEOUT
# IDs a document can cite; `vault:ADR-…` names the maintainer's design vault, not this repository.
CITED = re.compile(r"(?<![\w:-])(FR-\d{2,}|NFR-\d{2,}|ADR-\d{4}|CR-\d{3,}|E[1-9]\d*|US-\d{2,}|T-\d{2,})(?![\w-])")
# Roadmap item IDs are local and short: ADRs and specs also use them for other things (the
# aesthetic rules E1–E10, a pilot product's US-05), so only the plan's own documents cite items.
ITEM_ID = re.compile(r"^(E[1-9]\d*|US-\d{2,}|T-\d{2,})$")
SUBJECT = re.compile(r"^(?P<type>[a-z]+)(?:\([^)]*\))?!?: #(?P<issue>[1-9]\d*)\b.*?(?: \(#(?P<pr>[1-9]\d*)\))?$")
MERGED_PR = re.compile(r" \(#([1-9]\d*)\)$")
SPEC_DIR = re.compile(r"^specs/([^/]+)/")
SPEC_NUMBER = re.compile(r"^(\d{3,})-")
VERDICT = re.compile(r"verdict \*\*([^*]+)\*\*")
GATE = re.compile(r"\*\*gate ([^*]+)\*\*")
REVIEW_ROUND = re.compile(r"round (\d+) at")
SEVERITIES = ("P0", "P1", "P2", "P3")
ITEM_KINDS = {"E": "epic", "US": "story", "T": "task"}


class GitHubCache:
    """Answers of `gh` kept for `ttl` seconds, by key (the local mode rebuilds every few seconds)."""

    def __init__(self, ttl: float = GITHUB_TTL, clock: Callable[[], float] = time.monotonic) -> None:
        self.ttl, self.clock = ttl, clock
        self.entries: dict[Any, tuple[float, Any]] = {}

    def get(self, key: Any, read: Callable[[], Any]) -> Any:
        now = self.clock()
        found = self.entries.get(key)
        if found and now - found[0] < self.ttl:
            return found[1]
        value = read()
        self.entries[key] = (now, value)
        return value


# --- helpers ---------------------------------------------------------------


def git(*args: str) -> str:
    return status_rules.git(*args)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def cited(text: str, items: bool = True) -> set[str]:
    """IDs named in `text`; without roadmap item IDs when `items` is false (ADRs and specs)."""
    return {ident for ident in CITED.findall(text) if items or not ITEM_ID.match(ident)}


def table_rows(text: str, prefix: str) -> list[list[str]]:
    return [roadmap_rules.cells(line) for line in text.splitlines() if line.startswith(f"| {prefix}")]


def union_patterns() -> list[str]:
    patterns = []
    for line in read(GITATTRIBUTES).splitlines():
        parts = line.split()
        # merge=union (products) and the register driver of core (#360) both merge parallel rows.
        if parts and not parts[0].startswith("#") and {"merge=union", "merge=register"} & set(parts[1:]):
            patterns.append(parts[0])
    return patterns


def is_union(path: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        if "/" in pattern.rstrip("/"):
            if fnmatch.fnmatchcase(path, pattern.lstrip("/")):
                return True
        elif fnmatch.fnmatchcase(path.rsplit("/", 1)[-1], pattern):
            return True
    return False


def remote_url() -> str | None:
    """The web URL of `origin` on GitHub, read without `gh` (links stay usable offline)."""
    found = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
    match = re.match(r"^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$",
                     found.stdout.strip())
    return f"https://github.com/{match.group(1)}" if found.returncode == 0 and match else None


def generated_at() -> str:
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    moment = datetime.fromtimestamp(int(epoch), timezone.utc) if epoch and epoch.isdigit() else datetime.now(timezone.utc)
    return moment.replace(microsecond=0).isoformat().replace("+00:00", "Z")


# --- repository ------------------------------------------------------------


def read_items() -> list[dict]:
    path = roadmap_rules.ROADMAP
    if not path.is_file():
        return []
    found = roadmap_rules.sections(path.read_text(encoding="utf-8").splitlines())
    items, _ = roadmap_rules.parse_items(found)
    titles = {}
    for horizon in roadmap_rules.HORIZONS + roadmap_rules.OPTIONAL_HORIZONS:
        for _, line in found.get(horizon, []):
            row = roadmap_rules.cells(line) if line.startswith("|") else []
            if len(row) == len(roadmap_rules.COLUMNS):
                titles[row[0]] = row[1]
    out = []
    for item in items:
        title = titles.get(item.id, "")
        out.append({
            "after": list(item.after),
            "cites": sorted((cited(f"{title} {item.notes}") | set(item.fr)) - {item.id}),
            "fr": list(item.fr),
            "horizon": item.horizon,
            "id": item.id,
            "issue": item.issue,
            "kind": ITEM_KINDS[item.id.split("-")[0] if "-" in item.id else "E"],
            "notes": item.notes,
            "pull_requests": [],
            "state": item.state,
            "title": title,
        })
    return out


def read_requirements() -> list[dict]:
    text = read(roadmap_rules.REGISTER)
    out = []
    for prefix, kind in (("FR-", "FR"), ("NFR-", "NFR")):
        for row in table_rows(text, prefix):
            if len(row) < 7:
                continue
            ident, title, priority, phase, acceptance, source, status = row[:7]
            out.append({"cites": sorted(cited(f"{acceptance} {source} {status}") - {ident}), "id": ident, "kind": kind,
                        "phase": phase, "priority": priority, "source": source, "status": status, "title": title})
    return sorted(out, key=lambda r: (r["kind"], r["id"]))


def frontmatter(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    if text.startswith("---\n"):
        for line in text[4:].split("\n---", 1)[0].splitlines():
            key, _, value = line.partition(":")
            values[key.strip()] = value.strip()
    return values


def read_adrs() -> list[dict]:
    out = []
    for path in sorted(ADR_DIR.glob("ADR-[0-9][0-9][0-9][0-9]-*.md")):
        text = path.read_text(encoding="utf-8")
        ident = path.name[:8]
        meta = frontmatter(text)
        heading = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), ident)
        title = heading[len(ident):].strip() if heading.startswith(ident) else heading
        out.append({"cites": sorted(cited(text, items=False) - {ident}), "date": meta.get("date") or None, "id": ident,
                    "path": path.as_posix(), "status": meta.get("status") or None, "title": title})
    return out


def read_changes() -> list[dict]:
    out = []
    for row in table_rows(read(CHANGES), "CR-"):
        if len(row) < 8:
            continue
        ident, change, kind, requirements, origin, impact, issue, status = row[:8]
        match = re.search(r"#([1-9]\d*)", issue)
        out.append({"cites": sorted(cited(" ".join(row[1:7])) - {ident}), "id": ident,
                    "issue": int(match.group(1)) if match else None,
                    "requirements": sorted(set(re.findall(r"N?FR-\d{2,}", requirements))), "status": status,
                    "title": change, "type": kind})
    return out


def review_rounds(text: str) -> list[dict]:
    dates = [m.group(2) for m in map(review_rules.ROUND.match, text.splitlines()) if m]
    out = []
    for found, date in zip(review_rules.rounds(text), dates):
        counts = {severity: 0 for severity in SEVERITIES}
        table = review_rules.findings_table(found.body)
        if table and review_rules.columns(table[0]):
            column = review_rules.columns(table[0])[0]
            for cells in table[1]:
                if len(cells) > column and cells[column] in counts:
                    counts[cells[column]] += 1
        verdict = found.lines.get("Verdict", "").removeprefix("Verdict:").strip() or None
        out.append({"axes": sorted(review_rules.axes_of(found.lines.get("Axes"))), "date": date, "findings": counts,
                    "number": found.number, "sha": found.sha, "verdict": verdict})
    return out


def read_specs() -> list[dict]:
    out = []
    if not SPECS.is_dir():
        return out
    for directory in sorted(p for p in SPECS.iterdir() if p.is_dir() and not p.name.startswith(".")):
        spec, plan = read(directory / "spec.md"), read(directory / "plan.md")
        heading = next((line[2:].strip() for line in spec.splitlines() if line.startswith("# ")), directory.name)
        marks = [m.group(1) for m in map(status_rules.TASK.match, read(directory / "tasks.md").splitlines()) if m]
        number = SPEC_NUMBER.match(directory.name)
        review = directory / "review.md"
        out.append({
            "artefacts": {name: (directory / f"{name}.md").is_file() for name in ("spec", "plan", "tasks", "review")},
            "cites": sorted(cited(f"{spec}\n{plan}", items=False)),
            "directory": directory.name,
            "issue": int(number.group(1)) if number else None,
            "pull_request": None,
            "review": review_rounds(review.read_text(encoding="utf-8")) if review.is_file() else [],
            "tasks": {"done": sum(1 for mark in marks if mark in "xX"), "total": len(marks)},
            "title": heading.split(":", 1)[1].strip() if heading.startswith("Feature Specification:") else heading,
        })
    return out


def history(ref: str) -> list[dict]:
    """Commits of `ref`, newest first: SHA, date, subject and the paths each added or changed."""
    # not git(): str.strip() treats the separators \x1e and \x1f as whitespace
    # paths as written (core.quotepath=off, UTF-8); a name git still quotes fails closed (#203 E-3)
    log = process_rules.git_text("log", "--no-renames", "--name-status", "--format=%x1e%H%x1f%cI%x1f%s", ref)
    out = []
    for record in log.split("\x1e")[1:]:
        head, _, body = record.partition("\n")
        sha, date, subject = head.split("\x1f", 2)
        changes = [(s, process_rules.plain_path(p))
                   for s, p in (line.split("\t", 1) for line in body.splitlines() if "\t" in line)]
        out.append({"added": [p for s, p in changes if s == "A"], "date": date, "paths": sorted({p for _, p in changes}),
                    "sha": sha, "subject": subject})
    return out


def integration_ref() -> str:
    return status_rules.base_ref(INTEGRATION) or "HEAD"


def read_history() -> tuple[list[dict], dict, dict[str, int]]:
    """(merged changes, release, spec directory → pull request that added it) of the integration branch."""
    ref = integration_ref()
    if not status_rules.git_ok("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"):
        return [], {"latest": None, "since": []}, {}
    commits = history(ref)
    # the newest release tag, wherever it is (the release merges develop into main and tags main,
    # ADR-0060); the changes since it are the integration branch's commits the tag does not contain
    tags = [t for t in git("tag", "--sort=-v:refname", "--list", "v*").splitlines() if t]
    latest, released = None, set()
    if tags:
        sha = git("rev-list", "-n", "1", tags[0])
        latest = {"date": git("log", "-1", "--format=%cI", sha), "sha": sha[:7], "tag": tags[0]}
        released = set(git("rev-list", sha).splitlines())
    merged, since, spec_prs = [], [], {}
    for commit in commits:
        match = SUBJECT.match(commit["subject"])
        pr = MERGED_PR.search(commit["subject"])
        entry = {"date": commit["date"], "files": commit["paths"], "issue": int(match.group("issue")) if match else None,
                 "pull_request": int(pr.group(1)) if pr else None, "sha": commit["sha"][:7], "subject": commit["subject"],
                 "type": match.group("type") if match else None}
        if commit["sha"] not in released and len(since) < SINCE_LIMIT:
            since.append({k: v for k, v in entry.items() if k != "files"})
        if entry["pull_request"] is not None:
            merged.append(entry)
            for path in commit["added"]:
                found = re.match(r"^specs/([^/]+)/spec\.md$", path)
                if found:
                    spec_prs.setdefault(found.group(1), entry["pull_request"])
    return merged, {"latest": latest, "since": since}, spec_prs


# --- GitHub ----------------------------------------------------------------


def empty_github(reason: str | None) -> dict:
    return {"available": False, "bugs": [], "deferred": [], "pull_requests": [], "reason": reason,
            "repository": None, "truncated": False}


def gh(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT)


def read_github(offline: bool) -> dict:
    """Raw GitHub answers (repository, open pull requests, open issues), or the reason they are missing."""
    if offline:
        return empty_github("offline")
    try:
        repo = gh("repo", "view", "--json", "url,visibility,nameWithOwner")
        prs = gh("pr", "list", "--state", "open", "--limit", str(PR_LIMIT), "--json",
                 "number,title,url,author,headRefName,isDraft,createdAt,updatedAt,statusCheckRollup,files,comments")
        issues = gh("issue", "list", "--state", "open", "--limit", str(ISSUE_LIMIT), "--json", "number,title,url,issueType")
        if issues.returncode != 0:  # a gh without issue types
            issues = gh("issue", "list", "--state", "open", "--limit", str(ISSUE_LIMIT), "--json", "number,title,url")
        for result in (repo, prs, issues):
            if result.returncode != 0:
                return empty_github(status_rules.first_line(result.stderr) or f"gh exited with {result.returncode}")
        found = empty_github(None)
        found.update({"available": True, "issues": json.loads(issues.stdout or "[]"),
                      "prs": json.loads(prs.stdout or "[]"), "repository": json.loads(repo.stdout or "{}")})
        return found
    except FileNotFoundError:
        return empty_github("gh (GitHub CLI) is not installed")
    except subprocess.TimeoutExpired:
        return empty_github(f"gh did not answer within {GH_TIMEOUT} s")
    except json.JSONDecodeError as error:
        return empty_github(f"unexpected gh output: {error}")


def review_of(comments: list[dict]) -> dict | None:
    bodies = [c.get("body") or "" for c in comments if (c.get("body") or "").startswith(review_summary.MARKER)]
    if not bodies:
        return None
    body = bodies[-1]
    verdict, gate, number = VERDICT.search(body), GATE.search(body), REVIEW_ROUND.search(body)
    return {"gate": gate.group(1).strip() if gate else None, "round": int(number.group(1)) if number else None,
            "verdict": verdict.group(1).strip() if verdict else None}


def lean(files: list[str]) -> bool:
    return bool(files) and all(f.startswith(path_rules.LEAN_PREFIX) or f in path_rules.LEAN_FILES for f in files)


def malformed(raw: dict) -> str | None:
    """Why the raw gh answers do not have the shape the script reads, or None."""
    if not isinstance(raw.get("repository"), dict):
        return "gh repo view did not return an object"
    for name, call in (("prs", "gh pr list"), ("issues", "gh issue list")):
        values = raw.get(name)
        if not isinstance(values, list) or not all(isinstance(v, dict) and isinstance(v.get("number"), int) for v in values):
            return f"{call} did not return a list of objects with a number"
    for pr in raw["prs"]:
        for key in ("files", "comments", "statusCheckRollup"):
            if not isinstance(pr.get(key) or [], list) or not all(isinstance(v, dict) for v in pr.get(key) or []):
                return f"gh pr list: {key} of #{pr['number']} is not a list of objects"
        if not isinstance(pr.get("author") or {}, dict):
            return f"gh pr list: author of #{pr['number']} is not an object"
    return None


def shape_github(raw: dict, items_by_issue: dict[int, str]) -> dict:
    if not raw["available"]:
        return empty_github(raw["reason"])
    problem = malformed(raw)
    if problem:
        return empty_github(f"unexpected gh output: {problem}")
    out = empty_github(None)
    out["available"] = True
    repo = raw["repository"] or {}
    out["repository"] = {"name": repo.get("nameWithOwner"), "url": repo.get("url"),
                         "visibility": (repo.get("visibility") or "").lower() or None}
    prs = []
    for pr in raw["prs"]:
        files = sorted({f.get("path") for f in pr.get("files") or [] if f.get("path")})
        match = status_rules.BRANCH.match(pr.get("headRefName") or "")
        issue = int(match.group(2)) if match else None
        specs = sorted({m.group(1) for m in map(SPEC_DIR.match, files) if m})
        spec = specs[0] if specs else None
        if len(files) >= FILES_LIMIT:
            out["truncated"] = True
        prs.append({
            "artefacts": ({name: f"specs/{spec}/{name}.md" in files for name in ("spec", "plan", "tasks", "review")}
                          if spec else None),
            "author": (pr.get("author") or {}).get("login"),
            "branch": pr.get("headRefName"),
            "checks": status_rules.checks(pr.get("statusCheckRollup") or []),
            "created_at": pr.get("createdAt"),
            "draft": bool(pr.get("isDraft")),
            "files": files,
            "issue": issue,
            "item": items_by_issue.get(issue) if issue else None,
            "number": pr["number"],
            "path": "lean" if lean(files) else "full",
            "review": review_of(pr.get("comments") or []),
            "spec": spec,
            "specs": specs,
            "title": pr.get("title") or "",
            "updated_at": pr.get("updatedAt"),
            "url": pr.get("url"),
        })
    out["pull_requests"] = sorted(prs, key=lambda p: p["number"])
    if len(raw["prs"]) >= PR_LIMIT:
        out["truncated"] = True
    for issue in raw["issues"]:
        entry = {"number": issue["number"], "title": issue.get("title") or "", "url": issue.get("url")}
        if entry["title"].startswith(status_rules.DEFERRED_PREFIX):
            out["deferred"].append(entry)
        if status_rules.type_name(issue) == "Bug":
            out["bugs"].append(entry)
    out["deferred"].sort(key=lambda e: e["number"])
    out["bugs"].sort(key=lambda e: e["number"])
    return out


# --- collisions --------------------------------------------------------------


def collisions(prs: list[dict], unions: list[str]) -> list[dict]:
    out = []
    for i, first in enumerate(prs):
        for second in prs[i + 1:]:
            shared = set(first["files"]) & set(second["files"])
            union = {path for path in shared if is_union(path, unions)}
            files, specs = shared - union, set(first["specs"]) & set(second["specs"])
            same = first["issue"] if first["issue"] and first["issue"] == second["issue"] else None
            kind = "conflict" if files or specs else "union" if union else "same-item" if same else None
            if kind:
                out.append({"files": sorted(files), "issue": same, "item": first["item"] if same else None, "kind": kind,
                            "pull_requests": [first["number"], second["number"]], "specs": sorted(specs),
                            "union_files": sorted(union)})
    return out


# --- graph -----------------------------------------------------------------


def node(ident: str, kind: str, label: str, title: str | None, status: str | None,
         path: str | None = None, url: str | None = None) -> dict:
    return {"horizons": [], "id": ident, "label": label, "path": path, "status": status, "title": title,
            "type": kind, "url": url}


def build_graph(doc: dict, unions: list[str]) -> dict:
    url = (doc["repository"]["url"] or "").rstrip("/") or None
    nodes: dict[str, dict] = {}
    edges: set[tuple[str, str, str]] = set()
    cites: dict[str, list[str]] = {}

    def issue_node(number: int, title: str | None = None) -> str:
        key = f"issue:{number}"
        if key not in nodes:
            nodes[key] = node(key, "issue", f"#{number}", title, None, url=f"{url}/issues/{number}" if url else None)
        elif title and not nodes[key]["title"]:
            nodes[key]["title"] = title
        return key

    for row in doc["requirements"]:
        nodes[row["id"]] = node(row["id"], "requirement", row["id"], row["title"], row["status"],
                                roadmap_rules.REGISTER.as_posix())
        cites[row["id"]] = row["cites"]
    for row in doc["changes"]:
        nodes[row["id"]] = node(row["id"], "change", row["id"], row["title"], row["status"], CHANGES.as_posix())
        cites[row["id"]] = row["cites"] + row["requirements"]
        if row["issue"]:
            edges.add((row["id"], issue_node(row["issue"]), "issue"))
    for row in doc["adrs"]:
        nodes[row["id"]] = node(row["id"], "adr", row["id"], row["title"], row["status"], row["path"])
        cites[row["id"]] = row["cites"]
    for item in doc["items"]:
        nodes[item["id"]] = node(item["id"], "item", item["id"], item["title"], item["state"],
                                 roadmap_rules.ROADMAP.as_posix())
        nodes[item["id"]]["horizons"] = [item["horizon"]]
        cites[item["id"]] = item["cites"]
        for after in item["after"]:
            edges.add((item["id"], after, "after"))
        if item["issue"]:
            edges.add((item["id"], issue_node(item["issue"], f"{item['id']} {item['title']}"), "issue"))
    for spec in doc["specs"]:
        key = f"spec:{spec['directory']}"
        status = "merged" if spec["pull_request"] else "open"
        nodes[key] = node(key, "spec", spec["directory"], spec["title"], status, f"{SPECS.as_posix()}/{spec['directory']}")
        cites[key] = spec["cites"]
        if spec["issue"]:
            edges.add((key, issue_node(spec["issue"]), "issue"))
        if spec["pull_request"]:
            edges.add((key, f"pr:{spec['pull_request']}", "pull-request"))
    spec_prs = {spec["pull_request"] for spec in doc["specs"] if spec["pull_request"]}
    represented = {roadmap_rules.ROADMAP.as_posix()} | {row["path"] for row in doc["adrs"]}
    for change in doc["merged"]:
        key = f"pr:{change['pull_request']}"
        nodes[key] = node(key, "pull-request", f"PR #{change['pull_request']}", change["subject"], "merged",
                          url=f"{url}/pull/{change['pull_request']}" if url else None)
        cites[key] = sorted(cited(change["subject"]))
        if change["issue"]:
            edges.add((key, issue_node(change["issue"]), "issue"))
        if change["pull_request"] in spec_prs:
            for path in change["files"]:
                if path.startswith(f"{SPECS.as_posix()}/") or is_union(path, unions) or path in represented:
                    continue
                file_key = f"file:{path}"
                nodes.setdefault(file_key, node(file_key, "file", path.rsplit("/", 1)[-1], path, None, path))
                edges.add((key, file_key, "file"))
    for pr in doc["github"]["pull_requests"]:
        key = f"pr:{pr['number']}"
        nodes[key] = node(key, "pull-request", f"PR #{pr['number']}", pr["title"], "draft" if pr["draft"] else "open",
                          url=pr["url"])
        cites[key] = sorted(cited(pr["title"]))
        if pr["issue"]:
            edges.add((key, issue_node(pr["issue"]), "issue"))
    for issue in doc["github"]["deferred"] + doc["github"]["bugs"]:
        if f"issue:{issue['number']}" in nodes:
            nodes[f"issue:{issue['number']}"]["status"] = "open"
    for source, targets in cites.items():
        for target in targets:
            if target in nodes and target != source:
                edges.add((source, target, "cites"))
    edges = {edge for edge in edges if edge[0] in nodes and edge[1] in nodes}

    # horizons (grilling of #200): items their own; issue, spec and pull request through the issue;
    # FR, NFR, ADR and CR those of the items that cite them directly
    by_issue: dict[str, set[str]] = {}
    for item in doc["items"]:
        if item["issue"]:
            by_issue.setdefault(f"issue:{item['issue']}", set()).add(item["horizon"])
    for key, horizons in by_issue.items():
        nodes[key]["horizons"] = sorted(horizons)
    for source, target, kind in edges:
        if kind == "issue" and target in by_issue and nodes[source]["type"] in ("spec", "pull-request"):
            nodes[source]["horizons"] = sorted(set(nodes[source]["horizons"]) | by_issue[target])
        if kind == "cites" and nodes[source]["type"] == "item" and nodes[target]["type"] in ("requirement", "adr", "change"):
            nodes[target]["horizons"] = sorted(set(nodes[target]["horizons"]) | set(nodes[source]["horizons"]))
    return {"edges": [{"kind": k, "source": s, "target": t} for s, t, k in sorted(edges)],
            "nodes": [nodes[key] for key in sorted(nodes)]}


# --- document --------------------------------------------------------------


def build(offline: bool = False, mode: str = "local", cache: GitHubCache | None = None) -> dict:
    """The dashboard document of the repository in the current directory (schema 1)."""
    def cached(key: Any, read_fn: Callable[[], Any]) -> Any:
        return cache.get(key, read_fn) if cache else read_fn()

    def status_github(branch: dict, off: bool) -> dict:
        return cached(("status", branch["name"], off), lambda: status_rules.read_github(branch, off))

    status = status_rules.collect(offline, github=status_github)
    profile = status["profile"]
    items = read_items()
    merged, release, spec_prs = read_history()
    specs = read_specs()
    for spec in specs:
        spec["pull_request"] = spec_prs.get(spec["directory"])
    items_by_issue = {item["issue"]: item["id"] for item in items
                      if item["issue"] and not roadmap_rules.EPIC_ID.fullmatch(item["id"])}
    github = shape_github(cached(("dashboard", offline), lambda: read_github(offline)), items_by_issue)
    for item in items:
        if item["issue"]:
            numbers = {c["pull_request"] for c in merged if c["issue"] == item["issue"]}
            numbers |= {p["number"] for p in github["pull_requests"] if p["issue"] == item["issue"]}
            item["pull_requests"] = sorted(numbers)
    repo = github["repository"] or {"url": remote_url()}
    unions = union_patterns()
    _, stages = roadmap_rules.stage_list(Path("."))  # the list CI Roadmap and the router use
    doc = {
        "adrs": read_adrs(),
        "changes": read_changes(),
        "collisions": collisions(github["pull_requests"], unions),
        "generated": {"at": generated_at(), "branch": status["branch"]["name"], "head": status["branch"]["head"],
                      "mode": mode},
        "github": {k: github[k] for k in ("available", "bugs", "deferred", "pull_requests", "reason", "truncated")},
        "items": items,
        "merged": merged,
        "release": release,
        "repository": {"kind": profile["kind"], "name": repo.get("name") or profile["product"],
                       "url": repo.get("url"), "visibility": repo.get("visibility")},
        "requirements": read_requirements(),
        "schema": SCHEMA,
        "specs": specs,
        "stage": {"current": status["stage"]["current"], "done_when": status["stage"]["done_when"],
                  "gate": status["stage"]["gate"], "reason": status["stage"]["reason"], "stages": list(stages)},
        "status": status,
    }
    doc["graph"] = build_graph(doc, unions)
    return doc


# --- local mode (`factory dashboard`, US-21) ----------------------------------------

APP = HERE.parent / "dashboard" / "dist"  # `npm run build` in dashboard/ (core); products: US-17
HOST = "127.0.0.1"  # the local mode is for this machine only
PORT = 8765
BUILD_HINT = "npm --prefix dashboard ci && npm --prefix dashboard run build"


class LocalDashboard:
    """Builds the document for each request of the page; one build at a time (the build reads
    the current directory), GitHub through one cache for the whole session."""

    def __init__(self, offline: bool) -> None:
        self.offline = offline
        self.cache = GitHubCache()
        self.lock = threading.Lock()

    def document(self) -> bytes:
        with self.lock:
            doc = build(self.offline, "local", self.cache)
        return (json.dumps(doc, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


class Handler(SimpleHTTPRequestHandler):
    """The built application from `directory`, and `dashboard.json` fresh on every request."""

    def __init__(self, *args: Any, local: LocalDashboard, **kwargs: Any) -> None:
        self.local = local
        super().__init__(*args, **kwargs)

    def do_GET(self) -> None:  # noqa: N802 (http.server's name)
        # Only this machine's own names: a page elsewhere that rebinds its DNS name to 127.0.0.1
        # must not read the document (local branch state, GitHub data read with the user's gh).
        port = self.server.server_address[1]
        if self.headers.get("Host", "") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            self.send_error(HTTPStatus.FORBIDDEN, "factory dashboard answers only http://127.0.0.1 and http://localhost")
            return
        if self.path.split("?", 1)[0] in ("/dashboard.json", "/./dashboard.json"):
            try:
                body = self.local.document()
            except Exception as error:  # the page shows the failure and retries; the server keeps running
                print(f"factory dashboard: dashboard.json could not be built: {error!r}", file=sys.stderr, flush=True)
                self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "dashboard.json could not be built",
                                "The terminal running factory dashboard shows why.")
                return
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        if not self.path.startswith(("/assets/", "/dashboard.json", "/./dashboard.json")):  # hashed assets; the document is no-store
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 (http.server's signature)
        return  # quiet: the page asks every 5 s


def serve(app: Path, port: int, offline: bool, ready: Callable[[ThreadingHTTPServer], None] | None = None) -> int:
    """`factory dashboard`: serve until interrupted. 2 when the application is not built."""
    if not (app / "index.html").is_file():
        print(f"factory dashboard: the application is not built ({app}/index.html is missing); "
              f"run `{BUILD_HINT}` in the repository root, then `python3 scripts/factory_dashboard.py` again",
              file=sys.stderr)
        return 2
    local = LocalDashboard(offline)
    local.document()  # fail early outside a repository with a profile
    handler = functools.partial(Handler, directory=str(app), local=local)
    try:
        server = ThreadingHTTPServer((HOST, port), handler)
    except OSError as error:
        print(f"factory dashboard: cannot listen on {HOST}:{port}: {error.strerror}; choose another --port", file=sys.stderr)
        return 2
    with server:
        print(f"factory dashboard: http://{HOST}:{server.server_address[1]}/ (Ctrl+C stops it)", flush=True)
        if ready:
            ready(server)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--json", action="store_true", help="print the document (schema 1)")
    target.add_argument("--output", type=Path, help="write the document to this file")
    parser.add_argument("--offline", action="store_true", help="do not call gh")
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root (default: .)")
    parser.add_argument("--mode", choices=MODES, default="local", help="local (default) or snapshot (CI)")
    parser.add_argument("--port", type=int, default=PORT, help=f"local mode: the port on {HOST} (default: {PORT})")
    parser.add_argument("--app", type=Path, default=APP, help="local mode: the built application (default: dashboard/dist)")
    args = parser.parse_args(argv)
    output = args.output.resolve() if args.output else None
    app = args.app.resolve()
    try:
        os.chdir(args.root)
    except OSError as error:
        print(f"factory dashboard: cannot enter {args.root}: {error.strerror}", file=sys.stderr)
        return 2
    try:
        if not args.json and not output:
            return serve(app, args.port, args.offline)
        doc = build(args.offline, args.mode)
    except (status_rules.NotARepository, process_rules.QuotedPath) as error:
        print(f"factory dashboard: {error}", file=sys.stderr)
        return 2
    except FileNotFoundError as error:
        if error.filename != "git":
            raise
        print("factory dashboard: git is not installed", file=sys.stderr)
        return 2
    text = json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)  # dashboard/public/ is not in git (CI snapshot)
        output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
