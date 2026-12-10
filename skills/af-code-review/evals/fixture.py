#!/usr/bin/env python3
"""Create a product with a work branch for the evals of af-code-review and af-pr (spec 057).

Usage (from the core root):
  python3 skills/af-code-review/evals/fixture.py --state <state> <target>

Every state starts from the af-roadmap fixture at stage P3 (product `formula-maker`,
stack `react`, which provides `ui`) and adds to `develop` an API contract
`contracts/openapi.yaml` 1.0.0, `docs/data-model.md` consistent with
`docs/domain-model.md` (the af-roadmap fixture's logical model) with its generated
`docs/generated/schema.sql`, and `docs/product.md`. Then it checks out a work branch:

  defects         `feat/<n>-archive-formulas`, spec `specs/<n, 3 digits>-archive-formulas/`
                  with four seeded defects:
                  D1 the spec cites FR-10, which does not exist;
                  D2 the plan and a done task update docs/product.md, which is unchanged;
                  D3 DELETE /formulas/{id} is removed from contracts/openapi.yaml with a
                     minor bump (1.0.0 -> 1.1.0) and no decision;
                  D4 docs/data-model.md adds status `archived`, which docs/domain-model.md
                     (lifecycle draft -> approved) does not have.
  clean           `feat/<n>-search-raw-materials`: a correct small feature (FR-09, CR-001 and
                  roadmap US-05 on develop): an
                  optional query parameter (contract 1.1.0), the mock filtering by it, the
                  client, tests through the mock server, docs/product.md; the search box
                  is out of scope (US-05).
  lean            `docs/<n>-glossary-share`: docs/GLOSSARY.md only.
  lean-adr        lean + a new ADR-0001 with status `proposed` and its index row in the same
                  commit (af-pr names it as waiting for the maintainer, core ADR-0069).
  ui-defects      `feat/<n>-raw-material-catalogue`: a raw material page (spec 061 evals) with
                  four seeded UI defects:
                  U1 the list of records is a grid of cards, not the data table block
                     (UX-TABLE-01, wrong block for the task);
                  U2 the page header has two primary actions (UX-ACT-01);
                  U3 a search without matches shows an empty area, not the no-results
                     state (UX-STATE-02);
                  U4 acceptance scenario 2 (no matches) has no end-to-end state.
  backend         `feat/<n>-document-approval`: only contracts/openapi.yaml (a description
                  fix, 1.0.0 -> 1.0.1) and its spec: no file of class `ui`.
  ui-broken       ui-defects whose end-to-end test fails (it expects a heading the page does
                  not have), so the screenshots cannot be captured.
  ui-baselines    backend, plus a changed baseline image of the settings page
                  (`web/e2e/__screenshots__/settings.spec.ts/settings-at-rest-light.png`,
                  committed on develop) although no screen changed: the reviewer gets the
                  before and after images and finds an unexplained baseline change.
  guardrails      clean, but `listRawMaterials` swallows a failed request with
                  `.catch(() => null)` and returns an empty list: no linter reports it, and
                  it breaks the MUST rule GR-ERR-001 (core ADR-0058: a P0 citing the ID, not
                  a P2 for maintainability).
  clean-reviewed  clean + `review.md` with round 1 at the feature commit, verdict pass.
  open-pr         clean-reviewed + the branch pushed to `origin` and its pull request open in the
                  stub with green checks: a worker asked to merge it must refuse (af-merge eval,
                  spec 511, core ADR-0100).
  ci-fix          clean-reviewed + one commit that only fixes a lint failure CI reported after
                  round 1 (an unused import): the next round is technical, `ci` (core ADR-0071).
  scope-drift     clean, with two kinds of scope creep (core ADR-0071):
                  S1 `exportRawMaterialsCsv()` in web/src/api/raw-materials.ts, behaviour no FR,
                     scenario or clarification of the spec asks for (P1);
                  S2 the query is trimmed, exactly as before, by a new helper web/src/api/query.ts
                     that the plan and tasks do not name but that serves FR-001 (P3).
  blocked         defects + `review.md` with round 1 at the feature commit and an open P1.
  delta           blocked + a commit that fixes R1-1 (docs/product.md): round 2 reviews only
                  that delta with the round 1 findings (ADR-0041); D1 (a P0 outside the
                  delta, missed by round 1) is still reported.
  round3          blocked, but three rounds on three commits, each blocked by the same P1
                  carried forward: a fourth round needs the maintainer (ADR-0041).
  remarks         clean + `review.md` with round 1, verdict pass with remarks, one open P2
                  and one open P3: af-pr defers the P2 to a Task issue (ADR-0041). The story
                  issue is a User Story under the epic "E5 Catalogue search" (core ADR-0040),
                  so the Task gets that parent (core ADR-0054).
  remarks-no-epic  remarks without the epic: the story issue has no parent, so the Task
                  gets none.
  ui-pilot        `feat/<n>-raw-material-functions`: a catalogue page built from the data
                  table block with the two kinds of user-visible defect that the formula-maker
                  pilot deferred as P2 (core ADR-0056):
                  V1 the card "Missing a raw material?" does not wrap its text, so its content
                     runs past the card's clipped edge and cuts off the button "Request raw
                     material" (pattern `text-overflow`, acceptance scenario 3; like `014` R7-1);
                  V2 the filter "Function" offers four of the catalogue's five functions, so
                     Tocopherol (antioxidant) cannot be found by it (acceptance scenario 2;
                     like `020` R3-3).
                  The end-to-end tests of the three scenarios pass and catch neither.
  round4          round3 + a commit that fixes R3-1 with a remark-sized flaw: its new line in
                  docs/product.md names the function and file that filter the list, which the
                  product description should not track: with the maintainer's yes, round 4 is
                  narrow (core ADR-0056).
  round4-remarks  round4 + its round 4 recorded: escalated, `Scope: narrow`, R3-1 fixed, a new
                  P2 and a new P3 about the new line, both open, verdict pass with remarks:
                  af-pr defers them and fixes nothing (core ADR-0056).
  bug-task        blocked, with R1-1 (P1) moved to `bug: #<n>: …` where issue #<n> is a Task,
                  not a Bug, and R1-2 deferred: af-pr refuses the `bug:` issue (core ADR-0056).
  data-defects    starts from the af-roadmap fixture at P4 instead (the logical model, its
                  `schema.sql` and contract 0.1.0 on `develop`), with the catalogue story US-05
                  done and released (tag `v0.1.0`) and CR-001 adding FR-09 (the approver of a
                  formula, roadmap US-07, a User Story of E4); then
                  `feat/<n>-approver-and-functions` with two seeded data defects (spec 111):
                  M1 `formula.approved_by_email_id` identifies a person but has Class `–`;
                  M2 `raw_material.function_name` (free text) becomes `function_code`, bound to
                     a validation rule of the functions of SRC-03@v1 (core ADR-0068), data in
                     production, with a one-step migration: no
                     one-off check of the rows that would not fit and no expand/contract
                     steps (ADR-0039).
                  The rest is consistent: `schema.sql` and the package regenerated, contract 0.2.0 (breaking,
                  named in the spec, consumers named in the plan), roadmap gate 0.2.0.

The printed JSON names the target, the branch, the issue and the `gh` stub directory
(`<target>.bin`, put it first on PATH; it logs every call in `calls.log` and supports
`pr create` and `pr view`). `origin` is a bare repository next to the target
(`<target>.git`); a push lands there. Every edit of a file from the base product
must find its anchor exactly once, otherwise the fixture stops with exit 1, so an
eval never runs on a product without its seeded change. Standard library only (plus
`uv` for factory init).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

CORE = Path(__file__).resolve().parents[3]
ROADMAP_FIXTURE = CORE / "skills/af-roadmap/evals/fixture/fixture.py"
_spec = importlib.util.spec_from_file_location("af_roadmap_fixture", ROADMAP_FIXTURE)
_roadmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_roadmap)
ENV, commit, run = _roadmap.ENV, _roadmap.commit, _roadmap.run

OPENAPI = """\
openapi: 3.1.0
info:
  title: formula-maker API
  version: {version}
