# Feature Specification: Non-interactive `factory init` (#512)

**Feature Branch**: `feat/512-noninteractive-init`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #512, roadmap item US-47 of epic E6 (#459). `factory init` asks for missing
parameters with a prompt, which an agent cannot answer. ADR-0101 (proposed, decision S3) and FR-61
(proposed, CR-022) make it non-interactive: every parameter is given by a flag or in an answers file
(`--answers <file>.yaml`); without a terminal a missing parameter is an error that lists every
missing parameter and writes nothing; a prompt appears only at a terminal; the generator tests and
the CI init smoke run init without a terminal. US-49 (`af-setup`, the setup wizard) writes the
answers file, so its format is one a wizard can write.

## Clarifications

### Session 2026-12-10 (feature grilling; the coordinator as the maintainer's proxy)

- Q: Which parameters are required? → A: only the product name and the target directory. The
  stacks (default: none), the agent tools (default: claude and copilot) and skipping Spec Kit
  (default: no) have defaults and are never missing: FR-35 allows a product with zero stacks, and
  existing callers pass no stack.
- Q: What is asked at a terminal? → A: as today: when the product name or the target is missing,
  init asks for the product name, the stacks and the target, plus one prompt for the agent tools
  with its default; nothing is asked when both required values are given.
- Q: What is the answers file's format? → A: a YAML mapping whose keys are the flag names:
  `product` (string), `target` (string path), `stacks` (list of strings), `agents` (list of
  strings), `skip-speckit` (boolean). An unknown key, a wrong type, an unreadable file or invalid
  YAML is a usage error (exit 64) that lists every error and writes nothing. No version key.
- Q: Which wins when a flag and the file give the same parameter? → A: the flag; `--stack` on the
  command line replaces the file's `stacks` as a whole (no merge).
- Q: How is a relative `target` in the file resolved? → A: against the current directory, like the
  flag; the wizard writes an absolute path.
- Q: How is "without a terminal" detected? → A: as today, by whether standard input is a terminal;
  no flag that forces the non-interactive path.
- Q: What does the error without a terminal say? → A: `[FAIL] factory init: missing parameters (no
  terminal to ask; pass them as flags or in --answers)`, then one line per missing parameter naming
  the flag and the answers key (`  - --product (answers: product)`, `  - <target> (answers:
  target)`); exit 64; nothing is created. Invalid values (for example of the agent tools) are
  reported in the same run.
- Q: What runs in CI? → A: the first `Init smoke` step runs init from an answers file with standard
  input from `/dev/null`; a new step asserts the missing-parameter error (exit 64, the list, no
  target created); the other init steps keep their flags.
- Q: Is the change breaking (ADR-0074)? → A: no: flags, defaults and exit codes stay; the answers
  file is additive; the error without a terminal only gets more precise.
- Q: Which docs change? → A: only the `factory init v0` section of `docs/tech.md` (no reflow of
  neighbouring lines) and the command's own help text; no glossary entry.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - An agent creates a product from an answers file (Priority: P1)

The setup wizard (US-49) has collected the parameters from the human. It writes them to an answers
file and runs `factory init --answers <file>` from a shell without a terminal. Init creates the
product exactly as it would from the same values given as flags, and asks nothing.

**Why this priority**: it is the prerequisite of the wizard and the core of ADR-0101 S3: an agent
cannot answer a prompt.

**Independent Test**: write an answers file with every key, run init with standard input not a
terminal, and compare the product with one made from the same values as flags.

**Acceptance Scenarios**:

1. **Given** an answers file with `product`, `target`, `stacks`, `agents` and `skip-speckit`,
   **When** init runs without a terminal with only `--answers`, **Then** it creates the product
   with those values, prints the usual success line, exits 0 and asks nothing.
2. **Given** an answers file with only `product` and `target`, **When** init runs without a
   terminal, **Then** it creates a product with no stacks and both agent tools, as the flags'
   defaults would.
3. **Given** an answers file naming one stack and the flag `--stack` naming another, **When** init
   runs, **Then** the product has only the stack of the flag.
4. **Given** an answers file whose `target` is relative, **When** init runs, **Then** the product
   is created at that path under the current directory, not under the file's directory.

---

### User Story 2 - Without a terminal, a missing parameter is a clear error and nothing is written (Priority: P1)

An agent (or CI) runs init without the product name or the target, by flag or in the file. Init
cannot ask, so it fails at once with the list of what is missing, naming for each the flag and the
answers key, and writes nothing. The agent asks the human for exactly those values.

**Why this priority**: an error that names every missing value lets an agent recover in one step,
and nothing half-written is left behind (FR-61).

**Independent Test**: run init without a terminal with neither required value and check the exit
code, the listed lines and that the target was not created.

**Acceptance Scenarios**:

