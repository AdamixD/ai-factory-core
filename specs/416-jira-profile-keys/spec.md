# Feature Specification: Profile keys for the external tracker (#416)

**Feature Branch**: `feat/416-jira-profile-keys`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User Story #416, roadmap item US-34 of epic E8 (#414): a repository opts into the
external tracker overlay with keys in `.factory/factory.yaml` – `external-tracker: none | jira`
(default `none`) and the block `jira:` with `site`, `project` and `label` – validated wherever the
profile is read (FR-49, ADR-0078, ADR-0079). The later items of E8 (the bot `tracker-sync`, US-35
onwards) read one validated source of this configuration.

## Clarifications

### Session 2026-12-09 (feature grilling, `af-grilling`; the maintainer accepted every recommendation)

- Q: A `jira:` block while `external-tracker` is `none` or absent, an unknown key inside `jira:`,
  an unknown `external-tracker` value? → A: each is an error whose message names the key; no
  configuration is silently ignored.
- Q: The label's shape beyond ADR-0079 (lower-case letters, digits and hyphens, prefix `af-`, no
  colon, not a technical label)? → A: strict kebab-case – `af-` followed by one or more groups of
  lower-case letters and digits joined by single hyphens (no `af-` alone, no double or trailing
  hyphen) – and at most 255 characters, Jira's own limit for a label.
- Q: The form of `jira.site`? → A: exactly `https://<name>.atlassian.net`: a lower-case name, no
  path, no port, no trailing slash. Only Jira Cloud (ADR-0078 pins the Jira Cloud REST API; the
  trial runs on a Jira Free site).
- Q: The form of `jira.project`? → A: Jira Cloud's project key rule: an upper-case letter followed
  by 1–9 upper-case letters, digits or underscores (2–10 characters). That the project exists is
  checked by the bot's `bootstrap` (US-35), not here.
- Q: What does the product template's profile contain? → A: an explicit
  `external-tracker: none` line with a comment naming the values and ADR-0078, and a commented
  example of the `jira:` block.
- Q: Where does the validation live? → A: only in the generator's profile loader, which `factory
  init`, product sync, core's CI `Generated files` and a product's CI `Core sync` (on every pull
  request) run. How the standard-library bot reads the keys is decided by US-35.
- Q: Which profile kinds may set the keys? → A: both `kind: product` and `kind: core`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A repository turns the Jira overlay on with a valid profile (Priority: P1)

A product team that plans in Jira sets `external-tracker: jira` and fills `jira.site`,
`jira.project` and `jira.label` in `.factory/factory.yaml`. The factory accepts the profile and
keeps the values available to the later parts of the overlay.

**Why this priority**: without one validated configuration no later item of E8 (the bot, the
intake gate, the agent side) can start.

**Independent Test**: load a profile with `external-tracker: jira` and a valid `jira:` block; the
load reports no error and returns the three values.

**Acceptance Scenarios**:

1. **Given** a profile with `external-tracker: jira`, `site: https://example.atlassian.net`,
   `project: INV` and `label: af-invoices`, **When** the profile is loaded, **Then** there is no
   error and the tracker is `jira` with those three values.
2. **Given** the same profile in a repository of `kind: core`, **When** it is loaded, **Then**
   there is no error either.
3. **Given** a profile without `external-tracker` and without `jira:`, **When** it is loaded,
   **Then** there is no error and the tracker is `none`.
4. **Given** a profile with `external-tracker: none` and no `jira:`, **When** it is loaded,
   **Then** there is no error and the tracker is `none`.

---

### User Story 2 - A wrong tracker configuration fails with a message naming the key (Priority: P1)

A maintainer mistypes the label, the site or the project key, or leaves the block half filled. The
factory refuses the profile – in `factory init`, in product sync and in the CI check that runs
sync's `--check` on every pull request – and the message names the key that is wrong and why.

**Why this priority**: a wrong label would make the bot take another repository's tickets or none
(ADR-0079); catching it in the profile keeps Jira out of the loop and costs nothing at run time.

**Independent Test**: load each invalid profile below; each load reports exactly one error that
names the offending key.

**Acceptance Scenarios**:

1. **Given** `external-tracker: jira` without a `jira:` block, **When** the profile is loaded,
   **Then** an error names `jira` as required.
