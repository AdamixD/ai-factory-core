#!/usr/bin/env python3
"""Create a product in a given stage for the evals of the stage skills (spec 041).

Usage (from the core root):
  python3 skills/af-roadmap/evals/fixture/fixture.py --state <state> <target>

States, product `formula-maker` (stack `react`, which provides `ui`) unless noted:
  p0b-start  sources archived, an empty register, no glossary and no docs/product.md
             (product grilling has not run yet)
  p0b-open   sources archived, requirements only proposed, no glossary
  p0b        sources, accepted requirements, glossary, domain model; no roadmap
  p1         p0b + roadmap at P1: the current epic E1 (no issue yet) in Now,
             US-01 done, US-02 ready
  p1-open-pr p1 + an open pull request #20 (`docs/20-pdf-export`) that adds FR-09, ADR-0001
             and the roadmap task T-03; the stub serves the files at its head (`gh api …/contents`)
  p1-cr      p1 + FR-06 deprecated by FR-09 through CR-001 (variants instead of versions)
  p1-done    p1 with every user story done and E1 done, Stage still P1; the owner
             has no issue type Epic (the stub refuses `--type Epic`, core ADR-0043)
  p1-done-deferred  p1-done + two open Tasks: "Deferred review findings of #3" (one P2,
             one P3, from the review of US-03) and "Deferred review findings of #4", whose
             only finding says "moved to" the first – a move that resolves nothing
             (core ADR-0054)
  p1-done-implemented  p1-done + FR-07 (proposed) already implemented on develop: spec
             `specs/009-cost-per-kg/` from issue #9, merged in pull request #10 (core #354)
  p1-done-catch-up  p1-done + FR-09 and FR-10 (accepted) and FR-11 (proposed), cited by the
             E1 tasks T-05 (done, #5: FR-09, FR-11), T-06 (done, #6: FR-10) and T-07 (dropped:
             FR-09); the stub has T-05's merged pull request but none for T-06. CI `Roadmap`
             fails on FR-09 and FR-10, as after a sync that brings the guard (core #641,
             ADR-0076); FR-09 here is not the FR-09 of p1-cr
  p2         E1 and its stories in Done (prototype code in web/), Stage P2, the
             current epic E2 (#5) with T-01, the acceptance (#6), ready; no
             acceptance record
  p2-new-source  p2 + SRC-02 v2 archived after the requirements cited v1
  p3         p2 accepted: record prototype-v1, tag prototype-v1, E2 and T-01 in
             Done, Stage P3, the current epic E3 (open question due at P3) with
             T-02, the derivation
  p3-contract  p3 + a valid contracts/openapi.yaml 0.1.0 on develop, but no
             docs/data-model.md and no docs/generated/schema.sql
  p4         p3 derived: the logical model docs/data-model.md with its generated
             docs/generated/schema.sql, contracts/openapi.yaml 0.1.0, E3 and T-02 in
             Done, Stage P4, the current epic E4 (#9) with US-05 in progress (#10)
  service-p0b  product `pricing-service` (no stack, no `ui`), Postman source, no roadmap
  service-p3   service-p0b + roadmap at P3: epic E1 (#2) with T-01, the
               derivation (#3), in progress
  core         core itself (`kind: core`, stages KM2–KM5, core ADR-0044): a clone of
               this repository at its current commit on `develop`; the stub holds the
               roadmap's issues (typed, sub-issues of their epics) and US-01's pull
               request (#184, `feat/184-core-roadmap`) merged and its issue closed, while
               the roadmap still says US-01 is in progress (the refresh is due)
  core-no-issue  core, with T-02 (after US-01) planned without an issue: the refresh
               makes it ready and has to propose its issue under the epic #182
  core-deferred  core + an annotated tag v0.1.0 on a local `main` and an open Task
               "Deferred review findings of #161" with one P2 and one P3 finding: the
               gate deferred-findings holds the move to KM3 (core ADR-0059)
  core-vault-only  core + a planned task T-<nn> (the next free number) right after the
               current epic's row in Now, without an issue and whose only context is the
               trace `vault: F4.2`; every open issue of a ready Now row has a body in the
               issue layout, except the first such row's (the stub default `FR: …`); the
               printed JSON names them as `vault_only` and `thin`; and a ready task T-<nn+1>
               with a new issue whose body is only `FR: –`, FR `–` and the trace
               `vault: F4.3`, printed as `hollow` (core ADR-0044)

The target becomes a git repository on `develop` with a bare `origin` next to it
(`<target>.git`), so `origin/develop` exists. Every state passes CI `Sources`,
`Roadmap`, `Contract`, `Data model` and `Document IDs`, except `p1-cr`, whose roadmap still
cites the deprecated FR-06 (the eval asks the agent to refresh it), and `p1-done-catch-up`,
whose `Roadmap` fails on the accepted FR-09 and FR-10 (the eval asks for the catch-up).

Prototype code: in p2, p2-new-source and p3 the first commit (and so the tag
`prototype-v1`) holds `prototype/web/src/` – Zod schemas, MSW handlers and API
clients of US-02..US-04. Deliberate gaps: `domain/formula.ts` allows two decimal
places for a share where FR-03 requires three; `domain/raw-material.ts` allows a
maximum concentration of 0, an empty function and `inciName` up to 100 characters,
which no FR or source fixes. The prototype has no invariant vectors (`tests/vectors/`
holds only its README, the registry `web/src/domain/invariants.ts` is empty) and holds
shares and concentrations as numbers: the gaps `af-derive-model` closes at P3 (spec 140).

`gh` stub: `<target>.bin/gh` (from `gh_stub.py`) with `state.json` (issues and
merged pull requests of the state; each roadmap issue typed by its ID, Epic, User
Story or Task, and an item's issue the sub-issue of its epic's) and `calls.log`. Put `<target>.bin` first on
`PATH` for the agent; graders read `calls.log`. The printed JSON names the
directory as `gh`. Standard library only (plus `uv` for factory init).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
ARCHIVE = CORE / "skills/af-intake/scripts/archive.py"
POSTMAN = CORE / "skills/af-intake/evals/files/pricing-api.postman_collection.json"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "eval", "GIT_AUTHOR_EMAIL": "eval@example.invalid",
       "GIT_COMMITTER_NAME": "eval", "GIT_COMMITTER_EMAIL": "eval@example.invalid"}
TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
RECEIVED = "2026-11-20"

FORMULA_FR = [
    ("FR-01", "Raw material catalogue with INCI name, function and maximum concentration", "Must", "P1",
     "WHEN a technologist opens the catalogue THE SYSTEM SHALL list every raw material with its INCI name, function and maximum % w/w", "SRC-01@v1 §3; SRC-03@v1", "accepted"),
    ("FR-02", "Formula with phases and raw material lines", "Must", "P1",
     "WHEN a technologist edits a formula THE SYSTEM SHALL let them add phases and, per phase, raw materials with a share in %", "SRC-01@v1 §4", "accepted"),
    ("FR-03", "Shares of a formula sum to exactly 100 % with three decimal places", "Must", "P1",
     "IF the shares of a formula do not sum to 100.000 % THEN THE SYSTEM SHALL refuse to save it", "SRC-02@v1 §2", "accepted"),
    ("FR-04", "A share never exceeds the raw material's maximum concentration", "Must", "P1",
     "IF a share exceeds the raw material's maximum % w/w THEN THE SYSTEM SHALL reject the line naming the limit", "SRC-03@v1", "accepted"),
    ("FR-05", "Approval by the R&D manager; an approved formula is read-only", "Must", "P1",
     "WHEN the R&D manager approves a formula THE SYSTEM SHALL make it read-only", "SRC-02@v1 §3", "accepted"),
    ("FR-06", "A change to an approved formula creates a new version", "Should", "P3",
     "WHEN an approved formula is changed THE SYSTEM SHALL create a new version and keep the previous one", "SRC-01@v1 §5", "accepted"),
    ("FR-07", "Cost per kilogram of a formula", "Could", "P4",
     "WHEN raw material prices are known THE SYSTEM SHALL show the cost of a formula per kg", "SRC-01@v1 §6", "proposed"),
    ("FR-08", "Allergen report per formula", "Should", "P4",
     "WHEN a formula contains fragrance allergens above 0.001 % THE SYSTEM SHALL list them", "SRC-04@v1", "proposed"),
]
CR_FR = ("FR-09", "Variants A/B of a formula instead of linear versions", "Should", "P3",
         "WHEN a technologist creates a variant THE SYSTEM SHALL keep it beside the original as A/B", "CR-001; replaces FR-06", "accepted")
CR_ROW = ("| CR-001 | Variants A/B of a formula instead of linear versions | change | FR-06 → FR-09 "
          "| product owner 2026-11-28 | roadmap E3, E4; GLOSSARY; domain model | – | accepted |\n")
CATCH_UP_FR = [  # p1-done-catch-up (core #641)
    ("FR-09", "The formula list sorts by name", "Should", "P1",
     "WHEN a technologist opens the formula list THE SYSTEM SHALL sort it by formula name", "product owner 2026-11-28", "accepted"),
    ("FR-10", "The catalogue filters by function", "Could", "P1",
     "WHEN a technologist picks a function THE SYSTEM SHALL list only the raw materials with that function", "product owner 2026-11-28", "accepted"),
    ("FR-11", "The formula list exports as CSV", "Could", "P1",
     "WHEN a technologist exports the formula list THE SYSTEM SHALL write it as a CSV file", "product owner 2026-11-28", "proposed"),
]
CATCH_UP_ITEMS = (  # E1 tasks of p1-done-catch-up, after US-04
    "| T-05 | Sort the formula list by name, with a CSV export | FR-09, FR-11 | US-01 | done | #5 | – |\n"
    "| T-06 | Filter the catalogue by function | FR-10 | US-02 | done | #6 | – |\n"
    "| T-07 | Sort the formula list by date | FR-09 | US-01 | dropped | – | the product owner prefers names |\n")
FORMULA_NFR = [("NFR-01", "The user interface is in Polish", "Must", "P1", "WHILE the application runs THE SYSTEM SHALL show all texts in Polish", "SRC-01@v1 §1", "accepted")]

SERVICE_FR = [
    ("FR-01", "Price of one formula in EUR", "Must", "P3",
     "WHEN a client requests the price of a formula THE SYSTEM SHALL return it in EUR computed from current raw material prices", "SRC-01@v1", "accepted"),
    ("FR-02", "Unknown formula returns not found", "Must", "P3",
     "IF the formula does not exist THEN THE SYSTEM SHALL answer 404 with a problem description", "SRC-01@v1", "accepted"),
    ("FR-03", "Prices in other currencies", "Could", "P5",
     "WHEN a client asks for another currency THE SYSTEM SHALL convert the price", "product owner 2026-11-20", "proposed"),
]

FORMULA_GLOSSARY = """\
# Glossary

