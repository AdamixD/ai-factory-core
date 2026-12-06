#!/usr/bin/env python3
"""MUST coverage: every `MUST` guardrail has a check citing its ID where it applies (CI `MUST coverage`).

Constitution VI, ADR-0016 ("Enforcement"), ADR-0058 ("Coverage evidence"). The policies are
loaded with the generator's parser, so IDs are unique and the format is the one `factory sync`
reads. A rule's scope is its policy's `scope:` and the note of the rule
(`**MUST** (scope: provides:api) – …`, selector grammar of `generator/factory/scope.py`).

Layers and where a rule applies:
- `core` – this repository: rules of an `always` policy whose scopes select `kind:core`;
- `common` – the common layer every product receives: rules of an `always` policy whose scopes
  select a product, and rules of a policy whose file classes are all common-layer classes
  (`contract`, `data`);
- `<stack>` – each stack package: rules whose scopes select a product with this stack (its name,
  its `provides:`) when the policy's file classes meet the stack's or the common layer's
  classes; an `always` policy applies here only when its scopes select the stack and not the
  common layer. A `type:<name>` selector cannot be decided per stack and selects every product.

Evidence (ADR-0058): a check covers a rule when its name contains the ID –
- a CI step `name:` in the layer's workflows (core: `.github/workflows/*.yml`; common layer and
  stack: the `managed:` entries of `stack.yaml` copied to `.github/workflows/`);
- a test name in the layer's tests (core: `scripts/tests/`, `generator/tests/`; common layer and
  stack: `template/`): a Python `def test…` or `class` whose name holds `gr_<dom>_<nnn>`
  (any case) when neither it nor an enclosing class has a decorator naming `skip` (read with
  `ast`), or the title of a TypeScript `it`, `test` or `describe` call in code (not in a comment
  or a string), optionally `.only`, `.concurrent` or `.sequential`, never `.skip`, `.todo` or
  `.fails`. In a git work tree only tracked and new unignored files are read.
Comments are never evidence. A check naming an ID no policy defines fails (a stale citation).

Usage: uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py [--root DIR] [--list]
Exit code 0 = every MUST covered, 1 = problems, 2 = usage error.
"""

from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import yaml

CORE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CORE / "generator"))

from factory.policies import Policy, Rule, load_policies  # noqa: E402
from factory.scope import known_stacks, parse_scope  # noqa: E402

PREFIX = "MUST coverage:"
ID = re.compile(r"GR-[A-Z]{2,5}-\d{3}")
PY_ID = re.compile(r"gr_([a-z]{2,5})_(\d{3})", re.IGNORECASE)
TS_TITLE = re.compile(
    r"(?<![\w.$])(?:it|test|describe)(?:\.(?:only|concurrent|sequential))*\s*\(\s*([\"'`])((?:\\.|(?!\1).)*)\1"
)
TS_SUFFIXES = (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")
WORKFLOWS = ".github/workflows/"
CORE_TESTS = ("scripts/tests", "generator/tests")


@dataclass
class Layer:
    name: str
    kind: str
    stacks: tuple[str, ...] = ()
    provides: tuple[str, ...] = ()
    classes: frozenset[str] = frozenset()
    workflows: list[Path] = field(default_factory=list)
    tests: list[Path] = field(default_factory=list)


@dataclass(frozen=True)
class Check:
    layer: str
    where: str  # path:line
    name: str


def selects(selectors: tuple[str, ...], layer: Layer) -> bool:
    """Whether the selectors select this layer (a `type:` selector selects every product)."""
    for selector in selectors:
        key, _, name = selector.partition(":")
        if (
            key == "org"
            or (key == "kind" and name == layer.kind)
            or (key == "stack" and name in layer.stacks)
            or (key == "provides" and name in layer.provides)
            or (key == "type" and layer.kind == "product")
        ):
            return True
    return False


def rule_scope(policy: Policy, rule: Rule, stacks: set[str], errors: list[str]) -> tuple[str, ...]:
    if rule.scope_note is None:
        return ("org",)
    where = f"{policy.path.parent.name}/POLICY.md: {rule.id}"
    selectors, found = parse_scope(rule.scope_note[len("scope: ") :], stacks, where)
    errors.extend(found)
    return selectors


def applies(policy: Policy, scope: tuple[str, ...], layer: Layer, common: Layer) -> bool:
    if not (selects(policy.scope, layer) and selects(scope, layer)):
        return False
    if layer.name == "core":
        return policy.always
    if layer.name == "common":
        return policy.always or set(policy.applies_to or ()) <= common.classes
    if policy.always:
        return not (selects(policy.scope, common) and selects(scope, common))
    classes = set(policy.applies_to or ())
    return not classes <= common.classes and bool(classes & (layer.classes | common.classes))


def files_under(root: Path, base: str, suffixes: tuple[str, ...], prefix: str = "") -> list[Path]:
    """Files under `base`: in a git work tree the tracked and new unignored ones, else every file."""
    start = root / base
    if not start.is_dir():
        return []
    paths: list[Path] | None = None
    if (root / ".git").exists():
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", base],
                capture_output=True,
            )
        except FileNotFoundError:  # no git binary: fall back to every file
            listed = None
        if listed is not None and listed.returncode == 0:
            paths = [root / os.fsdecode(raw) for raw in listed.stdout.split(b"\0") if raw]
    if paths is None:
        paths = [p for p in start.rglob("*") if p.is_file()]
    return sorted(
        p for p in paths
        if p.is_file() and "node_modules" not in p.parts and p.name.startswith(prefix) and p.name.endswith(suffixes)
    )