1. **Given** no product name and no target, **When** init runs without a terminal, **Then** it
   prints the missing-parameters line and one line each for `--product (answers: product)` and
   `<target> (answers: target)`, exits 64 and creates nothing.
2. **Given** a target but no product name, **When** init runs without a terminal, **Then** only the
   product name is listed, and the target directory is not created.
3. **Given** no product name and an invalid agent tool, **When** init runs without a terminal,
   **Then** both the missing product name and the invalid agent tool are reported in the same run,
   with exit 64.
4. **Given** init runs without a terminal, **Then** it never waits for input, whatever is missing.

---

### User Story 3 - A wrong answers file is refused before anything is written (Priority: P1)

The wizard or a human writes an answers file with a typo in a key, a wrong type or broken YAML.
Init refuses it as a usage error, names every problem, and writes nothing.

**Why this priority**: a silently ignored key (for example `stack` instead of `stacks`) would make
a product different from what the human confirmed.

**Independent Test**: run init with each kind of wrong file and check exit 64, the listed errors
and that nothing was created.

**Acceptance Scenarios**:

1. **Given** an answers file with an unknown key, **When** init runs, **Then** it names the key and
   the known keys, exits 64 and writes nothing.
2. **Given** an answers file whose `stacks` is a string, whose `skip-speckit` is not a boolean or
   whose `product` is not a string, **When** init runs, **Then** each wrong value is named with the
   expected type, in one run, with exit 64.
3. **Given** a path to a missing file, a file that is not valid YAML, or a file whose top level is
   not a mapping, **When** init runs, **Then** it names the file and the problem, exits 64 and
   writes nothing.
4. **Given** an answers file whose `agents` names an unknown tool, **When** init runs, **Then** it
   is refused by the same rules as the flag `--agents`, the message naming the file and the key,
   with exit 64.

---

### User Story 4 - A human at a terminal is still asked (Priority: P2)

A maintainer runs init by hand at a terminal without the product name. Init asks, as today, for the
product name, the stacks and the target, and now also for the agent tools with their default.

**Why this priority**: the interactive path must keep working for people (ADR-0101: prompts remain
for a human at a terminal), but it is the existing behaviour with one prompt more.

**Independent Test**: run init with standard input a terminal (simulated) and scripted answers, and
check the product.

**Acceptance Scenarios**:

1. **Given** a terminal and no flags but the target, **When** init runs, **Then** it asks for the
   product name, the stacks and the agent tools (default both), and uses the answers.
2. **Given** a terminal and an answers file with the product name and the target, **When** init
   runs, **Then** nothing is asked.
3. **Given** a terminal, a missing product name and stacks or agent tools already given (by flag or
   file), **When** init runs, **Then** those are not asked.
4. **Given** a terminal and an empty answer to the agent tools prompt, **When** init runs, **Then**
   both agent tools are used.

---

### User Story 5 - CI runs init without a terminal (Priority: P2)

CI's init smoke proves the non-interactive path end to end: one step makes the smoke product from
an answers file with standard input from `/dev/null`, and one step checks the missing-parameter
error.

**Why this priority**: the acceptance of #512 and the confirmation of ADR-0101 name the CI init
smoke.

**Independent Test**: run the two steps' commands locally and check their results.

**Acceptance Scenarios**:

1. **Given** the `Init smoke` job, **When** it runs, **Then** the first init step writes an answers
   file and runs init with `--answers` and standard input from `/dev/null`, and the product passes
   its own checks as before.
2. **Given** the `Init smoke` job, **When** the new step runs init without the product name and
   without a terminal, **Then** it asserts exit 64, the listed missing parameter and that the target
   does not exist.

### Edge Cases

- An empty answers file (no document) is not a mapping: refused with exit 64.
- `stacks: []` in the file is a given value (a product with no stacks); at a terminal the stacks
  prompt is then not shown.
- `skip-speckit: true` in the file and no flag skips Spec Kit; the flag `--skip-speckit` can only
  turn skipping on, so with the flag present skipping is on whatever the file says.
- A key named like a removed flag (`ui`) is an unknown key; the flag `--ui` keeps its own pointer to
  `--stack`.
- An invalid product name or an unknown stack from the file is refused by init's existing
  validation with the same message and exit code as from the flags (exit 1, nothing written).
- `--answers` given twice: the last one is used, like any other single-valued flag.
- At a terminal, an invalid answer to the agent tools prompt is refused like an invalid `--agents`
  (exit 64, nothing written).
- Standard input is a terminal but a required value is missing and the human gives an empty
  product name: init's existing validation refuses the name, as today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `factory init` MUST accept every parameter – product name, target, stacks, agent
  tools and skipping Spec Kit – as a flag and as a key of an answers file given with `--answers
  <file>`.
