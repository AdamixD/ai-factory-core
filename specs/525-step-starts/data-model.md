# Data model: execution record version 2, invocation evidence, step overrides

## Execution record (`specs/<feature>/usage.json`)

The envelope of ADR-0096 (spec 238 `data-model.md`), unchanged except:

| Field | Version 1 | Version 2 |
|---|---|---|
| `version` | `1` | `2` |
| `steps` | six entries: specify, clarify, plan, tasks, analyze, implement | seven entries: the six, then `review` |
| `steps[].source` | a tool, `commits`, or null | a tool, `commits`, `hook`, `review.md`, or null |
| `gaps` | `steps.<step>` gaps of source `commits` | the same, `steps.review` included |

`steps[]` entries stay `{step, at, source}`: `at` a UTC time ending in `Z` or null; `at` and `source` both set
or both null. `summary_version` stays 1.

### Step start rules (version 2)

| Step | First choice (`source` = tool) | Fallback |
|---|---|---|
| specify | earliest `specify` invocation over measured tools | earliest `ai-factory-feature` invocation (`hook`); else R3 on the `spec.md` commit (`commits`) |
| clarify, analyze | earliest invocation | null + gap (they leave no file) |
| plan, tasks | earliest invocation | R3 on the `plan.md` / `tasks.md` commit (`commits`) |
| implement | earliest invocation | R3 on the first commit at or after the tasks commit changing a path outside the spec directory (`commits`) |
| review | earliest `review` invocation, if not before implement's start | author time of round 1's commit in `review.md` (`review.md`); else null + gap |

R3 (a start from commits): the author time of the branch commit before the artefact commit (the artefact
commit's own time when it is the branch's first), raised to the latest start among the earlier steps,
capped at the artefact commit's time. Session starts are never moved.

## Invocation evidence (both versions)

- **Measured tools**: `tools[]` with `status == "measured"`.
- **Shown steps**: the union of the keys of `steps` of the measured tools whose `steps` is an object.
- **Spec Kit steps**: specify, clarify, plan, tasks, analyze, implement (`review` and `ai-factory-feature`
  are never Spec Kit steps of the gate).
- For each Spec Kit step: `invoked` if shown; else `unverified` if some measured tool has `steps: null`;
  else `not invoked`.

## Step override (`specs/<feature>/review.md`)

```markdown
## Spec Kit steps

- plan: overridden: <the maintainer's words, verbatim, in their language>
```

- The section starts at the line `## Spec Kit steps` and ends at the next `## ` heading or the end of file;
  anywhere in the file, at most once.
- Each non-blank line is `- <step>: overridden: <reason>`; `<step>` one of the six Spec Kit steps; `<reason>`
  non-empty.
- Problems: another line in the section, an unknown step, an empty reason, a second line for the same step, a
  second section.
- An override of an invoked or unverified step is not a problem; the check notes it.

## State of a Spec Kit step in the gate

```text
shown by a measured tool ─────────────────► invoked                  (pass)
not shown, a measured tool has steps null ► unverified              (warning, pass)
not shown, otherwise ─────────────────────► not invoked ─ override ► overridden (pass, printed)
                                                         └ none ───► failure
```
