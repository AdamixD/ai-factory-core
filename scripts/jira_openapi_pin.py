#!/usr/bin/env python3
"""Pin the Jira Cloud REST OpenAPI description that tracker-sync is tested against (ADR-0078; spec 424).

Reads the upstream description (swagger v3, about 2.5 MB; its `info.version` is a snapshot hash,
so the pin is the file's sha256) and writes an extract: the operations of
`scripts/tracker_sync.py` OPERATIONS, the schemas they reference (transitively) and `x-pin` with
the source URL, the sha256 of the full upstream file, the date and the operation names. The fake
Jira and the contract test (scripts/tests/) read only the extract; CI never downloads anything.

Refresh after adding an operation to OPERATIONS, or to follow a newer API:
  curl -sSL -o /tmp/swagger-v3.v3.json https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json
  python3 scripts/jira_openapi_pin.py --from /tmp/swagger-v3.v3.json
  python3 -m unittest discover -s scripts/tests -p 'test_tracker_sync*.py'
--check rebuilds the extract from --from and fails when the committed one differs.

Usage: jira_openapi_pin.py [--from FILE] [--check] [--date YYYY-MM-DD]
Exit code 0 = written or equal, 1 = differs (--check) or an operation is missing upstream.
Core only (not managed into products). Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tracker_sync  # noqa: E402

SOURCE = "https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json"
EXTRACT = ROOT / "scripts/tests/fixtures/jira/swagger-v3.extract.json"


def _refs(node: object, schemas: dict, found: set[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str) and value.startswith("#/components/schemas/"):
                name = value.rsplit("/", 1)[1]
                if name not in found:
                    found.add(name)
                    _refs(schemas[name], schemas, found)
            else:
                _refs(value, schemas, found)
    elif isinstance(node, list):
        for item in node:
            _refs(item, schemas, found)


def extract(upstream: dict, sha256: str, fetched: str) -> dict:
    paths: dict[str, dict] = {}
    missing = []
    for name, (method, template, _kind) in tracker_sync.OPERATIONS.items():
        operation = upstream.get("paths", {}).get(template, {}).get(method.lower())
        if operation is None:
            missing.append(f"{name}: {method} {template}")
            continue
        entry = paths.setdefault(template, {})
        if "parameters" in upstream["paths"][template]:
            entry["parameters"] = upstream["paths"][template]["parameters"]
        entry[method.lower()] = operation
    if missing:
        raise SystemExit("not in the upstream description: " + "; ".join(missing))
    schemas = upstream.get("components", {}).get("schemas", {})
    found: set[str] = set()
    _refs(paths, schemas, found)
    return {
        "openapi": upstream["openapi"],
        "info": {"title": upstream["info"]["title"], "version": upstream["info"]["version"]},
        "x-pin": {"source": SOURCE, "sha256": sha256, "fetched": fetched,
                  "operations": sorted(tracker_sync.OPERATIONS)},
        "paths": dict(sorted(paths.items())),
        "components": {"schemas": {name: schemas[name] for name in sorted(found)}},
    }


def render(document: dict) -> str:
    return json.dumps(document, indent=1, sort_keys=False, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--from", dest="source", help="a downloaded upstream file (default: download it)")
    parser.add_argument("--check", action="store_true", help="fail when the committed extract differs")
    parser.add_argument("--date", help="the fetch date to record (default: today, or the committed one with --check)")
    args = parser.parse_args(argv)
    if args.source:
        raw = Path(args.source).read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=60) as answer:  # noqa: S310 (a constant https URL)
            raw = answer.read()
    sha256 = hashlib.sha256(raw).hexdigest()
    committed = json.loads(EXTRACT.read_text(encoding="utf-8")) if EXTRACT.is_file() else None
    fetched = args.date or (committed["x-pin"]["fetched"] if args.check and committed
                            else datetime.date.today().isoformat())
    text = render(extract(json.loads(raw), sha256, fetched))
    print(f"upstream sha256 {sha256}")
    if args.check:
        if EXTRACT.is_file() and EXTRACT.read_text(encoding="utf-8") == text:
            print(f"{EXTRACT.relative_to(ROOT)} matches")
            return 0
        print(f"{EXTRACT.relative_to(ROOT)} differs: run without --check to refresh it", file=sys.stderr)
        return 1
    EXTRACT.parent.mkdir(parents=True, exist_ok=True)
    EXTRACT.write_text(text, encoding="utf-8")
    print(f"wrote {EXTRACT.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