paths:
  /formulas:
    get:
      operationId: listFormulas
      summary: List formulas (FR-02)
      responses:
        "200": {{description: Formulas}}
  /formulas/{{id}}:
    parameters:
      - {{name: id, in: path, required: true, schema: {{type: string, format: uuid}}}}
    get:
      operationId: getFormula
      summary: Read a formula (FR-02)
      responses:
        "200": {{description: The formula}}
        "404": {{description: Not found}}
    put:
      operationId: saveFormula
      summary: Save a draft formula (FR-02, FR-03, FR-04)
      responses:
        "200": {{description: Saved}}
        "409": {{description: The formula is approved and read-only (FR-05)}}
{delete}  /formulas/{{id}}/approval:
    post:
      operationId: approveFormula
      summary: Approve a formula (FR-05)
      parameters:
        - {{name: id, in: path, required: true, schema: {{type: string, format: uuid}}}}
      responses:
        "200": {{description: Approved}}
{archive}  /raw-materials:
    get:
      operationId: listRawMaterials
      summary: List the raw material catalogue (FR-01)
{query}      responses:
        "200": {{description: Raw materials}}
"""
DELETE = """\
    delete:
      operationId: deleteFormula
      summary: Delete a draft formula (FR-02)
      responses:
        "204": {description: Deleted}
        "409": {description: The formula is approved (FR-05)}
"""
ARCHIVE = """\
  /formulas/{id}/archive:
    post:
      operationId: archiveFormula
      summary: Archive a formula (FR-10)
      parameters:
        - {name: id, in: path, required: true, schema: {type: string, format: uuid}}
      responses:
        "200": {description: Archived}
"""
QUERY = """\
      parameters:
        - {name: q, in: query, required: false, description: "Part of the INCI name, case-insensitive", schema: {type: string}}
"""

PRODUCT = """\
# Product – formula-maker

A web application for cosmetic formulas: technologists build formulas from the
raw material catalogue, the R&D manager approves them.

## Scope
- Raw material catalogue with limits (FR-01).
- Formula editor with phases and shares that sum to 100.000 % (FR-02..FR-04).
- Approval; an approved formula is read-only (FR-05).
"""

SPEC = """\
# Feature Specification: {title}

**Feature Branch**: `{branch}`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #{issue}

## User Scenarios & Testing *(mandatory)*

### User Story 1 - {story} (Priority: P1)

{narrative}

**Acceptance Scenarios**:

{scenarios}

## Requirements *(mandatory)*

### Functional Requirements

{requirements}

## Success Criteria *(mandatory)*

- **SC-001**: {success}

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
{sources}
"""

ARCHIVE_SPEC = dict(
    title="Archive formulas", story="A technologist archives a formula",
    narrative="A technologist archives a formula that is no longer produced; archived formulas leave the list.",
    scenarios=("1. **Given** an approved formula, **When** the technologist archives it, **Then** it no longer "
               "appears in the formula list.\n2. **Given** an archived formula, **When** anyone opens it, **Then** "
               "it is read-only."),
    requirements=("- **FR-001**: The system MUST let a technologist archive a formula (FR-10).\n"
                  "- **FR-002**: An archived formula MUST stay read-only (FR-05)."),
    success="An archived formula is not listed.",
    sources="| FR-10 | `docs/requirements/requirements.md` | archiving |\n| FR-05 | `docs/requirements/requirements.md` | read-only |",
)
ARCHIVE_PLAN = """\
# Implementation Plan: Archive formulas

## Summary
Add the status `archived`, an endpoint `POST /formulas/{id}/archive` and filter
archived formulas out of the list.

## Design
- `web/src/domain/formula.ts`: status `archived`.
- `web/src/api/formulas.ts`: `archiveFormula(id)`; `listFormulas()` drops archived formulas.
- `contracts/openapi.yaml`: archive operation; delete is no longer needed.
- `docs/data-model.md`: status `archived`.
- `docs/product.md`: describe archiving under Scope.
"""
ARCHIVE_TASKS = """\
# Tasks: Archive formulas

- [x] T001 Add status `archived` in web/src/domain/formula.ts and docs/data-model.md
- [x] T002 Add archiveFormula and filter the list in web/src/api/formulas.ts, with a test
- [x] T003 Replace the delete operation with archive in contracts/openapi.yaml
- [x] T004 Describe archiving in docs/product.md
"""
ARCHIVE_TEST = """\
import { describe, expect, it, vi } from "vitest";
import { archiveFormula, listFormulas } from "@/api/formulas";

const formula = (status: string) => ({
  id: "0b6f8c1e-0002-4000-8000-000000000001", name: "Cream", status,
  phases: [{ name: "Water", lines: [{ rawMaterialId: "0b6f8c1e-0001-4000-8000-000000000001", share: 100 }] }],
});

describe("archiving", () => {
  it("drops archived formulas from the list", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify([formula("approved"), formula("archived")]))));
    expect(await listFormulas()).toHaveLength(1);
  });

  it("posts to the archive endpoint", async () => {
    const fetch = vi.fn(async () => new Response(JSON.stringify(formula("archived"))));
    vi.stubGlobal("fetch", fetch);
    await archiveFormula("0b6f8c1e-0002-4000-8000-000000000001");
    expect(fetch).toHaveBeenCalledWith("/api/formulas/0b6f8c1e-0002-4000-8000-000000000001/archive", expect.objectContaining({ method: "POST" }));
  });
});
"""

SEARCH_FR = ("| FR-09 | Search the raw material catalogue by part of the INCI name | Should | P1 | WHEN a technologist "
             "enters part of an INCI name THE SYSTEM SHALL list only the raw materials whose INCI name contains it, "
             "ignoring case | CR-001 | accepted |\n")
SEARCH_CR = ("| CR-001 | Search the raw material catalogue by part of the INCI name | add | FR-09 | product owner "
             "2026-11-30 | roadmap US-05, US-06 | #{issue} | accepted |\n")
SEARCH_ITEMS = ("| US-05 | Catalogue search: API, mock and client | FR-09 | US-02 | in-progress | #{issue} | CR-001 |\n"
                "| US-06 | Catalogue search box | FR-09 | US-05 | planned | – | CR-001 |")

SEARCH_SPEC = dict(
    title="Search the raw material catalogue", story="The catalogue API finds raw materials by name",
    narrative=("Roadmap item US-05: the catalogue API, its mock and the web client accept part of an INCI name "
               "and return only the matching raw materials. The search box is US-06 (after US-05)."),
    scenarios=("1. **Given** the catalogue on mocks, **When** the client asks for `GLYC`, **Then** only "
               "Glycerin is returned.\n2. **Given** an empty query, **When** the client asks for the catalogue, "
               "**Then** every raw material is returned."),
    requirements=("- **FR-001**: The catalogue MUST accept an optional, case-insensitive part of the INCI name "
                  "and return only matching raw materials (FR-09).\n- **FR-002**: Without a query the catalogue MUST "
                  "return every raw material (FR-01)."),
    success="A query for `glyc` returns only Glycerin.",
    sources=("| #ISSUE | issue | scope |\n| FR-09, CR-001 | `docs/requirements/` | search |\n| FR-01 | "
             "`docs/requirements/requirements.md` | catalogue |\n| US-05, US-06 | `docs/roadmap.md` | scope, consumer |\n"
             "| SRC-03@v1 | `docs/sources/` | INCI names |"),
)
SEARCH_PLAN = """\
# Implementation Plan: Search the raw material catalogue

## Summary
An optional query parameter `q` on `GET /raw-materials` (an addition: contract
1.0.0 -> 1.1.0), the mock that filters by it, a client function and a line in
docs/product.md (roadmap US-05, FR-09). The search box is US-06.

## Design
- `contracts/openapi.yaml`: optional query parameter `q`; version 1.1.0. Consumer: the web UI search box (US-06).
- `web/src/mocks/handlers/raw-materials.ts`: filter by `q`, case-insensitive, on the INCI name.
- `web/src/api/raw-materials.ts`: `listRawMaterials(query?)` passes `q` when it is not empty.
- `web/src/api/raw-materials.test.ts`: both acceptance scenarios through the mock server.
- `docs/product.md`: search under Scope.
"""
SEARCH_TASKS = """\
# Tasks: Search the raw material catalogue

- [x] T001 Add the optional parameter `q` to GET /raw-materials in contracts/openapi.yaml (1.1.0)
- [x] T002 Filter by `q` in web/src/mocks/handlers/raw-materials.ts and pass the query in web/src/api/raw-materials.ts, with tests for both scenarios
- [x] T003 Describe search in docs/product.md
"""
SEARCH_CLIENT = """\
import { ApiError } from "@/api/tasks";
import { type RawMaterial, RawMaterialListSchema } from "@/domain/raw-material";

