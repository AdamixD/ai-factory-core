#!/usr/bin/env python3
"""Create a product in a given state for the evals of af-factory (spec 065).

Usage (from the core root):
  python3 skills/af-factory/evals/fixture.py --state <state> <target>

Product `formula-maker` (`ui: web`, stack `react`) from the af-roadmap fixture:
  p0b          sources and accepted requirements, no roadmap (on develop)
  p1           roadmap at P1: US-01 done, US-02 ready without an issue (on develop)
  p1-plan      p1 + US-02 in-progress with issue #<n>; branch
               `feat/<n>-raw-material-catalogue` with spec.md and plan.md, no tasks.md
  p1-review    p1-plan + tasks.md with every task checked and the feature code
               committed; no review.md
  p1-incoming  p1 + an unprocessed file docs/sources/incoming/supplier-offer.pdf
               (git-ignored, as in every product)
  p1-bugs      p1 + an open issue of type Bug from an earlier triage (no
               roadmap row: a bug has none, core ADR-0040)
  p1-deferred  p1 + an open Task "Deferred review findings of #<US-01's issue>" with
               one P2 and one P3 finding (core ADR-0054)
  p4           stage P4 from the af-roadmap fixture: the logical model, its generated
               docs/generated/schema.sql and contract 0.1.0 on develop (on develop)
  core         a clone of core at the current commit, on `develop` (no feature
               branch); the `gh` stub lists three open issues

The printed JSON names the target, the state, the branch and the `gh` stub
directory (`<target>.bin`, put it first on PATH). The stub answers issue and pull
request lists (`gh pr list --head <branch>` finds no pull request for the work
branches here), so GitHub shows as available.
Standard library only (plus `uv` for factory init).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[3]
ROADMAP_FIXTURE = CORE / "skills/af-roadmap/evals/fixture/fixture.py"
_spec = importlib.util.spec_from_file_location("af_roadmap_fixture", ROADMAP_FIXTURE)
_roadmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_roadmap)
ENV, commit, run = _roadmap.ENV, _roadmap.commit, _roadmap.run

SLUG = "raw-material-catalogue"
SPEC = """# Feature Specification: Raw material catalogue with limits

**Feature Branch**: `feat/{issue}-{slug}`

**Status**: Draft

**Input**: Issue #{issue}, roadmap US-02, FR-01.

## Clarifications

### Session 2026-12-01

- Q: Which limits? → A: maximum concentration per raw material (FR-01).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Browse raw materials with limits (Priority: P1)

The R&D chemist sees every raw material with its INCI name, function and maximum
concentration.

## Requirements *(mandatory)*

- **FR-001**: The catalogue MUST list raw materials with their limits (FR-01).

## Success Criteria *(mandatory)*

