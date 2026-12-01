"""The UX standard and the aesthetic rules are checkable (spec 063 FR-008, FR-009, SC-003; ADR-0036).

`design/UX.md` holds rules `### UX-<AREA>-<NN> <title>` with the fields Rule, Source,
Implemented by and Checked by; the section "Aesthetic rules" of `design/DESIGN.md` holds E1–E10
with Rule, Implemented by and Checked by. Every check named `unit: <file> › <title>` or
`e2e: <file> › <title>` must be a test of the `react` stack with that title, so a rule never
points at a test that does not exist; the other checks say `review (#61)`.
"""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass, field
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
UX = CORE / "design/UX.md"
DESIGN = CORE / "design/DESIGN.md"
HEADING = re.compile(r"^### (UX-([A-Z]+)-(\d{2})|E(\d+)) (\S.*)$")
FIELD = re.compile(r"^\*\*(Rule|Source|Implemented by|Checked by):\*\* (.+)$")
CHECK = re.compile(r"^(unit|e2e): (web/\S+) › (.+)$")
GOVUK = re.compile(r"^GOV\.UK Design System – .+ \(adapted, OGL v3\.0\): https://design-system\.service\.gov\.uk/\S+/$")
CARBON = re.compile(r"^Carbon Design System – .+ \(paraphrased\): https://carbondesignsystem\.com/\S+$")
OGL = "Contains public sector information licensed under\n  the Open Government Licence v3.0"
UX_AREAS = {"FORM", "ACT", "FEED", "STATE", "TABLE", "FILTER", "NAV", "TEXT"}
UX_FIELDS = ("Rule", "Source", "Implemented by", "Checked by")
E_FIELDS = ("Rule", "Implemented by", "Checked by")


@dataclass
class Rule:
    title: str
    headings: int = 0  # how many headings use this ID (more than one is a duplicate)
    fields: dict[str, str] = field(default_factory=dict)

    def get(self, name: str) -> str:
        return self.fields.get(name, "")


def parse(text: str) -> dict[str, Rule]:
    """Rules by ID with their fields (a rule ends at the next heading)."""
    rules: dict[str, Rule] = {}
    current: Rule | None = None
    for line in text.splitlines():
        if line.startswith("#"):
            match = HEADING.match(line)
            current = rules.setdefault(match.group(1), Rule(match.group(5))) if match else None
            if current is not None:
                current.headings += 1
            continue
        found = FIELD.match(line)
        if current is not None and found:
            current.fields[found.group(1)] = found.group(2).strip()
    return rules


def source_file(path: str) -> Path:
    """A product path (`web/…`) of a test, as the file it comes from in core."""
    rel = path.removeprefix("web/")
    for product, core in (("src/components/blocks/", "stacks/react/catalogue/blocks/"), ("src/components/ui/", "stacks/react/catalogue/ui/")):
        if rel.startswith(product):
            return CORE / core / rel.removeprefix(product)
    return CORE / "stacks/react/template" / rel


def check_problems(checks: str) -> list[str]:
    problems: list[str] = []
    for check in (part.strip() for part in checks.split(";")):
        if check == "review (#61)":
            continue
        match = CHECK.match(check)
        if not match:
            problems.append(f"{check!r}: not 'unit: web/<file> › <title>', 'e2e: …' or 'review (#61)'")
            continue
        kind, path, title = match.groups()
        file = source_file(path)
        if kind == "e2e" and not path.startswith("web/e2e/"):
            problems.append(f"{check!r}: end-to-end tests live in web/e2e/")
        if not file.is_file():
            problems.append(f"{check!r}: {file.relative_to(CORE)} does not exist")
            continue
        text = file.read_text(encoding="utf-8")
        # a test's title: the first argument of it(…) or test(…), or a `name:` line of a case table
        titled = re.compile(r"(?:\b(?:it|test)\(\s*|^\s*name:\s*)([\"'`])" + re.escape(title) + r"\1", re.M)
        if not titled.search(text):
            problems.append(f"{check!r}: no test titled {title!r} in {file.relative_to(CORE)}")
    return problems


def rule_problems(rules: dict[str, Rule], fields: tuple[str, ...]) -> list[str]:
    problems: list[str] = []
    for rule_id, rule in rules.items():
        if rule.headings != 1:
            problems.append(f"{rule_id}: listed {rule.headings} times")
        for name in fields:
            if not rule.get(name):
                problems.append(f"{rule_id}: no {name}")
        if not re.search(r"\b(MUST|SHOULD)\b", rule.get("Rule")):
            problems.append(f"{rule_id}: the rule is not phrased with MUST, MUST NOT or SHOULD")
        problems += [f"{rule_id}: {p}" for p in check_problems(rule.get("Checked by"))]
    return problems


