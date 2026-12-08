# Implementation Plan: ADR and FR checks

**Branch**: `feat/354-adr-fr-checks` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

D-6, D-7 and the D-8 rule of #203 Part 4, decided at the feature grilling (D1–D3, D6):
an optional ADR frontmatter field `refines`, filled in the 23 ADRs whose body says they refine
another; `check_doc_ids.py` derives the "Refined by" column of `docs/adr/README.md` and checks
it, the supersede symmetry, the requirement statuses and deprecation targets, and the IDs in
each spec's `## Sources` table; `af-adr` writes the field and the column; `af-requirements`
allows `implemented` at acceptance when the implementation is already on `develop`.

## Technical Context

**Language**: Python 3 standard library (the check and its tests); Markdown (skills, docs, ADRs).
**Dependencies**: none new; no network.
**Testing**: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`
(`test_check_doc_ids.py`); one eval each of `af-adr` and `af-requirements` in a fresh product
(`skills/af-roadmap/evals/fixture/fixture.py`).
**Constraints**: `check_doc_ids.py` is managed in products (`stacks/common/stack.yaml`), so it
must pass on a product's data that does not contradict itself: a three-column ADR index, specs
without `## Sources`, spec-local `FR-001` and `core ADR-…` citations. Standard library only.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; grilling decisions D1–D3, D6 in the spec |
| II. `docs/` is the living state | Pass – `docs/adr/README.md` and the register rules in this pull request |
| VII. Decisions are recorded | Pass – the grilling's decisions in Clarifications; no new ADR (the field extends ADR-0007's format, decided by the maintainer as D1) |
| VIII. English | Pass |

## Design decisions

1. **Frontmatter parsing** (`check_doc_ids.py`): one `frontmatter(text)` returns the
   `key: value` pairs between the first two `---` lines; `ids(value)` splits a field on commas
   and whitespace and keeps `ADR-\d{4}` tokens (a non-ID token is an error: "bad value"). `refines`,
   `supersedes` and `superseded-by` use it; a missing field is empty.
2. **Refines** (FR-003–FR-005): each `refines` ID must exist and differ from the ADR itself.
   Expected cell of ADR X = the ADRs whose `refines` contains X, ascending, joined by `, `;
   `–` when none. The index row regex takes the header's columns: `INDEX_ROW` matches 3 or 4
   cells; the header line `| ADR | Title | Status | Refined by |` switches the 4-column check.
   Without the column and with any `refines` value → one error "docs/adr/README.md has no
   'Refined by' column, but ADR-… refine others". A cell differing from the expected →
   "index 'Refined by' for ADR-X is '…', expected '…'". Hyphen `-` is accepted for `–`.
3. **Supersede rules** (FR-006): for each ADR A, each B in `superseded-by` must exist and list A
   in `supersedes`; `status: superseded` needs a non-empty `superseded-by`; for each accepted B
   and each A in B's `supersedes`, A must exist, have status `superseded` and list B in
   `superseded-by`. A `proposed` B only needs A to exist (af-adr changes A on acceptance).
4. **Requirement statuses** (FR-007, FR-008): the register row's last cell must match
   `proposed|accepted|implemented|verified|deprecated|deprecated \(→ (?:FR|NFR)-\d{2,}\)`; the
   target must be a row of the register. `check_requirements` gets these with the existing
   duplicate check.
5. **Sources IDs** (FR-009): a new `check_specs(root)` reads `specs/*/spec.md`; the Sources table
   is the lines starting with `|` between `## Sources` and the next `## ` heading. In every cell,
   `(?<![\w:/-])(FR|NFR|ADR|CR)-\d+` tokens are checked, except FR/NFR IDs with a leading zero
   and three or more digits (spec-local) and tokens preceded by `core ` or `vault:`. Known IDs:
   the register, `changes.md` rows and ADR numbers. Error: `specs/<dir>/spec.md:<line> cites
   <ID> in Sources, which does not exist`. No `specs/` (a fresh product) passes. Printed as its
   own section `[ok] specs`.
6. **Data** (FR-002): add `refines:` after `superseded-by:` in the 23 ADRs (list in
   [research.md](research.md)); add the "Refined by" column to every row of
   `docs/adr/README.md` (values from the check's expectation); the ADR template
   (`skills/af-adr/assets/adr-template.md`) gets `refines:`. The other ADRs get no line (the
   field is optional) to keep the diff to the 23 decisions that refine.
7. **Skills** (FR-010, FR-011): `af-adr` "New ADR" – a step "Refines": set `refines` when the new
   ADR refines (narrows or extends without replacing) an older one, and add it to the target's
   "Refined by" cell; add the column (cells `–`) when the index lacks it; the index row gets
   `–` in a four-column index; verify names the new checks. `af-requirements` step 6 – the
   `implemented` bullet gains the acceptance case: on the maintainer's instruction to accept a
   row whose implementation is already on `develop`, set `implemented` in the same pull request
   and cite the evidence (spec directory, pull request) in the description or the row's source.
   One eval for `af-adr`; two for `af-requirements` (the evidence on `develop` and without it), the first on a
   new fixture state `p1-done-implemented` of `skills/af-roadmap/evals/fixture/fixture.py`. `factory sync`
   regenerates `.claude/skills/`.
8. **Docs** (FR-012): `docs/adr/README.md` frontmatter and CI bullets; the register's rules
   (status flow, CI bullet) in `docs/requirements/requirements.md`; the module docstring of the
   check. Product templates (`stacks/common/template/docs/…`) are not changed: they reach a
   product once, and af-adr adds the column when a product first needs it (spec clarify).
9. **Roadmap**: T-24's row narrowed to this scope with issue #354; T-37 appended after T-24
   (`planned`, register statuses, FR-03 / FR-10 change requests, core `docs/product.md`).

## Project Structure

```text
scripts/ci/check_doc_ids.py                 # rules 1–5
scripts/tests/test_check_doc_ids.py         # one case per rule, repository passes
docs/adr/ADR-00{16,17,19,20,21,27,29,30,31,34,38,39,40,41,42,43,44,56,57,58,64,65,71}-*.md  # refines
docs/adr/README.md                          # column, rules
docs/requirements/requirements.md           # rules header only
docs/roadmap.md                             # T-24, T-37 rows
skills/af-adr/SKILL.md, assets/adr-template.md, evals/evals.json
skills/af-requirements/SKILL.md, evals/evals.json
skills/af-roadmap/evals/fixture/fixture.py   # state p1-done-implemented
.claude/skills/af-adr/**, .claude/skills/af-requirements/** (generated)
```

## Sequencing

Spec, plan and tasks first on the current `develop`; before editing `docs/adr/**`,
`docs/roadmap.md` or the register, rebase onto a `develop` that contains #353 (T-36: ADR-0071
accepted, FR-43 accepted, FR-30 deprecated).
