"""The GitHub Copilot adapter, in an ASSUMED record format (ADR-0095, spec 468 research R2).

No Copilot-harness session was available to verify the format; it follows third-party descriptions of
`${COPILOT_HOME:-~/.copilot}/session-state/<session>/events.jsonl` (events with `type`, `data`, `timestamp`)
and `workspace.yaml`. Whatever the records do not hold is reported unknown with a reason, never zero. The
follow-up Task T-73 (#495) verifies the format on a real session. The adapter keeps no text of a session.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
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


def _call_usage(data: dict) -> tuple[str | None, Usage]:
    inner = data.get("usage") if isinstance(data.get("usage"), dict) else data
    model = data.get("model") or inner.get("model")
    usage = _usage(inner, requests=1) or Usage(None, None, None, None, 1)
    return (model if isinstance(model, str) else None), usage


def _usage(values: dict, requests: int | None) -> Usage | None:
    """One call's or one model's usage; a count the record does not hold is None, never 0."""
    total = as_int(values.get("inputTokens"))
    output = as_int(values.get("outputTokens"))
    if total is None and output is None:
        return None
    read = as_int(values.get("cacheReadTokens"))
    write = as_int(values.get("cacheWriteTokens"))
    # inputTokens includes both cache buckets (assumed format): fresh input is known only with both. The records give
    # no 5-minute / 1-hour split of the cache writes, so it stays unknown (spec 524).
    fresh = None if None in (total, read, write) else max(total - read - write, 0)
    return Usage(input_tokens=fresh, output_tokens=output, cache_read_tokens=read, cache_write_tokens=write,
                 requests=requests)


def _activity(kind: str) -> bool:
    """An event type that marks the human's or the agent's activity, or a call's usage."""
    return kind == "user.message" or kind in PER_CALL or kind.startswith(("assistant.", "tool."))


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
        except OSError as error:
            if not repo.holds(cwd):
                return None
            return Session(tool=TOOL, id=record.parent.name, cwd=cwd,
                           unknown={"records": f"the record file cannot be read ({type(error).__name__})"})
        for row in rows:
            if row["type"] == "session.start" and isinstance(row.get("data"), dict):
                context = row["data"].get("context") if isinstance(row["data"].get("context"), dict) else {}
                cwd = context.get("cwd") or row["data"].get("cwd") or cwd
                branch = context.get("branch") or branch
        if not repo.holds(cwd):
            return None
        session = Session(tool=TOOL, id=record.parent.name, cwd=cwd)
        per_call = any(row["type"] in PER_CALL for row in rows)
        totals: list[tuple[datetime | None, str, Usage]] = []
        untimed = untimed_usage = 0
        for row in rows:
            time = parse_time(row.get("timestamp"))
            if row["type"] == "session.shutdown":
                data = row["data"] if isinstance(row.get("data"), dict) else {}
                if not per_call:
                    totals.extend((time, model, usage) for model, usage in _shutdown(data))
                continue
            events = self._events(row, time, cwd, branch, per_call)
            if time is None and _activity(row["type"]):
                untimed += 1
                if row["type"] in PER_CALL:
                    untimed_usage += 1
            else:
                session.events.extend(events)
        # Totals at shutdown carry tokens, not activity: they take the time of the last activity.
        last = max((e.time for e in session.events), default=None)
        for time, model, usage in totals:
            if last or time:
                session.events.append(Event(time=last or time, kind="agent", branch=branch, cwd=cwd,
                                            model=model, usage=usage))
        session.events.sort(key=lambda e: e.time)
        if rows and not session.events:
            session.unknown["records"] = ("the Copilot events carry no readable `timestamp` (assumed format)"
                                          if untimed else "the Copilot record holds no known event (assumed format)")
            return session
        session.unknown["steps"] = STEPS_REASON
        session.unknown["subagents"] = SUBAGENTS_REASON
        usages = [e.usage for e in session.events if e.usage is not None]
        if untimed_usage:
            session.unknown["tokens"] = session.unknown["requests"] = (
                f"{untimed_usage} Copilot usage event(s) without a readable `timestamp` (assumed format)")
        elif not usages:
            session.unknown["tokens"] = session.unknown["requests"] = NO_USAGE_REASON
        else:
            if any(None in (u.input_tokens, u.output_tokens, u.cache_read_tokens, u.cache_write_tokens)
                   for u in usages):
                session.unknown["tokens"] = "a Copilot usage event lacks some token counts (assumed format)"
            if any(u.requests is None for u in usages):
                session.unknown["requests"] = "the Copilot totals hold no request count (assumed format)"
        if skipped or untimed:
            session.unknown["skipped"] = (f"{skipped} unreadable and {untimed} untimed record line(s) skipped")
        return session if session.events or session.unknown else None

    def _events(self, row: dict, time: datetime | None, cwd: str | None, branch: str | None,
                per_call: bool) -> list[Event]:
        kind, data = row["type"], row.get("data") if isinstance(row.get("data"), dict) else {}
        if time is None:
            return []
        if kind == "user.message":
            return [Event(time=time, kind="human", branch=branch, cwd=cwd)]
        if kind in PER_CALL:
            if not per_call:
                return []
            model, usage = _call_usage(data)
            return [Event(time=time, kind="agent", branch=branch, cwd=cwd, model=model, usage=usage)]
        if kind.startswith(("assistant.", "tool.")):
            return [Event(time=time, kind="agent", branch=branch, cwd=cwd)]
        return []


register(TOOL, Copilot)
