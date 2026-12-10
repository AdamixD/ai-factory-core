"""The Claude Code adapter (ADR-0095, spec 468 research R1).

Reads `<CLAUDE_CONFIG_DIR or ~/.claude>/projects/<encoded cwd>/<session>.jsonl` and the session's
`<session>/subagents/agent-*.jsonl`. Takes from each `user` and `assistant` line only its time, working
directory, branch, sidechain flag, model, usage and API message id, and the name of an invoked `speckit-*`
skill or command; it keeps no text of the session.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .model import Event, Repo, Session, Usage, as_int, parse_time, register

TOOL = "claude-code"
COMMAND = re.compile(r"<command-name>/?speckit-([a-z][a-z0-9-]*)</command-name>")
SKILL = re.compile(r"^speckit-([a-z][a-z0-9-]*)$")


def default_home() -> Path:
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(configured) if configured else Path.home() / ".claude"


def encode(path: str) -> str:
    """Claude Code's project directory name for a working directory."""
    return re.sub(r"[^A-Za-z0-9]", "-", path)


def _blocks(content: object) -> list[dict]:
    return [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []


def _is_prompt(line: dict) -> bool:
    if line.get("isMeta") or line.get("isSidechain") or "toolUseResult" in line:
        return False
    content = (line.get("message") or {}).get("content")
    if isinstance(content, str):
        return True
    blocks = _blocks(content)
    return bool(blocks) and not any(block.get("type") == "tool_result" for block in blocks)


def _step(line: dict) -> str | None:
    content = (line.get("message") or {}).get("content")
    if line.get("type") == "user" and isinstance(content, str):
        found = COMMAND.search(content)
        return found.group(1) if found else None
    for block in _blocks(content):
        if line.get("type") == "user" and block.get("type") == "text":
            found = COMMAND.search(str(block.get("text", "")))
            if found:
                return found.group(1)
        if block.get("type") == "tool_use" and block.get("name") == "Skill":
            found = SKILL.match(str((block.get("input") or {}).get("skill", "")))
            if found:
                return found.group(1)
    return None


def _usage(message: dict) -> Usage | None:
    usage = message.get("usage")
    if not isinstance(usage, dict):
        return None
    return Usage(
        input_tokens=as_int(usage.get("input_tokens")),
        output_tokens=as_int(usage.get("output_tokens")),
        cache_read_tokens=as_int(usage.get("cache_read_input_tokens")),
        cache_write_tokens=as_int(usage.get("cache_creation_input_tokens")),
        requests=1,
    )


class ClaudeCode:
    tool = TOOL

    def __init__(self, home: Path | None = None) -> None:
        self.home = home if home is not None else default_home()

    def available(self) -> bool:
        return (self.home / "projects").is_dir()

    def _directories(self, repo: Repo) -> list[Path]:
        prefixes = {encode(path) for path in repo.paths()}
        projects = self.home / "projects"
        return sorted(d for d in projects.iterdir()
                      if d.is_dir() and any(d.name.startswith(prefix) for prefix in prefixes))

    def sessions(self, repo: Repo) -> list[Session]:
        if not self.available():
            return []
        found: list[Session] = []
        for directory in self._directories(repo):
            for record in sorted(directory.glob("*.jsonl")):
                session = Session(tool=TOOL, id=record.stem)
                seen: set[str] = set()
                skipped = self._read(record, repo, session, seen, sidechain=False)
                for sub in sorted((directory / record.stem / "subagents").glob("agent-*.jsonl")):
                    skipped += self._read(sub, repo, session, seen, sidechain=True)
                if skipped:
                    session.unknown["skipped"] = f"{skipped} unreadable record line(s) skipped"
                if session.events:
                    session.events.sort(key=lambda e: e.time)
                    session.cwd = session.events[0].cwd
                    found.append(session)
        return found

    def _read(self, path: Path, repo: Repo, session: Session, seen: set[str], sidechain: bool) -> int:
        skipped = 0
        try:
            handle = path.open(encoding="utf-8", errors="replace")
        except OSError:
            return 1
        with handle:
            for raw in handle:
                try:
                    line = json.loads(raw)
                except ValueError:
                    skipped += 1
                    continue
                if not isinstance(line, dict) or line.get("type") not in ("user", "assistant"):
                    continue
                event = self._event(line, repo, seen, sidechain)
                if event is not None:
                    session.events.append(event)
        return skipped

    def _event(self, line: dict, repo: Repo, seen: set[str], sidechain: bool) -> Event | None:
        time = parse_time(line.get("timestamp"))
        cwd = line.get("cwd") if isinstance(line.get("cwd"), str) else None
        if time is None or not repo.holds(cwd):
            return None
        side = sidechain or bool(line.get("isSidechain"))
        branch = line.get("gitBranch") if isinstance(line.get("gitBranch"), str) and line.get("gitBranch") else None
        message = line.get("message") if isinstance(line.get("message"), dict) else {}
        kind = "subagent" if side else ("human" if line["type"] == "user" and _is_prompt(line) else "agent")
        model = usage = None
        if line["type"] == "assistant":
            name = message.get("model")
            key = message.get("id") or line.get("requestId")
            if isinstance(name, str) and not name.startswith("<"):
                model = name
                if key is None or key not in seen:
                    usage = _usage(message)
                    if key is not None and usage is not None:
                        seen.add(key)
        return Event(time=time, kind=kind, branch=branch, cwd=cwd, model=model, usage=usage,
                     step=_step(line))


register(TOOL, ClaudeCode)