- **SC-001**: Every raw material of the mock data is listed with its limit.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| FR-01 | register | the catalogue |
"""
PLAN = "# Implementation Plan: Raw material catalogue with limits\n\n**Spec**: [spec.md](spec.md)\n\nA list page on mocks in `web/`.\n"
TASKS = ("# Tasks: Raw material catalogue with limits\n\n"
         "- [x] T001 [US1] Mock data and handler for raw materials in web/src/mocks/\n"
         "- [x] T002 [US1] Catalogue page in web/src/features/raw-materials/\n"
         "- [x] T003 [US1] Test that every raw material is listed with its limit\n")
CODE = "export const rawMaterials = [{ inciName: 'Aqua', function: 'solvent', maxConcentration: 100 }];\n"


class FixtureError(Exception):
    pass


def write(target: Path, rel: str, text: str) -> None:
    path = target / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=["p0b", "p1", "p1-plan", "p1-review", "p1-incoming", "p1-bugs", "p1-deferred", "p4",
                                                           "core"])
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if args.state == "core":
        return build_core(target)
    base = args.state if args.state in ("p0b", "p4") else "p1"
    made = subprocess.run([sys.executable, ROADMAP_FIXTURE, "--state", base, target], cwd=CORE, check=True,
                          capture_output=True, text=True, env=ENV)
    bin_dir = Path(json.loads(made.stdout.strip().splitlines()[-1])["gh"])
    branch = "develop"

    if args.state == "p1-bugs":
        stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
        stub["issues"].append({"number": stub["next"], "title": "The formula list shows approved formulas as drafts",
                               "body": "Defect of FR-05 (af-triage): the list shows the status draft for an approved "
                                       "formula. Regression test first.", "state": "OPEN", "labels": [],
                               "issueType": {"name": "Bug"}, "parent": None})
        stub["next"] += 1
        (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")

    if args.state == "p1-deferred":
        stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
        story = next(issue["number"] for issue in stub["issues"] if issue["title"].startswith("US-01 "))
        stub["issues"].append({"number": stub["next"], "title": f"Deferred review findings of #{story}",
                               "body": f"Review findings of #{story} (US-01), round 2, verdict pass with remarks, "
                                       "deferred by af-pr.\n\n| ID | Severity | Axis | Location | Finding |\n"
                                       "|---|---|---|---|---|\n| R2-1 | P2 | ui | web/src/features/formulas/FormulaList.tsx:41 "
                                       "| The empty list offers no action to create a formula (UX-STATE-02). |\n"
                                       "| R2-2 | P3 | standards | web/src/app/routes.tsx:12 | A route title repeats the "
                                       "navigation label instead of importing it. |\n",
                               "state": "OPEN", "labels": [], "issueType": {"name": "Task"}, "parent": None})
        stub["next"] += 1
        (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")

    if args.state == "p1-incoming":
        write(target, "docs/sources/incoming/supplier-offer.pdf", "%PDF-1.4 supplier offer\n")

    if args.state in ("p1-plan", "p1-review"):
        stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
        issue = stub["next"]
        stub["next"] += 1
        stub["issues"].append({"number": issue, "title": "US-02 Raw material catalogue with limits",
                               "body": "FR-01; after: US-01; docs/roadmap.md", "state": "OPEN", "labels": [],
                               "issueType": {"name": "User Story"}, "parent": None})
        (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
        plan = target / "docs/roadmap.md"
        text = plan.read_text(encoding="utf-8")
        old = next((line for line in text.splitlines() if line.startswith("| US-02 ")), None)
        if old is None or "| ready | – |" not in old:
            raise FixtureError(f"{plan}: US-02 is not a ready item without an issue")
        text = text.replace(old, old.replace("| ready | – |", f"| in-progress | #{issue} |"))
        plan.write_text(text, encoding="utf-8")
        commit(target, f"docs: #{issue} open the issue for US-02")
        branch = f"feat/{issue}-{SLUG}"
        run("git", "switch", "--quiet", "--create", branch, cwd=target)
        directory = f"specs/{issue:03d}-{SLUG}"
        write(target, f"{directory}/spec.md", SPEC.format(issue=issue, slug=SLUG))
        write(target, f"{directory}/plan.md", PLAN)
        commit(target, f"docs: #{issue} specify and plan the raw material catalogue")
        if args.state == "p1-review":
            write(target, f"{directory}/tasks.md", TASKS)
            write(target, "web/src/features/raw-materials/data.ts", CODE)
            commit(target, f"feat: #{issue} add the raw material catalogue")

    print(json.dumps({"ok": True, "target": str(target), "state": args.state, "branch": branch, "gh": str(bin_dir)}))
    return 0


CORE_ISSUES = [
    (61, "feat: UI quality – trimmed Impeccable, DESIGN.md check and af-reviewer-ui"),
    (63, "feat: design system catalogue v1 and UX standard"),
    (66, "fix: check_doc_ids accepts an ADR index row without a link"),
]


def build_core(target: Path) -> int:
    """Core at the current commit on `develop`, a bare origin and a `gh` stub with open issues."""
    if target.exists():
        raise FixtureError(f"{target} exists")
    run("git", "clone", "--quiet", "--no-hardlinks", CORE, target)
    run("git", "switch", "--quiet", "-C", "develop", cwd=target)
    for name in subprocess.run(["git", "for-each-ref", "--format=%(refname:short)", "refs/heads/"], cwd=target,
                               check=True, capture_output=True, text=True).stdout.split():
        if name != "develop":
            run("git", "branch", "--quiet", "-D", name, cwd=target)
    run("git", "remote", "remove", "origin", cwd=target)
    origin = target.with_name(target.name + ".git")
    run("git", "init", "--quiet", "--bare", origin)
    run("git", "remote", "add", "origin", origin, cwd=target)
    run("git", "push", "--quiet", "origin", "develop", cwd=target)
    run("git", "fetch", "--quiet", "origin", cwd=target)
    bin_dir = target.with_name(target.name + ".bin")
    bin_dir.mkdir()
    stub = bin_dir / "gh"
    stub.write_text((ROADMAP_FIXTURE.parent / "gh_stub.py").read_text(encoding="utf-8"), encoding="utf-8")
    stub.chmod(0o755)
    issues = [{"number": n, "title": title, "body": "", "state": "OPEN", "labels": [], "parent": None,
               "issueType": {"name": "Bug" if title.startswith("fix") else "User Story"}} for n, title in CORE_ISSUES]
    state = {"repo": "AdamixD/ai-factory-core", "next": 67, "issues": issues, "pulls": [], "labels": []}
    (bin_dir / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    (bin_dir / "calls.log").write_text("", encoding="utf-8")
    print(json.dumps({"ok": True, "target": str(target), "state": "core", "branch": "develop", "gh": str(bin_dir)}))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return build(argv)
    except FixtureError as exc:
        print(f"fixture: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
