# Data model: Non-interactive `factory init` (#512)

## Parameter

| Parameter | Flag | Answers key | Type in the file | Required | Default | Prompt at a terminal |
|---|---|---|---|---|---|---|
| Product name | `--product` | `product` | non-empty string | yes | – | "Product name (lower-case, e.g. formula-maker)" |
| Target directory | positional `<target>` | `target` | non-empty string (path; relative to the current directory) | yes | – (prompt default `ai-factory-<product>`) | "Target directory" |
| Stacks | `--stack` (repeatable) | `stacks` | list of strings (may be empty) | no | none | "Stacks, space-separated (available: …)" |
| Agent tools | `--agents a,b` | `agents` | list of strings | no | `claude, copilot` | "Agent tools, comma-separated" with default `claude,copilot` |
| Skip Spec Kit | `--skip-speckit` | `skip-speckit` | boolean | no | `false` | never asked |

Merging, per parameter: flag if given, else the answers key if present, else (at a terminal, in the
interactive pass) the prompt, else the default; a required parameter with no value is **missing**.
`--skip-speckit` is "flag or file". `--stack` given replaces the file's `stacks` as a whole.

The interactive pass runs only when standard input is a terminal, no answers or flag error was found
and the product name or the target is missing; in it, the product name, the stacks, the agent tools
and the target are asked in that order, each only when not given by flag or file.

## Answers file

A YAML document whose top level is a mapping with at most the five keys above. Rules:

- unreadable file, invalid YAML, a top level that is not a mapping (an empty file included) → error;
- a key not in the table → error naming it and the known keys;
- a value of the wrong type → error naming the key and the expected type;
- `agents` → `factory.profile.parse_agents` errors (unknown tool, duplicate, empty list);
- all errors of one file are reported together; init writes nothing.

Init only reads the file; it never writes or changes it.

## Missing parameter (error without a terminal)

```
[FAIL] factory init: missing parameters (no terminal to ask; pass them as flags or in --answers)
  - --product (answers: product)
  - <target> (answers: target)
```

Exit 64. Printed together with any answers file or flag errors of the same run.
