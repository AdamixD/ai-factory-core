# Research: Non-interactive `factory init` (#512)

Every decision of the grilling is in the spec's Clarifications; this file records the technical
choices the plan makes on top of them.

## R1. Where the parameters are gathered

- **Decision**: in the command-line script `generator/factory_init.py`, by one pure function that
  takes the parsed flags, the answers file's mapping and whether standard input is a terminal, and
  returns the values or the errors. `generator/factory/init.py` (the library: `Request`, `plan`,
  `init`) does not change: it already receives a complete `Request`.
- **Rationale**: gathering is the command line's job; the library's callers (tests, `factory_stack`)
  already build a `Request` themselves. A pure function is testable without a terminal and without
  running init.
- **Alternatives considered**: reading the answers file in the library (`factory/init.py`) – rejected:
  the library never reads flags and would gain a second entry point for the same values.

## R2. Telling "not given" from "given as the default"

- **Decision**: `--agents` and `--stack` get the default `None` in `argparse`; the defaults
  (`claude,copilot`, no stacks) are applied after the flags and the file are merged. `--skip-speckit`
  stays a `store_true` flag: it can only turn skipping on, so the merged value is "flag or file".
- **Rationale**: FR-003 (a flag beats the file) needs to know whether the flag was given;
  `--agents` with the default string today hides that.
- **Alternatives considered**: a sentinel default string – rejected: `None` is the `argparse` idiom
  and needs no comparison with a magic value.

## R3. Reading and checking the answers file

- **Decision**: `yaml.safe_load` (PyYAML 6.0.4 is already a dependency of the script); the top level
  must be a mapping; the allowed keys are `product`, `target`, `stacks`, `agents`, `skip-speckit`.
  Type checks are strict: `product` and `target` are non-empty strings, `stacks` a list of strings,
  `agents` a list checked by `factory.profile.parse_agents` (the profile's and the flag's rules,
  ADR-0087), `skip-speckit` a real boolean (`isinstance(value, bool)`). Every problem is collected; the
  messages name the file and the key.
- **Rationale**: a typo or a wrong type would otherwise make a product different from what the human
  confirmed in the wizard (spec US 3). One validator for `agents` keeps one rule (FR-010).
- **Alternatives considered**: a JSON Schema – rejected: a new dependency for five keys; tolerating
  unknown keys – rejected by the grilling (no version key, so unknown keys must fail loudly).

## R4. Order of the checks and the exit code

- **Decision**: the answers file errors, the flag errors (`--agents`) and the missing parameters are
  all collected before anything happens, printed as one `[FAIL]` block per kind, and the run exits 64.
  A prompt is shown only when standard input is a terminal **and** there is no answers or flag error.
  Validation of values (product name, stacks, target emptiness) stays in `factory.init.plan` (exit 1),
  as today.
- **Rationale**: FR-009 (all errors in one run, nothing written); never prompting a human for values
  that would be refused anyway.
- **Alternatives considered**: stopping at the first error – rejected: an agent would need one run
  per error.

## R5. Terminal detection and tests

- **Decision**: `sys.stdin.isatty()` decides, as today. Unit tests call `factory_init.main` in-process
  with `sys.stdin` patched (an object whose `isatty` returns `True` or `False`) and `builtins.input`
  patched for scripted answers; one test runs the script as a subprocess with standard input from
  `/dev/null` to prove the real non-terminal path, using the missing-parameter case so it stops before
  init.
- **Rationale**: FR-011 – all without a real terminal; the subprocess test covers the actual
  `isatty()` of a redirected stdin.
- **Alternatives considered**: a `--no-input` flag – rejected by the grilling.

## R6. CI init smoke

- **Decision**: the first `Init smoke` step writes `$RUNNER_TEMP/smoke-answers.yaml` (a heredoc with
  `product: smoke` and the absolute `target`) and runs `uv run generator/factory_init.py --answers …
  </dev/null`. A new step right after runs init with a target but no product name, with stdin from
  `/dev/null`, and asserts exit 64, the line `  - --product (answers: product)` and that the target
  does not exist.
- **Rationale**: FR-012; the product made from the file then passes the existing "own checks" step,
  so the answers path is proven end to end.
- **Alternatives considered**: moving every init step to an answers file – rejected by the grilling
  (the other steps keep their flags).

## R7. Breaking change (ADR-0074)

- **Decision**: not breaking; if `scripts/ci/check_breaking.py` raises a signal, the pull request
  description carries `Not breaking: <reason>`.
- **Rationale**: flags, defaults and exit codes are unchanged; the answers file is additive.
