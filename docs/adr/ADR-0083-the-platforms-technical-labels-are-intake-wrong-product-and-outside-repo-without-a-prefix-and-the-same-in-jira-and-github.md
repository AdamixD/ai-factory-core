---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0079, ADR-0080
---
# ADR-0083 The platform's technical labels are `intake`, `wrong-product` and `outside-repo`, without a prefix and the same in Jira and GitHub

## Context and Problem Statement
ADR-0079 reserves the platform's technical labels `af-intake`, `af-wrong-product` and
`af-outside-repo`, and requires a repository's Jira label to be `af-<name>` (`jira.label`, US-34,
`generator/factory/profile.py`). ADR-0080 and FR-50, FR-52 give an intake issue the GitHub label
`af-intake` (`skills/af-triage/`, `scripts/withdraw.py`, `scripts/factory_status.py`). The intake
gate of US-37 (#435) is the first place where a technical label appears in Jira: on a ticket taken
as intake, on a ticket released as "not this product", and on a ticket that belongs to no
repository. In a shared Jira project a technical label that starts with `af-` reads like one more
product (`af-intake` next to `af-invoices`), and a different name in Jira and in GitHub would make
one concept two words.

How are the platform's technical labels named, in Jira and in GitHub?

## Decision Drivers
- a technical label never looks like a product's label
- one name per concept, in Jira and in GitHub
- no collision with a repository label, by construction
- the label of an intake issue is not confused with the skill `af-intake`

## Considered Options
1. No prefix, the same names in Jira and GitHub: `intake`, `wrong-product`, `outside-repo`
2. A namespace of their own, the same in both: `ai-factory-intake`, `ai-factory-wrong-product`,
   `ai-factory-outside-repo`
3. Keep `af-intake`, `af-wrong-product`, `af-outside-repo` (ADR-0079)

## Decision Outcome
Chosen option: "1", because the names are short, read as what they mean, and can never be a
repository label, since a repository label must start with `af-`.

- **Names.** The technical labels are `intake`, `wrong-product` and `outside-repo`, the same in
  Jira and in GitHub.
- **Jira.** The bot `tracker-sync` adds `intake` to a ticket it takes as an intake and
  `wrong-product` to a ticket it releases as "not this product" (removing the repository label and
  `intake`); the bot that takes the ticket later removes `wrong-product`. A person sets
  `outside-repo` on a ticket in "Ready for AI Intake Review" that belongs to no repository, and no
  bot warns about it.
- **GitHub.** An intake issue carries `intake` (until now `af-intake`, FR-50, FR-52); the label
  `wrong-product` on an intake issue is the "not this product" signal to the bot.
- **Profile.** `jira.label` keeps its rules (prefix `af-`, lower-case kebab-case, no colon); the
  list of reserved names leaves the validation, because no technical label starts with `af-`.
- **Migration.** A product with issues labelled `af-intake` renames the label once
  (`gh label edit af-intake --name intake`); GitHub renames it in place and its issues keep it.
  The change is breaking for the products (ADR-0074).

### Consequences
- Good: in Jira only products start with `af-`; one word per concept in both tools.
- Good: the label `intake` no longer repeats the name of the skill `af-intake`.
- Bad: short words may already be used by other teams on the same Jira site, so a JQL filter on
  `intake` may also return their tickets; the bot never decides by the label alone (the property
  `ai-factory` and the register decide, ADR-0079).
- Bad: a breaking rename for products that already have `af-intake` issues.

### Confirmation
- The bot's contract tests (US-37): the labels the bot writes and reads in Jira and GitHub are the
  names above.
- The profile tests: `jira.label` accepts any valid `af-` name, and no technical label passes its
  rules.
- A grep in the tests of core: no `af-intake` label left in the scripts, skills and template.

## Pros and Cons of the Options

### 1. No prefix, the same names
- Good: short and readable; impossible to confuse with a product.
- Bad: may coincide with labels of other teams on the site.

### 2. A namespace of their own
- Good: unique on the site and clearly the platform's.
- Bad: long; the maintainer preferred plain words.

### 3. Keep `af-`
- Good: no change, no migration.
- Bad: technical labels look like products in Jira; the GitHub label repeats the skill's name.

## More Information
- Refines ADR-0079 (the names of the technical labels, the profile's reservation) and ADR-0080 (the
  label of an intake issue).
- Related: FR-49, FR-50, FR-52 (CR-018), ADR-0074; roadmap E8 (US-37, #435).
- The maintainer's feature grilling of #435, 2026-12-09.