def ux_problems(text: str) -> list[str]:
    rules = parse(text)
    problems = rule_problems(rules, UX_FIELDS)
    areas = {rule_id.split("-")[1] for rule_id in rules}
    if missing := UX_AREAS - areas:
        problems.append(f"areas without rules: {', '.join(sorted(missing))}")
    if unknown := areas - UX_AREAS:
        problems.append(f"unknown areas: {', '.join(sorted(unknown))}")
    for rule_id, rule in rules.items():
        for source in (part.strip() for part in rule.get("Source").split(";")):
            if not (source == "AI Factory" or GOVUK.match(source) or CARBON.match(source)):
                problems.append(f"{rule_id}: source {source!r} is not GOV.UK (adapted, OGL v3.0), Carbon (paraphrased) or AI Factory")
    if "GOV.UK Design System" in text and OGL not in text:
        problems.append("rules adapted from GOV.UK need the OGL v3.0 attribution statement")
    return problems


def aesthetic_problems(text: str) -> list[str]:
    section = text.split("\n## Aesthetic rules\n", 1)
    if len(section) != 2:
        return ["DESIGN.md has no section 'Aesthetic rules'"]
    rules = parse(section[1].split("\n## ", 1)[0])
    problems = rule_problems(rules, E_FIELDS)
    expected = [f"E{n}" for n in range(1, 11)]
    if list(rules) != expected:
        problems.append(f"aesthetic rules must be {', '.join(expected)} in order, found {', '.join(rules)}")
    return problems


class DesignRules(unittest.TestCase):
    def test_ux_standard_is_complete_and_checkable(self) -> None:
        self.assertEqual(ux_problems(UX.read_text(encoding="utf-8")), [])

    def test_aesthetic_rules_are_complete_and_checkable(self) -> None:
        self.assertEqual(aesthetic_problems(DESIGN.read_text(encoding="utf-8")), [])

    def test_every_automated_rule_names_a_check(self) -> None:
        rules = parse(UX.read_text(encoding="utf-8"))
        automated = [rule_id for rule_id, rule in rules.items() if rule.get("Checked by") != "review (#61)"]
        self.assertGreaterEqual(len(automated), len(rules) * 2 // 3, "most rules are checked automatically")


RULE = """### UX-FORM-01 Validate on submit
**Rule:** Validation MUST run on submit.
**Source:** AI Factory
**Implemented by:** `FormPage`
**Checked by:** {check}
"""


class SeededViolations(unittest.TestCase):
    """Each check of this module fails on a broken rule."""

    def problems(self, text: str) -> list[str]:
        return rule_problems(parse(text), UX_FIELDS)

    def test_a_valid_rule_passes(self) -> None:
        check = "unit: web/src/components/blocks/form-page/form-page.test.tsx › shows the pending state and submits once"
        self.assertEqual(self.problems(RULE.format(check=check)), [])

    def test_a_missing_test_fails(self) -> None:
        check = "unit: web/src/components/blocks/form-page/form-page.test.tsx › validates the weather"
        self.assertIn("no test titled", "\n".join(self.problems(RULE.format(check=check))))

    def test_a_missing_file_fails(self) -> None:
        self.assertIn("does not exist", "\n".join(self.problems(RULE.format(check="e2e: web/e2e/nothing.spec.ts › x"))))

    def test_a_malformed_check_fails(self) -> None:
        self.assertIn("not 'unit:", "\n".join(self.problems(RULE.format(check="manual testing"))))

    def test_a_missing_field_and_a_duplicate_id_fail(self) -> None:
        text = RULE.format(check="review (#61)").replace("**Source:** AI Factory\n", "") * 2
        problems = "\n".join(self.problems(text))
        self.assertIn("no Source", problems)
        self.assertIn("listed 2 times", problems)

    def test_a_rule_without_must_fails(self) -> None:
        text = RULE.format(check="review (#61)").replace("MUST run", "runs")
        self.assertIn("not phrased with MUST", "\n".join(self.problems(text)))

    def test_a_quoted_string_that_is_not_a_test_title_fails(self) -> None:
        # "Create task" is a string in form-page.test.tsx (a button name), not a test title
        check = "unit: web/src/components/blocks/form-page/form-page.test.tsx › Create task"
        self.assertIn("no test titled", "\n".join(self.problems(RULE.format(check=check))))

    def test_an_unattributed_govuk_source_fails(self) -> None:
        text = RULE.format(check="review (#61)").replace(
            "AI Factory", "GOV.UK Design System – Validation (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/validation/"
        )
        self.assertIn("OGL v3.0 attribution", "\n".join(ux_problems(text)))

    def test_a_quoted_carbon_source_fails(self) -> None:
        text = RULE.format(check="review (#61)").replace("AI Factory", "Carbon: filtering")
        self.assertIn("is not GOV.UK", "\n".join(ux_problems(text)))

    def test_missing_aesthetic_rules_fail(self) -> None:
        self.assertIn("E1, E2", "\n".join(aesthetic_problems("\n## Aesthetic rules\n\n### E1 Tokens\n**Rule:** MUST.\n")))


if __name__ == "__main__":
    unittest.main()
