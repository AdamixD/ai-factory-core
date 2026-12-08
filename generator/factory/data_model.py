"""Product sync: regenerate the data model package (core ADR-0068 point 6, FR-42, spec 312).

The paths under `docs/generated/data-model/` count as sync paths of a sync pull request
(`scripts/ci/sync_exemption.py`) because a managed script writes them and CI `Data model`
regenerates and compares them byte for byte. After product sync has written the managed files,
`regenerate()` runs the product's own copy of `scripts/data_model_package.py` – the one this sync
just wrote – then, when the product has it, `scripts/data_model_diagram.py` (the ER diagrams,
core US-30, GR-DATA-019), and reports the package files they changed. `docs/generated/schema.sql` is not
regenerated: a change of the generated DDL is a database change the product takes on the full path.

A product without a data model, or without the script, has nothing to regenerate. A model the
script rejects (a broken guardrail, or the previous format without the legacy marker) is reported
as a conflict, so the sync fails and names the findings; the product fixes its model, or adds the
marker in a documentation-only pull request, and syncs again.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Callable

SCRIPT = "scripts/data_model_package.py"
DIAGRAMS = "scripts/data_model_diagram.py"
MODEL = "docs/data-model.md"
PACKAGE = "docs/generated/data-model"

Shell = Callable[[list[str], Path], "subprocess.CompletedProcess[str]"]


def _snapshot(product: Path) -> dict[str, bytes]:
    folder = product / PACKAGE
    if not folder.is_dir():
        return {}
    return {p.relative_to(product).as_posix(): p.read_bytes() for p in sorted(folder.iterdir()) if p.is_file()}


def regenerate(product: Path, shell: Shell, report) -> None:
    """Run the product's package script; add the changed package paths or a conflict to `report`."""
    changed, conflicts = _run(product, shell)
    report.changed += changed
    report.conflicts += conflicts


def _run(product: Path, shell: Shell) -> tuple[list[str], list[tuple[str, str]]]:
    if not (product / SCRIPT).is_file() or not (product / MODEL).is_file():
        return [], []
    before = _snapshot(product)
    for script in (SCRIPT, DIAGRAMS):
        if script == DIAGRAMS and not (product / DIAGRAMS).is_file():
            continue
        done = shell([sys.executable, script], product)
        if done.returncode != 0:
            findings = [line for line in (done.stderr + done.stdout).splitlines() if line.strip()]
            reason = "; ".join(findings[:3]) + (f" … and {len(findings) - 3} more" if len(findings) > 3 else "")
            return [], [(PACKAGE, f"{script} failed: {reason or f'exit {done.returncode}'}")]
    after = _snapshot(product)
    changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    return changed, []
