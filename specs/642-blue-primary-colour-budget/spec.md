# Feature Specification: Blue primary and exception-only status tints in the organisation tokens (#642)

**Feature Branch**: `feat/642-blue-primary-colour-budget`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #642 (roadmap T-99, epic E9 #534): the organisation tokens and the catalogue get one blue primary
(`#1447e6` = `oklch(0.488 0.243 264.376)`, the same value in light and dark mode, with a white foreground) and a
"colour budget": a tinted background only for exceptions (destructive, warning), a dot for what is happening and for
settled states, the primary blue only where the user is (primary button, logo, selected control), grey issue-type
icons, and links in the text colour. The maintainer decided these on 2026-12-11 in the coordinator's dashboard
visual review; a richer variant was rejected as over-coloured.

## Clarifications

### Session 2026-12-11 (the maintainer, in this session; the rest is settled in #642)

- Q: Is the change breaking for products (ADR-0074)? → A: Yes. After the sync a product's own visual baselines no
  longer match (the primary button, the logo, the tinted exceptions), so its CI fails until it takes new baselines:
  point 4 of ADR-0074's definition. The pull request title carries `!` and the description says what a product
  does at its sync.
- Q: How does a status badge get the exception tint? → A: From its tone, automatically: `destructive` and `warning`
  always draw the tint; `info`, `success` and `neutral` stay a dot in an outline badge. The badge's interface does
  not change, so products follow the colour budget at their sync without a code change.
