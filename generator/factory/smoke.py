"""Template smoke: run a stack's `smoke:` commands in a product made by init (ADR-0024)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable

from .profile import STACKS, load_stack, stack_options

Shell = Callable[[str, Path], int]


def bash(command: str, cwd: Path) -> int:
    return subprocess.run(["bash", "-c", command], cwd=cwd).returncode


def smoke(core: Path, stack: str, product: Path, shell: Shell = bash, log: Callable[[str], None] | None = None) -> list[str]:
    """Run the commands in order and stop at the first failure; returns errors."""
    errors: list[str] = []
    spec = load_stack(core, stack, errors)
    if spec is None:
        return errors
    options = stack_options(spec, STACKS / stack / "stack.yaml", errors)
    if not options.smoke:
        errors.append(f"{STACKS / stack / 'stack.yaml'}: no smoke commands")
    if errors:
        return errors
    workdir = product / spec["directory"]
    if not workdir.is_dir():
        return [f"{workdir} is missing: create the product with factory init --stack {stack}"]
    log = log or (lambda line: print(line, flush=True))
    for command in options.smoke:
        log(f"$ {command}  (in {workdir})")
        code = shell(command, workdir)
        if code != 0:
            return [f"{command!r} failed with exit code {code}"]
    return []
