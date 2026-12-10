"""The GitHub Copilot adapter, in an ASSUMED record format (ADR-0095, spec 468 research R2).

No Copilot-harness session was available to verify the format; it follows third-party descriptions of
`${COPILOT_HOME:-~/.copilot}/session-state/<session>/events.jsonl` (events with `type`, `data`, `timestamp`)
and `workspace.yaml`. Whatever the records do not hold is reported unknown with a reason, never zero. The
follow-up Task T-73 (#495) verifies the format on a real session. The adapter keeps no text of a session.
"""

from __future__ import annotations

import json
import os
from dataclasses import replace
from pathlib import Path

from .model import Event, Repo, Session, Usage, as_int, parse_time, register

TOOL = "copilot"
PER_CALL = ("session.usage_record", "assistant.usage")
STEPS_REASON = "the Copilot records show no Spec Kit invocations (assumed format)"
SUBAGENTS_REASON = "the Copilot records do not tell subagent calls apart (assumed format)"
NO_USAGE_REASON = "the Copilot session holds no usage event"


def default_home() -> Path:
    configured = os.environ.get("COPILOT_HOME")
    return Path(configured) if configured else Path.home() / ".copilot"


def _workspace(path: Path) -> dict[str, str]:
    """`key: value` lines of `workspace.yaml` (flat; no YAML library needed)."""
    found: dict[str, str] = {}
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            key, sep, value = line.partition(":")
            if sep and key and not key.startswith((" ", "#")):
                found[key.strip()] = value.strip().strip("'\"")
    except OSError:
        pass
    return found


def _call_usage(data: dict) -> tuple[str | None, Usage | None]:
    inner = data.get("usage") if isinstance(data.get("usage"), dict) else data
    model = data.get("model") or inner.get("model")
    return (model if isinstance(model, str) else None), _usage(inner, requests=1)


def _usage(values: dict, requests: int | None) -> Usage | None:
    total = as_int(values.get("inputTokens"))
    output = as_int(values.get("outputTokens"))
    if total is None and output is None:
        return None
    read = as_int(values.get("cacheReadTokens")) or 0
    write = as_int(values.get("cacheWriteTokens")) or 0
    fresh = None if total is None else max(total - read - write, 0)  # inputTokens includes both caches
    return Usage(input_tokens=fresh, output_tokens=output, cache_read_tokens=read, cache_write_tokens=write,
                 requests=requests)


def _shutdown(data: dict) -> list[tuple[str, Usage]]:
    found = []
    metrics = data.get("modelMetrics")
    for model, values in (metrics.items() if isinstance(metrics, dict) else []):
        if not isinstance(values, dict):
            continue
        requests = values.get("requests")
        count = as_int(requests.get("count")) if isinstance(requests, dict) else None
        usage = _usage(values.get("usage") if isinstance(values.get("usage"), dict) else {}, count)
        if usage is not None:
            found.append((str(model), usage))
    return found


class Copilot:
    tool = TOOL

    def __init__(self, home: Path | None = None) -> None:
        self.home = home if home is not None else default_home()

    def available(self) -> bool:
        return (self.home / "session-state").is_dir()

    def sessions(self, repo: Repo) -> list[Session]:
        if not self.available():
            return []
        found = []
        for record in sorted((self.home / "session-state").glob("*/events.jsonl")):
            session = self._read(record, repo)
            if session is not None:
                found.append(session)
        return found

    def _read(self, record: Path, repo: Repo) -> Session | None:
        workspace = _workspace(record.parent / "workspace.yaml")
        cwd, branch = workspace.get("cwd") or None, workspace.get("branch") or None
        rows, skipped = [], 0
        try:
            with record.open(encoding="utf-8", errors="replace") as handle:
                for raw in handle:
                    try:
                        row = json.loads(raw)
                    except ValueError:
                        skipped += 1
                        continue
                    if isinstance(row, dict) and isinstance(row.get("type"), str):
                        rows.append(row)
        except OSError:
            return None
        for row in rows:
            if row["type"] == "session.start" and isinstance(row.get("data"), dict):
                context = row["data"].get("context") if isinstance(row["data"].get("context"), dict) else {}
                cwd = context.get("cwd") or row["data"].get("cwd") or cwd
                branch = context.get("branch") or branch
        if not repo.holds(cwd):
            return None
        session = Session(tool=TOOL, id=record.parent.name, cwd=cwd)
        per_call = any(row["type"] in PER_CALL for row in rows)
        totals: list[Event] = []
        for row in rows:
            events = self._event(row, cwd, branch, per_call)
            if events and row["type"] == "session.shutdown":
                totals.extend(events)
            elif events:
                session.events.extend(events)
        # Totals at shutdown carry tokens, not activity: they take the time of the last activity.
        last = max((e.time for e in session.events), default=None)
        session.events.extend(replace(e, time=last) if last else e for e in totals)
        session.events.sort(key=lambda e: e.time)
        session.unknown["steps"] = STEPS_REASON
        session.unknown["subagents"] = SUBAGENTS_REASON
        usages = [e.usage for e in session.events if e.usage is not None]
        if not usages:
            session.unknown["tokens"] = NO_USAGE_REASON
            session.unknown["requests"] = NO_USAGE_REASON
        else:
            if any(u.input_tokens is None or u.output_tokens is None for u in usages):
                session.unknown["tokens"] = "a Copilot usage event lacks its token counts"
            if any(u.requests is None for u in usages):
                session.unknown["requests"] = "the Copilot totals hold no request count"
        if skipped:
            session.unknown["skipped"] = f"{skipped} unreadable record line(s) skipped"
        return session if session.events else None

    def _event(self, row: dict, cwd: str | None, branch: str | None, per_call: bool) -> list[Event] | None:
        time = parse_time(row.get("timestamp"))
        if time is None:
            return None
        kind, data = row["type"], row.get("data") if isinstance(row.get("data"), dict) else {}
        if kind == "user.message":
            return [Event(time=time, kind="human", branch=branch, cwd=cwd)]
        if kind in PER_CALL and per_call:
            model, usage = _call_usage(data)
            return [Event(time=time, kind="agent", branch=branch, cwd=cwd, model=model, usage=usage)]
        if kind == "session.shutdown" and not per_call:
            return [Event(time=time, kind="agent", branch=branch, cwd=cwd, model=model, usage=usage)
                    for model, usage in _shutdown(data)] or None
        if kind.startswith(("assistant.", "tool.")):
            return [Event(time=time, kind="agent", branch=branch, cwd=cwd)]
        return None


register(TOOL, Copilot)