- Q: Which tone has the status `rejected` on the dashboard? → A: Neutral: a settled state with nothing to do. The
  tint of a freshly rejected change request needs its date and stays with the registers of T-100 (#643).
- Q (review round 1, R1-6): Does the selected segment of a toggle group take the primary fill? → A: No: it stays
  grey as today (the maintainer compared both in light and dark mode); the blue fills only the primary button, the
  selected checkbox, radio and switch, the default badge (the current stage) and the logo.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Exceptions stand out, everything else stays calm (Priority: P1)

A person reading any AI Factory application – the core dashboard first – sees at a glance what needs attention: a
blocked item, a failing check, a decision that waits. Only those states carry a tinted background. What is moving
(in progress, ready, running, open) shows a blue dot, what is settled (done, merged, accepted, pass, pass with
remarks) a green dot, and what is merely planned or a draft a grey dot.

**Why this priority**: today amber marks half of the roadmap ("planned", "draft") and a blocker has the same weight
as data, so people learn to ignore the colour. The review rated both P1.

**Independent Test**: render a status badge in each tone in light and dark mode: only `destructive` and `warning`
have a tinted background, every badge shows its label, and the dashboard's tone of each listed status follows the
state map below.

**Acceptance Scenarios**:

1. **Given** a status with the tone `destructive` or `warning`, **When** it is shown, **Then** it has a tinted
   background with a border in its tone, a dot in its tone and its label in the text colour.
2. **Given** a status with the tone `info`, `success` or `neutral`, **When** it is shown, **Then** it is an outline
   badge with a dot in its tone and its label, as today.
3. **Given** the dashboard's statuses, **When** their tone is chosen, **Then** `planned`, `draft`, `pending`,
   `rejected`, `superseded`, `deprecated`, `dropped`, `deferred` and an unknown or missing status are neutral;
   `proposed` and `needs-clarification` are warning ("awaits decision", "needs clarification"); `ready`,
   `in-progress`, `in-review`, `running` and `open` are info; `accepted`, `implemented`, `verified`, `done`,
   `merged`, `success`, `pass` and `pass with remarks` are success; `blocked`, `failure`, `failing` and `conflict`
   are destructive.
4. **Given** the dashboard's graph, **When** its legend explains the status borders, **Then** the warning and
   neutral entries say what those tones now mean.

---

### User Story 2 - One blue marks where the user is, in both modes (Priority: P1)

A person sees one interaction colour, the same in light and dark mode: the primary button, the selected checkbox,
radio or switch, the default badge and the logo in the sidebar are blue with white text. Links and text never
take the blue; they stay in the text colour. In light mode the focus ring is the same blue; in dark mode, where the
blue is too dark to be read on the dark surface, the focus ring stays grey. The sidebar navigation looks exactly as
today.

**Why this priority**: the logo is near-black in light mode and blue in dark mode today, the only hue of the
application and in one mode only; the maintainer chose this blue as the organisation's primary.

**Independent Test**: compute the contrast of the token pairs in both modes and look at the catalogue showcase and
the dashboard in both modes: the primary pairs pass, no text or link is blue, the dark focus ring is grey.

**Acceptance Scenarios**:

1. **Given** light or dark mode, **When** a primary button, a selected checkbox, radio or switch, a default badge or
   the sidebar logo is drawn, **Then** its fill is `#1447e6` and its content white, with at least 4.5:1 contrast.
2. **Given** a link-styled button or badge, or a link inside an empty state or a field description, **When** it is
   drawn or hovered, **Then** its text is in the text colour, never in the primary colour.
3. **Given** light mode, **When** a control has keyboard focus, **Then** the focus ring is the primary blue with at
   least 3:1 against the background and the card; **Given** dark mode, **Then** it stays today's grey with at least
   3:1.
4. **Given** the sidebar, **When** an item is active or focused, **Then** it looks as before this change.
5. **Given** the dashboard, **When** a text link, the source link of a panel or the current step of a branch is
   drawn in dark mode, **Then** it is in the text colour, not the primary blue.

---

### User Story 3 - Grey type icons and priority badges ready for the dashboard items that follow (Priority: P2)

The dashboard items after this one (T-95, T-96, US-55, US-56, T-100) need an issue-type marker and a priority
badge that follow the colour budget. The catalogue offers both: a grey icon per issue type (Epic, User Story, Task,
Bug), whose shape and accessible name tell the type, and a priority badge where P0 and P1 carry the destructive tint
without a dot and P2 and P3 stay outline.

**Why this priority**: it unblocks the next items; no page shows them in this change.

**Independent Test**: render each type icon and each priority in the showcase and in unit tests: the icons are
grey and named, P0 and P1 are tinted without a dot, P2 and P3 are outline.

**Acceptance Scenarios**:

1. **Given** each issue type, **When** its icon is drawn, **Then** it is a distinct icon from the organisation's
   icon set in the muted text colour, with the accessible name the caller gives.
2. **Given** the priorities P0 and P1, **When** they are drawn, **Then** they have the destructive tint, no dot and
   the priority as their label; **Given** P2 and P3, **Then** they are outline badges with the priority as label.
3. **Given** the catalogue showcase, **When** it is opened in light and dark mode, **Then** it shows every tone of
   the status badge, every priority and every type icon, and passes the accessibility scan.

---

### User Story 4 - A product knows what the sync changes and what it does (Priority: P2)

A product's maintainer who syncs the core release with this change reads in the release notes that it is
breaking, why (the visual baselines change), and what to do (take new baselines from CI). The decision is recorded
as an ADR that refines ADR-0032, and the design document describes the blue primary and the colour budget.

**Why this priority**: the maintainer decided the change is breaking; without the note a product's red CI after the
sync has no explanation.

**Independent Test**: read the pull request description, the ADR and `design/DESIGN.md`.

**Acceptance Scenarios**:

1. **Given** the pull request, **When** its title and description are read, **Then** the title carries `!` and the
   description says that a product takes new visual baselines after its sync (`docs/runbooks/visual-baselines.md`).
2. **Given** the ADR index, **When** it is read, **Then** a proposed ADR records the blue primary in both modes, the
   grey dark focus ring and the colour budget, and says that a brandbook may later replace the value in `design/`.

### Edge Cases

- The blue is 2.90:1 on the dark background and 2.63:1 on the dark card: in dark mode it is never text, a thin line,
  a dot or the focus ring; it appears only as a fill with white content.
- A product used `variant="link"` of the button or badge and got the near-black or light-grey primary as text: after
  the change it gets the text colour, which keeps the same look in light mode and the same contrast in dark mode.
- A product used a status badge with the `warning` tone for a state that is not an exception: it now draws the tint;
  the colour budget says warning is only for exceptions, so the product's tone choice is the thing to change.
- The dot inside a tinted badge must still reach 3:1 against the tint, as a non-text mark, in both modes.
- The status text of the dashboard may carry a suffix (`deprecated (→ FR-90)`, `in review · checks running`): the
  tone is chosen from its start, as today.
- No company or brand name appears anywhere: the blue is named by its value and its role.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The organisation tokens MUST set `primary` and `sidebar-primary` to `oklch(0.488 0.243 264.376)`
  (`#1447e6`) in light and in dark mode, and `primary-foreground` and `sidebar-primary-foreground` to the same white
  in both modes.
- **FR-002**: The organisation tokens MUST set `ring` to the primary value in light mode and keep `ring` at
  `oklch(0.556 0 0)` in dark mode; `sidebar-ring`, `sidebar-accent` and every other token keep their values.
- **FR-003**: The catalogue MUST NOT use the primary colour as a text colour: the link variants of the button and
  the badge and the hover colour of links inside an empty state or a field description use the text colour.
- **FR-004**: The status badge MUST draw `destructive` and `warning` with a tinted background (the tone at 10 % over
  the surface in light mode, 16 % in dark mode), a border in the tone at 38 %, a dot in the tone and the label in
  the text colour; it MUST draw `info`, `success` and `neutral` as today (outline, dot, label). It MUST always show
  its label.
- **FR-005**: The catalogue MUST offer a priority badge: P0 and P1 with the destructive tint of FR-004 and no dot,
  P2 and P3 as outline badges; the label is the priority.
- **FR-006**: The catalogue MUST offer a type icon for the issue types Epic, User Story, Task and Bug: one distinct
  icon each from the organisation's icon set, in the muted text colour at the size of a badge icon, with an
  accessible name given by the caller.
- **FR-007**: The token tests MUST check, in both modes, at least 4.5:1 for the primary foreground on the primary,
  for the text colour on each exception tint over the background and the card, and at least 3:1 for the light focus
  ring and for each tone's dot on its tint.
- **FR-008**: The dashboard MUST choose status tones by the state map of User Story 1, scenario 3, and its graph
  legend MUST describe the warning and neutral tones accordingly, in English and Polish.
- **FR-009**: The dashboard's own links and its current-step marker MUST use the text colour, not the primary blue.
- **FR-010**: The sidebar MUST look as before: its active item, its focus ring and its surface do not change; only
  its logo takes the blue.
- **FR-011**: The catalogue showcase MUST show the tinted status tones, the priorities and the type icons, and its
  visual baselines and the dashboard's MUST be retaken in light and dark mode; every screen MUST pass the
  accessibility scan in both modes.
- **FR-012**: A proposed ADR MUST refine ADR-0032 with the blue primary, the dark grey ring and the colour budget;
  `design/DESIGN.md` MUST describe them in its colour section and in rule E10, without a company or brand name.
- **FR-013**: The pull request MUST carry `!` in its title and say what a product does at its sync.

### Key Entities

- **Colour token**: a named colour with a light and a dark value; this change sets new values for `primary`,
  `primary-foreground`, `sidebar-primary`, `sidebar-primary-foreground` and the light `ring`.
- **Tone**: the meaning of a status colour – neutral, info, success, warning or destructive; warning and
  destructive are the exceptions.
- **State map**: the dashboard's rule from a status text to its tone.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every text pair of the tokens holds at least 4.5:1 and every focus and dot pair at least 3:1 in both
  modes (0 failing pairs).
- **SC-002**: A typical dashboard screen with no exception shows no tinted background, and at most two hues besides
  grey (the primary blue and the info blue in light mode).
- **SC-003**: The accessibility scan reports 0 violations on the catalogue showcase and on every dashboard page in
  both modes.
- **SC-004**: No planned or draft item is drawn in the warning colour anywhere on the dashboard.
- **SC-005**: The words of the organisation's company or brand appear 0 times in the change.

## Assumptions

- "White" is the near-white `oklch(0.985 0 0)` that every foreground of the tokens uses for white today; it holds
  well over 4.5:1 on the blue.
- The sidebar's focus ring stays grey in both modes, since the navigation stays exactly as today; only `ring`
  changes.
- `info`, `success`, `warning` and `destructive` keep their values; no token is added.
- The dashboard pages owned by other items (Work page and its item column by T-95, Plan by US-55) take the type
  icon and the priority badge in those items; Overview's alarms, the registers' priorities and the Delivery trend
  arrows are T-100's. This change only remaps tones, the legend and link colours, which every page shares.
- Products receive the tokens, the catalogue and the showcase baselines at their next sync; their own pages' visual
  baselines are theirs to retake.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #642 | issue body, 2026-12-11 | the scope, the token values, the colour budget, "done when" |
| T-99 | `docs/roadmap.md`, E9 (#534) | the item, its order before T-95 |
| FR-20 | `docs/requirements/requirements.md` | the organisation design system and its tokens |
| FR-23 | `docs/requirements/requirements.md` | the UI catalogue that reaches every product |
| ADR-0031 | accepted | the catalogue and the tokens as the only colour source |
| ADR-0032 | accepted | the visual foundation this change refines (tokens, dark mode) |
| ADR-0036 | accepted, rules E1, E2, E6, E8, E9, E10 | the aesthetic rules the change keeps or refines |
| ADR-0062 | accepted | the dashboard applies core's own design system |
| ADR-0074 | accepted, point 1.4 | why the change is breaking for products |
| #643, #644 | issue bodies, 2026-12-11 | what T-100 and T-101 take, so this change leaves it |