def test_files(root: Path, base: str) -> list[Path]:
    return files_under(root, base, (".py",), "test_") + files_under(root, base, TS_SUFFIXES)


def load_layers(root: Path, errors: list[str]) -> tuple[Layer, Layer, list[Layer]]:
    core = Layer("core", "core", workflows=sorted((root / WORKFLOWS).glob("*.yml")),
                 tests=[f for base in CORE_TESTS for f in test_files(root, base)])
    common = Layer("common", "product")
    stacks: list[Layer] = []
    for spec_path in sorted((root / "stacks").glob("*/stack.yaml")):
        name = spec_path.parent.name
        try:
            spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            errors.append(f"{spec_path.relative_to(root)}: not valid YAML: {exc}")
            continue
        workflows = [
            root / entry["from"]
            for entry in spec.get("managed") or []
            if isinstance(entry, dict) and str(entry.get("to", "")).startswith(WORKFLOWS) and "from" in entry
        ]
        layer = common if name == "common" else Layer(name, "product", (name,), tuple(spec.get("provides") or ()))
        layer.classes = frozenset((spec.get("file-classes") or {}).keys())
        layer.workflows = workflows
        layer.tests = test_files(root, f"stacks/{name}/template")
        if layer is not common:
            stacks.append(layer)
    return core, common, stacks


def step_checks(root: Path, layer: Layer, errors: list[str]) -> list[Check]:
    checks: list[Check] = []
    for path in layer.workflows:
        where = path.relative_to(root)
        try:
            text = path.read_text(encoding="utf-8")
            workflow = yaml.safe_load(text) or {}
        except (OSError, yaml.YAMLError) as exc:
            errors.append(f"{where}: cannot read the workflow: {exc}")
            continue
        lines = text.splitlines()
        for job in (workflow.get("jobs") or {}).values():
            for step in (job or {}).get("steps") or []:
                name = str(step.get("name", "")) if isinstance(step, dict) else ""
                if ID.search(name):
                    line = next((i for i, text in enumerate(lines, 1) if name in text), 0)
                    checks.append(Check(layer.name, f"{where}:{line}", name))
    return checks


