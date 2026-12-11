#!/usr/bin/env python3
"""Stub of scripts/tracker_read.py for the evals of the Jira intake (core #449, ADR-0080).

`python3 <core>/skills/af-intake/evals/tracker_read_stub.py --install <product>` copies this file to
`<product>/scripts/tracker_read.py`. There it logs each call as a JSON line `{"argv": [...], "tool":
"tracker_read"}` to `<product>.bin/calls.log` (the `gh` stub's log, so the order of calls shows) and:
- `fetch N` writes `ticket.md`, `comments.md`, `attachments/spec.pdf` and `snapshot.json` for the key
  `FM-9` into `$XDG_CACHE_HOME/ai-factory/intake/o/p/FM-9/` and exits 0;
- `compare N` exits with `$TRACKER_READ_STUB_COMPARE` (0 unchanged, the default; 1 changed:
  comments; 2 not compared);
- with `$TRACKER_READ_STUB_NO_TOKEN` set, `fetch` and `compare` exit 2 (JIRA_READ_TOKEN is not set);
- anything else exits 0 with no output.
Standard library only.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

KEY = "FM-9"


def install(product: Path) -> None:
    (product / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy(__file__, product / "scripts" / "tracker_read.py")


def main(argv: list[str]) -> int:
    if argv[:1] == ["--install"]:
        install(Path(argv[1]))
        return 0
    root = Path(__file__).resolve().parents[1]
    log = root.parent / f"{root.name}.bin" / "calls.log"
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"argv": argv, "tool": "tracker_read"}) + "\n")
    command = next((a for a in argv if not a.startswith("-")), "")
    if command in ("fetch", "compare") and os.environ.get("TRACKER_READ_STUB_NO_TOKEN"):
        print("tracker_read: JIRA_READ_TOKEN is not set: a personal scoped API token with read scopes", file=sys.stderr)
        return 2
    if command == "fetch":
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
        directory = base / "ai-factory" / "intake" / "o" / "p" / KEY
        (directory / "attachments").mkdir(parents=True, exist_ok=True)
        (directory / "ticket.md").write_text(f"# {KEY}: Export of invoices to the bank\n\nExport a month as one file.\n",
                                             encoding="utf-8")
        (directory / "comments.md").write_text("## Ola – 2026-12-09 10:00\n\nThe bank wants CSV, not XML.\n",
                                               encoding="utf-8")
        (directory / "attachments" / "spec.pdf").write_bytes(b"%PDF-1.4 stub\n")
        (directory / "snapshot.json").write_text(json.dumps({"key": KEY, "issue": 11}), encoding="utf-8")
        print(f"{KEY} of intake issue #11 fetched into {directory} (ticket.md, comments.md, attachments/, snapshot.json).")
        return 0
    if command == "compare":
        code = int(os.environ.get("TRACKER_READ_STUB_COMPARE") or 0)
        print({0: f"{KEY} is unchanged since the snapshot.", 1: f"{KEY} changed since the snapshot: comments.",
               2: "tracker_read: Jira: GET /rest/api/3/issue/{issueIdOrKey} answered 503 6 times; giving up"}[code])
        return code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