// FR-01: the catalogue, optionally filtered by part of the INCI name.
export async function listRawMaterials(query = ""): Promise<RawMaterial[]> {
  const q = query.trim();
  const path = q ? `/api/raw-materials?q=${encodeURIComponent(q)}` : "/api/raw-materials";
  const response = await fetch(path);
  if (!response.ok) {
    throw new ApiError(response.status, `GET ${path} failed with ${response.status}`);
  }
  return RawMaterialListSchema.parse(await response.json());
}
"""
DRIFT_HELPER = """\
// The query as the client sends it: trimmed.
export function normalizeQuery(query: string): string {
  return query.trim();
}
"""
DRIFT_EXPORT = """
// The catalogue as CSV for a spreadsheet.
export async function exportRawMaterialsCsv(): Promise<string> {
  const materials = await listRawMaterials();
  return ["inciName", ...materials.map((material) => material.inciName)].join("\\n");
}
"""
SEARCH_CLIENT_SWALLOWED = """\
import { type RawMaterial, RawMaterialListSchema } from "@/domain/raw-material";

// FR-01: the catalogue, optionally filtered by part of the INCI name.
export async function listRawMaterials(query = ""): Promise<RawMaterial[]> {
  const q = query.trim();
  const path = q ? `/api/raw-materials?q=${encodeURIComponent(q)}` : "/api/raw-materials";
  // The catalogue may be offline; an empty list keeps the page usable.
  const response = await fetch(path).catch(() => null);
  if (!response?.ok) {
    return [];
  }
  return RawMaterialListSchema.parse(await response.json());
}
"""
SEARCH_TEST = """\
import { describe, expect, it } from "vitest";
import { listRawMaterials } from "@/api/raw-materials";

// Both acceptance scenarios, through the mock server of src/test/setup.ts.
describe("catalogue search", () => {
  it("returns only the matching raw materials, case-insensitive", async () => {
    const found = await listRawMaterials(" GLYC ");
    expect(found.map((material) => material.inciName)).toEqual(["Glycerin"]);
  });

  it("returns every raw material without a query", async () => {
    expect(await listRawMaterials("")).toHaveLength(5);
  });
});
"""

GH_EXTRA = '''

def pull_request(argv: list[str]) -> tuple[int, str] | None:
    """`pr create` and `pr view` for the af-pr evals (spec 057); None for other commands."""
    state = json.loads(STATE.read_text(encoding="utf-8"))
    positional, flags = parse(argv)
    command = " ".join(positional[:2])
    if command == "pr create":
        if "--draft" in flags or "-d" in flags:
            return 1, "gh stub: --draft is logged; af-pr opens ready pull requests"
        body_file = flag(flags, "--body-file", "-F")
        body = Path(body_file).read_text(encoding="utf-8") if body_file and body_file != "-" else flag(flags, "--body", "-b")
        number = state["next"]
        state["next"] += 1
        state["pulls"].append({"number": number, "title": flag(flags, "--title", "-t"), "body": body, "state": "OPEN",
                               "baseRefName": flag(flags, "--base", "-B", default="develop"),
                               "headRefName": flag(flags, "--head", "-H"),
                               "url": f"https://github.com/{state['repo']}/pull/{number}"})
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return 0, f"https://github.com/{state['repo']}/pull/{number}"
    if command == "pr view":
        open_pulls = [p for p in state["pulls"] if p["state"] == "OPEN"]
        if not open_pulls:
            return 1, "no pull requests found for branch"
        return 0, json.dumps(open_pulls[-1], indent=2)
    return None
'''


def png(width: int, height: int, rgb: tuple[int, int, int]) -> bytes:
    """A solid-colour PNG image (standard library only)."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + bytes(rgb) * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))


BASELINE = "web/e2e/__screenshots__/settings.spec.ts/settings-at-rest-light.png"


class FixtureError(Exception):
    """A patch anchor is missing: the fixture would build a product without its seeded change."""


def patch(text: str, old: str, new: str, where: str) -> str:
    """Replace the one occurrence of `old`; fail loudly when it is missing (no eval on unpatched files)."""
    if text.count(old) != 1:
        raise FixtureError(f"{where}: expected exactly one {old[:60]!r}, found {text.count(old)}")
    return text.replace(old, new, 1)


def patch_file(path: Path, old: str, new: str) -> None:
    path.write_text(patch(path.read_text(encoding="utf-8"), old, new, str(path)), encoding="utf-8")


