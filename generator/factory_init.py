#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.4", "skills-ref==0.1.1"]
# ///
"""factory init v0 – create a product repository from this core (F1.6, FR-35, ADR-0022).

Usage:
  uv run generator/factory_init.py [--answers <file>.yaml] --product <name> [--stack <s>]...
      [--agents claude,copilot] [--skip-speckit] <target>

Copies the common layer to the root and each stack to its directory, the managed
files and the Spec Kit pin, installs Spec Kit with the core extension, runs
factory sync into the target and runs `git init` on `develop` without a commit.
The shape of the product follows from what its stacks provide (ADR-0047): there is
no `--ui`. `--agents` names the agent tools the product is worked with (the profile's
`agents:`, default both): the generated files and the Spec Kit integrations of each (ADR-0087).

Every parameter is a flag or a key of the answers file (`--answers`, ADR-0101, spec 512): a YAML
mapping with only `product` (string), `target` (string; relative to the current directory),
`stacks` (list of strings), `agents` (list of strings) and `skip-speckit` (boolean). A flag beats
the file; `--stack` replaces the file's `stacks` as a whole. Only the product name and the target
are required; the stacks (none), the agent tools (both) and skipping Spec Kit (no) have defaults.
Missing values are asked for only on a terminal (stdin a TTY); without one init lists the missing
parameters, writes nothing and exits 64. Exit code 0 = created, 1 = refused or failed, 64 = usage
(a wrong answers file, an invalid `--agents`, missing parameters without a terminal, `--ui`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from factory.init import Request, core_commit, dirty_warning, init
from factory.profile import AGENT_TOOLS, parse_agents

CORE = Path(__file__).resolve().parents[1]
USAGE = 64

KEYS = ("product", "target", "stacks", "agents", "skip-speckit")  # the answers file's keys = the flag names
REQUIRED = {"product": "--product", "target": "<target>"}  # parameter -> its flag; the rest have defaults
MISSING = "[FAIL] factory init: missing parameters (no terminal to ask; pass them as flags or in --answers)"


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    answer = input(f"{prompt}{suffix}: ").strip()
    return answer or (default or "")


def agent_list(text: str) -> tuple[tuple[str, ...], list[str]]:
    """The agent tools of a comma-separated `--agents` value or prompt answer, validated like the profile's `agents:`."""
    return parse_agents([part.strip() for part in text.split(",")], "factory init --")


def read_answers(path: Path) -> tuple[dict[str, object], list[str]]:
    """The answers file's values by key (`target` a Path, `agents` validated), and every error of the file."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        return {}, [f"cannot read the file: {getattr(error, 'strerror', None) or error}"]
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        return {}, [f"not valid YAML: {str(error).splitlines()[0]}"]
    if not isinstance(data, dict):
        return {}, [f"the answers must be a mapping of {', '.join(KEYS)}, not {type(data).__name__}"]
    values: dict[str, object] = {}
    errors: list[str] = []
    for key, value in data.items():
        if key not in KEYS:
            errors.append(f"unknown key {key!r} (known: {', '.join(KEYS)})")
        elif key in ("product", "target"):
            if isinstance(value, str) and value.strip():
                values[key] = Path(value) if key == "target" else value
            else:
                errors.append(f"{key} must be a non-empty string, not {value!r}")
        elif key == "stacks":
            if isinstance(value, list) and all(isinstance(stack, str) for stack in value):
                values[key] = list(value)
            else:
                errors.append(f"stacks must be a list of strings, not {value!r}")
        elif key == "agents":
            agents, agent_errors = parse_agents(value, "")
            errors.extend(agent_errors)
            if not agent_errors:
                values[key] = agents
        elif isinstance(value, bool):  # skip-speckit
            values[key] = value
        else:
            errors.append(f"skip-speckit must be true or false, not {value!r}")
    return values, errors


def merge(args: argparse.Namespace, answers: dict[str, object], agents: tuple[str, ...] | None) -> dict[str, object]:
    """Per parameter the flag if given, else the answers file's value, else None (`skip-speckit`: flag or file)."""
    flags = {"product": args.product, "target": args.target, "stacks": args.stack, "agents": agents}
    values = {key: flag if flag is not None else answers.get(key) for key, flag in flags.items()}
    values["skip-speckit"] = args.skip_speckit or bool(answers.get("skip-speckit", False))
    return values


