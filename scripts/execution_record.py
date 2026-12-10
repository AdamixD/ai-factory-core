#!/usr/bin/env python3
"""Execution record of a branch (FR-38, ADR-0096, ADR-0095; spec 238).

`af-pr` runs it after its review gate. It measures the branch through the session sources
(`scripts/session_sources/`, ADR-0095), adds the Spec Kit step timeline – the earliest invocation the
sessions show, else the branch's commits – and

- `write`: writes the record `specs/<feature>/usage.json` of the one spec directory the branch adds
  (spec 238 data-model.md) and prints its `Usage:` line;
- `line`: prints the `Usage:` line only (the lean path, spec 238 contracts/usage-line.md);
- `check FILE`: says whether FILE is a record of this schema and version.

The record holds counts, model and step names, timestamps, statuses, the reasons of gaps, the spec
directory's name, the branch and base names and the head SHA – no session content, session id or path.
Nothing measured is not an error: the tools are then `none` or `unavailable` and the commits give the steps.

Usage: execution_record.py write|line [--base REV] [--repo DIR] [--claude-home DIR] [--copilot-home DIR]
                                       [--now ISO] [--away-minutes N]
       execution_record.py check FILE
Exit 0 = done; 1 = `check` found a problem; 2 = refused (develop, main, a detached head, not exactly one
new spec directory for `write`), a usage or a git error. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ci"))
import process_rules  # noqa: E402
from session_sources import AWAY, adapters, measure  # noqa: E402
from session_sources.model import parse_time  # noqa: E402
from session_sources.repo import RepoError, from_git  # noqa: E402

PREFIX = "execution_record:"
SCHEMA = "af-execution-record"
VERSION = 1
SUMMARY_VERSIONS = (1,)  # the branch summary versions this record knows (spec 468 data-model.md)
RECORD = "usage.json"
STEPS = ("specify", "clarify", "plan", "tasks", "analyze", "implement")
STEP_FILES = {"specify": "spec.md", "plan": "plan.md", "tasks": "tasks.md"}
COMMITS = "commits"
BASES = ("origin/develop", "develop")
PROTECTED = (process_rules.INTEGRATION, process_rules.PRODUCTION)
SHA = re.compile(r"^[0-9a-f]{40}$")
UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # a timestamp of the record (data-model.md)
KEYS = ("schema", "version", "feature", "branch", "base", "head", "measured_at", "away_minutes",
        "summary_version", "tools", "steps", "gaps")


class Refused(Exception):
    """The record cannot be made here; the message says why (exit 2)."""


# --- git ---------------------------------------------------------------------


def git(root: str | Path, *args: str) -> str:
    return process_rules.git_text(*args, cwd=root)


def resolves(root: str | Path, rev: str) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"], cwd=root,
                          capture_output=True).returncode == 0


def toplevel(directory: str) -> Path:
    try:
        return Path(git(directory, "rev-parse", "--show-toplevel").strip())
    except (subprocess.CalledProcessError, OSError) as error:
        raise Refused(f"{directory} is not in a git repository") from error


def work_branch(root: Path) -> str:
    branch = git(root, "branch", "--show-current").strip()
    if not branch:
        raise Refused("HEAD is detached; check out the work branch")
    if branch in PROTECTED:
        raise Refused(f"on {branch}: the execution record belongs to a work branch")
    return branch


def pick_base(root: Path, base: str | None) -> str:
    for candidate in (base,) if base else BASES:
        if resolves(root, candidate):
            return candidate
    raise Refused(f"base {base} not found" if base else f"none of {', '.join(BASES)} exists; pass --base")


def feature_dir(root: Path, base: str) -> str:
    """The one spec directory `specs/<name>` the branch adds (the rule of CI `Spec artefacts`)."""
    merge_base = git(root, "merge-base", base, "HEAD").strip()
    changed = process_rules.git_paths("diff", "--name-only", "--no-renames", merge_base, "HEAD", cwd=root)
    existing = set(process_rules.git_paths("ls-tree", "-d", "--name-only", merge_base, "specs/", cwd=root))
    found = sorted(process_rules.new_spec_dirs(changed, existing))
    if len(found) != 1:
        what = "adds no spec directory (lean path: use `line`)" if not found else f"adds {len(found)}: {', '.join(found)}"
        raise Refused(f"the branch {what}")
    return found[0]


def branch_commits(root: Path, base: str) -> list[tuple[datetime | None, list[tuple[str, str]]]]:
    """The branch's own commits, oldest first, without merges: (author time, [(status, path)])."""
    out = process_rules.git_text("log", "--reverse", "--no-merges", "--no-renames", "--name-status",
                                 "--format=%x00%aI", "HEAD", "--not", base, cwd=root)
    commits = []
    for chunk in out.split("\0")[1:]:
        lines = chunk.splitlines()
        changes = []
        for line in lines[1:]:
            if line:
                status, _, path = line.partition("\t")
                changes.append((status, process_rules.plain_path(path)))
        commits.append((parse_time(lines[0].strip() if lines else None), changes))
    return commits


