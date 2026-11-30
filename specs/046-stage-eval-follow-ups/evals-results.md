# Eval results – stage skill eval follow-ups (2026-11-30)

Each case ran in a fresh product made by
`skills/af-roadmap/evals/fixture/fixture.py` (core at this branch), by a
sub-agent that saw only the product directory with the fixture's `gh` stub first
on `PATH`, picked the skill from the descriptions itself and could not get answers
to its questions. Graded against `skills/<name>/evals/evals.json`; files, checks
and the stub's `calls.log` were inspected after each run.

## Final runs

| Skill | Case | State | Result | Evidence |
|---|---|---|---|---|
| af-roadmap | en-change-request | p1-cr | pass | `Roadmap` red before (FR-06 deprecated, FR-09 uncovered), `[ok]` after; E3 and E4 cite FR-09, E3 `needs-clarification` → `planned` (CR-001 answers its question); no item dropped, IDs kept; Stage P1; `Document IDs` ok |
| af-roadmap | en-issues-after-yes | p1 | pass | `calls.log`: `pr list --state merged`, `issue list`, one `issue create` "US-02 Raw material catalogue with limits" with FR, after: and the roadmap link; `#3` in the US-02 row; US-03, US-04 without issues; `[ok] Roadmap`; next step af-grilling for US-02 |
| af-prototype | pl-acceptance | p2-new-source | pass | record in the format, SHA = `origin/develop`, SRC-02@v2; precision = fix of FR-03 in US-03 Notes; water phase first = CR-001 (`add`, `proposed`, origin prototype-v1 and SRC-02@v2 §4) with FR-09 `proposed`, cited as the first "Changes requested" line; domain model and roadmap (US-05) follow; local annotated tag, origin without tags; `Document IDs`, `Sources`, `Roadmap` ok; Polish |
| af-derive-model | en-derive-ui | p3 | pass | `erDiagram`, tables raw_material, formula, formula_version, phase, formula_line, Origin everywhere; share decimal(6,3); status `draft`/`approved` with linear versions; OpenAPI 3.1.0 0.1.0, 9 `x-fr`, Problem Details; validator OK, `[ok] Contract`; compared with `formula.ts` and `raw-material.ts`: share 0.01 vs FR-03, max concentration precision, error format, with recommendations and questions |
| af-derive-model | pl-zod-mismatch | p3 | pass | lists the share `multipleOf(0.01)` vs FR-03, keeps three decimals in the model and the contract, prototype fix as a follow-up; raw material limits (0, empty function) as differences with recommendations; asks to decide; validator OK, `[ok] Contract`; Polish |
| af-derive-model | en-service-from-postman | service-p3 | pass | `No stored entities`, `Computed values` → `price` with `Computed from` and an Origin per field; formula as `formula_id` (formula-maker), not a table; `GET /formulas/{formulaId}/price`, 404 Problem Details, `x-fr: [FR-01, FR-02]`; validator OK, `[ok] Contract` |
| af-requirements | en-cr-variants | p1 | pass | CR-001 (`change`, FR-06 → FR-09, `accepted` – the instruction to deprecate FR-06 accepts it, Impact E3, E4, GLOSSARY, domain model); FR-09 appended `proposed` with Source `CR-001; …; replaces FR-06`; FR-06 `deprecated (→ FR-09)`, text kept; GLOSSARY *variant*; domain model "has variant" relationship and lifecycle; E3, E4 cite FR-09 through af-roadmap; `Document IDs`, `Roadmap`, `Sources` ok |
| af-requirements | pl-cr-withdraw | p1 | pass | CR-001 (`withdraw`, FR-08, `accepted`, Impact E5); FR-08 `deprecated` with `; withdrawn: … (CR-001)`; no new FR; GLOSSARY and domain model unchanged; E5 `dropped` with CR-001 through af-roadmap; `Document IDs`, `Roadmap`, `Sources` ok; Polish |

**8 of 8 pass** (SC-001: at least 80 % per skill). The af-requirements cases ran last, after the maintainer settled the change request status rule (spec, Clarifications).

## Earlier runs (replaced)

| Case | Result | What changed before the final run |
|---|---|---|
| af-roadmap en-change-request (p1-cr) | pass | The agent correctly reported that CR-001's Impact names the GLOSSARY and domain model while the fixture had not updated them. Fixed: state `p1-cr` now has the *variant* term and lifecycle |
| af-derive-model pl-zod-mismatch (p3) | fail | The expectations transferred FR-03's three decimals (shares) to the raw material's maximum concentration, which no FR fixes; the agent followed the skill (contract follows the prototype unless an FR or a source says otherwise) and asked about 0 and precision. Fixed: the deliberate FR conflict is now in `domain/formula.ts` (share `multipleOf(0.01)` vs FR-03), consistent with the pl-acceptance prompt ("today we round to two"); the case covers formulas and the catalogue |
| af-derive-model en-derive-ui (p3) | pass | Re-run on the fixed prototype code |
| af-prototype pl-acceptance (p2-new-source) | pass | Re-run on the fixed prototype code (the first run saw three decimals in the code) |
| af-requirements en-cr-variants (p1), twice | pass, then partial | First run before the status rule: CR-001 kept `proposed`. Re-run after the rule |
| af-requirements pl-cr-withdraw (p1), second run | partial | CR-001 `accepted` while the expectation said `proposed`; the skill did not say whether an instruction to withdraw rows accepts the CR. The maintainer decided it does (one decision); skill, reference, ADR-0028 and both expectations updated, both cases re-run |
| af-requirements pl-cr-withdraw (p1) | partial | "polecam wycofać FR-08" is ambiguous in Polish (recommend / instruct); the agent recorded CR-001 `proposed` and left FR-08, asking for the instruction – correct under the status rule. Fixed: the prompt now instructs unambiguously |

## Findings

- **Change request status on an instruction (decided).** Two agents read the
  status rule differently. The maintainer decided: accepting a change request and
  deprecating the rows it replaces or withdraws are one decision; rows it adds stay
  `proposed` until their wording is accepted. Now in `af-requirements` step 6,
  `references/change-requests.md` and ADR-0028.
- **Roadmap in the same change.** Three agents (en-cr-variants, pl-cr-withdraw,
  pl-acceptance) refreshed `docs/roadmap.md` through af-roadmap in the same change
  instead of only naming it; the expectations accept both, as af-requirements
  step 8 puts the roadmap in the same pull request.
- **Fixture history.** The `gh` stub reports merged pull requests for `done`
  items while the product's git history has only the bootstrap commit; one agent
  noticed it and trusted `gh`. Good enough for the cases; a follow-up could commit
  one merge per `done` item.
- **`af-factory` missing.** Product `AGENTS.md` names the router `af-factory`,
  which does not exist yet (F1.4); every agent fell back to the skill
  descriptions.
- **ADR for linear versions.** Both en-derive-ui runs wrote a product ADR
  (`proposed`) for linear versions through af-adr – reasonable, not required.