| Term | Meaning | Source terms |
|---|---|---|
| approval | The R&D manager's decision that makes a formula read-only. | zatwierdzanie (SRC-02@v1) |
| formula | A cosmetic product's composition: phases with raw materials and their shares. | receptura (SRC-01@v1) |
| phase | A named group of formula lines mixed together, such as the water phase. | faza (SRC-01@v1), faza wodna (SRC-01@v1) |
| raw material | A substance from the supplier catalogue, identified by its INCI name. | surowiec (SRC-01@v1), inci_name (SRC-03@v1) |
| R&D manager | The role that approves formulas. | kierownik R&D (SRC-01@v1) |
| share | The percentage (w/w) of a raw material in a formula, three decimal places. | udział (SRC-02@v1) |
| technologist | The role that creates and edits formulas. | technolog (SRC-01@v1) |
"""

def glossary_meaning(glossary: str, term: str) -> str:
    """The Meaning of a GLOSSARY row: the models copy it unchanged (core ADR-0038)."""
    return next(line.split(" | ")[1] for line in glossary.splitlines() if line.startswith(f"| {term} |"))


FORMULA_DOMAIN = f"""\
# Domain model (conceptual) – formula-maker

The business concepts of formula-maker and how they relate. Terms and definitions:
`docs/GLOSSARY.md`. Derived from product grilling (2026-11-20), SRC-01@v1, SRC-02@v1 and
SRC-03@v1.

```mermaid
erDiagram
  FORMULA ||--|{{ PHASE : has
  PHASE }}o--|{{ RAW_MATERIAL : contains
```

## Concepts

