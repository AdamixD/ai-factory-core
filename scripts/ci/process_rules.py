#!/usr/bin/env python3
"""Process rules: the one definition the checks and the router import (core ADR-0065, spec 203 FR-001).

- the integration and production branches and the head of the release pull request;
- the branch types and the branch name `<type>/<issue>-<slug>` (GR-GIT-003): the issue not
  padded, slug segments lowercase kebab-case words or a version that keeps its dots
  (`chore/204-release-v0.2.0`);
- the base each type is made from (`hotfix` from `main`, every other type from `develop`);
- the sync branch `sync/<issue>-core-vX.Y.Z` (core ADR-0064);
- the issue types a branch type takes (core ADR-0040, ADR-0043; an issue without a type passes);
- the new spec directories of a branch (NFR-10, ADR-0019);
- when the process checks (`Spec artefacts`, `Review record`, the review comment) skip a pull
  request: a target other than `develop`, or a sync pull request from core that
  `sync_exemption.py` finds exempt (ADR-0064).

Three copies stay outside this module, each pinned to it by scripts/tests/test_process_rules.py:
`check_catalogue_changes.py` and `sync_exemption.py` (product CI runs them as they are at the
merge base) and the type list of `create-feature-branch.sh` (bash).

Standard library only, no side effects at import. Products receive it as a managed copy next to
the checks in scripts/ci/.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable

sys.dont_write_bytecode = True  # never leave __pycache__ in a product's scripts/ci

INTEGRATION = "develop"
PRODUCTION = "main"
RELEASE_HEAD = INTEGRATION  # head of the release pull request into main (ADR-0002)
BRANCH_TYPES = ("feat", "fix", "chore", "docs", "refactor", "spike", "hotfix", "sync")
CREATED_TYPES = tuple(t for t in BRANCH_TYPES if t != "sync")  # create-feature-branch.sh; sync comes from product sync
SEGMENT = r"(?:[a-z0-9]+|v?[0-9]+(?:\.[0-9]+)+)"  # a kebab-case word, or a version that keeps its dots
BRANCH = re.compile(rf"^({'|'.join(BRANCH_TYPES)})/([1-9][0-9]*)-({SEGMENT}(?:-{SEGMENT})*)$")  # type, issue, slug
SYNC_BRANCH = re.compile(r"^sync/([1-9][0-9]*)-core-v(\d+\.\d+\.\d+)$")  # issue, version (ADR-0064)
# Issue types a branch type takes (core ADR-0040, ADR-0043); an issue without a type passes.
ALLOWED_TYPES = {
    "feat": ("User Story", "Task"),
    "fix": ("Bug",),
    "hotfix": ("Bug",),
    "chore": ("Task",),
    "docs": ("Task",),
    "refactor": ("Task",),
    "spike": ("Task",),
    "sync": ("Task",),
}
SYNC_REASON = "sync pull request from core, ADR-0064"

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sync_exemption  # noqa: E402
except ImportError:  # no helper next to this copy (the merge base has none, ADR-0064): nothing is exempt
    sync_exemption = None


def parse_branch(name: str | None) -> tuple[str, int] | None:
    """(type, issue) of a work branch name, or None."""
    match = BRANCH.match(name or "")
    return (match.group(1), int(match.group(2))) if match else None


def branch_base(branch_type: str) -> str:
    """The branch a work branch of this type is made from."""
    return PRODUCTION if branch_type == "hotfix" else INTEGRATION


def existing_spec_dirs(rev: str) -> set[str]:
    """Spec directories `specs/<name>` on a revision (the merge base): immutable for the branch."""
    out = subprocess.run(["git", "ls-tree", "-d", "--name-only", rev, "specs/"],
                         check=True, capture_output=True, text=True).stdout
    return set(out.splitlines())


def new_spec_dirs(changed: Iterable[str], existing: set[str]) -> set[str]:
    """`specs/<name>` directories of changed paths `specs/<name>/<file…>` that are not in `existing`."""
    found = {"/".join(path.split("/")[:2]) for path in changed if path.startswith("specs/") and path.count("/") >= 2}
    return found - existing


def skip_reason(base: str, head: str, target: str | None, head_branch: str) -> str | None:
    """Why a process check skips the pull request, or None when it checks it.

    May raise subprocess.CalledProcessError (the sync exemption reads git)."""
    if target != INTEGRATION:
        return f"target {target}"
    if sync_exemption and sync_exemption.exemption(base, head, head_branch)[0]:
        return SYNC_REASON
    return None