def fail(title: str, errors: list[str]) -> None:
    print(f"[FAIL] factory init: {title}")
    for error in errors:
        print(f"  - {error}")


def interview(values: dict[str, object]) -> list[str]:
    """At a terminal: ask for each parameter not given yet (the product name, the stacks, the agent tools,
    the target); the errors of an invalid agent tools answer."""
    if values["product"] is None:
        values["product"] = ask("Product name (lower-case, e.g. formula-maker)")
    if values["stacks"] is None:
        available = sorted(p.parent.name for p in (CORE / "stacks").glob("*/stack.yaml") if p.parent.name != "common")
        values["stacks"] = ask(f"Stacks, space-separated (available: {', '.join(available) or 'none yet'})", "").split()
    if values["agents"] is None:
        answer = ask("Agent tools, comma-separated", ",".join(AGENT_TOOLS))
        agents, errors = agent_list(answer)
        if errors:
            return errors
        values["agents"] = agents
    if values["target"] is None:
        values["target"] = Path(ask("Target directory", f"ai-factory-{values['product']}"))
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", type=Path, nargs="?", help="new or empty directory for the product (answers key: target)")
    parser.add_argument("--answers", type=Path,
                        help=f"YAML file with the parameters by flag name ({', '.join(KEYS)}); a flag beats the file")
    parser.add_argument("--product", help="product name, e.g. formula-maker (repository ai-factory-<name>)")
    parser.add_argument("--ui", help=argparse.SUPPRESS)  # gone (ADR-0047): refused with a pointer to --stack
    parser.add_argument("--stack", action="append", default=None,
                        help="stack package from core/stacks (repeatable; replaces the file's stacks; default none)")
    parser.add_argument("--agents", default=None,
                        help=f"comma-separated agent tools the product is worked with (default: {','.join(AGENT_TOOLS)})")
    parser.add_argument("--skip-speckit", action="store_true", help="do not install Spec Kit (tests, offline)")
    args = parser.parse_args(argv)
    if args.ui is not None:
        print("[FAIL] factory init: --ui is gone (ADR-0047): the shape of the product follows from what its stacks provide; pass --stack")
        return USAGE

    answers: dict[str, object] = {}
    answer_errors: list[str] = []
    if args.answers is not None:
        answers, answer_errors = read_answers(args.answers)
    agents: tuple[str, ...] | None = None
    agent_errors: list[str] = []
    if args.agents is not None:
        agents, agent_errors = agent_list(args.agents)
    values = merge(args, answers, agents)
    missing = [key for key in REQUIRED if values[key] is None]
    terminal = sys.stdin.isatty()

    if answer_errors:
        fail(f"invalid --answers {args.answers}", answer_errors)
    if agent_errors:
        fail("invalid --agents", agent_errors)
    if missing and not terminal:
        print(MISSING)
        for key in missing:
            print(f"  - {REQUIRED[key]} (answers: {key})")
    if answer_errors or agent_errors or (missing and not terminal):
        return USAGE
    if missing:
        errors = interview(values)
        if errors:
            fail("invalid agent tools", errors)
            return USAGE

    target = Path(values["target"]).resolve()
    request = Request(str(values["product"]), tuple(values["stacks"] or ()), target, bool(values["skip-speckit"]),
                      values["agents"] or AGENT_TOOLS)
    warning = dirty_warning(CORE, core_commit(CORE))
    if warning:
        print(warning, file=sys.stderr)
    errors = init(CORE, request)
    if errors:
        print("[FAIL] factory init")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"[ok] factory init: {target}")
    print("Next: the maintainer follows docs/runbooks/bootstrap.md in the product (the GitHub")
    print("repository, a bootstrap issue, the first commit, main, the first push, the default branch).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
