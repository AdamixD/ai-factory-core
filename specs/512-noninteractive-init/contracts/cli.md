# Contract: `factory init` command line (#512)

The wizard of US-49 (`af-setup`) depends on this contract.

## Invocation

```
uv run generator/factory_init.py [--answers <file>.yaml] [--product <name>] [--stack <s>]...
    [--agents <tool>[,<tool>]] [--skip-speckit] [<target>]
```

## Answers file

```yaml
product: formula-maker            # string, required unless --product
target: /abs/path/ai-factory-formula-maker   # string, required unless <target>; relative = current directory
stacks: [react, fastapi]          # list of strings, optional (default [])
agents: [claude, copilot]         # list of strings, optional (default both)
skip-speckit: false               # boolean, optional (default false)
```

No other key is allowed. A flag beats the same key; `--stack` replaces `stacks` as a whole.

## Output and exit codes (unchanged codes)

| Case | Output (stdout) | Exit |
|---|---|---|
| Created | `[ok] factory init: <target>` and the bootstrap pointer | 0 |
| Refused by validation of values or failed | `[FAIL] factory init` + `  - <error>` lines | 1 |
| Answers file wrong | `[FAIL] factory init: invalid --answers <file>` + `  - <error>` lines | 64 |
| Invalid `--agents` | `[FAIL] factory init: invalid --agents` + `  - <error>` lines | 64 |
| No terminal, required value missing | `[FAIL] factory init: missing parameters (no terminal to ask; pass them as flags or in --answers)` + `  - --product (answers: product)` / `  - <target> (answers: target)` | 64 |
| `--ui` | unchanged pointer to `--stack` | 64 |

Several 64 blocks may appear in one run. With exit 64 nothing is created or written.

## Prompts

Only when standard input is a terminal, no 64-error was found and the product name or the target is
missing: product name, stacks, agent tools, target – each only when not already given.
