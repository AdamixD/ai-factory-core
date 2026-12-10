#!/usr/bin/env python3
"""MUST coverage: every `MUST` guardrail has a check citing its ID where it applies (CI `MUST coverage`).

Constitution VI, ADR-0016 ("Enforcement"), ADR-0058 ("Coverage evidence"). The policies are
loaded with the generator's parser, so IDs are unique and the format is the one `factory sync`
reads. A rule's scope is its policy's `scope:` and the note of the rule
(`**MUST** (scope: provides:api) – …`, selector grammar of `generator/factory/scope.py`).

Layers and where a rule applies:
- `core` – this repository: rules of an `always` policy whose scopes select `kind:core` (a
  skill-loaded policy, `applies-to: [skill:<name>]`, counts as `always` everywhere, core ADR-0100);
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
  stack: `template/` and its managed test files, spec 303): a Python `def test…` or `class` whose name holds `gr_<dom>_<nnn>`
  (any case) when neither it nor an enclosing class has a decorator naming `skip` (read with
  `ast`), or the title of a TypeScript `it`, `test` or `describe` call in code (not in a comment
  or a string), optionally `.only`, `.concurrent` or `.sequential`, never `.skip`, `.todo` or
  `.fails`. In a git work tree only tracked and new unignored files are read.
The finders live in `generator/factory/evidence.py`, shared with the policies index of products.
Comments are never evidence. A check naming an ID no policy defines fails (a stale citation).

Usage: uv run --no-project --with pyyaml==6.0.4 --with skills-ref==0.1.1 python scripts/ci/check_must_coverage.py [--root DIR] [--list]
Exit code 0 = every MUST covered, 1 = problems, 2 = usage error.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

CORE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CORE / "generator"))

from factory.evidence import ID, Check, is_test_file, test_file_checks, test_files, workflow_checks  # noqa: E402
from factory.policies import Policy, Rule, load_policies  # noqa: E402

PREFIX = "MUST coverage:"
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


def rule_scope(rule: Rule) -> tuple[str, ...]:
    """The rule's selectors as policies.py parsed them; a rule without a scope note applies to the organisation."""
    return rule.scope or ("org",)


def applies(policy: Policy, scope: tuple[str, ...], layer: Layer, common: Layer) -> bool:
    if not (selects(policy.scope, layer) and selects(scope, layer)):
        return False
    always = policy.always or policy.skill is not None  # a skill-loaded policy applies like `always` (core ADR-0100)
    if layer.name == "core":
        return always
    if layer.name == "common":
        return always or set(policy.applies_to or ()) <= common.classes
    if always:
        return not (selects(policy.scope, common) and selects(scope, common))
    classes = set(policy.applies_to or ())
    return not classes <= common.classes and bool(classes & (layer.classes | common.classes))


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
        managed_code = [
            root / entry["from"]
            for entry in spec.get("managed") or []
            if isinstance(entry, dict) and "from" in entry and not str(entry.get("to", "")).startswith(WORKFLOWS)
            and is_test_file(Path(str(entry["from"])).name) and (root / entry["from"]).is_file()
        ]
        layer.tests = test_files(root, f"stacks/{name}/template") + managed_code
        if layer is not common:
            stacks.append(layer)
    return core, common, stacks


def step_checks(root: Path, layer: Layer, errors: list[str]) -> list[Check]:
    return [c for path in layer.workflows for c in workflow_checks(layer.name, path, str(path.relative_to(root)), errors)]


def test_checks(root: Path, layer: Layer, errors: list[str]) -> list[Check]:
    return [c for path in layer.tests for c in test_file_checks(layer.name, path, str(path.relative_to(root)), errors)]


def coverage(root: Path) -> tuple[dict[tuple[str, str], list[Check]], list[str]]:
    """((layer, rule ID) -> checks citing it, for every MUST where it applies; problems)."""
    policies, errors = load_policies(root)
    core, common, stacks = load_layers(root, errors)
    layers = [core, common, *stacks]
    checks = [c for layer in layers for c in step_checks(root, layer, errors) + test_checks(root, layer, errors)]
    defined = {rule.id for policy in policies for rule in policy.rules}
    for check in checks:
        for unknown in sorted(set(ID.findall(check.name)) - defined):
            errors.append(f"{check.where}: check {check.name!r} cites {unknown}, which no policy defines")
    result: dict[tuple[str, str], list[Check]] = {}
    for policy in policies:
        for rule in policy.rules:
            scope = rule_scope(rule)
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