2. **Given** `external-tracker: jira` and a `jira:` block missing `site`, `project` or `label`,
   **When** it is loaded, **Then** an error names the missing key (`jira.site`, `jira.project` or
   `jira.label`).
3. **Given** a label `invoices` (no `af-`), `af-Invoices` (upper case), `af:invoices` or
   `af-inv:oices` (colon), `af-` (nothing after the prefix), `af--invoices` or `af-invoices-`
   (double or trailing hyphen), or a label longer than 255 characters, **When** it is loaded,
   **Then** an error names `jira.label` and the rule it breaks.
4. **Given** the label `af-intake`, `af-wrong-product` or `af-outside-repo`, **When** it is loaded,
   **Then** an error names `jira.label` as one of the platform's technical labels.
5. **Given** a site `http://example.atlassian.net`, `https://example.atlassian.net/`,
   `https://example.atlassian.net/jira`, `https://Example.atlassian.net` or
   `https://jira.example.com`, **When** it is loaded, **Then** an error names `jira.site` and the
   expected form.
6. **Given** a project `inv`, `I`, `1NV`, `INV-1` or `ABCDEFGHIJK` (11 characters), **When** it is
   loaded, **Then** an error names `jira.project` and the key rule.
7. **Given** `external-tracker: github` (or any value other than `none` and `jira`), **When** it is
   loaded, **Then** an error names `external-tracker` and its allowed values.
8. **Given** `external-tracker: none` or no `external-tracker`, and a `jira:` block, **When** it is
   loaded, **Then** an error names `jira` as allowed only with `external-tracker: jira`.
9. **Given** `external-tracker: jira` and a `jira:` block with an extra key (for example `token`),
   **When** it is loaded, **Then** an error names the unknown key `jira.token`.
10. **Given** a `jira:` value that is not a mapping, or a key whose value is not a string, **When**
    it is loaded, **Then** an error names the key and the expected type.

---

### User Story 3 - A new product shows where the overlay is turned on (Priority: P2)

A product made by `factory init` has the line `external-tracker: none` in its profile with a comment
naming the allowed values and ADR-0078, and a commented example of the `jira:` block, so the team
sees where to switch the overlay on. The generated profile passes validation unchanged.

**Why this priority**: discoverability; the overlay works without it, so it follows the validation.

**Independent Test**: run `factory init` for a smoke product and load its profile: it contains the
line and the commented example, and validates without an error.

**Acceptance Scenarios**:

1. **Given** a new product from `factory init`, **When** its `.factory/factory.yaml` is read,
   **Then** it has `external-tracker: none` and a commented `jira:` example with `site`, `project`
   and `label`.
2. **Given** that profile, **When** the example lines are uncommented with valid values and the
   tracker is set to `jira`, **Then** it validates without an error.

---

### Edge Cases

- A `jira:` key present with an empty value (`jira:` alone, which YAML reads as null) counts as a
  block that is not a mapping: with `external-tracker: jira` it is an error naming `jira`; with
  `none` or no tracker it is still an error, because the key is present.
- `external-tracker:` with an empty value (YAML null) is not `none` and not `jira`, so it fails as
  an unknown value (FR-001); only an absent key means `none`.
- A value written with quotes (`label: "af-invoices"`) is the same string and passes.
- A numeric-looking project key such as `123` (YAML reads it as a number) fails as not a string.
- Several errors in one block are all reported in one run, each naming its key.
- The label is checked as written: no case folding and no trimming, so `af-invoices ` (trailing
  space inside quotes) fails.
- Whether the label is unique in the Jira project is not checked here: the bot checks it at every
  run (ADR-0079).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The profile MUST accept an optional key `external-tracker` with the value `none` or
  `jira`; an absent key MUST mean `none`; any other value MUST be an error naming
  `external-tracker` and the allowed values.
- **FR-002**: WHEN `external-tracker` is `jira`, the profile MUST have a `jira:` mapping with the
  keys `site`, `project` and `label`, each a string; a missing block, a block that is not a mapping,
  a missing key or a value that is not a string MUST each be an error naming the key.
- **FR-003**: WHEN `external-tracker` is `none` or absent, a `jira:` key MUST be an error naming
  `jira` and stating that it is allowed only with `external-tracker: jira`.
