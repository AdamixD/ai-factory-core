# Research: Migrate accepted design-vault ADRs

Source: design vault `AI-Factory/02 ADR/` (Polish, local), read 2026-11-29;
frontmatter fields `status`, `zakres` (scope), `data-decyzji` (decision date).

## R1 Inventory

| Vault ID | Scope | Status | Decision date | In scope |
|---|---|---|---|---|
| 0001 | vault | accepted | 2026-11-28 | no (vault only) |
| 0002 | all | accepted | 2026-11-28 | yes |
| 0003 | all | proposed | – | no |
| 0004 | core | superseded by 0022 | – | no |
| 0005 | all | accepted | 2026-11-28 | yes |
| 0006 | all | accepted | 2026-11-28 | yes |
| 0007 | all | superseded by 0020 | – | no |
| 0008 | core | accepted | 2026-11-28 | yes |
| 0009 | core | superseded by 0019 | – | no |
| 0010 | core | proposed | – | no |
| 0011 | all | proposed | – | no |
| 0012 | all | accepted | 2026-11-28 | yes |
| 0013 | all | accepted | 2026-11-28 | yes |
| 0014 | all | accepted | 2026-11-28 | yes |
| 0015 | product | accepted | 2026-11-28 | no (product) |
| 0016 | all | accepted | 2026-11-28 | yes |
| 0017 | all | accepted | 2026-11-28 | yes |
| 0018 | core | accepted | 2026-11-28 | yes |
| 0019 | core | accepted | 2026-11-28 | yes |
| 0020 | product | accepted | 2026-11-28 | no (product) |
| 0021 | all | accepted | 2026-11-29 | already ADR-0002 |
| 0022 | all | accepted | 2026-11-29 | yes |
| 0023 | core | accepted | 2026-11-29 | yes (accepted during this work, vault commit 615669f) |

## R2 Numbering

- Decision: next free repository number (ADR-0005 on `develop` 854702a), in vault
  order: 0002→0005, 0005→0006, 0006→0007, 0008→0008, 0012→0009, 0013→0010,
  0014→0011, 0016→0012, 0017→0013, 0018→0014, 0019→0015, 0022→0016, 0023→0017.
- Rationale: ADR-0001 already fixed the rule (next free number, vault ID in "More
  Information"); vault order keeps related decisions close.
- Alternatives considered: keep vault numbers (collides with ADR-0002 to ADR-0004);
  priority order with vault:ADR-0022 first (no benefit once all land in one pull
  request).

## R3 Form

- Decision: adapt, not translate literally. Context is self-contained; decision
  details go into a table where the vault had a callout or a long option title;
  option titles are short and repeated in "Pros and Cons"; vault callouts ("accepted
  by the user on …") become one provenance line in "More Information"; research
  notes are described, not linked.
- Rationale: matches ADR-0002 to ADR-0004 and the maintainer's instruction ("adapt
  the form").
- Alternatives considered: literal translation (keeps vault-only links and Polish
  structure); summary only (that is ADR-0001).

## R4 Status

- Decision: `accepted`, `date` = vault `created`, `decision-date` = vault
  `data-decyzji`, `deciders` = Adam Dąbkowski.
- Rationale: maintainer's decision in the session; the precedent is ADR-0002
  (vault:ADR-0021).
- Alternatives considered: `proposed` until re-accepted (rejected, see plan,
  Complexity Tracking).

## R5 Relations to existing repository ADRs

- ADR-0001 to ADR-0004 are not edited. Where a later decision refines a migrated
  one, the migrated ADR names it:
  - ADR-0006 (vault 0005): branch protection replaced by ADR-0002;
    `branch_template` not used, ADR-0004.
  - ADR-0010 (vault 0013): refined by ADR-0016 ("Enforcement").
  - ADR-0008 (vault 0008): refined by ADR-0016 (generator targets).
  - ADR-0016 (vault 0022): refined by ADR-0017; supersedes vault:ADR-0004, which
    was never adopted here, so `supersedes:` stays empty and the fact is in prose.
- The ADR index gets a vault → repository table so readers of ADR-0001 find the
  full records.

## R6 Content decisions to review

- ADR-0015 (vault 0019): the vault says "the rest of the set as in ADR-0009"
  (superseded); the still-valid part of vault:ADR-0009 (Emil Kowalski's skills,
  shadcn MCP, web-design-guidelines, accessibility-engineering, axe-core, Motion AI
  Kit, optional Figma / Mobbin MCP; rejected transitions.dev, taste-skill, zivtech
  a11y) is stated in the table.
- ADR-0015: the vault cites bare issue numbers; attributed from context as
  `impeccable#1638`, `impeccable#1703`, `impeccable#1452`, `ui-ux-pro-max#613`,
  `ui-ux-pro-max#614`.
- Spec Kit issue numbers (#4200, #4270, #4164) are written as `spec-kit#NNNN`.
- Consequences marked "Bad: –" in the vault are filled from the vault's own
  "Pros and Cons" minus (ADR-0009, ADR-0012, ADR-0013) instead of being left empty.
- Product-scoped vault:ADR-0015 and vault:ADR-0020 stay in ADR-0001; the index says
  they move to product repositories.

## R7 References in `docs/`

`grep -rn vault docs/` outside `docs/adr/`: `runbooks/self-install-recovery.md`
(vault:ADR-0018 → ADR-0014), `requirements/requirements.md` (rules line "ADR-0006
in the decision baseline" → ADR-0007; NFR-01 source vault:ADR-0002 → ADR-0005;
NFR-02 source vault:ADR-0006 → ADR-0007). The FR rows' source "vault hub
2026-11-28" refers to the product hub note, not an ADR, and stays.