- **FR-002**: The answers file MUST be a YAML mapping with only the keys `product` (string),
  `target` (string), `stacks` (list of strings), `agents` (list of strings) and `skip-speckit`
  (boolean); any other key, a value of the wrong type, an unreadable file, invalid YAML or a top
  level that is not a mapping MUST be refused with exit 64, every error listed in one run, and
  nothing written.
- **FR-003**: A flag MUST take precedence over the same parameter in the answers file; a `--stack`
  on the command line MUST replace the file's `stacks` as a whole.
- **FR-004**: A relative `target` from the answers file MUST be resolved against the current
  directory, exactly like the positional target.
- **FR-005**: The product name and the target MUST be the only required parameters; the stacks
  (none), the agent tools (claude and copilot) and skipping Spec Kit (no) MUST keep their defaults
  when given neither by flag nor in the file.
- **FR-006**: When standard input is not a terminal and a required parameter is given neither by
  flag nor in the answers file, init MUST print `[FAIL] factory init: missing parameters (no
  terminal to ask; pass them as flags or in --answers)` followed by one line per missing parameter
  naming its flag and its answers key, exit 64, and create or write nothing.
- **FR-007**: Init MUST NOT prompt for input unless standard input is a terminal.
- **FR-008**: At a terminal, when the product name or the target is missing, init MUST ask for the
  product name, the stacks and the target as today, and for the agent tools with the default
  `claude,copilot`; it MUST NOT ask for a parameter already given by flag or in the file, and MUST
  ask nothing when both required values are given.
- **FR-009**: Errors of the answers file, missing parameters and invalid flag values (such as
  `--agents`) MUST be reported together in one run, before anything is written.
- **FR-010**: The agent tools from the answers file MUST be validated by the same rules as the flag
  `--agents` and the profile key `agents:` (ADR-0087); the message names the file and the key.
- **FR-011**: The generator tests MUST cover init by flags, by the answers file, flags over the
  file, the answers file errors, the error without a terminal (nothing written) and the prompts at a
  terminal, all without a real terminal.
- **FR-012**: CI's `Init smoke` MUST create the smoke product from an answers file with standard
  input from `/dev/null`, and MUST assert the missing-parameter error (exit 64, the listed
  parameter, no target created) in a step of its own; the other init steps keep their flags.
- **FR-013**: The `factory init v0` section of `docs/tech.md` and the command's help text MUST name
  `--answers`, its keys and types, flags over the file, and the error without a terminal; no other
  section of `docs/tech.md` changes.
- **FR-014**: Existing flags, their defaults and init's exit codes (0 created, 1 refused or failed,
  64 usage) MUST stay unchanged.

### Key Entities

- **Answers file**: a YAML mapping of init's parameters by flag name, written by a wizard or a
  human; one file per init run; read only by init, never written by it.
- **Parameter**: one input of init with its flag, its answers key, its type, and either required
  (product name, target) or a default (stacks, agent tools, skipping Spec Kit).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An agent can create a product with one command and no prompt: init from an answers
  file without a terminal succeeds in 100% of the generator test runs and in CI.
- **SC-002**: Every run without a terminal that lacks a required value ends with exit 64 and leaves
  the target absent, and its output names every missing value (0 missing values unnamed in tests).
- **SC-003**: Every wrong answers file in the tests is refused with all its errors in one run and
  nothing written.
- **SC-004**: The existing init tests and CI init steps pass unchanged apart from the smoke step
  this feature moves to an answers file and the one assertion of the old missing-product message,
  which the new message replaces.

## Assumptions

- PyYAML is already a dependency of the init script, so reading YAML needs no new dependency.
- The wizard (US-49) writes absolute paths and every key it knows; a human may write a partial file.
- Init's existing validation (product name, stacks, target emptiness) stays where it is and needs
  no change; this feature only gathers the parameters before it.
- The CI runner's standard input is not a terminal; redirecting it from `/dev/null` makes that
  explicit.
- FR-61 stays `proposed`: it also covers the wizard and the setup list (US-48, US-49); its status
  is the maintainer's.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #512 | issue body, 2026-12-10 | scope and acceptance of US-47 |
| US-47 | `docs/roadmap.md`, E6 | roadmap item; prerequisite of US-49 |
| FR-61 | `docs/requirements/requirements.md` (proposed, CR-022) | the error without a terminal, nothing written |
| FR-35 | `docs/requirements/requirements.md` | init's parameters, zero or more stacks, write nothing on error |
| FR-58 | `docs/requirements/requirements.md` | the agent tools parameter (`--agents`) |
| ADR-0101 | decision S3 (proposed) | every parameter by flag or `--answers`; prompts only at a terminal; CI smoke without a terminal |
| ADR-0022 | accepted | `factory init` creates products |
| ADR-0047 | accepted | stacks as building blocks; no `--ui` |
| ADR-0087 | accepted | validation of the agent tools |
| ADR-0074 | accepted | the change is not breaking |