- **FR-004**: A key inside `jira:` other than `site`, `project` and `label` MUST be an error naming
  it as `jira.<key>`.
- **FR-005**: `jira.label` MUST be `af-` followed by one or more groups of lower-case letters and
  digits joined by single hyphens, at most 255 characters, and MUST NOT be `af-intake`,
  `af-wrong-product` or `af-outside-repo`; each violation MUST be an error naming `jira.label` and
  the rule it breaks (the rule covers ADR-0079's no-colon rule).
- **FR-006**: `jira.site` MUST be exactly `https://<name>.atlassian.net`, where `<name>` is
  lower-case letters, digits and hyphens, starting and ending with a letter or digit, with no path,
  port, query or trailing slash; a violation MUST be an error naming `jira.site` and the expected
  form.
- **FR-007**: `jira.project` MUST be an upper-case letter followed by 1–9 upper-case letters,
  digits or underscores; a violation MUST be an error naming `jira.project` and the rule.
- **FR-008**: The rules of FR-001 to FR-007 MUST apply to profiles of `kind: product` and of
  `kind: core` alike.
- **FR-009**: The validation MUST run wherever the generator loads the profile – `factory init`,
  `factory sync` and its `--check`, product sync and `factory_stack.py add` – and an error MUST
  stop the run as other profile errors do.
- **FR-010**: The loaded profile MUST expose the tracker (`none` or `jira`) and, for `jira`, the
  site, project and label, for the later parts of the overlay.
- **FR-011**: The product template's `.factory/factory.yaml` MUST contain the line
  `external-tracker: none` with a comment naming `none | jira` and ADR-0078, and a commented
  example of the `jira:` block with `site`, `project` and `label`; a new product's profile MUST
  validate without an error.
- **FR-012**: Nothing in this feature MUST call Jira or any network service (ADR-0078).
- **FR-013**: `docs/tech.md` MUST describe the keys, their rules and where they are validated,
  citing FR-49, ADR-0078 and ADR-0079.

### Key Entities

- **External tracker setting**: the repository's choice, `none` (default) or `jira`.
- **Jira block**: `site` (the Jira Cloud address), `project` (the project key) and `label` (the
  repository's exact Jira label, unique in the project by the bot's run-time check).
- **Technical labels**: `af-intake`, `af-wrong-product` and `af-outside-repo`, reserved by the
  platform (ADR-0079).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every invalid case of User Story 2 (at least 25 distinct inputs) fails with a message
  that names the offending key, and every valid case of User Story 1 passes – all covered by
  automated tests.
- **SC-002**: A profile without the new keys behaves exactly as before: the existing generator
  tests pass unchanged and core's own profile validates.
- **SC-003**: A product made by `factory init` passes the template smoke with the new template
  profile.
- **SC-004**: No code added by this feature opens a network connection.

## Assumptions

- The repository's profile is the only place of the configuration; the token (`JIRA_TOKEN`,
  `JIRA_READ_TOKEN`) is never in the profile (ADR-0078, GR-SEC-001), so no secret key is accepted
  there – a `jira.token` key fails as unknown (FR-004).
- Product sync never rewrites `.factory/factory.yaml` (it comes from the template once, at init),
  so existing products get the keys only when their maintainers add them; nothing migrates.
- The change is not breaking for products: a profile without the keys keeps working (ADR-0074).
- Jira Cloud's site and key rules are stable; a Jira Data Center site is out of scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #416 | User Story, 2026-12-09 | scope, acceptance |
| US-34 | `docs/roadmap.md`, epic E8 (#414) | the roadmap item |
| FR-49 | `docs/requirements/requirements.md`, accepted | the keys required with `external-tracker: jira`; no Jira call while `none` |
| ADR-0078 | accepted 2026-12-09, "Profile" | the keys, the default `none`, Jira Cloud |
| ADR-0079 | accepted 2026-12-09, "Repository label" | the label rules and the technical labels |
| ADR-0074 | accepted | the breaking-change self-assessment |
| Feature grilling | maintainer, 2026-12-09 (Clarifications) | the strict label shape and its 255-character limit, the site and project key forms, the template lines, where validation lives |
