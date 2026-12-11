# Implementation Plan: Profile keys for the external tracker

**Branch**: `feat/416-jira-profile-keys` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

## Summary

`.factory/factory.yaml` gets `external-tracker: none | jira` (default `none`) and, only with `jira`,
the block `jira:` with `site`, `project` and `label`. The generator's profile loader validates them
with the rules the maintainer settled at grilling (strict `af-` kebab-case label, the technical
labels refused, the Jira Cloud site and project key forms, no stray block, no unknown key) and
exposes the values on `Profile` for the bot of US-35. The product template's profile shows the
setting with a commented example. No Jira call, no new dependency.

## Technical Context

- Python 3.12 with PyYAML 6.0.4 (the generator's pinned script dependencies); standard `re`.
- Tests: `unittest` in `generator/tests/` (run by CI `Generator tests`), the `Init smoke` steps and
  the template smoke for the template profile.
- No unknowns: every rule is fixed in the spec's Clarifications.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`generator/`, `stacks/common/template/`) |
| II. `docs/` living state | Pass – `docs/tech.md` (generator section) in the same pull request; roadmap row US-34 set `done` in its own commit |
| III. Stable IDs | Pass – no new ID; cites FR-49, ADR-0078, ADR-0079 |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – no skill or generated file changes |
| VI. Guardrails are checks | Pass – no `MUST` rule changes; the validation is a check of its own, covered by tests |
| VII. Decisions recorded | Pass – the decisions are ADR-0078 and ADR-0079 (accepted) and the spec's Clarifications |
| VIII. English | Pass |

## Design

### `generator/factory/profile.py`

- Constants: `TRACKERS = ("none", "jira")`, `JIRA_KEYS = ("site", "project", "label")`,
  `TECHNICAL_LABELS = ("af-intake", "af-wrong-product", "af-outside-repo")` (ADR-0079),
  `LABEL_MAX = 255`, and the patterns, always used with `fullmatch`:
  - label `af-[a-z0-9]+(?:-[a-z0-9]+)*`;
  - site `https://[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.atlassian\.net`;
  - project `[A-Z][A-Z0-9_]{1,9}`.
- `@dataclass(frozen=True) class Jira: site: str; project: str; label: str`.
- `Profile` gets `tracker: str = "none"` and `jira: Jira | None = None` (defaults keep every
  existing constructor call valid).
- `external_tracker(data: dict, errors: list[str]) -> tuple[str, Jira | None]`, called from
  `load_profile` for every kind; each message starts with `.factory/factory.yaml: ` and the key:
  1. `external-tracker` absent → `none`; present and not one of `TRACKERS` (null included) →
     error listing `none | jira` and ADR-0078; the tracker then counts as `none` for the rest.
  2. `jira` present while the tracker is not `jira` → error "allowed only with
     `external-tracker: jira`".
  3. tracker `jira`: `jira` absent → error "required"; not a mapping → error "must be a mapping
     of site, project and label"; unknown keys → one error each `jira.<key>`; each of `JIRA_KEYS`
     missing → error "required"; not a string → error "must be a string".
  4. `label_error(label)` returns the first rule broken (one message, or None), in this order so the message is the most
     specific one: longer than 255; a colon (ADR-0079: colons break JQL; checked before the prefix
     so `af:invoices` reports the colon); a technical label; no `af-` prefix; upper-case letters;
     otherwise not kebab-case (empty group, double or trailing hyphen, another character).
  5. site and project: one error each with the expected form
     (`https://<name>.atlassian.net`, lower-case name, no path or trailing slash; Jira Cloud key:
     an upper-case letter and 1–9 upper-case letters, digits or underscores).
  6. `Jira(...)` only when the block has no error, so `Profile.jira` is never half valid.
- Every entry point already goes through `load_profile` via `factory.build()` (`factory_sync.py`
  and `--check`, `factory_init.py`, product sync, `factory_stack.py add`), so FR-009 needs no
  other change.

### `stacks/common/template/.factory/factory.yaml`

After `core-commit:`:

```yaml
external-tracker: none      # none | jira: mirror this repository into a Jira project (ai-factory-core ADR-0078)
# jira:                     # only with external-tracker: jira (ai-factory-core ADR-0079)
#   site: https://example.atlassian.net
#   project: INV            # the Jira project key
#   label: af-invoices      # this repository's exact Jira label: af- and lower-case kebab-case
```

### Docs

- `docs/tech.md`, section "Generator `factory sync` v0": a bullet **External tracker** with the
  keys, the rules, where they are validated, and that no Jira call happens (FR-49, ADR-0078,
  ADR-0079).
- `docs/roadmap.md`: US-34 `done` in a commit of its own (af-pr step 4). FR-49 stays `accepted`:
  its other items (US-35, US-36, T-50) are open.

## Breaking change (ADR-0074)

Not breaking. The keys are optional and a profile without them loads as before. A product whose
profile happened to have a top-level `jira:` or `external-tracker:` key would now fail; no product
made by `factory init` has either, and the template file reaches products only at init.

## Tests

- `generator/tests/test_profile_tracker.py` (new, `RepoCase`): the valid cases of User Story 1
  (product and core; absent; explicit `none`); every invalid case of User Story 2 and the edge
  cases, each asserting exactly one error that names its key (several errors in one block: one
  per key); `Profile.tracker` and `Profile.jira` values.
- `generator/tests/test_profile_tracker.py`, class `TemplateProfile` (the real template, rendered
  as `factory init` renders it; `test_init.py` runs on fixture templates): a new product's profile
  contains `external-tracker: none` and the commented example, and loads without an error;
  uncommenting the example with `external-tracker: jira` loads without an error (User Story 3).
- Existing suites unchanged (SC-002); `uv run generator/factory_sync.py --check` in core; the init
  and template smokes (SC-003).
