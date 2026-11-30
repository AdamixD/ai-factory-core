#!/usr/bin/env python3
"""Squash commit body from a pull request description (FR-19, ADR-0030; spec 057 FR-011).

Reads the description on stdin and prints it without complete HTML comments
(`<!-- … -->`, the template's guidance), with runs of blank lines collapsed and
surrounding blank lines removed. Code (fenced blocks and inline code spans) is
kept verbatim, so a literal `<!--` there survives; an unclosed `<!--` is kept.
The merge train (`scripts/merge-pr.sh`) passes the result to `gh pr merge
--body-file` for squash merges, so the record of a lean change (ADR-0019) reaches
git history.

Usage: gh pr view <pr> --json body --jq .body | python3 scripts/squash_body.py
Exit code 0. Standard library only.
"""

from __future__ import annotations

import re
import sys

# Leftmost wins: a complete HTML comment (removed, code inside it included), a fenced
# code block (``` or ~~~ at line start, up to the matching fence) or an inline code
# span (both kept, so a `<!--` inside code is not taken for a comment).
TOKEN = re.compile(
    r"(?P<comment><!--.*?-->)"
    r"|(?P<fence>^(?P<mark>```|~~~)[^\n]*\n.*?^(?P=mark)[^\n]*$)"
    r"|(?P<span>(?P<ticks>`+)(?!`).+?(?<!`)(?P=ticks)(?!`))",
    re.DOTALL | re.MULTILINE,
)
BLANK_RUN = re.compile(r"\n[ \t]*(\n[ \t]*)+\n")


def squash_body(text: str) -> str:
    text = text.replace("\r\n", "\n")
    body = TOKEN.sub(lambda m: "" if m.group("comment") else m.group(0), text)
    body = "\n".join(line.rstrip() for line in body.split("\n"))
    body = BLANK_RUN.sub("\n\n", body)
    return body.strip("\n")


def main() -> int:
    body = squash_body(sys.stdin.read())
    if body:
        print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
