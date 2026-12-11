# Guardrails

How the rules in `policies/` work, for the people who write and follow them and for the agents
that read them (ADR-0016, ADR-0017, ADR-0058). This file explains guardrails; it is not a policy
and holds no rule.

## What a guardrail is

A **guardrail** is one rule with an ID, `GR-<DOM>-NNN`, that is machine-checkable or about
security. A **policy** is the domain that groups them: `policies/<domain>/POLICY.md`, with the
domain's artefacts next to it (for example `logging/log-entry.schema.json`).

Guardrails say *what* must hold. *How* to build things lives elsewhere, in its strongest form:
templates and tool configuration of a stack package (`stacks/<stack>/`), procedures in skills
(`skills/`), reference code with Incorrect / Correct pairs (ADR-0016, "Hierarchy of knowledge
forms"). A rule never points to its check; the check points to the rule by citing its ID.
A guardrail never grows into a directory of examples: that know-how belongs to a stack skill or
template.

Every directory under `policies/` is one domain with its own ID prefix (for example `errors` →
`GR-ERR`, `git` → `GR-GIT`); its frontmatter says where it applies. The directories are the list:
a new domain needs no change here.

## Anatomy of a rule

```markdown
---
domain: logging            # = the directory name
scope: provides:api        # which repositories get the policy (selectors below)
applies-to: [source]       # file classes, or `always`
version: 0.2.0             # MAJOR.MINOR.PATCH of the policy
---
# Policy: logging

### GR-LOG-002
**MUST** – Application code writes diagnostics only through the configured logger.

(fenced block: `# Incorrect` example, then `# Correct` example)

Rationale: output that bypasses the logger has no level, no `trace_id` and no redaction.
```

- **Level** – `MUST` or `SHOULD` (RFC 2119), nothing else.
- **Scope note** – optional, after the level: `**MUST** (scope: provides:api) – …`; it narrows
  the policy's scope for this rule, in the same selector grammar.
- **Sentence** – one sentence that states what the check catches.
- **Example** – one fenced block with one `# Incorrect` before one `# Correct`.
- **Rationale** – one line: why the rule exists. Agents do not receive it (ADR-0017); it is for
  people and for review, which judges the intent the check cannot see.

`factory sync` parses every policy and fails on a broken one (`generator/factory/policies.py`):
missing fields, an unknown file class or selector, a second ID prefix in one domain, a duplicate
ID across domains.

## Levels

| Level | Meaning | Guaranteed by |
|---|---|---|
| `MUST` | a violation is a defect; review weighs it P0 | a deterministic check named with the rule ID in every layer where the rule applies; CI `MUST coverage` fails without one (constitution VI) |
| `SHOULD` | guidance; review weighs a violation P2 | nothing required; a check is welcome |

A rule that cannot be checked deterministically is a `SHOULD`. There is no third level such as
"MUST, checked by review only" (ADR-0058, option 3 rejected).

**Advisory review.** Code review (`af-code-review`) cites the ID of every rule a finding matches
and weighs a violated `MUST` as P0, which blocks the pull request until it is fixed or the
maintainer overrides it with a reason (ADR-0041). Review is "advisory" in this sense only: it is
never the guarantee of a `MUST` – the check is – and the maintainer has the final word. It does
not mean that a finding on a `MUST` merely warns (ADR-0058).

## IDs

- Form `GR-<DOM>-NNN`: two to five capital letters for the domain, three digits; one prefix per
  domain.
- An ID names one rule for good: it is never reused for another rule, and it survives a change of
  wording or of the source layout (ADR-0016, ADR-0058).
- Checks, review findings (`Cites`), commits and docs cite the ID instead of repeating the rule.
  CI rejects a check that names an ID no policy defines (`MUST coverage`).

## Scope: who gets which rule

Two filters decide whether a rule reaches a repository and its agent:

1. **Selectors** – the policy's `scope:` and the rule's scope note, in the grammar of
   `generator/factory/scope.py`; any selector that matches selects:
   `org` (every repository), `kind:core` / `kind:product`, `stack:<name>`, `provides:<capability>`
   (`ui`, `api` – what the product's stack packages provide, ADR-0047) and `type:<name>`.
2. **File classes** – `applies-to:` lists the classes the rule is about (`source`, `contract`,
   `data`, `ui`, declared by the common layer and the stack packages); the agent loads the rule
   when it reads or writes a matching file. `always` loads it in every session and needs an intro
   starting `Always on:` that says why. `[skill:<name>]` alone loads it with that skill only:
   no rules file is generated, the rules go into the skill's generated copies as
   `references/policy-<domain>.md`, and the skill reads them – for rules that matter only while
   the skill runs, such as `coordination` for `af-orchestrate` (core ADR-0100). For CI
   `MUST coverage` such a policy applies like `always`.

A rule reaches a repository only when the policy's `scope:` and the rule's scope note (if any)
both select it; a policy left without rules is not generated. The generator filters once, before
every target renders, and the generated line carries no note (ADR-0058, US-08 #186): a React
product receives GR-ERR-001 and GR-ERR-002, not GR-ERR-003 and GR-ERR-004.

## Where a rule reaches

| Who | Gets | From |
|---|---|---|
| Claude Code in core and products | `.claude/rules/af-<domain>.md`: sentence and example of each rule, `paths` from the file classes | `factory sync` (ADR-0017); never edit the generated file |
| The session that runs a skill (both tools) | for a policy with `applies-to: [skill:<name>]`: `references/policy-<domain>.md` in the skill's generated copies, the same body | `factory sync` (core ADR-0100); never edit the generated file |
| GitHub Copilot in VS Code, with the Claude target too | the same `.claude/rules/af-<domain>.md`: the Copilot harness reads them beside `AGENTS.md` (T-64) | `factory sync` (ADR-0103); never edit the generated file |
| GitHub Copilot in VS Code, without the Claude target | `.github/instructions/af-<domain>.instructions.md`: the same sentence and example, `applyTo` from the file classes | `factory sync` (ADR-0087, ADR-0103); never edit the generated file |
| Products, the full text | `.factory/policies.md`: ID, level, sentence, rationale and the checks that cite the ID, for the rules that apply; the policies' artefacts in `.factory/policies/<domain>/` | `factory sync` (ADR-0058, US-09 #187); never edit the generated files |
| People in core | this directory | – |

## Checks and coverage

A `MUST` is covered in a layer – core, the common layer every product receives, or a stack
package – when a **CI step** or a **test** of that layer is named with the rule ID and verifies
the effective tool configuration or the behaviour (for example `ESLint.calculateConfigForFile`,
a logger test). A comment such as `# GR-LOG-001` is not evidence. `docs/tech.md`, "Guardrail
checks and MUST coverage", lists the layers, the evidence the script reads and the current map;
`--list` prints it:

```bash
uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py --list
```

A new stack package covers every `MUST` that applies to it before it merges (`stacks/README.md`).

## Lifecycle

All changes go through a pull request in core, like any other change (constitution I), and reach
products with core's release and product sync (ADR-0021).

- **Add a rule.** Write it in the matching `POLICY.md` with the next free number of the domain;
  for a `MUST`, add the check named with the ID in every layer where it applies in the same pull
  request, then run `uv run generator/factory_sync.py` and the coverage script. A new domain gets
  its own directory, prefix and frontmatter.
- **Change a rule.** Reword it, change its example, scope or level, and bump the policy's
  `version` by impact (`docs/tech.md`, "Guardrail checks and MUST coverage"): PATCH for wording
  or an example, MINOR for a new rule or a changed scope or level, MAJOR for a removed rule. A
  `SHOULD` raised to `MUST` needs its check in the same pull request (constitution VI).
- **Remove a rule.** Delete its section and its checks; the ID is not reused.
- **Decide.** A change that is architecturally significant – such as a new level or a new source
  layout (ADR-0058) – is an ADR first (constitution VII).
- **Split.** One `POLICY.md` per domain stays until a domain has more than ten rules or a rule
  needs metadata beyond level and scope; then the domain becomes a directory with `README.md` and
  one `GR-<DOM>-NNN.md` per rule, with the same IDs and the same generated output (ADR-0058).

## Exceptions

An exception to a rule is a **product ADR** (`docs/adr/` of the product, skill `af-adr`;
ADR-0016). An exception register with expiry dates is deferred until after the pilot
(ADR-0016). A blocked review finding is closed only by a fix or the maintainer's override with
a reason (ADR-0041). A product never edits its managed rules or checks (`.claude/rules/af-*`,
managed workflows and scripts; constitution VI): a rule that is wrong for every product is
changed here.