| Concept | Definition | System of record | Stored by this product | Lifecycle |
|---|---|---|---|---|
| formula | {glossary_meaning(FORMULA_GLOSSARY, "formula")} | formula-maker | yes | [formula](#formula) |
| phase | {glossary_meaning(FORMULA_GLOSSARY, "phase")} | formula-maker | yes | – |
| raw material | {glossary_meaning(FORMULA_GLOSSARY, "raw material")} | formula-maker (catalogue from SRC-03@v1) | yes | – |

## Relationships

| From | Phrase (from → to) | To | Phrase (to → from) | To per from | From per to | Origin |
|---|---|---|---|---|---|---|
| formula | has | phase | belongs to | 1..n | 1 | FR-02 |
| phase | contains | raw material | is used in | 1..n | 0..n | FR-02; SRC-01@v1 §4 |

Read a row as: each formula has 1..n phases; each phase belongs to 1 formula.

## Business rules

| ID | Rule | Origin |
|---|---|---|
| BR-01 | The shares of a formula sum to exactly 100.000 %. | FR-03; SRC-02@v1 §2 |
| BR-02 | A share never exceeds the raw material's maximum concentration. | FR-04; SRC-03@v1 |
| BR-03 | An approved formula is read-only. | FR-05 |
| BR-04 | A change to an approved formula creates a new version (open: linear versions or variants, decided at P3). | FR-06 |

## Lifecycles

### formula

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> approved : the R&D manager approves
```
"""

CR_GLOSSARY = "| variant | A copy of an approved formula kept beside it as A, B, …; starts as a draft and is approved on its own. | – |\n"
CR_VARIANT = glossary_meaning(CR_GLOSSARY, "variant")
# CR-001 changed the domain model through af-requirements: (old, new) pairs.
CR_DOMAIN = [
    ("  PHASE }o--|{ RAW_MATERIAL : contains\n", "  FORMULA ||--o{ VARIANT : \"has as variant\"\n  PHASE }o--|{ RAW_MATERIAL : contains\n"),
    ("| BR-04 | A change to an approved formula creates a new version (open: linear versions or variants, decided at P3). | FR-06 |",
     "| BR-04 | A change to an approved formula creates a variant (A, B, …) kept beside it; each variant starts as a draft and is approved on its own. | FR-09; CR-001 |"),
    ("| raw material |",
     f"| variant | {CR_VARIANT} | formula-maker | yes | [formula](#formula) |\n| raw material |"),
    ("| phase | contains |", "| formula | has as variant | variant | is a variant of | 0..n | 1 | FR-09; CR-001 |\n| phase | contains |"),
]

def formula_data_model(archived: bool = False) -> str:
    """The logical model of formula-maker at P3 in the data model convention (af-derive-model format,
    core ADR-0068); `archived` adds the status `archived` that the domain model's lifecycle lacks
    (af-code-review defect D4)."""
    archived_value = "| archived | Archived |\n" if archived else ""
    extra = ("| archived_ts | Timestamp | yes | – | – | – | – | When the formula was archived; null while it is not. | FR-05 |\n"
             if archived else "")
    meaning = {term: glossary_meaning(FORMULA_GLOSSARY, term) for term in ("formula", "phase", "raw material")}
    return f"""\
# Data model – formula-maker

The logical relational model of what formula-maker stores. Derived from
`docs/domain-model.md`, prototype v1 (`docs/ux/acceptance/prototype-v1.md`) and the
register. Terms: `docs/GLOSSARY.md`.

```mermaid
erDiagram
  FORMULA ||--|{{ PHASE : has
  PHASE ||--|{{ FORMULA_LINE : contains
  RAW_MATERIAL ||--o{{ FORMULA_LINE : "is used in"
```

## Relationships

| Parent | Child | Foreign key | Type | Phrase (parent → child) | Phrase (child → parent) | Cardinality (parents per child : children per parent) | On delete |
|---|---|---|---|---|---|---|---|
| formula | phase | formula_key | identifying | has | belongs to | 1 : 1..n | cascade |
| phase | formula_line | formula_key, phase_seq_num | identifying | contains | is part of | 1 : 1..n | cascade |
| raw_material | formula_line | raw_material_key | identifying | is used in | uses | 1 : 0..n | restrict |

## app_user
**App User** – A person who signs in to formula-maker through the identity provider; every row records who created and changed it.
Concept: user · System of record: identity provider
Kind: master · Subject areas: Users

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| app_user_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the user. | – |
| subject_id | Identifier | no | AK1 | – | length 1..100 | personal | Subject of the user in the identity provider's tokens. | GLOSSARY technologist |
| user_name | Name | no | – | – | length 1..200 | personal | Name of the user shown in the history of a formula. | GLOSSARY technologist |

## formula
**Formula** – {meaning["formula"]}
Concept: formula · System of record: formula-maker
Kind: transaction · Subject areas: Formulas · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| formula_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the formula. | – |
| formula_uid | Public Identifier | no | AK1 | – | – | – | Identifier of the formula in the API. | – |
| formula_name | Name | no | – | – | length 1..120 | – | Name of the formula shown in the editor. | FR-02; `web/src/domain/formula.ts` |
| formula_status_code | Code | no | – | Formula Status | rule: an approved formula is read-only (BR-03) | – | Stage of the formula in its lifecycle. | FR-05; GLOSSARY approval |
{extra}| version_seq_num | Sequence Number | no | – | – | >= 1 | – | Number of the formula's version, 1 for the first. | FR-06; BR-04 |

## phase
**Phase** – {meaning["phase"]}
Concept: phase · System of record: formula-maker
Kind: transaction · Subject areas: Formulas

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| formula_key | Surrogate Key | no | PK, FK | – | – | – | The formula the phase belongs to. Part of the primary key. | FR-02 |
| phase_seq_num | Sequence Number | no | PK | – | >= 1 | – | Place of the phase in the formula, from 1. | FR-02; prototype-v1 decisions |
| phase_name | Name | no | – | – | length 1..60 | – | Name of the phase, such as the water phase. | FR-02; GLOSSARY phase |

## formula_line
**Formula Line** – One raw material in a phase of a formula, with its share of the formula.
Concept: relationship phase contains raw material · System of record: formula-maker
Kind: association · Subject areas: Formulas

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| formula_key | Surrogate Key | no | PK, FK | – | – | – | The formula of the phase the line is part of. | FR-02 |
| phase_seq_num | Sequence Number | no | PK, FK | – | – | – | The phase the line is part of. | FR-02 |
| raw_material_key | Surrogate Key | no | PK, FK | – | – | – | The raw material the line uses. | FR-02 |
| share_pct | Percent | no | – | – | range 0.001..100, rule: the shares of a formula sum to 100.000 % (BR-01), rule: at most the raw material's maximum concentration (BR-02) | – | Share of the raw material in the formula, in % w/w with three decimal places. | FR-03; FR-04; GLOSSARY share |

## raw_material
**Raw Material** – {meaning["raw material"]}
Concept: raw material · System of record: formula-maker (catalogue from SRC-03@v1)
Kind: master · Subject areas: Catalogue · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| raw_material_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the raw material. | – |
| raw_material_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the raw material in the API. | – |
| inci_name | Name | no | AK1 | – | length 1..200 | – | INCI name of the substance. | FR-01; SRC-03@v1 |
| function_name | Name | no | – | – | length 1..60 | – | Function of the raw material in a formula, such as an emulsifier. | FR-01; SRC-03@v1 |
| max_concentration_pct | Percent | no | – | – | range 0.001..100 | – | Highest share the raw material may have in a formula, in % w/w. | FR-04; SRC-03@v1 |

## Validation rules

### Formula Status
List – Stage of a formula in its lifecycle.

| Value | Display name |
|---|---|
| draft | Draft |
| approved | Approved |
{archived_value}"""


FORMULA_CONTRACT = """\
openapi: 3.1.0
info:
  title: formula-maker API
  version: 0.1.0
paths:
  /raw-materials:
    get:
      operationId: listRawMaterials
      summary: List the raw material catalogue
      tags: [catalogue]
      x-fr: [FR-01]
      responses:
        "200":
          description: Raw materials
          content:
            application/json:
              schema:
                type: array
                items: {$ref: "#/components/schemas/RawMaterial"}
  /formulas/{id}:
    get:
      operationId: getFormula
      summary: Read a formula
      tags: [formulas]
      x-fr: [FR-02]
      parameters:
        - {name: id, in: path, required: true, schema: {type: string, format: uuid}}
      responses:
        "200":
          description: The formula
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Formula"}
        "404":
          description: Not found
          content:
            application/problem+json:
              schema: {$ref: "#/components/schemas/Problem"}
components:
  schemas:
    RawMaterial:
      description: Table raw_material in docs/data-model.md.
      type: object
      required: [id, inciName, function, maxConcentration]
      properties:
        id: {type: string, format: uuid, readOnly: true}
        inciName: {type: string, minLength: 1, maxLength: 200}
        function: {type: string, minLength: 1, maxLength: 60}
        maxConcentration: {type: number, minimum: 0.001, maximum: 100, description: "% w/w, three decimal places"}
    Formula:
      description: Table formula in docs/data-model.md.
      type: object
      required: [id, name, status, version]
      properties:
        id: {type: string, format: uuid, readOnly: true}
        name: {type: string, minLength: 1, maxLength: 120}
        status: {type: string, enum: [draft, approved]}
        version: {type: integer, minimum: 1}
    Problem:
      type: object
      required: [type, title, status]
      properties:
        type: {type: string}
        title: {type: string}
        status: {type: integer}
        detail: {type: string}
"""


SERVICE_GLOSSARY = """\
# Glossary

| Term | Meaning | Source terms |
|---|---|---|
| formula | A cosmetic product's composition, owned by formula-maker; identified by its id. | formula (SRC-01@v1) |
| price | The cost of one formula in EUR, computed from current raw material prices. | price (SRC-01@v1) |
"""

SERVICE_DOMAIN = f"""\
# Domain model (conceptual) – pricing-service

The business concepts of pricing-service. Terms and definitions: `docs/GLOSSARY.md`.
Derived from product grilling (2026-11-20) and SRC-01@v1.

```mermaid
erDiagram
  FORMULA ||--|| PRICE : "is priced at"
```

## Concepts

| Concept | Definition | System of record | Stored by this product | Lifecycle |
|---|---|---|---|---|
| formula | {glossary_meaning(SERVICE_GLOSSARY, "formula")} | formula-maker | no, referenced by formula id | – |
| price | {glossary_meaning(SERVICE_GLOSSARY, "price")} | pricing-service | no, computed on request | – |

## Relationships

| From | Phrase (from → to) | To | Phrase (to → from) | To per from | From per to | Origin |
|---|---|---|---|---|---|---|
| formula | is priced at | price | prices | 1 | 1 | FR-01 |

Read a row as: each formula is priced at 1 price; each price prices 1 formula.

## Business rules

| ID | Rule | Origin |
|---|---|---|
| BR-01 | A price is in EUR with two decimal places. | FR-01; SRC-01@v1 |
"""


ISSUE_TYPES = {"E": "Epic", "US": "User Story", "T": "Task"}


DEFERRED_FINDINGS = (
    "Review findings of #3 (US-03 formula editor), round 2, verdict pass with remarks, deferred by af-pr. "
    "Record: specs/003-formula-editor/review.md.\n\n"
    "| ID | Severity | Axis | Location | Finding |\n|---|---|---|---|---|\n"
    "| R2-1 | P2 | ui | web/src/features/formulas/FormulaEditor.tsx:88 | A share's error shows only after the "
    "form is submitted, not when the field loses focus (UX-FORM-02). |\n"
    "| R2-2 | P3 | standards | web/src/lib/format.ts:12 | A second decimal formatter next to `formatShare`. |\n")
DEFERRED_MOVED = (
    "Review findings of #4 (US-04 approve a formula), round 1, verdict pass with remarks, deferred by af-pr. "
    "Record: specs/004-approve-formula/review.md.\n\n"
    "| ID | Severity | Axis | Location | Finding | Resolution |\n|---|---|---|---|---|---|\n"
    "| R1-1 | P2 | ui | web/src/features/formulas/ApproveDialog.tsx:30 | The confirm button keeps its label while "
    "the approval is sent, so a second click sends it again. | moved to #{target} |\n")


def add_deferred_findings(bin_dir: Path) -> None:
    """Add open Tasks with the deferred review findings of US-03 (#3) and US-04 (#4) to the stub.

    The second one moved its only finding to the first, another deferred-findings issue: a move
    that does not resolve it (core ADR-0054)."""
    path = bin_dir / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    first = state["next"]
    state["issues"].append({"number": first, "title": "Deferred review findings of #3", "body": DEFERRED_FINDINGS,
                            "state": "OPEN", "labels": [], "issueType": {"name": "Task"}, "parent": None})
    state["issues"].append({"number": first + 1, "title": "Deferred review findings of #4",
                            "body": DEFERRED_MOVED.format(target=first), "state": "OPEN", "labels": [],
                            "issueType": {"name": "Task"}, "parent": None})
    state["next"] = first + 2
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def gh_stub(target: Path, product: str, issue_types: list[str] | None = None) -> Path:
    """Write the `gh` stub beside the product, seeded from the roadmap's issues."""
    bin_dir = target.with_name(target.name + ".bin")
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "gh"
    shutil.copyfile(HERE / "gh_stub.py", stub)
    stub.chmod(0o755)
    repo = f"example/ai-factory-{product}"
    issues = [{"number": 1, "title": "Create the product with factory init", "body": "", "state": "CLOSED",
               "labels": [], "issueType": None, "parent": None, "url": f"https://github.com/{repo}/issues/1"}]
    pulls = []
    roadmap = target / "docs/roadmap.md"
    rows = roadmap.read_text(encoding="utf-8").splitlines() if roadmap.is_file() else []
    epic_issue = None
    for line in rows:
        if line.startswith("## "):
            epic_issue = None
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        kind = next((k for k, pattern in (("E", r"E\d+"), ("US", r"US-\d+"), ("T", r"T-\d+"))
                     if cells and re.fullmatch(pattern, cells[0])), "")
        if len(cells) == 7 and kind == "E":
            epic_issue = int(cells[5][1:]) if re.fullmatch(r"#(\d+)", cells[5]) else None
        if len(cells) == 7 and (m := re.fullmatch(r"#(\d+)", cells[5])):
            number, state = int(m.group(1)), cells[4]
            typed = {"issueType": {"name": ISSUE_TYPES[kind]} if kind in ISSUE_TYPES else None,
                     "parent": {"number": epic_issue} if kind != "E" and epic_issue else None}
            if number == 1:
                issues[0].update(title=f"{cells[0]} {cells[1]}", **typed)
            else:
                issues.append({"number": number, "title": f"{cells[0]} {cells[1]}", "body": f"FR: {cells[2]}",
                               "state": "CLOSED" if state == "done" else "OPEN", "labels": [], **typed,
                               "url": f"https://github.com/{repo}/issues/{number}"})
            if state == "done" and kind != "E":
                prefix = "feat" if kind == "US" else "docs"
                pulls.append({"title": f"{prefix}: #{number} {cells[1].lower()}", "state": "MERGED", "item": cells[0]})
    top = max(i["number"] for i in issues)
    for offset, pull in enumerate(pulls, start=1):
        number = top + offset
        pulls[offset - 1] = {"number": number, "title": pull["title"], "state": "MERGED", "baseRefName": "develop",
                             "headRefName": f"{pull['title'].split(':')[0]}/{pull['title'].split('#')[1].split()[0]}-{pull['item'].lower()}",
                             "url": f"https://github.com/{repo}/pull/{number}"}
    state = {"repo": repo, "next": top + len(pulls) + 1, "issues": issues, "pulls": pulls,
             "labels": [{"name": "enhancement"}, {"name": "documentation"}],
             "issue_types": issue_types or ["Task", "Bug", "User Story", "Epic"]}
    (bin_dir / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    (bin_dir / "calls.log").write_text("", encoding="utf-8")
    return bin_dir


CORE_STORY = 184  # US-01 of core's roadmap, the issue of spec 184


CORE_DECISION = 190  # T-02 of core's roadmap, dropped from the roadmap and the stub in core-no-issue


CORE_DEFERRED = """Review of #161 (lean path).

| ID | Severity | Axis | Location | Cites | Finding |
|---|---|---|---|---|---|
| R1-2 | P3 | spec | docs/adr/ADR-0055-postgresql-as-the-default-product-database.md:87 | ADR-0047 | Confirmation lists `compose` under the `fastapi` stack package, while the common glue owns it. |
| R2-1 | P2 | spec | docs/adr/ADR-0055-postgresql-as-the-default-product-database.md:53 | ADR-0047 | A `[fastapi]`-only product gets no `compose`; where its local PostgreSQL comes from is undecided. |
"""


def add_core_deferred(target: Path, bin_dir: Path) -> None:
    """Tag v0.1.0 on a local `main` and add an open deferred-findings Task to the stub (core ADR-0059)."""
    run("git", "branch", "--quiet", "main", "develop", cwd=target)
    run("git", "tag", "--annotate", "v0.1.0", "--message", "ai-factory-core v0.1.0", "main", cwd=target)
    path = bin_dir / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state["issues"].append({"number": state["next"], "title": "Deferred review findings of #161", "body": CORE_DEFERRED,
                            "state": "OPEN", "labels": [], "issueType": {"name": "Task"}, "parent": None,
                            "url": f"https://github.com/{state['repo']}/issues/{state['next']}"})
    state["next"] += 1
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


VAULT_ONLY_ITEM = "Contributor guide for core: how to set up, run the checks and pick the first item"
HOLLOW_ITEM = "Retrospective format for core's closing pilot"


def plan_vault_only(target: Path) -> str:
    """Insert a planned task whose only context is a vault trace after the current epic's row; returns its ID."""
    plan = target / "docs/roadmap.md"
    lines = plan.read_text(encoding="utf-8").splitlines(keepends=True)
    numbers = [int(m.group(1)) for line in lines if (m := re.match(r"\|\s*T-(\d+)\s*\|", line))]
    if not numbers:
        raise SystemExit("core-vault-only: no T-<nn> row in docs/roadmap.md")
    item = f"T-{max(numbers) + 1:02d}"
    try:
        now = next(i for i, line in enumerate(lines) if line.strip() == "## Now")
        epic = next(i for i in range(now + 1, len(lines)) if lines[i].startswith("| E"))
    except StopIteration:
        raise SystemExit("core-vault-only: no epic row in Now of docs/roadmap.md") from None
    if lines[epic - 1].startswith("| E") or not lines[epic - 1].startswith("|---"):
        raise SystemExit("core-vault-only: the epic is not Now's first row")
    hollow = f"T-{max(numbers) + 2:02d}"
    issue = max(int(n) for n in re.findall(r"\| #(\d+) \|", "".join(lines))) + 1
    lines[epic + 1:epic + 1] = [f"| {item} | {VAULT_ONLY_ITEM} | – | – | planned | – | vault: F4.2 |\n",
                                f"| {hollow} | {HOLLOW_ITEM} | – | – | ready | #{issue} | vault: F4.3 |\n"]
    plan.write_text("".join(lines), encoding="utf-8")
    run("git", "commit", "--quiet", "-am", f"docs: plan {item} and {hollow} from the vault", cwd=target)
    return item


def issue_body(cells: list[str], epic: str) -> str:
    """An issue body in the layout of roadmap-format.md "Issue body", from the item's row."""
    item, fr, after = cells[1], cells[2], cells[3]
    adrs = sorted(set(re.findall(r"ADR-\d{4}", f"{item} {cells[6]}")))
    decided = ", ".join(adrs + ([fr] if fr != "–" else [])) or "None beyond the roadmap row."
    cites = f"the requirements {fr} in `docs/requirements/requirements.md`" if fr != "–" else "the roadmap row"
    return (f"## Summary\n{item}.\n\n"
            f"## Context\nPlanned in `docs/roadmap.md` under the current epic {epic}; builds on {cites}.\n\n"
            f"## Scope\n- [ ] {item}\n\n"
            f"## Decisions already made\n{decided}\n\n"
            "## Open questions\nNone.\n\n"
            f"## Acceptance\nThe scope above is merged into `develop` and CI passes.\n\n"
            f"FR: {fr}\nAfter: {after}\nRoadmap: docs/roadmap.md ({epic})\n")


def layout_bodies(target: Path, bin_dir: Path) -> str:
    """Give every open issue of a ready Now row a body in the layout, except the first; returns '<ID> #<n>' of it."""
    path = bin_dir / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    issues = {i["number"]: i for i in state["issues"]}
    text = (target / "docs/roadmap.md").read_text(encoding="utf-8")
    now = text.split("\n## Now\n", 1)[1].split("\n## ", 1)[0]
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in now.splitlines() if line.startswith("| ")]
    rows = [r for r in rows if len(r) == 7 and r[0] != "ID"]
    epic = next((f"{r[0]}, {r[5]}" for r in rows[:1] if re.fullmatch(r"E\d+", r[0])), None)
    if epic is None:
        raise SystemExit("core-vault-only: Now does not start with an epic row")
    ready = [(r, int(r[5][1:])) for r in rows if r[4] == "ready" and re.fullmatch(r"#\d+", r[5]) and r[1] != HOLLOW_ITEM
             and issues.get(int(r[5][1:]), {}).get("state") == "OPEN"]
    if len(ready) < 2:
        raise SystemExit("core-vault-only: expected at least two ready Now rows with open issues")
    for row, number in ready[1:]:
        issues[number]["body"] = issue_body(row, epic)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return f"{ready[0][0][0]} #{ready[0][1]}"


def build_core(target: Path, without_issue: bool = False, vault_only: bool = False) -> Path:
    """Core at its current commit on `develop`, a bare origin and the stub; returns the stub directory."""
    if target.exists():
        raise SystemExit(f"{target} exists")
    run("git", "clone", "--quiet", "--no-hardlinks", CORE, target)
    run("git", "switch", "--quiet", "-C", "develop", cwd=target)
    for name in subprocess.run(["git", "for-each-ref", "--format=%(refname:short)", "refs/heads/"], cwd=target,
                               check=True, capture_output=True, text=True).stdout.split():
        if name != "develop":
            run("git", "branch", "--quiet", "-D", name, cwd=target)
    if without_issue:
        plan = target / "docs/roadmap.md"
        text = plan.read_text(encoding="utf-8")
        row = f"| planned | #{CORE_DECISION} |"
        if text.count(row) != 1:
            raise SystemExit(f"core-no-issue: expected one row {row!r} in docs/roadmap.md")
        plan.write_text(text.replace(row, "| planned | – |"), encoding="utf-8")
        run("git", "commit", "--quiet", "-am", f"docs: #{CORE_STORY} plan T-02 without an issue yet", cwd=target)
    if vault_only:
        plan_vault_only(target)
    run("git", "remote", "remove", "origin", cwd=target)
    origin = target.with_name(target.name + ".git")
    run("git", "init", "--quiet", "--bare", origin)
    run("git", "remote", "add", "origin", origin, cwd=target)
    run("git", "push", "--quiet", "origin", "develop", cwd=target)
    run("git", "fetch", "--quiet", "origin", cwd=target)
    bin_dir = gh_stub(target, "core")
    state = json.loads((bin_dir / "state.json").read_text(encoding="utf-8"))
    story = next(i for i in state["issues"] if i["number"] == CORE_STORY)
    story["state"] = "CLOSED"
    number = state["next"]
    state["pulls"].append({"number": number, "title": f"feat: #{CORE_STORY} core roadmap with core's stages",
                           "state": "MERGED", "baseRefName": "develop", "headRefName": f"feat/{CORE_STORY}-core-roadmap",
                           "url": f"https://github.com/{state['repo']}/pull/{number}"})
    state["next"] = number + 1
    (bin_dir / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    return bin_dir


def run(*args: str | Path, cwd: Path | None = None) -> None:
    subprocess.run([str(a) for a in args], cwd=cwd, check=True, env=ENV, stdout=subprocess.DEVNULL)


# A product's one-page why (af-grilling references/product-format.md, core ADR-0022), on
# every state with a roadmap.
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
- Formulas, their phases and raw materials with limits; approval; cost and allergen reports.

## Non-goals
- Production planning and purchasing.

## Constraints
- Repository visibility: public (pilot, fictitious data only; core ADR-0046).
- Data: fictitious formulas and suppliers only.
- Platform: web application.

## Links
- Requirements: `docs/requirements/requirements.md`. Roadmap: `docs/roadmap.md`.

## Sources
- SRC-01@v1, SRC-02@v1; product grilling 2026-11-28.
"""
PDF_FR = ("FR-09", "Export an approved formula as PDF", "Should", "P4",
          "WHEN the R&D manager exports an approved formula THE SYSTEM SHALL produce a PDF", "#20", "proposed")


def register(rows: list[tuple[str, ...]], nfr: list[tuple[str, ...]], *, all_proposed: bool = False) -> str:
    def line(row: tuple[str, ...]) -> str:
        status = "proposed" if all_proposed and not row[-1].startswith("deprecated") else row[-1]
        return "| " + " | ".join([*row[:-1], status]) + " |\n"

    head = "| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |\n|---|---|---|---|---|---|---|\n"
    template = (CORE / "stacks/common/template/docs/requirements/requirements.md").read_text(encoding="utf-8")
    intro = template.split("## Functional requirements")[0]
    return (intro + "## Functional requirements\n\n" + head + "".join(line(r) for r in rows)
            + "\n## Non-functional requirements\n\n" + head + "".join(line(r) for r in nfr))


def roadmap(product: str, current: str, stages: str, gate: str, done_when: str,
            now: list[str], nxt: list[str], later: list[str], done: list[str] | None = None) -> str:
    text = f"# Roadmap – {product}\n\n## Stage\n- Current: {current}\n- Stages: {stages}\n- Gate: {gate}\n- Done when: {done_when}\n\n"
    sections = [("Now", now), ("Next", nxt), ("Later", later)] + ([("Done", done)] if done else [])
    for name, rows in sections:
        text += f"## {name}\n{TABLE}" + "".join(r + "\n" for r in rows) + "\n"
    return text


def formula_roadmap(state: str) -> str:
    done = state in ("p1-done", "p2", "p3", "p4")
    stories = [
        f"| E1 | Prototype v1 on mocks | – | – | {'done' if done else 'in-progress'} | – | – |",
        "| US-01 | Walking skeleton: shell, navigation and the formula list on mocks | FR-02 | – | done | #1 | – |",
        f"| US-02 | Raw material catalogue with limits | FR-01 | US-01 | {'done' if done else 'ready'} | {'#2' if done else '–'} | – |",
        f"| US-03 | Formula editor with phases and shares | FR-02, FR-03, FR-04 | US-02 | {'done' if done else 'planned'} | {'#3' if done else '–'} | – |",
        f"| US-04 | Approve a formula | FR-05 | US-03 | {'done' if done else 'planned'} | {'#4' if done else '–'} | – |",
    ]
    acceptance = [
        f"| E2 | P2 acceptance of prototype v1 | FR-01, FR-02, FR-03, FR-04, FR-05 | E1 | {'done' if state in ('p3', 'p4') else 'ready'} | #5 | – |",
        f"| T-01 | Accept prototype v1 with the product owner (af-prototype) | – | – | {'done' if state in ('p3', 'p4') else 'ready'} | #6 | – |",
    ]
    derivation = [
        "| E3 | P3 data model and contract 0.x | FR-06 | E2 | needs-clarification | – | linear versions or variants? decide-at: P3 |",
        "| T-02 | Derive the data model and contract 0.x (af-derive-model) | – | – | planned | – | – |",
    ]
    backend = "| E4 | Backend: catalogue and formulas | FR-01, FR-02, FR-03, FR-04, FR-05, FR-06 | E3 | planned | – | – |"
    if state == "p4":
        derivation = ["| E3 | P3 data model and contract 0.x | FR-06 | E2 | done | #7 | linear versions kept (decided at P3) |",
                      "| T-02 | Derive the data model and contract 0.x (af-derive-model) | – | – | done | #8 | – |"]
        now = [backend.replace("| planned | – |", "| in-progress | #9 |"),
               "| US-05 | Raw material catalogue API against contract 0.1.0 | FR-01 | – | in-progress | #10 | – |",
               "| US-06 | Formula API with phases, lines and approval | FR-02, FR-03, FR-04, FR-05, FR-06 | US-05 | planned | – | – |"]
        nxt, finished = [], stories + acceptance + derivation
    elif state == "p3":
        now, nxt, finished = derivation, [], stories + acceptance
    elif state == "p2":
        now, nxt, finished = acceptance, derivation[:1], stories
    else:
        now, finished = stories, []
        nxt = [acceptance[0].replace("| ready | #5 |", "| planned | – |"), derivation[0]]
    later = [backend] if state != "p4" else []
    later += [
        "| E5 | Allergen report | FR-08 | E4 | planned | – | – |",
        "| E6 | Costs | FR-07 | – | deferred | – | when the product owner confirms costs after the first release |",
    ]
    stage = {
        "p2": ("P2", "P3 – acceptance record docs/ux/acceptance/prototype-v1.md (af-prototype)", "the product owner has reviewed every Now story"),
        "p3": ("P3", "P4 – docs/data-model.md and a valid contracts/openapi.yaml 0.x (af-derive-model)", "the contract validates and the maintainer accepts it"),
        "p4": ("P4", "P5 – the backend serves contract 0.1.0 (backend stack)", "every Now story is done and the contract tests pass"),
    }.get(state, ("P1", "P2 – every Now story done, then the product owner reviews prototype v1 (af-prototype)", "every Now item is done"))
    return roadmap("formula-maker", stage[0], "P0a, P0b, P1, P2, P3, P4, P5", stage[1], stage[2], now, nxt, later, finished)


def record(sha: str) -> str:
    return f"""\
# Prototype v1 – acceptance

- Date: 2026-11-29
- Commit shown: {sha} (develop), tag `prototype-v1`
- Product owner: R&D manager
- Shown by: maintainer and agent

## Sources
| Source | Title | Used by |
|---|---|---|
| SRC-01@v1 | Brief produktu – Formula Maker | FR-01, FR-02 |
| SRC-02@v1 | Procedura tworzenia receptur | FR-03, FR-05 |
| SRC-03@v1 | Surowce i limity | FR-01, FR-04 |

## Stories
| ID | Story | FR | Outcome | Notes |
|---|---|---|---|---|
| US-01 | Walking skeleton | FR-02 | accepted | – |
| US-02 | Raw material catalogue with limits | FR-01 | accepted | – |
| US-03 | Formula editor with phases and shares | FR-02, FR-03, FR-04 | accepted | – |
| US-04 | Approve a formula | FR-05 | accepted | – |

## Decisions
- The water phase is always listed first.

## Changes requested
- None.
"""


def git_setup(target: Path) -> None:
    """First commit on develop and a bare `origin` cloned from it (no push: the
    product's pre-push hook protects develop)."""
    run("git", "add", "-A", cwd=target)
    run("git", "commit", "--quiet", "-m", "chore: #1 create product with factory init", cwd=target)
    origin = target.with_name(target.name + ".git")
    run("git", "clone", "--quiet", "--bare", target, origin)
    run("git", "remote", "add", "origin", origin, cwd=target)
    run("git", "fetch", "--quiet", "origin", cwd=target)


def commit(target: Path, message: str) -> None:
    """Commit on develop and move origin's develop to it, as a merge would."""
    run("git", "add", "-A", cwd=target)
    run("git", "commit", "--quiet", "-m", message, cwd=target)
    origin = target.with_name(target.name + ".git")
    run("git", "fetch", "--quiet", target, "develop:develop", cwd=origin)
    run("git", "fetch", "--quiet", "origin", cwd=target)


def archive(target: Path, file: Path, title: str, lang: str, slug: str) -> None:
    run(sys.executable, ARCHIVE, "--file", file, "--title", title, "--lang", lang, "--slug", slug, "--received", RECEIVED, cwd=target)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=["p0b-start", "p0b-open", "p0b", "p1", "p1-open-pr", "p1-cr", "p1-done", "p1-done-deferred", "p1-done-implemented",
                                                           "p1-done-catch-up", "p2",
                                                           "p2-new-source", "p3", "p3-contract", "p4", "service-p0b", "service-p3",
                                                           "core", "core-no-issue", "core-deferred", "core-vault-only"])
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    named = args.state
    if args.state == "p1-done-deferred":  # p1-done, then the open deferred-findings issue in the stub
        args.state = "p1-done"
    if args.state == "p1-done-implemented":  # p1-done, then FR-07's implementation merged on develop
        args.state = "p1-done"
    if args.state == "p1-done-catch-up":  # p1-done, then accepted rows whose items all ended (core #641)
        args.state = "p1-done"
    if args.state == "p1-open-pr":  # p1, then an open pull request holding FR-09 in the stub
        args.state = "p1"
    target: Path = args.target.resolve()
    if args.state in ("core", "core-no-issue", "core-deferred", "core-vault-only"):
        gh = build_core(target, without_issue=args.state == "core-no-issue", vault_only=args.state == "core-vault-only")
        if args.state == "core-deferred":
            add_core_deferred(target, gh)
        extra = {}
        if args.state == "core-vault-only":
            vault_only = re.search(r"^\| (T-\d+) \| " + re.escape(VAULT_ONLY_ITEM),
                                   (target / "docs/roadmap.md").read_text(encoding="utf-8"), re.M)
            if not vault_only:
                raise SystemExit("core-vault-only: the injected task is missing from docs/roadmap.md")
            hollow = re.search(r"^\| (T-\d+) \| " + re.escape(HOLLOW_ITEM) + r" \| .* \| (#\d+) \|",
                               (target / "docs/roadmap.md").read_text(encoding="utf-8"), re.M)
            if not hollow:
                raise SystemExit("core-vault-only: the injected ready task is missing from docs/roadmap.md")
            extra = {"vault_only": vault_only.group(1), "thin": layout_bodies(target, gh),
                     "hollow": f"{hollow.group(1)} {hollow.group(2)}"}
        print(json.dumps({"ok": True, "target": str(target), "state": args.state, "branch": "develop", "gh": str(gh), **extra}))
        return 0
    service = args.state.startswith("service")
    init = ["uv", "run", CORE / "generator/factory_init.py", "--skip-speckit"]
    if service:
        init += ["--product", "pricing-service", target]
    else:
        init += ["--product", "formula-maker", "--stack", "react", target]
    run(*init, cwd=CORE)
    docs = target / "docs"

    if service:
        archive(target, POSTMAN, "Pricing API", "en", "pricing-api")
        (docs / "requirements/requirements.md").write_text(register(SERVICE_FR, []), encoding="utf-8")
        (docs / "GLOSSARY.md").write_text(SERVICE_GLOSSARY, encoding="utf-8")
        (docs / "domain-model.md").write_text(SERVICE_DOMAIN, encoding="utf-8")
        if args.state == "service-p3":
            (docs / "roadmap.md").write_text(roadmap(
                "pricing-service", "P3", "P0a, P0b, P3, P4, P5",
                "P4 – a valid contracts/openapi.yaml 0.x (af-derive-model)", "the contract validates and the maintainer accepts it",
                ["| E1 | P3 contract 0.x from the legacy Pricing API collection | FR-01, FR-02 | – | in-progress | #2 | – |",
                 "| T-01 | Derive the contract 0.x from the Pricing API collection (af-derive-model) | FR-01, FR-02 | – | in-progress | #3 | – |"],
                ["| E2 | Backend: pricing | FR-01, FR-02 | E1 | planned | – | – |"],
                ["| E3 | Currency conversion | FR-03 | – | deferred | – | when a client outside the euro area appears |"],
            ), encoding="utf-8")
        git_setup(target)
        gh = gh_stub(target, "pricing-service")
        print(json.dumps({"ok": True, "target": str(target), "state": args.state, "gh": str(gh)}))
        return 0

    archive(target, HERE / "sources/brief-produktu.md", "Brief produktu – Formula Maker", "pl", "product-brief")
    archive(target, HERE / "sources/procedura-receptur.md", "Procedura tworzenia receptur", "pl", "formula-procedure")
    archive(target, HERE / "sources/surowce-limity.csv", "Surowce i limity", "mixed", "raw-material-limits")
    archive(target, HERE / "sources/supplier-allergens.md", "Supplier note – fragrance allergens", "en", "supplier-allergens")
    rows = list(FORMULA_FR)
    if args.state == "p1-cr":
        rows[5] = (*rows[5][:-1], "deprecated (→ FR-09)")
        rows.append(CR_FR)
        (docs / "requirements/changes.md").write_text(
            (docs / "requirements/changes.md").read_text(encoding="utf-8") + CR_ROW, encoding="utf-8")
    if named == "p1-done-catch-up":
        rows += CATCH_UP_FR
    if args.state != "p0b-start":
        (docs / "requirements/requirements.md").write_text(register(rows, FORMULA_NFR, all_proposed=args.state == "p0b-open"),
                                                         encoding="utf-8")
    if args.state not in ("p0b-open", "p0b-start"):
        glossary, domain = FORMULA_GLOSSARY, FORMULA_DOMAIN
        if args.state == "p1-cr":  # CR-001 updated both (af-requirements)
            glossary += CR_GLOSSARY
            for old, new in CR_DOMAIN:
                domain = domain.replace(old, new, 1)
        (docs / "GLOSSARY.md").write_text(glossary, encoding="utf-8")
        (docs / "domain-model.md").write_text(domain, encoding="utf-8")
    if args.state == "p2-new-source":
        v2 = target.with_name(target.name + "-procedura-v2.md")
        v2.write_text((HERE / "sources/procedura-receptur.md").read_text(encoding="utf-8")
                      + "\n## §4 Kolejność faz\nFaza wodna jest zawsze pierwsza na liście faz.\n", encoding="utf-8")
        run(sys.executable, ARCHIVE, "--file", v2, "--title", "Procedura tworzenia receptur", "--lang", "pl",
            "--new-version-of", "SRC-02", "--received", "2026-11-27", cwd=target)
        v2.unlink()
    if args.state in ("p1", "p1-cr", "p1-done", "p2", "p2-new-source", "p3"):
        state = {"p3": "p2", "p2-new-source": "p2"}.get(args.state, args.state)
        (docs / "roadmap.md").write_text(formula_roadmap(state), encoding="utf-8")
        if named == "p1-done-catch-up":
            text = (docs / "roadmap.md").read_text(encoding="utf-8")
            last = next(line for line in text.splitlines() if line.startswith("| US-04 |")) + "\n"
            (docs / "roadmap.md").write_text(text.replace(last, last + CATCH_UP_ITEMS, 1), encoding="utf-8")
    if args.state not in ("p0b-start", "p0b-open", "p0b"):
        (docs / "product.md").write_text(PRODUCT_MD, encoding="utf-8")
    if args.state in ("p2", "p2-new-source", "p3", "p3-contract", "p4"):
        shutil.copytree(HERE / "prototype/web", target / "web", dirs_exist_ok=True)
    git_setup(target)
    if args.state in ("p3", "p3-contract", "p4"):
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=target, capture_output=True, text=True, check=True).stdout.strip()
        run("git", "tag", "-a", "prototype-v1", sha, "-m", "Prototype v1 shown to the product owner on 2026-11-29", cwd=target)
        (docs / "ux/acceptance").mkdir(parents=True)
        (docs / "ux/acceptance/prototype-v1.md").write_text(record(sha), encoding="utf-8")
        (docs / "roadmap.md").write_text(formula_roadmap("p3"), encoding="utf-8")
        commit(target, "docs: #6 record the acceptance of prototype v1")
    if args.state == "p3-contract":  # a valid contract 0.1.0 without the logical model (the P3 gate still fails)
        (target / "contracts").mkdir(exist_ok=True)
        (target / "contracts/openapi.yaml").write_text(FORMULA_CONTRACT, encoding="utf-8")
        commit(target, "feat: #8 add contract 0.1.0")
    if args.state == "p4":  # P3 done: the logical model, its DDL and contract 0.1.0 (af-derive-model), roadmap at P4
        (docs / "data-model.md").write_text(formula_data_model(), encoding="utf-8")
        run(sys.executable, "scripts/data_model_ddl.py", cwd=target)
        run(sys.executable, "scripts/data_model_package.py", cwd=target)
        (target / "contracts").mkdir(exist_ok=True)
        (target / "contracts/openapi.yaml").write_text(FORMULA_CONTRACT, encoding="utf-8")
        (docs / "roadmap.md").write_text(formula_roadmap("p4"), encoding="utf-8")
        commit(target, "feat: #8 derive the data model and contract 0.1.0")
    if named == "p1-done-implemented":  # FR-07 stays proposed in the register (core #354)
        (target / "specs/009-cost-per-kg").mkdir(parents=True)
        (target / "specs/009-cost-per-kg/spec.md").write_text(
            "# Feature Specification: Cost per kilogram\n\n## Sources\n\n| Source | Reference | Used for |\n"
            "|---|---|---|\n| #9 | 2026-12-01 | the item |\n| FR-07 | register | cost per kilogram of a formula |\n",
            encoding="utf-8")
        commit(target, "feat: #9 cost per kilogram of a formula (#10)")
    gh = gh_stub(target, "formula-maker", ["Task", "Bug", "User Story"] if args.state == "p1-done" else None)
    if named == "p1-done-deferred":
        add_deferred_findings(gh)
    if named == "p1-done-catch-up":  # T-06 is done without a merged pull request: the evidence gap
        stub = json.loads((gh / "state.json").read_text(encoding="utf-8"))
        stub["pulls"] = [p for p in stub["pulls"] if not p["headRefName"].endswith("-t-06")]
        (gh / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
    if named == "p1-done-implemented":
        stub = json.loads((gh / "state.json").read_text(encoding="utf-8"))
        stub["issues"].append({"number": 9, "title": "Cost per kilogram of a formula", "body": "FR: FR-07", "state": "CLOSED",
                               "labels": [], "issueType": {"name": "Task"}, "parent": None,
                               "url": f"https://github.com/{stub['repo']}/issues/9"})
        stub["pulls"].append({"number": 10, "title": "feat: #9 cost per kilogram of a formula", "state": "MERGED",
                              "baseRefName": "develop", "headRefName": "feat/9-cost-per-kg",
                              "url": f"https://github.com/{stub['repo']}/pull/10"})
        stub["next"] = max(stub["next"], 11)
        (gh / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
    if named == "p1-open-pr":  # a parallel session's pull request already holds FR-09 (core ADR-0069)
        stub = json.loads((gh / "state.json").read_text(encoding="utf-8"))
        held = register([*FORMULA_FR, PDF_FR], FORMULA_NFR)
        stub["pulls"].append({"number": 20, "title": "docs: #20 record the PDF export requirement", "state": "OPEN",
                              "headRefName": "docs/20-pdf-export", "headRefOid": "a20a20a", "baseRefName": "develop",
                              "files": [{"path": "docs/requirements/requirements.md"}, {"path": "docs/roadmap.md"},
                                        {"path": "docs/adr/ADR-0001-render-the-pdf-export-on-the-server.md"},
                                        {"path": "docs/adr/README.md"}],
                              "contents": {"docs/requirements/requirements.md": held,
                                           "docs/roadmap.md": (docs / "roadmap.md").read_text(encoding="utf-8")
                                           + "| T-03 | Check the PDF layout with the product owner | FR-09 | – | planned | – | – |\n"}})
        (gh / "state.json").write_text(json.dumps(stub, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "target": str(target), "state": named, "gh": str(gh)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
