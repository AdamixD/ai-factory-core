---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0014
---
# ADR-0098 Core generates its own copies of managed files listed in its profile

## Context and Problem Statement
Core manages files into products (`managed:` entries `{from, to}` of `stacks/common/stack.yaml`, ADR-0021)
and also runs some of them itself. T-70 (spec 480) gave core the Jira bot's workflow as a byte copy of
`stacks/common/managed/tracker-sync.yml` in `.github/workflows/tracker-sync.yml`, kept equal by a unit test
– a second mechanism beside `factory sync`, which already keeps every other generated file of core equal to
its source and fails CI on a difference (FR-44). Core's `review.yml` shows what happens without either: it
was adapted by hand and drifted from the managed one. ADR-0014 makes core install its own process from HEAD,
but says nothing about managed files. How does core get the managed files it runs itself?

## Decision Drivers
- Core runs what products get, from HEAD (ADR-0014), so a defect shows in core before a release.
- One mechanism for generated files: `factory sync` writes, `factory sync --check` and CI fail on a difference.
- A contributor sees which file of core must not be edited by hand.
- No second source of truth beside `stack.yaml`.

## Considered Options
1. A core-only profile key `managed-copies:` listing the `to` paths of the common layer's `managed:` entries;
   `factory sync` writes each copy byte for byte from its `from`.
2. The same key as a list of `{from, to}` entries.
3. The same key as a list of `from` paths.
4. A byte copy per file with a unit test that keeps it equal (T-70's form).
5. A reusable `workflow_call` workflow in core that the managed workflow calls.

## Decision Outcome
Chosen option: "1", because it reuses `factory sync` and its check, names in the profile exactly the files
of core that are generated, and leaves `stack.yaml` the one place that maps a source to a path. Decided by
the maintainer on 2026-12-10 in the grilling of T-71 (#507); option 5 was already rejected in the grilling
of T-50 (spec 480).

1. **The key.** A `kind: core` profile may declare `managed-copies:`, a list of product paths; each is the
   `to` of exactly one `managed:` entry of the common layer, and the copy lies at the same path in core.
   Stack packages' entries are not eligible: core is built on no stack (`stacks: []`).
2. **Generation.** `factory sync` writes the bytes of the entry's `from` to the path; `--check` reports a
   missing or differing copy and names its source. A copy edited by hand is overwritten, as any generated file.
3. **Errors.** A path that is not the `to` of exactly one common entry, an entry that is its own source
   (`from` = `to`), a path another output of `factory sync` already generates, a duplicate, a value that is
   not a list of relative paths, a missing source or the key in a product's profile is a sync error, and
   nothing is written.
4. **Removal.** Removing a path from the key leaves the file in place as an ordinary file of core; the
   profile is the only record of what is generated.
5. **Scope.** The first entry is `.github/workflows/tracker-sync.yml`. Core's `review.yml` follows in a Task
   of its own, so a change to core's own review gate is not mixed with the generator's; `ci.yml` stays core's own.

### Consequences
- Good: one command and one check keep every generated file of core equal, the Jira bot's workflow included;
  T-70's equality test goes.
- Good: a managed change reaches core's copy in the same pull request, through the same command contributors
  already run.
- Bad: a managed file written for products (its header, `core ADR-` prefixes) runs unchanged in core; files
  that must differ in core cannot be listed.
- Bad: a path removed from the key leaves a file nothing checks any more until the same pull request decides
  its fate.

### Confirmation
The generator tests of `managed-copies:` (`generator/tests/`) and CI `Generated files`
(`uv run generator/factory_sync.py --check`) on every pull request.

## Pros and Cons of the Options

### 1. `managed-copies:` as `to` paths
- Good: the profile names core's generated files; moving a source changes only `stack.yaml`.
- Bad: the reader looks the source up in `stack.yaml` (the check's message names it).

### 2. `{from, to}` entries
- Good: explicit in one place.
- Bad: duplicates `stack.yaml`; the two can drift.

### 3. `from` paths
- Good: names the source.
- Bad: hides which file of core is generated, the one a contributor must not edit.

### 4. Byte copy with a unit test
- Good: no generator change.
- Bad: one test per file, a second mechanism beside `factory sync`; the fix is a manual copy.

### 5. Reusable `workflow_call` workflow
- Good: one file runs everywhere.
- Bad: two pins, no call across owners, and the bot's version taken from the caller (spec 480).

## More Information
- Refines ADR-0014: core installs its own process from HEAD, managed files included.
- Related: ADR-0021 (managed files reach products through product sync), ADR-0078 (the bot's workflow is
  core's only caller of Jira), FR-44; spec 480 (T-70), spec 507 (T-71).