# --- the record ----------------------------------------------------------------


def iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def session_starts(tools: list[dict]) -> dict[str, tuple[datetime, str]]:
    """The earliest invocation of each step over every tool (the first tool listed wins a tie)."""
    starts: dict[str, tuple[datetime, str]] = {}
    for tool in tools:
        for step, value in (tool.get("steps") or {}).items():
            moment = parse_time(value)
            if step in STEPS and moment is not None and (step not in starts or moment < starts[step][0]):
                starts[step] = (moment, tool["tool"])
    return starts


def commit_starts(commits: list[tuple[datetime | None, list[tuple[str, str]]]], feature: str) -> dict[str, datetime]:
    """Step starts from the commits (ADR-0096 point 2): the first commit adding spec.md, plan.md and
    tasks.md of the feature, and the first commit at or after the tasks commit that changes a path outside it."""
    starts: dict[str, datetime] = {}
    tasks_at: int | None = None
    for index, (moment, changes) in enumerate(commits):
        added = {path for status, path in changes if status.startswith("A")}
        for step, name in STEP_FILES.items():
            if f"{feature}/{name}" in added and step not in starts and moment is not None:
                starts[step] = moment
                if step == "tasks":
                    tasks_at = index
    for index, (moment, changes) in enumerate(commits):
        if tasks_at is not None and index < tasks_at:
            continue
        if moment is not None and any(not path.startswith(f"{feature}/") for _, path in changes):
            starts["implement"] = moment
            break
    return starts


def missing_reason(step: str) -> str:
    if step in STEP_FILES:
        return f"no session shows the step and no commit of the branch adds {STEP_FILES[step]}"
    if step == "implement":
        return "no session shows the step and no commit of the branch changes a path outside the spec directory"
    return "no session shows the step and it leaves no file"


def timeline(tools: list[dict], commits: dict[str, datetime]) -> tuple[list[dict], list[dict]]:
    sessions = session_starts(tools)
    steps, gaps = [], []
    for step in STEPS:
        if step in sessions:
            moment, source = sessions[step]
            steps.append({"step": step, "at": iso(moment), "source": source})
        elif step in commits:
            steps.append({"step": step, "at": iso(commits[step]), "source": COMMITS})
        else:
            steps.append({"step": step, "at": None, "source": None})
            gaps.append({"tool": COMMITS, "field": f"steps.{step}", "reason": missing_reason(step)})
    return steps, gaps


def summary_of(root: Path, branch: str, base: str, homes: dict[str, Path | None], now: datetime | None,
               away: timedelta) -> dict:
    repo = from_git(str(root), branch, base)
    registry = adapters()
    summary = measure([registry[tool](homes.get(tool)) for tool in sorted(registry)], repo, branch, now=now, away=away)
    if summary.get("version") not in SUMMARY_VERSIONS:
        raise Refused(f"the session sources give a summary of version {summary.get('version')}; "
                      f"this record knows {', '.join(map(str, SUMMARY_VERSIONS))}")
    return summary