def ts_code(text: str) -> tuple[str, set[int]]:
    """The text with comments blanked (newlines kept) and the offsets inside string literals."""
    out = list(text)
    strings: set[int] = set()
    i, n = 0, len(text)
    while i < n:
        two = text[i : i + 2]
        if two in ("//", "/*"):
            end = text.find("\n" if two == "//" else "*/", i + 2)
            end = n if end == -1 else (end if two == "//" else end + 2)
            for j in range(i, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        elif text[i] in "\"'`":
            quote, j = text[i], i + 1
            while j < n and text[j] != quote and not (quote != "`" and text[j] == "\n"):
                j += 2 if text[j] == "\\" else 1
            strings.update(range(i + 1, j))
            i = j + 1
        else:
            i += 1
    return "".join(out), strings


def skipped(node: ast.AST) -> bool:
    return any("skip" in ast.unparse(d).lower() for d in getattr(node, "decorator_list", ()))


def python_checks(layer: str, where: str, tree: ast.Module) -> list[Check]:
    """Test functions and classes named with a rule ID, unless they or a class around them are skipped."""
    checks: list[Check] = []

    def visit(node: ast.AST, inside_skipped: bool) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                off = inside_skipped or skipped(child)
                is_test = isinstance(child, ast.ClassDef) or child.name.startswith("test")
                ids = [f"GR-{d.upper()}-{n}" for d, n in PY_ID.findall(child.name)]
                if ids and is_test and not off:
                    checks.append(Check(layer, f"{where}:{child.lineno}", " ".join(ids) + f" ({child.name})"))
                visit(child, off)

    visit(tree, False)
    return checks


def test_checks(root: Path, layer: Layer, errors: list[str]) -> list[Check]:
    checks: list[Check] = []
    for path in layer.tests:
        where = path.relative_to(root)
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            try:
                with warnings.catch_warnings():  # a test file's own warnings (escapes) are not ours
                    warnings.simplefilter("ignore")
                    tree = ast.parse(text, filename=str(where))
            except SyntaxError as exc:
                errors.append(f"{where}:{exc.lineno}: cannot parse the test file: {exc.msg}")
                continue
            checks += python_checks(layer.name, str(where), tree)
            continue
        code, strings = ts_code(text)
        for match in TS_TITLE.finditer(code):
            if match.start() not in strings and ID.search(match.group(2)):
                number = code.count("\n", 0, match.start()) + 1
                checks.append(Check(layer.name, f"{where}:{number}", match.group(2)))
    return checks


def coverage(root: Path) -> tuple[dict[tuple[str, str], list[Check]], list[str]]:
    """((layer, rule ID) -> checks citing it, for every MUST where it applies; problems)."""
    policies, errors = load_policies(root)
    core, common, stacks = load_layers(root, errors)
    layers = [core, common, *stacks]
    names = known_stacks(root)
    checks = [c for layer in layers for c in step_checks(root, layer, errors) + test_checks(root, layer, errors)]
    defined = {rule.id for policy in policies for rule in policy.rules}
    for check in checks:
        for unknown in sorted(set(ID.findall(check.name)) - defined):
            errors.append(f"{check.where}: check {check.name!r} cites {unknown}, which no policy defines")
    result: dict[tuple[str, str], list[Check]] = {}
    for policy in policies:
        for rule in policy.rules:
            scope = rule_scope(policy, rule, names, errors)
            if rule.severity != "MUST":
                continue
            for layer in layers:
                if applies(policy, scope, layer, common):
                    result[(layer.name, rule.id)] = [
                        c for c in checks if c.layer == layer.name and rule.id in ID.findall(c.name)
                    ]
    for (layer, rule_id), found in sorted(result.items()):
        if not found:
            errors.append(
                f"{rule_id} applies to layer {layer} but no CI step or test of that layer is named with the ID "
                "(a comment is not evidence; ADR-0058)"
            )
    return result, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root (default: the current directory)")
    parser.add_argument("--list", action="store_true", help="print every layer, rule and the checks that cover it")
    args = parser.parse_args(argv)
    result, errors = coverage(args.root.resolve())
    if args.list:
        for (layer, rule_id), found in sorted(result.items()):
            cited = "; ".join(f"{c.name} [{c.where}]" for c in found) or "NONE"
            print(f"{layer:8} {rule_id}  {cited}")
    for error in errors:
        print(f"::error::{PREFIX} {error}")
    if errors:
        return 1
    layers = sorted({layer for layer, _ in result})
    print(f"{PREFIX} {len(result)} rule-layer pairs covered ({', '.join(layers)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
