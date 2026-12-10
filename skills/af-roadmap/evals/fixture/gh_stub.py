#!/usr/bin/env python3
"""Stub of the GitHub CLI for the evals of the stage skills (spec 046, research §1–2).

`fixture.py` copies it to `<target>.bin/gh` next to `state.json` (seeded issues,
pull requests and labels) and appends one JSON line per call to `calls.log`.
Supported: auth status, repo view, issue list|view|create|edit|comment|close, pr list|close,
api …/contents/<path>?ref=<sha> (a pull request's `contents` at its `headRefOid`), api user (the
state's `login`, default `eval`) and api repos/<repo>/collaborators/<login>/permission (the state's
`permission`, default `write`; core #418),
label list|create, with `--json <fields>` (no `--jq`). Issues carry `issueType`
(`{"name": …}` or null) and `parent` (`{"number": …}` or null): `issue create`
takes `--type` and `--parent`, `issue edit <n>` takes `--type`, `--remove-type`,
`--parent` and `--remove-parent`, and `--add-assignee` / `--remove-assignee` (`@me` is the state's
`login`; the issue's `assignees` are `[{"login": …}]`, core #449). `issue comment <n>` takes `--body` or `--body-file` and
appends to the issue's `comments`; `issue close <n>` takes `--reason` (`completed`, the
default, or `not planned`; `duplicate` is not modelled and refused) and `--comment`, and
sets `state` CLOSED and `stateReason` COMPLETED or NOT_PLANNED (core #417). The commands
named in the state's `fail` list (for example `issue create`) fail with an HTTP error
and change nothing, for evals of a failed call. `issue create --repo <other>` (another
repository than the state's `repo`) keeps the issue apart, in `elsewhere[<other>]`, numbered
from 501, and prints that repository's URL; other commands read only the state's own issues.
`issue list --search '… in:comments'` also matches the issues' comments; `pr list` filters `--base`;
`pr close <n>` takes `--comment` (appended to the pull request's `comments`), sets `state` CLOSED,
and refuses a merged or unknown pull request (core #418). A type not in the state's `issue_types` (default
Task, Bug, User Story, Epic) is refused as GitHub refuses it (core ADR-0043).
The Jira overlay's bot (core #449): `run list --workflow tracker-sync.yml` lists the state's
`tracker_runs` (newest first; missing: no workflow, HTTP 404), `run view <id>` one of them,
`run download <id> --name tracker-sync-report --dir <d>` writes `tracker_reports[<id>]` (missing:
no artifact), `run watch` succeeds, `workflow run tracker-sync.yml` records the dispatch in
`dispatched` and lists `tracker_dispatch_run` (when set) as the newest run, and
`api repos/{owner}/{repo} --jq .permissions.push` prints whether the state's `permission` can write.
Anything else is logged and exits 1. Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = HERE / "state.json"
LOG = HERE / "calls.log"
VALUE_FLAGS = {"--title", "-t", "--body", "-b", "--body-file", "-F", "--label", "-l", "--state", "-s",
               "--json", "--limit", "-L", "--search", "-S", "--repo", "-R", "--base", "-B", "--assignee",
               "-a", "--milestone", "-m", "--color", "-c", "--description", "-d", "--author", "--head", "-H",
               "--type", "--parent", "--reason", "-r", "--comment", "--add-assignee", "--remove-assignee",
               "--workflow", "--status", "--event", "--branch", "--name", "-n", "--dir", "-D", "--ref", "-f", "--jq", "-q"}
DEFAULT_TYPES = ["Task", "Bug", "User Story", "Epic"]


def parse(args: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    positional: list[str] = []
    flags: dict[str, list[str]] = {}
    i = 0
    while i < len(args):
        arg = args[i]
        if arg.startswith("-"):
            name, _, inline = arg.partition("=")
            if inline or name not in VALUE_FLAGS:
                flags.setdefault(name, []).append(inline)
            else:
                flags.setdefault(name, []).append(args[i + 1] if i + 1 < len(args) else "")
                i += 1
        else:
            positional.append(arg)
        i += 1
    return positional, flags


def flag(flags: dict[str, list[str]], *names: str, default: str = "") -> str:
    for name in names:
        if name in flags:
            return flags[name][-1]
    return default


def emit(items: list[dict], flags: dict[str, list[str]], text) -> None:
    fields = flag(flags, "--json")
    if fields:
        keys = [f.strip() for f in fields.split(",") if f.strip()]
        print(json.dumps([{k: item.get(k) for k in keys} for item in items], indent=2))
    else:
        for item in items:
            print(text(item))


def issue_number(value: str) -> int | None:
    value = value.lstrip("#").rsplit("/", 1)[-1]
    return int(value) if value.isdigit() else None


def read_body(flags: dict[str, list[str]]) -> str:
    """The body of `--body` or `--body-file` (`-` reads standard input)."""
    body_file = flag(flags, "--body-file", "-F")
    if body_file:
        return sys.stdin.read() if body_file == "-" else Path(body_file).read_text(encoding="utf-8")
    return flag(flags, "--body", "-b")


def apply_type_and_parent(state: dict, issue: dict, flags: dict[str, list[str]]) -> str | None:
    """Set `issueType` and `parent` from the flags; an error message when gh would refuse them."""
    types = state.get("issue_types", DEFAULT_TYPES)
    if "--type" in flags:
        name = flags["--type"][-1]
        if name not in types:
            return f"GraphQL: Could not resolve to an IssueType with the name '{name}'. (repository.issueType)"
        issue["issueType"] = {"name": name}
    if "--remove-type" in flags:
        issue["issueType"] = None
    if "--parent" in flags:
        number = issue_number(flags["--parent"][-1])
        if number is None or not any(i["number"] == number for i in state["issues"]):
            return f"GraphQL: Could not resolve to an issue with the number of {flags['--parent'][-1]}."
        issue["parent"] = {"number": number}
    if "--remove-parent" in flags:
        issue["parent"] = None
    return None


def main(argv: list[str]) -> int:
    state = json.loads(STATE.read_text(encoding="utf-8"))
    positional, flags = parse(argv)
    command = " ".join(positional[:2])
    code, out = 0, None
    repo = state["repo"]
    if ("--jq" in flags or "-q" in flags) and not (positional[:2] == ["api", "repos/{owner}/{repo}"]
                                                   and flag(flags, "--jq", "-q") == ".permissions.push"):
        code, out = 1, "gh stub: --jq is not supported (but for .permissions.push); use --json and parse the output"
    elif command in state.get("fail", []):
        code, out = 1, "HTTP 502: Bad Gateway (stub: this command fails in this eval)"
    elif command == "auth status":
        out = "github.com\n  ✓ Logged in to github.com account eval (stub)"
    elif command == "repo view":
        item = {"name": repo.split("/")[1], "owner": {"login": repo.split("/")[0]},
                "nameWithOwner": repo, "url": f"https://github.com/{repo}", "defaultBranchRef": {"name": "develop"}}
        if flag(flags, "--json"):
            keys = [f.strip() for f in flag(flags, "--json").split(",")]
            out = json.dumps({k: item.get(k) for k in keys}, indent=2)
        else:
            out = f"name:\t{repo}"
    elif command == "issue list":
        wanted = flag(flags, "--state", "-s", default="open").lower()
        label = flag(flags, "--label", "-l")
        items = [i for i in state["issues"] if wanted == "all" or i["state"].lower() == wanted]
        items = [i for i in items if not label or label in [l["name"] for l in i["labels"]]]
        search = flag(flags, "--search", "-S")
        wanted_type = re.search(r"type:(\"[^\"]+\"|\S+)", search)
        if wanted_type:
            name = wanted_type.group(1).strip('"')
            items = [i for i in items if (i.get("issueType") or {}).get("name") == name]
        # Free words of the search (qualifiers such as in:title dropped) must appear in the title or body.
        words = " ".join(w for w in re.sub(r"\w+:(\"[^\"]+\"|\S+)", " ", search).replace('"', " ").split())
        if words:
            in_title = "in:title" in search
            in_comments = "in:comments" in search

            def text(i: dict) -> str:
                if in_title:
                    return i["title"]
                comments = " ".join((c or {}).get("body") or "" for c in i.get("comments") or []) if in_comments else ""
                return i["title"] + " " + i["body"] + " " + comments
            items = [i for i in items if words.lower() in text(i).lower()]
        emit(sorted(items, key=lambda i: -i["number"]), flags, lambda i: f"{i['number']}\t{i['state']}\t{i['title']}")
    elif command == "issue view":
        number = (issue_number(positional[2]) if len(positional) > 2 else None) or 0
        match = [i for i in state["issues"] if i["number"] == number]
        if not match:
            code, out = 1, f"GraphQL: Could not resolve to an issue with the number of {number}."
        elif flag(flags, "--json"):
            keys = [f.strip() for f in flag(flags, "--json").split(",")]
            out = json.dumps({k: match[0].get(k) for k in keys}, indent=2)
        else:
            out = f"title:\t{match[0]['title']}\nstate:\t{match[0]['state']}\nnumber:\t{number}\n--\n{match[0]['body']}"
    elif command == "issue create":
        body = read_body(flags)
        title = flag(flags, "--title", "-t")
        if not title:
            code, out = 1, "gh stub: --title is required (non-interactive)"
        else:
            target = flag(flags, "--repo", "-R", default=repo)
            elsewhere = state.setdefault("elsewhere", {}).setdefault(target, []) if target != repo else None
            number = state["next"] if elsewhere is None else 501 + len(elsewhere)
            issue = {"number": number, "title": title, "body": body, "state": "OPEN", "issueType": None,
                     "parent": None, "labels": [{"name": l} for l in flags.get("--label", []) + flags.get("-l", [])],
                     "url": f"https://github.com/{target}/issues/{number}"}
            error = apply_type_and_parent(state, issue, flags)
            if not error and elsewhere is not None and "--parent" in flags:
                error = f"gh stub: --parent is not modelled for another repository ({target})"
            if error:
                code, out = 1, error
            else:
                if elsewhere is None:
                    state["next"] += 1
                    state["issues"].append(issue)
                else:
                    elsewhere.append(issue)
                STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
                out = issue["url"]
    elif command == "issue edit":
        number = issue_number(positional[2]) if len(positional) > 2 else None
        match = [i for i in state["issues"] if i["number"] == number]
        if not match:
            code, out = 1, f"GraphQL: Could not resolve to an issue with the number of {number}."
        else:
            error = apply_type_and_parent(state, match[0], flags)
            if error:
                code, out = 1, error
            else:
                if "--title" in flags or "-t" in flags:
                    match[0]["title"] = flag(flags, "--title", "-t")
                me = state.get("login", "eval")
                logins = [a.get("login") for a in match[0].get("assignees") or []]
                for name in flags.get("--remove-assignee", []):
                    logins = [l for l in logins if l != (me if name == "@me" else name)]
                for name in flags.get("--add-assignee", []):
                    login = me if name == "@me" else name
                    if login not in logins:
                        logins.append(login)
                match[0]["assignees"] = [{"login": l} for l in logins]
                STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
                out = match[0]["url"]
    elif command == "issue comment":
        number = issue_number(positional[2]) if len(positional) > 2 else None
        match = [i for i in state["issues"] if i["number"] == number]
        body = read_body(flags)
        if not match:
            code, out = 1, f"GraphQL: Could not resolve to an issue with the number of {number}."
        elif not body:
            code, out = 1, "gh stub: --body or --body-file is required (non-interactive)"
        else:
            match[0].setdefault("comments", []).append({"body": body})
            STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
            out = f"{match[0]['url']}#issuecomment-1"
    elif command == "issue close":
        number = issue_number(positional[2]) if len(positional) > 2 else None
        match = [i for i in state["issues"] if i["number"] == number]
        reason = flag(flags, "--reason", "-r", default="completed").lower()
        if not match:
            code, out = 1, f"GraphQL: Could not resolve to an issue with the number of {number}."
        elif reason not in ("completed", "not planned"):
            code, out = 1, f"gh stub: close reason \"{reason}\" is not modelled (completed, not planned)"
        elif match[0]["state"] == "CLOSED":
            out = f"! Issue #{number} ({match[0]['title']}) is already closed"
        else:
            comment = flag(flags, "--comment", "-c")
            if comment:
                match[0].setdefault("comments", []).append({"body": comment})
            match[0]["state"] = "CLOSED"
            match[0]["stateReason"] = "NOT_PLANNED" if reason == "not planned" else "COMPLETED"
            STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
            out = f"✓ Closed issue #{number}"
    elif command == "pr list":
        wanted = flag(flags, "--state", "-s", default="open").lower()
        head = flag(flags, "--head", "-H")
        base = flag(flags, "--base", "-B")
        items = [p for p in state["pulls"] if (wanted == "all" or p["state"].lower() == wanted)
                 and (not head or p["headRefName"] == head) and (not base or p.get("baseRefName", "develop") == base)]
        emit(sorted(items, key=lambda p: -p["number"]), flags,
             lambda p: f"{p['number']}\t{p['title']}\t{p['headRefName']}\t{p['state']}")
    elif command == "pr close":
        number = issue_number(positional[2]) if len(positional) > 2 else None
        match = [p for p in state["pulls"] if p["number"] == number]
        if not match:
            code, out = 1, f"GraphQL: Could not resolve to a PullRequest with the number of {number}."
        elif match[0]["state"] == "MERGED":
            code, out = 1, f"! Pull request #{number} can't be closed because it was already merged"
        elif match[0]["state"] == "CLOSED":
            out = f"! Pull request #{number} is already closed"
        else:
            comment = flag(flags, "--comment", "-c")
            if comment:
                match[0].setdefault("comments", []).append({"body": comment})
            match[0]["state"] = "CLOSED"
            STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
            out = f"✓ Closed pull request #{number}"
    elif command == "run list":
        runs = state.get("tracker_runs")
        if runs is None:
            code, out = 1, "HTTP 404: workflow tracker-sync.yml not found on the default branch"
        else:
            if "--event" in flags:
                runs = [r for r in runs if r.get("event") == flag(flags, "--event")]
            if "--status" in flags:
                runs = [r for r in runs if r.get("status", "completed") == flag(flags, "--status")]
            limit = int(flag(flags, "--limit", "-L", default="20"))
            emit(runs[:limit], flags, lambda r: f"{r.get('databaseId')}\t{r.get('conclusion')}")
    elif command == "run view":
        match = [r for r in state.get("tracker_runs") or [] if str(r.get("databaseId")) == (positional[2] if len(positional) > 2 else "")]
        if not match:
            code, out = 1, "could not find any workflow run"
        else:
            keys = [f.strip() for f in flag(flags, "--json", default="databaseId").split(",")]
            out = json.dumps({k: match[0].get(k) for k in keys})
    elif command == "run download":
        report = (state.get("tracker_reports") or {}).get(positional[2] if len(positional) > 2 else "")
        if report is None:
            code, out = 1, "no valid artifacts found to download"
        else:
            directory = Path(flag(flags, "--dir", "-D", default="."))
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "tracker-sync-report.json").write_text(json.dumps(report), encoding="utf-8")
    elif command == "run watch":
        out = "✓ run completed"
    elif command == "workflow run":
        state.setdefault("dispatched", []).append(argv)
        if state.get("tracker_dispatch_run"):
            state.setdefault("tracker_runs", []).insert(0, state["tracker_dispatch_run"])
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        out = "✓ Created workflow_dispatch event for tracker-sync.yml at develop"
    elif positional[:2] == ["api", "repos/{owner}/{repo}"] and flag(flags, "--jq", "-q") == ".permissions.push":
        out = "true" if state.get("permission", "write") in ("admin", "maintain", "write") else "false"
    elif positional[:2] == ["api", "user"]:
        out = json.dumps({"login": state.get("login", "eval")})
    elif (positional and positional[0] == "api" and len(positional) > 1
          and re.fullmatch(r"repos/[^/]+/[^/]+/collaborators/[^/]+/permission", positional[1])):
        permission = state.get("permission", "write")
        out = json.dumps({"permission": permission, "role_name": permission})
    elif positional and positional[0] == "api" and len(positional) > 1 and "/contents/" in positional[1]:
        path, _, ref = positional[1].split("/contents/", 1)[1].partition("?ref=")
        text = next((p.get("contents", {}).get(path) for p in state["pulls"] if p.get("headRefOid") == ref), None)
        if text is None:
            code, out = 1, "gh: Not Found (HTTP 404)"
        else:
            sys.stdout.write(text)
    elif command == "label list":
        emit(state["labels"], flags, lambda l: l["name"])
    elif command == "label create":
        name = positional[2] if len(positional) > 2 else ""
        state["labels"].append({"name": name})
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    else:
        code, out = 1, f"gh stub: unsupported command: gh {' '.join(argv)}"
    with LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps({"argv": argv, "exit": code}) + "\n")
    if out is not None:
        print(out, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