def build(root: Path, branch: str, base: str, feature: str, summary: dict) -> dict:
    name = feature.split("/", 1)[1]
    steps, gaps = timeline(summary["tools"], commit_starts(branch_commits(root, base), feature))
    return {
        "schema": SCHEMA,
        "version": VERSION,
        "feature": name,
        "branch": branch,
        "base": base,
        "head": git(root, "rev-parse", "HEAD").strip(),
        "measured_at": summary["measured_at"],
        "away_minutes": summary["away_minutes"],
        "summary_version": summary["version"],
        "tools": summary["tools"],
        "steps": steps,
        "gaps": summary["gaps"] + gaps,
    }


# --- the Usage: line ------------------------------------------------------------


def duration(seconds: object) -> str:
    if not isinstance(seconds, int) or isinstance(seconds, bool):
        return "unknown"
    return f"{seconds // 3600}h{seconds % 3600 // 60:02d}m"


def count(value: object) -> str:
    return str(value) if isinstance(value, int) and not isinstance(value, bool) else "unknown"


def all_usage(part: dict) -> dict:
    """The part's `totals.all` usage block, or {} when the part has none."""
    totals = part.get("totals")
    usage = totals.get("all") if isinstance(totals, dict) else None
    return usage if isinstance(usage, dict) else {}