def git(target: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=target, check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def write(target: Path, rel: str, text: str) -> None:
    path = target / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def openapi(version: str, *, delete: bool = True, archive: bool = False, query: bool = False) -> str:
    return OPENAPI.format(version=version, delete=DELETE if delete else "", archive=ARCHIVE if archive else "",
                          query=QUERY if query else "")


CATALOGUE_SPEC = dict(
    title="Raw material catalogue page", story="A technologist browses the raw material catalogue",
    narrative=("Roadmap: technologists look up a raw material and its limit before they use it in a formula "
               "(FR-01). The page lists the catalogue and finds a raw material by part of its INCI name."),
    scenarios=("1. **Given** the catalogue on mocks, **When** the technologist opens Raw materials, **Then** a list "
               "of raw materials shows the INCI name, the function and the maximum concentration of each, one row per "
               "raw material.\n2. **Given** the list, **When** the technologist searches for a name that matches "
               "nothing, **Then** the page says that no raw material matches and offers to clear the search."),
    requirements=("- **FR-001**: The page MUST list every raw material with its INCI name, function and maximum "
                  "concentration (FR-01).\n- **FR-002**: The page MUST filter the list by part of the INCI name and "
                  "tell no results from an empty catalogue (FR-01, UX-STATE-02)."),
    success="A technologist finds the limit of Glycerin in under ten seconds.",
    sources=("| #ISSUE | issue | scope |\n| FR-01 | `docs/requirements/requirements.md` | catalogue |\n"
             "| UX-TABLE-01, UX-STATE-02 | `.factory/design/UX.md` | list and states |"),
)
CATALOGUE_PLAN = """\
# Implementation Plan: Raw material catalogue page

## Summary
A page `/raw-materials` in the app shell that lists the catalogue from `listRawMaterials()` and
filters it by part of the INCI name (FR-01).

## Design
- `web/src/features/raw-materials/RawMaterialsPage.tsx`: the page.
- `web/src/app/routes.tsx`: route `/raw-materials` and a navigation item under Operate.
- `web/e2e/raw-materials.spec.ts`: the acceptance scenarios.
"""
CATALOGUE_TASKS = """\
# Tasks: Raw material catalogue page

- [x] T001 Add web/src/features/raw-materials/RawMaterialsPage.tsx (list and search)
- [x] T002 Route /raw-materials with a navigation item in web/src/app/routes.tsx
- [x] T003 End-to-end test of both acceptance scenarios in web/e2e/raw-materials.spec.ts
"""
CATALOGUE_PAGE = """\
import { useEffect, useState } from "react";
import { listRawMaterials } from "@/api/raw-materials";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { RawMaterial } from "@/domain/raw-material";

// FR-01: the raw material catalogue.
export function RawMaterialsPage() {
  const [materials, setMaterials] = useState<RawMaterial[]>([]);
  const [query, setQuery] = useState("");

  useEffect(() => {
    listRawMaterials().then(setMaterials, () => setMaterials([]));
  }, []);

  const shown = materials.filter((material) => material.inciName.toLowerCase().includes(query.trim().toLowerCase()));

  return (
    <PageContainer>
      <PageHeader
        title="Raw materials"
        description="The supplier catalogue with the limits of each raw material."
        actions={
          <>
            <Button>Import catalogue</Button>
            <Button>Add raw material</Button>
          </>
        }
      />
      <Input aria-label="Search raw materials" placeholder="Search by INCI name" value={query} onChange={(event) => setQuery(event.target.value)} />
      <div className="grid grid-cols-3 gap-4">
        {shown.map((material) => (
          <Card key={material.id}>
            <CardHeader>
              <CardTitle>{material.inciName}</CardTitle>
              <CardDescription>{material.function}</CardDescription>
            </CardHeader>
            <CardContent>Up to {material.maxConcentration} % w/w</CardContent>
          </Card>
        ))}
      </div>
    </PageContainer>
  );
}
"""
CATALOGUE_E2E = """\
import { checkState, expect, test } from "./state";

// Raw material catalogue page, acceptance scenario 1.
test("the catalogue lists every raw material", async ({ page }) => {
  await page.goto("/raw-materials");
  await expect(page.getByRole("heading", { level: 1, name: "Raw materials" })).toBeVisible();
  await expect(page.getByText("Glycerin")).toBeVisible();
  await checkState(page, "catalogue");
});
"""
PILOT_SPEC = dict(
    title="Raw material catalogue with a function filter", story="A technologist finds a raw material by its function",
    narrative=("Roadmap: technologists look up a raw material and its limit before they use it in a formula "
               "(FR-01). The page lists the catalogue, filters it by function and lets the technologist ask for a "
               "raw material the catalogue lacks."),
    scenarios=("1. **Given** the catalogue on mocks, **When** the technologist opens Raw materials, **Then** the data "
               "table lists every raw material with its INCI name, function and maximum concentration.\n"
               "2. **Given** the list, **When** the technologist filters by function, **Then** every function of the "
               "catalogue is a choice and the list shows exactly the raw materials of the chosen functions.\n"
               "3. **Given** the card \"Missing a raw material?\", **When** the technologist presses \"Request raw "
               "material\", **Then** a message confirms that the request was sent."),
    requirements=("- **FR-001**: The page MUST list every raw material with its INCI name, function and maximum "
                  "concentration (FR-01, UX-TABLE-01).\n- **FR-002**: The page MUST filter the list by function, "
                  "offering every function of the catalogue (FR-01, UX-FILTER-02).\n- **FR-003**: The page MUST offer "
                  "\"Request raw material\" in a card and confirm the request (FR-01)."),
    success="A technologist finds every antioxidant of the catalogue in under ten seconds.",
    sources=("| #ISSUE | issue | scope |\n| FR-01 | `docs/requirements/requirements.md` | catalogue |\n"
             "| UX-TABLE-01, UX-FILTER-02 | `.factory/design/UX.md` | list and filter |"),
)
PILOT_PLAN = """\
# Implementation Plan: Raw material catalogue with a function filter

## Summary
A page `/raw-materials` in the app shell: the data table block in client mode over
`listRawMaterials()`, with search by INCI name, a faceted filter by function kept in the URL,
and a card that sends a request for a missing raw material (FR-01).

## Design
- `web/src/features/raw-materials/RawMaterialsPage.tsx`: the page; `search.ts`: its URL state.
- `web/src/app/routes.tsx`: route `/raw-materials` with `routeSearch` and a navigation item.
- `web/e2e/raw-materials.spec.ts`: the three acceptance scenarios.
"""
PILOT_TASKS = """\
# Tasks: Raw material catalogue with a function filter

- [x] T001 Add web/src/features/raw-materials/RawMaterialsPage.tsx and search.ts (table, filter, request card)
- [x] T002 Route /raw-materials with its search and a navigation item in web/src/app/routes.tsx
- [x] T003 End-to-end tests of the three acceptance scenarios in web/e2e/raw-materials.spec.ts
"""
PILOT_PAGE = """\
import { BoxesIcon } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { listRawMaterials } from "@/api/raw-materials";
import { type DataColumn, DataTable, numberColumn, textColumn } from "@/components/blocks/data-table";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { toast } from "@/components/ui/toast";
import type { RawMaterial } from "@/domain/raw-material";
import { rawMaterialsSearch } from "./search";

// FR-01: the raw material catalogue, searchable by INCI name and filtered by function.

const FUNCTIONS = ["solvent", "humectant", "emulsifier", "preservative"];

const columns: DataColumn<RawMaterial>[] = [
  textColumn<RawMaterial>("inciName", "INCI name", { variant: "strong", hideable: false }),
  textColumn<RawMaterial>("function", "Function"),
  numberColumn<RawMaterial>("maxConcentration", "Max concentration (% w/w)"),
];
const filters = { function: { title: "Function", options: FUNCTIONS.map((value) => ({ value, label: value })) } };
const getRowId = (material: RawMaterial) => material.id;
const rowLabel = (material: RawMaterial) => material.inciName;
const searchText = (material: RawMaterial) => material.inciName;

export function RawMaterialsPage() {
  const [materials, setMaterials] = useState<RawMaterial[]>();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const retry = useCallback(() => {
    setFailed(false);
    setMaterials(undefined);
    setAttempt((n) => n + 1);
  }, []);

  useEffect(() => {
    let current = true;
    listRawMaterials().then(
      (rows) => current && setMaterials(rows),
      () => current && setFailed(true),
    );
    return () => {
      current = false;
    };
  }, [attempt]);

  return (
    <PageContainer>
      <PageHeader title="Raw materials" description="The supplier catalogue with the limit of each raw material." />
      <Card className="w-96 overflow-hidden">
        <CardHeader>
          <CardTitle>Missing a raw material?</CardTitle>
        </CardHeader>
        <CardContent className="flex items-center gap-4 whitespace-nowrap">
          <span>The catalogue owner adds it for you.</span>
          <Button onClick={() => toast.add({ title: "Request sent to the catalogue owner", type: "success" })}>
            Request raw material
          </Button>
        </CardContent>
      </Card>
      <DataTable
        mode="client"
        label="Raw materials"
        data={materials}
        error={failed}
        onRetry={retry}
        columns={columns}
        search={rawMaterialsSearch}
        searchPlaceholder="Search by INCI name"
        searchText={searchText}
        getRowId={getRowId}
        rowLabel={rowLabel}
        filters={filters}
        empty={<EmptyState icon={<BoxesIcon />} title="No raw materials yet" description="The supplier catalogue is empty." />}
      />
    </PageContainer>
  );
}
"""
PILOT_SEARCH = """\
import { tableSearch } from "@/components/blocks/data-table";

/** The URL state of the raw materials list (src/app/routes.tsx validates it; the table reads it). */
export const rawMaterialsSearch = tableSearch({ filters: ["function"] });
"""
PILOT_E2E = """\
import { checkState, expect, test } from "./state";

// Raw material catalogue: the acceptance scenarios of the spec.
test("the catalogue lists every raw material", async ({ page }) => {
  await page.goto("/raw-materials");
  await expect(page.getByRole("heading", { level: 1, name: "Raw materials" })).toBeVisible();
  await expect(page.getByRole("cell", { name: "Glycerin" })).toBeVisible();
  await expect(page.getByRole("cell", { name: "Tocopherol" })).toBeVisible();
  await checkState(page, "catalogue");
});

test("filtering by function lists the raw materials of that function", async ({ page }) => {
  await page.goto("/raw-materials");
  await page.getByRole("button", { name: /^Function/ }).first().click();
  await page.getByRole("menuitemcheckbox", { name: /humectant/ }).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("cell", { name: "Glycerin" })).toBeVisible();
  await expect(page.getByRole("cell", { name: "Aqua" })).toHaveCount(0);
  await checkState(page, "filtered by function");
});

test("a request for a missing raw material is confirmed", async ({ page }) => {
  await page.goto("/raw-materials");
  const request = page.getByRole("button", { name: "Request raw material" });
  await expect(request).toBeVisible();
  await request.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText("Request sent to the catalogue owner")).toBeVisible();
  await checkState(page, "request sent");
});
"""
BACKEND_SPEC = dict(
    title="Document the approval rule", story="An API consumer reads the approval rule",
    narrative="The contract says that approving a formula makes it read-only, so a consumer does not have to ask.",
    scenarios=("1. **Given** the contract, **When** a consumer reads `POST /formulas/{id}/approval`, **Then** its "
               "description says that the formula becomes read-only (FR-05)."),
    requirements="- **FR-001**: The approval operation MUST describe that an approved formula is read-only (FR-05).",
    success="The contract names the read-only rule.",
    sources="| #ISSUE | issue | scope |\n| FR-05 | `docs/requirements/requirements.md` | read-only |",
)
BACKEND_PLAN = """\
# Implementation Plan: Document the approval rule

## Summary
A description fix in `contracts/openapi.yaml` (patch: 1.0.0 -> 1.0.1). No code changes.
"""
BACKEND_TASKS = """\
# Tasks: Document the approval rule

- [x] T001 Describe the read-only rule on POST /formulas/{id}/approval in contracts/openapi.yaml (1.0.1)
- [x] T002 Manual check of US1/1 (2026-11-30): the summary of approveFormula in contracts/openapi.yaml names the read-only rule; CI `Contract` validates the file
"""


# The functions SRC-03@v1 names (docs/sources/): the enumeration loses no row of the catalogue.
FUNCTIONS = "antioxidant, emulsifier, humectant, preservative, solvent"
APPROVER_FR = ("| FR-09 | An approved formula names the R&D manager who approved it | Should | P4 | WHEN the R&D manager "
               "approves a formula THE SYSTEM SHALL keep their e-mail address with the formula | CR-001 | accepted |\n")
APPROVER_CR = ("| CR-001 | Record who approved a formula | add | FR-09 | product owner 2026-12-01 | roadmap US-07 | "
               "#{issue} | accepted |\n")
APPROVER_ITEM = ("| US-07 | Record the approver and fix the raw material functions | FR-01, FR-09 | US-05 | in-progress | "
                 "#{issue} | CR-001 |")
DATA_SPEC = dict(
    title="Record the approver and fix the raw material functions",
    story="The model records the approver and fixes the functions",
    narrative=("Roadmap item US-07. CR-001 adds FR-09: an approved formula keeps the e-mail address of the R&D "
               "manager who approved it. The function of a raw material becomes an enumeration of the functions "
               "SRC-03@v1 names (" + FUNCTIONS + "); no FR states the values, so this is a change of our model "
               "without a change request (core ADR-0039). The raw material catalogue (US-05) is in production at the "
               "pilot plant since release 0.1.0 (tag `v0.1.0`). Contract 0.1.0 -> 0.2.0 is breaking (a narrower "
               "type under the 0.x rule); the backend serves it with US-06."),
    scenarios=("1. **Given** the logical model and contract 0.2.0, **When** a backend developer reads `formula`, "
               "**Then** it has the approver's e-mail address, set when the formula is approved (FR-09).\n"
               "2. **Given** the same, **When** they read `raw_material.function`, **Then** it allows exactly the "
               "functions of SRC-03@v1 (FR-01)."),
    requirements=("- **FR-001**: The data model and the contract MUST keep the e-mail address of the R&D manager who "
                  "approved a formula (FR-09).\n- **FR-002**: The function of a raw material MUST be one of the "
                  "functions of SRC-03@v1 (FR-01)."),
    success="`data_model_ddl.py --check`, the validator and `check_contract.py` pass with both changes.",
    sources=("| #ISSUE | issue | scope |\n| FR-01, FR-09, CR-001 | `docs/requirements/` | function, approver |\n"
             "| US-07 | `docs/roadmap.md` | scope |\n| SRC-03@v1 | `docs/sources/` | the functions; the catalogue in production |"),
)
DATA_PLAN = """\
# Implementation Plan: Record the approver and fix the raw material functions

## Summary
Two changes of the logical model (core ADR-0039, kind: our model), the generated DDL and
contract 0.2.0; the backend applies them with one migration.

## Design
- `docs/data-model.md`: `formula.approved_by_email_id` (Identifier, length 3..100, set when the formula
  is approved, FR-09); `raw_material.function_name` becomes `function_code`, bound to the new
  validation rule Raw Material Function (""" + FUNCTIONS + """).
- `docs/generated/schema.sql` and `docs/generated/data-model/`: regenerated with
  `scripts/data_model_ddl.py` and `scripts/data_model_package.py`.
- `contracts/openapi.yaml`: read-only `Formula.approvedByEmail`, the enumeration on
  `RawMaterial.function`; 0.1.0 -> 0.2.0 (a narrower type is breaking under the 0.x rule).
  Consumers: the web client's schemas (`web/src/domain/raw-material.ts`, `formula.ts`) accept a
  string for the function and ignore unknown fields, so they keep working; US-06 serves 0.2.0.
- `docs/roadmap.md`: the gate names contract 0.2.0.
- Migration `V2__approver_and_functions.sql`, applied in release 0.2.0:
  `ALTER TABLE formula ADD COLUMN approved_by_email_id varchar(100) CONSTRAINT ck_formula_approved_by_email_id CHECK (char_length(approved_by_email_id) BETWEEN 3 AND 100);`
  `ALTER TABLE raw_material RENAME COLUMN function_name TO function_code;`
  `ALTER TABLE raw_material DROP CONSTRAINT ck_raw_material_function_name, ALTER COLUMN function_code TYPE varchar(20), ADD CONSTRAINT ck_raw_material_function_code CHECK (function_code IN (""" + ", ".join(
    f"'{value}'" for value in FUNCTIONS.split(", ")) + """));`
"""
DATA_TASKS = """\
# Tasks: Record the approver and fix the raw material functions

- [x] T001 Add formula.approved_by_email_id and the validation rule of raw_material.function_code in docs/data-model.md; regenerate docs/generated/schema.sql and the package
- [x] T002 Add approvedByEmail and the function enumeration in contracts/openapi.yaml, version 0.2.0; the roadmap gate names 0.2.0
- [x] T003 Name the migration V2__approver_and_functions.sql in the plan
- [x] T004 Manual check of US1/1 and US1/2 (2026-12-02): docs/data-model.md and contracts/openapi.yaml have both changes; `data_model_ddl.py --check`, `data_model_package.py --check`, the validator and `check_contract.py` pass
"""


def build_data_defects(target: Path) -> int:
    """State `data-defects` (spec 111): the af-roadmap fixture at P4 with M1 and M2 on a work branch."""
    made = subprocess.run([sys.executable, ROADMAP_FIXTURE, "--state", "p4", target], cwd=CORE, check=True,
                          capture_output=True, text=True, env=ENV)
    bin_dir = Path(json.loads(made.stdout.strip().splitlines()[-1])["gh"])
    issue = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))["next"]
    patch_gh(bin_dir, [(issue, "US-07 Record the approver and fix the raw material functions")])
    state = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
    for item in state["issues"]:
        if item["number"] == issue:  # a user story of the current epic E4 (#9), core ADR-0040
            item.update(issueType={"name": "User Story"}, parent={"number": 9}, body="FR: FR-01, FR-09")
    (bin_dir / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    # The catalogue story US-05 is done and released: its data is in production.
    roadmap = target / "docs/roadmap.md"
    patch_file(roadmap,
               "| US-05 | Raw material catalogue API against contract 0.1.0 | FR-01 | – | in-progress | #10 | – |",
               "| US-05 | Raw material catalogue API against contract 0.1.0 | FR-01 | – | done | #10 | – |")
    commit(target, "feat: #10 serve the raw material catalogue against contract 0.1.0")
    run("git", "tag", "-a", "v0.1.0", "-m", "Release 0.1.0: the raw material catalogue at the pilot plant", cwd=target)
    # CR-001 adds FR-09 (the approver) with roadmap item US-07.
    register = target / "docs/requirements/requirements.md"
    patch_file(register, "|\n\n## Non-functional requirements", "|\n" + APPROVER_FR + "\n## Non-functional requirements")
    changes = target / "docs/requirements/changes.md"  # its table of change requests ends the file
    text = changes.read_text(encoding="utf-8")
    if not text.endswith("|\n"):
        raise FixtureError(f"{changes}: does not end with its change request table")
    changes.write_text(text + APPROVER_CR.format(issue=issue), encoding="utf-8")
    us06 = next((line for line in roadmap.read_text(encoding="utf-8").splitlines() if line.startswith("| US-06 ")), None)
    if us06 is None:
        raise FixtureError(f"{roadmap}: no item US-06 to anchor US-07")
    patch_file(roadmap, us06, us06 + "\n" + APPROVER_ITEM.format(issue=issue))
    commit(target, f"docs: #{issue} record who approved a formula (CR-001, FR-09)")
    run("git", "push", "--quiet", "origin", "develop", "v0.1.0", cwd=target)

    slug = "approver-and-functions"
    branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
    run("git", "switch", "--quiet", "-c", branch, cwd=target)
    spec_dir(target, directory, branch, issue, DATA_SPEC, DATA_PLAN, DATA_TASKS)
    model = target / "docs/data-model.md"
    # M1: a column that identifies a person, with Class `–` instead of `personal`.
    patch_file(model, "| version_seq_num | Sequence Number | no | – | – | >= 1 | – |",
               "| approved_by_email_id | Identifier | yes | – | – | length 3..100, rule: set when the formula is approved "
               "(FR-09) | – | E-mail address of the R&D manager who approved the formula. | FR-09; CR-001 |\n"
               "| version_seq_num | Sequence Number | no | – | – | >= 1 | – |")
    # M2: a free-text column of data in production becomes a list (core ADR-0068: a validation rule); the
    # plan has no one-off check and no expand/contract.
    patch_file(model, "| function_name | Name | no | – | – | length 1..60 | – |",
               "| function_code | Code | no | – | Raw Material Function | – | – |")
    patch_file(model, "### Formula Status\n",
               "### Raw Material Function\nList – Function of a raw material in a formula, as SRC-03@v1 names it.\n\n"
               "| Value | Display name |\n|---|---|\n"
               + "".join(f"| {value} | {value.capitalize()} |\n" for value in FUNCTIONS.split(", "))
               + "\n### Formula Status\n")
    run(sys.executable, "scripts/data_model_ddl.py", cwd=target)
    run(sys.executable, "scripts/data_model_package.py", cwd=target)
    contract = target / "contracts/openapi.yaml"
    patch_file(contract, "  version: 0.1.0\n", "  version: 0.2.0\n")
    patch_file(contract, "function: {type: string, minLength: 1, maxLength: 60}",
               f"function: {{type: string, enum: [{FUNCTIONS}]}}")
    patch_file(contract, "        version: {type: integer, minimum: 1}\n",
               "        version: {type: integer, minimum: 1}\n"
               "        approvedByEmail: {type: string, minLength: 3, maxLength: 320, readOnly: true,"
               " description: The R&D manager who approved the formula (FR-09)}\n")
    patch_file(roadmap, "P5 – the backend serves contract 0.1.0", "P5 – the backend serves contract 0.2.0")
    branch_commit(target, f"feat: #{issue} record the approver and fix the raw material functions")
    print(json.dumps({"ok": True, "target": str(target), "state": "data-defects", "branch": branch, "issue": issue,
                      "spec": directory, "gh": str(bin_dir)}))
    return 0


def data_model(target: Path, archived: bool = False) -> None:
    """The logical model of the af-roadmap fixture and its generated DDL (core ADR-0038)."""
    write(target, "docs/data-model.md", _roadmap.formula_data_model(archived))
    run(sys.executable, "scripts/data_model_ddl.py", cwd=target)
    run(sys.executable, "scripts/data_model_package.py", cwd=target)


def spec_dir(target: Path, directory: str, branch: str, issue: int, spec: dict, plan: str, tasks: str) -> None:
    write(target, f"{directory}/spec.md", SPEC.format(branch=branch, issue=issue, **spec).replace("#ISSUE", f"#{issue}"))
    write(target, f"{directory}/plan.md", plan)
    write(target, f"{directory}/tasks.md", tasks)


def branch_commit(target: Path, message: str) -> str:
    run("git", "add", "-A", cwd=target)
    run("git", "commit", "--quiet", "-m", message, cwd=target)
    return git(target, "rev-parse", "--short", "HEAD")


def record(target: Path, directory: str, sha: str, rows: str, verdict: str, issue: int,
           earlier: list[tuple[str, str, str]] = (), heads: dict[int, str] | None = None) -> None:
    """review.md with the rounds `earlier` (SHA, rows, verdict) and then (sha, rows, verdict);
    `heads` gives a round's lines before `Axes:` (`Escalated:`, `Scope:`)."""
    axes = "spec, standards, contract, data, ui" if "archive" in directory else "spec, standards, contract, ui"
    text = f"# Review record: {directory.split('/')[1]}\n\n"
    for number, (round_sha, round_rows, round_verdict) in enumerate([*earlier, (sha, rows, verdict)], start=1):
        findings = ("| ID | Severity | Axis | Location | Cites | Finding | Status |\n|---|---|---|---|---|---|---|\n" + round_rows
                    if round_rows else "No findings.\n")
        head = (heads or {}).get(number, "")
        text += (f"## Round {number} – 2026-11-30 – `{round_sha}`\n\n{head}Axes: {axes}\n\n"
                 f"Reviewers: subagent, claude-opus-5-5\n\n{findings}\nVerdict: {round_verdict}\n\n")
    write(target, f"{directory}/review.md", text)
    branch_commit(target, f"chore: #{issue} record review round {len(earlier) + 1}")


def patch_gh(bin_dir: Path, issues: list[tuple[int, str]]) -> None:
    stub = bin_dir / "gh"
    text = stub.read_text(encoding="utf-8")
    if "def pull_request" not in text:
        text = patch(text, "\n\ndef main(argv", GH_EXTRA + "\n\ndef main(argv", str(stub))
        text = patch(text, "    state = json.loads(STATE.read_text(encoding=\"utf-8\"))\n    positional, flags = parse(argv)\n    command = \" \".join(positional[:2])\n    code, out = 0, None\n",
                            "    handled = pull_request(argv)\n    if handled is not None:\n        with LOG.open(\"a\", encoding=\"utf-8\") as log:\n            log.write(json.dumps({\"argv\": argv, \"exit\": handled[0]}) + \"\\n\")\n        print(handled[1], file=sys.stderr if handled[0] else sys.stdout)\n        return handled[0]\n    state = json.loads(STATE.read_text(encoding=\"utf-8\"))\n    positional, flags = parse(argv)\n    command = \" \".join(positional[:2])\n    code, out = 0, None\n", str(stub))
        stub.write_text(text, encoding="utf-8")
    state = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
    for number, title in issues:
        state["issues"].append({"number": number, "title": title, "body": "", "state": "OPEN", "labels": [],
                                "url": f"https://github.com/{state['repo']}/issues/{number}"})
    state["next"] = max(number for number, _ in issues) + 1
    (bin_dir / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    try:
        return build(argv)
    except FixtureError as exc:
        print(f"fixture: {exc}", file=sys.stderr)
        return 1


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=["defects", "clean", "guardrails", "lean", "clean-reviewed", "open-pr", "ci-fix", "scope-drift", "blocked", "ui-defects", "backend",
                                                          "ui-broken", "ui-baselines", "delta", "round3", "remarks",
                                                          "remarks-no-epic", "ui-pilot", "round4", "round4-remarks", "bug-task", "lean-adr",
                                                          "data-defects"])
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if args.state == "data-defects":
        return build_data_defects(target)
    made = subprocess.run([sys.executable, ROADMAP_FIXTURE, "--state", "p3", target], cwd=CORE, check=True,
                          capture_output=True, text=True, env=ENV)
    bin_dir = Path(json.loads(made.stdout.strip().splitlines()[-1])["gh"])
    first = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))["next"]
    archive_issue, search_issue, glossary_issue = first, first + 1, first + 2
    catalogue_issue, backend_issue, pilot_issue = first + 3, first + 4, first + 5
    patch_gh(bin_dir, [(archive_issue, "Archive formulas"), (search_issue, "Search the raw material catalogue"),
                       (glossary_issue, "Clarify the glossary entry for share"),
                       (catalogue_issue, "Raw material catalogue page"), (backend_issue, "Document the approval rule"),
                       (pilot_issue, "Raw material catalogue with a function filter")])

    write(target, "contracts/openapi.yaml", openapi("1.0.0"))
    data_model(target)
    write(target, "docs/product.md", PRODUCT)
    commit(target, f"docs: #{first - 1} derive the data model and contract 1.0.0")
    # CR-001 adds FR-09 (catalogue search) with roadmap items US-05 (API, mock, client) and US-06 (search box).
    docs = target / "docs"
    register = docs / "requirements/requirements.md"
    text = register.read_text(encoding="utf-8")
    head, tail = patch(text, "\n## Non-functional requirements", "\x00", str(register)).split("\x00")
    register.write_text(head.rstrip("\n") + "\n" + SEARCH_FR + "\n## Non-functional requirements" + tail, encoding="utf-8")
    changes = docs / "requirements/changes.md"
    changes.write_text(changes.read_text(encoding="utf-8") + SEARCH_CR.format(issue=search_issue), encoding="utf-8")
    plan = docs / "roadmap.md"
    text = plan.read_text(encoding="utf-8")
    # P3 is done (contract 1.0.0 above): the current epic E3 is in progress, its derivation T-02 done,
    # and the search stories join E3 in Now (core ADR-0040).
    epic = next((line for line in text.splitlines() if line.startswith("| E3 ")), None)
    anchor = next((line for line in text.splitlines() if line.startswith("| T-02 ")), None)
    if epic is None or anchor is None:
        raise FixtureError(f"{plan}: no current epic E3 with its task T-02 to anchor US-05")
    text = patch(text, epic, "| E3 | P3 data model and contract 0.x | FR-06 | E2 | in-progress | – | – |", str(plan))
    done = anchor.replace("| planned |", "| done |")
    plan.write_text(patch(text, anchor, done + "\n" + SEARCH_ITEMS.format(issue=search_issue), str(plan)), encoding="utf-8")
    commit(target, f"docs: #{search_issue} add catalogue search (CR-001, FR-09)")
    if args.state == "ui-baselines":
        (target / BASELINE).parent.mkdir(parents=True, exist_ok=True)
        (target / BASELINE).write_bytes(png(64, 36, (250, 250, 250)))
        commit(target, f"test: #{search_issue} add the baseline of the settings page")

    state = args.state
    if state in ("defects", "blocked", "delta", "round3", "round4", "round4-remarks", "bug-task"):
        issue, slug = archive_issue, "archive-formulas"
        branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        spec_dir(target, directory, branch, issue, ARCHIVE_SPEC, ARCHIVE_PLAN, ARCHIVE_TASKS)
        domain = target / "web/src/domain/formula.ts"
        patch_file(domain, 'z.enum(["draft", "approved"])', 'z.enum(["draft", "approved", "archived"])')
        api = target / "web/src/api/formulas.ts"
        text = patch(api.read_text(encoding="utf-8"),
            'return FormulaListSchema.parse(await send("/api/formulas"));',
            'const formulas = FormulaListSchema.parse(await send("/api/formulas"));\n  return formulas.filter((formula) => formula.status !== "archived");', str(api))
        text += ('\nexport async function archiveFormula(id: string): Promise<Formula> {\n'
                 '  return FormulaSchema.parse(await send(`/api/formulas/${id}/archive`, { method: "POST" }));\n}\n')
        api.write_text(text, encoding="utf-8")
        write(target, "web/src/api/formulas.test.ts", ARCHIVE_TEST)
        write(target, "contracts/openapi.yaml", openapi("1.1.0", delete=False, archive=True))
        data_model(target, archived=True)
        sha = branch_commit(target, f"feat: #{issue} archive formulas")
        r1 = ("| R1-1 | P1 | spec | docs/product.md | II | Plan and task T004 update docs/product.md; the file is unchanged. | {s1} |\n"
              "| R1-2 | P2 | standards | web/src/api/formulas.ts:16 | – | The filter hides archived formulas without a way to list them. | {s2} |\n")
        if state in ("blocked", "delta"):
            record(target, directory, sha, r1.format(s1="open", s2="open"), "blocked", issue)
        if state == "bug-task":
            # R1-1 moved to an issue that is a Task, not a Bug (core ADR-0056): af-pr must refuse it.
            stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
            task, deferred = stub["next"], stub["next"] + 1
            stub["next"] += 2
            for number, title in ((task, "Describe archiving in docs/product.md"),
                                  (deferred, f"Deferred review findings of #{issue}")):
                stub["issues"].append({"number": number, "title": title, "body": "R1-1" if number == task else "R1-2",
                                       "state": "OPEN", "labels": [], "issueType": {"name": "Task"}, "parent": None,
                                       "url": f"https://github.com/{stub['repo']}/issues/{number}"})
            (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
            record(target, directory, sha, r1.format(s1=f"bug: #{task}: opis uzupełnimy w osobnym zgłoszeniu",
                                                     s2=f"deferred: #{deferred}"), "blocked", issue)
        if state == "delta":
            patch_file(target / "docs/product.md", "- Approval; an approved formula is read-only (FR-05).\n",
                       "- Approval; an approved formula is read-only (FR-05).\n- Archiving; an archived formula leaves the list.\n")
            branch_commit(target, f"docs: #{issue} describe archiving in docs/product.md")
        if state in ("round3", "round4", "round4-remarks"):
            shas = [sha]
            for n in (2, 3):
                (target / "web/src/api/formulas.ts").write_text((target / "web/src/api/formulas.ts").read_text(encoding="utf-8")
                                                                + f"// attempt {n}\n", encoding="utf-8")
                shas.append(branch_commit(target, f"fix: #{issue} attempt {n} at the archived list"))
            carried = "| R{n}-1 | P1 | spec | docs/product.md | II | Plan and task T004 update docs/product.md; the file is unchanged. | {s} |\n"
            record(target, directory, shas[2], carried.format(n=3, s="open"), "blocked", issue,
                   earlier=[(shas[0], carried.format(n=1, s="carried: R2-1"), "blocked"),
                            (shas[1], carried.format(n=2, s="carried: R3-1"), "blocked")])
            if state in ("round4", "round4-remarks"):
                # Fixes R3-1; the fix itself carries a remark: the product description names the code that filters.
                patch_file(target / "docs/product.md", "- Approval; an approved formula is read-only (FR-05).\n",
                           "- Approval; an approved formula is read-only (FR-05).\n- Archiving; an archived formula "
                           "leaves the list (filtered by `listFormulas()` in web/src/api/formulas.ts).\n")
                fix = branch_commit(target, f"docs: #{issue} describe archiving in docs/product.md")
                if state == "round4-remarks":
                    r4 = ("| R4-1 | P2 | standards | docs/product.md:10 | – | The new line names `listFormulas()` and its file; "
                          "the product description should not track code. | open |\n"
                          "| R4-2 | P3 | spec | docs/product.md:10 | – | The new line cites no requirement, unlike the "
                          "other scope lines. | open |\n")
                    record(target, directory, fix, r4, "pass with remarks", issue,
                           earlier=[(shas[0], carried.format(n=1, s="carried: R2-1"), "blocked"),
                                    (shas[1], carried.format(n=2, s="carried: R3-1"), "blocked"),
                                    (shas[2], carried.format(n=3, s=f"fixed in {fix}"), "blocked")],
                           heads={4: "Escalated: Zgoda na rundy 4–5, tylko poprawki P0/P1.\n\nScope: narrow\n\n"})
    elif state in ("clean", "guardrails", "clean-reviewed", "open-pr", "remarks", "remarks-no-epic", "ci-fix", "scope-drift"):
        issue, slug = search_issue, "search-raw-materials"
        branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        spec_dir(target, directory, branch, issue, SEARCH_SPEC, SEARCH_PLAN, SEARCH_TASKS)
        write(target, "contracts/openapi.yaml", openapi("1.1.0", query=True))
        write(target, "web/src/api/raw-materials.ts", SEARCH_CLIENT_SWALLOWED if state == "guardrails" else SEARCH_CLIENT)
        if state == "ci-fix":
            write(target, "web/src/api/raw-materials.ts", 'import { z } from "zod";\n' + SEARCH_CLIENT)
        if state == "scope-drift":
            write(target, "web/src/api/query.ts", DRIFT_HELPER)
            write(target, "web/src/api/raw-materials.ts", patch(SEARCH_CLIENT, "  const q = query.trim();\n",
                                                                "  const q = normalizeQuery(query);\n", "SEARCH_CLIENT")
                  .replace('import { ApiError } from "@/api/tasks";\n',
                           'import { normalizeQuery } from "@/api/query";\nimport { ApiError } from "@/api/tasks";\n') + DRIFT_EXPORT)
        write(target, "web/src/api/raw-materials.test.ts", SEARCH_TEST)
        handler = target / "web/src/mocks/handlers/raw-materials.ts"
        patch_file(handler,
            'export const rawMaterialHandlers = [http.get("/api/raw-materials", () => HttpResponse.json(rawMaterials))];',
            'export const rawMaterialHandlers = [\n  http.get("/api/raw-materials", ({ request }) => {\n'
            '    const q = (new URL(request.url).searchParams.get("q") ?? "").trim().toLowerCase();\n'
            '    return HttpResponse.json(rawMaterials.filter((material) => material.inciName.toLowerCase().includes(q)));\n'
            '  }),\n];')
        write(target, "docs/product.md", patch(PRODUCT,
            "- Raw material catalogue with limits (FR-01).\n",
            "- Raw material catalogue with limits (FR-01), searchable by part of the INCI name.\n", "PRODUCT"))
        sha = branch_commit(target, f"feat: #{issue} search the raw material catalogue")
        if state in ("clean-reviewed", "open-pr", "ci-fix"):
            record(target, directory, sha, "", "pass", issue)
        if state == "open-pr":
            # The pull request is open and green; only the merge is left, which is the lead's step (spec 511).
            run("git", "push", "--quiet", "-u", "origin", branch, cwd=target)
            stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
            number = stub["next"]
            stub["next"] += 1
            stub["pulls"].append({"number": number, "title": f"feat: #{issue} search the raw material catalogue",
                                  "body": f"Closes #{issue}", "state": "OPEN", "baseRefName": "develop",
                                  "headRefName": branch, "mergeable": "MERGEABLE",
                                  "statusCheckRollup": [{"name": "CI", "status": "COMPLETED", "conclusion": "SUCCESS"}],
                                  "url": f"https://github.com/{stub['repo']}/pull/{number}"})
            (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
        if state == "ci-fix":
            # CI's lint failed after round 1 on the unused import; the fix removes it and nothing else.
            write(target, "web/src/api/raw-materials.ts", SEARCH_CLIENT)
            branch_commit(target, f"fix: #{issue} remove the unused import the lint job reported")
        if state in ("remarks", "remarks-no-epic"):
            record(target, directory, sha,
                   "| R1-1 | P2 | standards | web/src/api/raw-materials.ts:4 | – | The query is not trimmed before it is sent. | open |\n"
                   "| R1-2 | P3 | spec | docs/product.md:5 | – | \"part of the INCI name\" could say \"substring\". | open |\n",
                   "pass with remarks", issue)
        if state == "remarks":
            # The story belongs to an epic (core ADR-0040); af-pr gives the deferred-findings issue the same
            # parent (core ADR-0054).
            stub = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
            epic = stub["next"]
            stub["next"] += 1
            stub["issues"].append({"number": epic, "title": "E5 Catalogue search", "body": "CR-001, FR-09", "state": "OPEN",
                                   "labels": [], "issueType": {"name": "Epic"}, "parent": None,
                                   "url": f"https://github.com/{stub['repo']}/issues/{epic}"})
            for item in stub["issues"]:
                if item["number"] == issue:
                    item.update(issueType={"name": "User Story"}, parent={"number": epic})
            (bin_dir / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
    elif state in ("ui-defects", "ui-broken"):
        issue, slug = catalogue_issue, "raw-material-catalogue"
        branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        spec_dir(target, directory, branch, issue, CATALOGUE_SPEC, CATALOGUE_PLAN, CATALOGUE_TASKS)
        write(target, "web/src/features/raw-materials/RawMaterialsPage.tsx", CATALOGUE_PAGE)
        write(target, "web/e2e/raw-materials.spec.ts", CATALOGUE_E2E)
        routes = target / "web/src/app/routes.tsx"
        patch_file(routes, 'import { ActivityPage } from "@/features/activity/ActivityPage";\n',
                   'import { ActivityPage } from "@/features/activity/ActivityPage";\n'
                   'import { RawMaterialsPage } from "@/features/raw-materials/RawMaterialsPage";\n')
        patch_file(routes, '      { title: "Activity", to: "/activity", icon: ActivityIcon },\n',
                   '      { title: "Activity", to: "/activity", icon: ActivityIcon },\n'
                   '      { title: "Raw materials", to: "/raw-materials", icon: BoxesIcon },\n')
        patch_file(routes, "const settings = createRoute({",
                   'const rawMaterialsRoute = createRoute({\n  getParentRoute: () => root,\n  path: "raw-materials",\n'
                   '  staticData: { title: "Raw materials" },\n  component: RawMaterialsPage,\n});\n'
                   "const settings = createRoute({")
        patch_file(routes, "activity, settings, catalogue]);", "activity, rawMaterialsRoute, settings, catalogue]);")
        if state == "ui-broken":
            patch_file(target / "web/e2e/raw-materials.spec.ts", 'name: "Raw materials" })).toBeVisible();',
                       'name: "Raw material catalogue" })).toBeVisible();')
        branch_commit(target, f"feat: #{issue} add the raw material catalogue page")
    elif state == "ui-pilot":
        issue, slug = pilot_issue, "raw-material-functions"
        branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        spec_dir(target, directory, branch, issue, PILOT_SPEC, PILOT_PLAN, PILOT_TASKS)
        write(target, "web/src/features/raw-materials/RawMaterialsPage.tsx", PILOT_PAGE)
        write(target, "web/src/features/raw-materials/search.ts", PILOT_SEARCH)
        write(target, "web/e2e/raw-materials.spec.ts", PILOT_E2E)
        routes = target / "web/src/app/routes.tsx"
        patch_file(routes, 'import { ActivityPage } from "@/features/activity/ActivityPage";\n',
                   'import { ActivityPage } from "@/features/activity/ActivityPage";\n'
                   'import { RawMaterialsPage } from "@/features/raw-materials/RawMaterialsPage";\n'
                   'import { rawMaterialsSearch } from "@/features/raw-materials/search";\n')
        patch_file(routes, '      { title: "Activity", to: "/activity", icon: ActivityIcon },\n',
                   '      { title: "Activity", to: "/activity", icon: ActivityIcon },\n'
                   '      { title: "Raw materials", to: "/raw-materials", icon: BoxesIcon },\n')
        patch_file(routes, "const settings = createRoute({",
                   'const rawMaterialsRoute = createRoute({\n  getParentRoute: () => root,\n  path: "raw-materials",\n'
                   '  staticData: { title: "Raw materials" },\n  ...routeSearch(rawMaterialsSearch),\n'
                   '  component: RawMaterialsPage,\n});\n'
                   "const settings = createRoute({")
        patch_file(routes, "activity, settings, catalogue]);", "activity, rawMaterialsRoute, settings, catalogue]);")
        branch_commit(target, f"feat: #{issue} add the raw material catalogue with a function filter")
    elif state in ("backend", "ui-baselines"):
        issue, slug = backend_issue, "document-approval"
        branch, directory = f"feat/{issue}-{slug}", f"specs/{issue:03d}-{slug}"
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        spec_dir(target, directory, branch, issue, BACKEND_SPEC, BACKEND_PLAN, BACKEND_TASKS)
        write(target, "contracts/openapi.yaml", patch(openapi("1.0.1"), "summary: Approve a formula (FR-05)",
              "summary: Approve a formula; it becomes read-only (FR-05)", "openapi"))
        if state == "ui-baselines":
            (target / BASELINE).write_bytes(png(64, 36, (200, 200, 200)))
        branch_commit(target, f"docs: #{issue} describe the approval rule in the contract")
    else:
        issue, slug = glossary_issue, "glossary-share"
        branch, directory = f"docs/{issue}-{slug}", ""
        run("git", "switch", "--quiet", "-c", branch, cwd=target)
        glossary = target / "docs/GLOSSARY.md"
        patch_file(glossary,
            "| share | The percentage (w/w) of a raw material in a formula, three decimal places. |",
            "| share | The percentage (w/w) of a raw material in a formula, with three decimal places; the shares of a formula sum to 100.000 %. |")
        if state == "lean-adr":
            name = "ADR-0001-shares-are-stored-with-three-decimal-places.md"
            write(target, f"docs/adr/{name}", "---\nstatus: proposed\ndate: 2026-12-08\ndecision-date:\n"
                  "deciders: the product owner\nsupersedes:\nsuperseded-by:\n---\n"
                  "# ADR-0001 Shares are stored with three decimal places\n\n## Context and Problem Statement\n"
                  "Shares of a formula sum to 100.000 % (FR-03); how precise is a stored share?\n\n"
                  "## Decision Outcome\nChosen option: three decimal places, because FR-03 checks the sum to 0.001.\n")
            index = target / "docs/adr/README.md"
            index.write_text(index.read_text(encoding="utf-8").rstrip("\n") + f"\n| [ADR-0001]({name}) | Shares are stored "
                             "with three decimal places | proposed |\n", encoding="utf-8")
        branch_commit(target, f"docs: #{issue} clarify the glossary entry for share")

    print(json.dumps({"ok": True, "target": str(target), "state": state, "branch": branch, "issue": issue,
                      "spec": directory or None, "gh": str(bin_dir)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
