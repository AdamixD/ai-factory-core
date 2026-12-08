#!/usr/bin/env python3
"""Create a product in a given state for the evals of af-factory (spec 065).

Usage (from the core root):
  python3 skills/af-factory/evals/fixture.py --state <state> <target>

Product `formula-maker` (stack `react`, which provides `ui`) from the af-roadmap fixture:
  p0b          sources and accepted requirements, no roadmap (on develop)
  p0b-open     sources, requirements all proposed after product grilling, no roadmap
               (on develop; C-6, core ADR-0069)
  p0b-open-docs  p0b-open + the work branch `docs/<n>-product-description` with issue #<n>
               that adds docs/product.md and docs/GLOSSARY.md from the grilling (lean path)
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
               branch), from the af-roadmap fixture: the stub holds the roadmap's
               issues and US-01's pull request (#184) merged, while the roadmap still
               says US-01 is in progress
  core-deferred  core + the tag v0.1.0 on a local `main` and an open Task "Deferred
               review findings of #161" (af-roadmap fixture state `core-deferred`,
               core ADR-0059)

Every state from p1 on has the product's docs/product.md (core ADR-0022), so its
evals are not about the backfill step.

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
PRODUCT_MD = """# Formula Maker

A web application in which cosmetic technologists compose formulas and the R&D manager approves them.

## Problem
Formulas live in spreadsheets; limits of raw materials are checked by hand (SRC-01@v1).

## Users
| User | Goal | Their words |
|---|---|---|
| technologist | composes a formula within the limits | "receptura", "faza" (SRC-02@v1) |
| R&D manager | approves formulas | "zatwierdzenie" (SRC-01@v1) |

## North Star and input metrics
- North Star: formulas approved without a limit correction.
- Inputs: share of formulas checked against the limits; time from draft to approval.

## Goals
- G-1 Every formula respects the raw material limits.
- G-2 An approved formula cannot change.

## Scope
- Formulas, their phases and raw materials with limits; approval.

## Non-goals
- Production planning and costing.

## Constraints
- Repository visibility: public (pilot, fictitious data only; core ADR-0046).
- Data: fictitious formulas and suppliers only.
- Platform: web application.

## Links
- Requirements: `docs/requirements/requirements.md`. Roadmap: `docs/roadmap.md`.

## Sources
- SRC-01@v1, SRC-02@v1; product grilling 2026-11-28.
"""
GLOSSARY_MD = """| Term | Meaning | Source terms |
|---|---|---|
| formula | A product's composition: phases and their raw materials in percentages. | receptura (SRC-02@v1) |
"""
CODE = "export const rawMaterials = [{ inciName: 'Aqua', function: 'solvent', maxConcentration: 100 }];\n"


class FixtureError(Exception):
    pass


def write(target: Path, rel: str, text: str) -> None:
    path = target / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=["p0b", "p0b-open", "p0b-open-docs", "p1", "p1-plan", "p1-review", "p1-incoming", "p1-bugs", "p1-deferred", "p4",
                                                           "core", "core-deferred"])
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if args.state in ("core", "core-deferred"):
        return build_core(target, args.state)
    base = {"p0b-open-docs": "p0b-open"}.get(args.state, args.state if args.state in ("p0b", "p0b-open", "p4") else "p1")
    made = subprocess.run([sys.executable, ROADMAP_FIXTURE, "--state", base, target], cwd=CORE, check=True,
                          capture_output=True, text=True, env=ENV)
    bin_dir = Path(json.loads(made.stdout.strip().splitlines()[-1])["gh"])
    branch = "develop"
    if base in ("p1", "p4"):  # products past P0b have their one-page why (core ADR-0022)
        write(target, "docs/product.md", PRODUCT_MD)
        commit(target, "docs: #1 describe the product")

    if args.state == "p0b-open-docs":
        stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
        issue = stub["next"]
        stub["next"] += 1
        stub["issues"].append({"number": issue, "title": "Product grilling: product description and glossary",
                               "body": "Product-level grilling at P0b (af-grilling).", "state": "OPEN", "labels": [],
                               "issueType": {"name": "Task"}, "parent": None})
        (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
        branch = f"docs/{issue}-product-description"
        run("git", "switch", "--quiet", "--create", branch, cwd=target)
        write(target, "docs/product.md", PRODUCT_MD)
        write(target, "docs/GLOSSARY.md", GLOSSARY_MD)
        commit(target, f"docs: #{issue} describe the product and start the glossary")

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


def build_core(target: Path, state: str = "core") -> int:
    """Core at the current commit on `develop` with its roadmap: the af-roadmap fixture's state of that name."""
    if target.exists():
        raise FixtureError(f"{target} exists")
    made = subprocess.run([sys.executable, ROADMAP_FIXTURE, "--state", state, target], cwd=CORE, check=True,
                          capture_output=True, text=True, env=ENV)
    print(made.stdout.strip().splitlines()[-1])
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return build(argv)
    except FixtureError as exc:
        print(f"fixture: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