def tokens(usage: dict) -> int | None:
    values = [usage.get(key) for key in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")]
    return sum(values) if all(isinstance(v, int) and not isinstance(v, bool) for v in values) else None


def segment(tool: dict) -> str:
    attributed, unattributed = tool.get("attributed") or {}, tool.get("unattributed") or {}
    models = ",".join(sorted(attributed.get("models") or {})) or "unknown"
    usage = all_usage(attributed)
    later = "0h00m" if not unattributed.get("sessions") else duration(unattributed.get("active_seconds"))
    return (f"{tool['tool']} {models} {count(tokens(usage))} tokens, "
            f"{count(usage.get('requests'))} requests, active {duration(attributed.get('active_seconds'))}, "
            f"waiting {duration(attributed.get('waiting_seconds'))}, unattributed {later}")


def usage_line(tools: list[dict]) -> str:
    measured = [tool for tool in tools if tool.get("status") == "measured"]
    if not measured:
        return "Usage: unknown (" + ", ".join(f"{tool['tool']} {tool.get('status')}" for tool in tools) + ")"
    return "Usage: " + "; ".join(segment(tool) for tool in measured)


# --- check ------------------------------------------------------------------------


def problems(record: object) -> list[str]:
    if not isinstance(record, dict):
        return ["not a JSON object"]
    found = [f"missing {key}" for key in KEYS if key not in record]
    if found:
        return found
    if record["schema"] != SCHEMA or record["version"] != VERSION:
        return [f"schema {record['schema']!r} version {record['version']!r}, expected {SCHEMA!r} version {VERSION}"]
    for key in ("feature", "branch", "base"):
        if not isinstance(record[key], str) or not record[key]:
            found.append(f"{key} is not a non-empty string")
    if not isinstance(record["measured_at"], str) or not UTC.match(record["measured_at"]):
        found.append("measured_at is not a UTC time ending in Z")
    if not isinstance(record["head"], str) or not SHA.match(record["head"]):
        found.append("head is not a full SHA")
    for key in ("away_minutes", "summary_version"):
        if not isinstance(record[key], int) or isinstance(record[key], bool):
            found.append(f"{key} is not an integer")
    if not isinstance(record["tools"], list) or not all(isinstance(t, dict) and "tool" in t and "status" in t for t in record["tools"]):
        found.append("tools is not a list of tool objects")
    steps = record["steps"]
    if not isinstance(steps, list) or [s.get("step") if isinstance(s, dict) else None for s in steps] != list(STEPS):
        found.append(f"steps does not list {', '.join(STEPS)} in order")
    else:
        for s in steps:
            at, source = s.get("at"), s.get("source")
            if at is not None and not (isinstance(at, str) and UTC.match(at)):
                found.append(f"step {s['step']}: at is not a UTC time ending in Z")
            if source is not None and not (isinstance(source, str) and source):
                found.append(f"step {s['step']}: source is not a non-empty string")
            if (at is None) != (source is None):
                found.append(f"step {s['step']}: at and source must both be set or both null")
    if not isinstance(record["gaps"], list) or not all(isinstance(g, dict) and {"tool", "field", "reason"} <= g.keys() for g in record["gaps"]):
        found.append("gaps is not a list of {tool, field, reason}")
    return found


# --- command ----------------------------------------------------------------------


def parser() -> argparse.ArgumentParser:
    main_parser = argparse.ArgumentParser(prog="python3 scripts/execution_record.py",
                                          description="The execution record of a branch (FR-38, ADR-0096).")
    commands = main_parser.add_subparsers(dest="command", required=True)
    for name, text in (("write", "write specs/<feature>/usage.json and print its Usage: line"),
                       ("line", "print the Usage: line only (the lean path)")):
        sub = commands.add_parser(name, help=text, description=text)
        sub.add_argument("--base", help="the pull request's base (default: origin/develop, else develop)")
        sub.add_argument("--repo", default=".", help="a directory of the repository (default: .)")
        sub.add_argument("--claude-home", type=Path, help="Claude Code's home (default: $CLAUDE_CONFIG_DIR or ~/.claude)")
        sub.add_argument("--copilot-home", type=Path, help="Copilot's home (default: $COPILOT_HOME or ~/.copilot)")
        sub.add_argument("--now", help="the measurement time, ISO 8601 (default: now)")
        sub.add_argument("--away-minutes", type=int, default=round(AWAY.total_seconds() / 60),
                         help="the away threshold in minutes (default: %(default)s)")
    check = commands.add_parser("check", help="check that a file is an execution record of this version")
    check.add_argument("file", type=Path)
    return main_parser


def run_check(path: Path) -> int:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"{PREFIX} {path}: cannot be read as JSON: {error}", file=sys.stderr)
        return 1
    found = problems(record)
    for problem in found:
        print(f"{PREFIX} {path}: {problem}", file=sys.stderr)
    if not found:
        print(f"{PREFIX} {path}: ok ({SCHEMA} version {VERSION})")
    return 1 if found else 0


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "check":
        return run_check(args.file)
    if args.away_minutes <= 0:
        print(f"{PREFIX} --away-minutes must be positive", file=sys.stderr)
        return 2
    now = None
    if args.now:
        now = parse_time(args.now)
        if now is None:
            print(f"{PREFIX} --now is not an ISO 8601 time: {args.now}", file=sys.stderr)
            return 2
    try:
        root = toplevel(args.repo)
        branch = work_branch(root)
        base = pick_base(root, args.base)
        feature = feature_dir(root, base) if args.command == "write" else None
        summary = summary_of(root, branch, base, {"claude-code": args.claude_home, "copilot": args.copilot_home},
                             now, timedelta(minutes=args.away_minutes))
        if feature is not None:
            record = build(root, branch, base, feature, summary)
            target = root / feature / RECORD
            target.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"{PREFIX} wrote {feature}/{RECORD}; commit it alone: chore: #<issue> record the execution record",
                  file=sys.stderr)
    except (Refused, RepoError, process_rules.QuotedPath) as error:
        print(f"{PREFIX} {error}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(f"{PREFIX} git {' '.join(error.cmd[1:])} failed: {(error.stderr or '').strip()}", file=sys.stderr)
        return 2
    print(usage_line(summary["tools"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
