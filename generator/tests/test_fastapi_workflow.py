"""The managed workflow of the `fastapi` package runs the contract tests through the gates only (#396).

`pytest` keeps the last `-m` it is given, so a step's own `-m` replaces the template's
`addopts = -m 'not contract'`. The canon test (gate 3, ADR-0050) must stay with
`scripts/gates.py behaviour`, which skips it while every operation of the canon is planned
(`x-planned`): collected anywhere else, schemathesis gets no operation at P3 of an API-only product
and fails `API database`.
"""

from __future__ import annotations

import re
import shlex
import tomllib
import unittest
from pathlib import Path

import yaml

CORE = Path(__file__).resolve().parents[2]
PACKAGE = CORE / "stacks" / "fastapi"
WORKFLOW = PACKAGE / "managed" / "fastapi.yml"
CANON_TEST = PACKAGE / "managed" / "api" / "tests" / "contract" / "test_canon.py"
PYPROJECT = PACKAGE / "template" / "pyproject.toml"
WORDS = {"and", "or", "not"}
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
EXPRESSION = re.compile(rf"{NAME.pattern}|[()\s]")


def selected(expression: str, markers: set[str]) -> bool:
    """Whether pytest's `-m` expression selects a test carrying `markers`."""
    if not expression.strip():
        return True
    tokens = EXPRESSION.findall(expression)
    if "".join(tokens) != expression:
        raise ValueError(f"not a marker expression of names, and, or, not and parentheses: {expression!r}")
    python = "".join(str(t in markers) if NAME.fullmatch(t) and t not in WORDS else t for t in tokens)
    return bool(eval(python, {"__builtins__": {}}))  # noqa: S307 - checked above: True, False, and, or, not, parentheses


def marker_expression(command: list[str], default: str) -> str:
    """The `-m` expression pytest applies: the last one given, else the one of `addopts`."""
    found = default
    for index, word in enumerate(command):
        if word == "-m" and index + 1 < len(command):
            found = command[index + 1]
        elif word.startswith("-m") and len(word) > 2:
            found = word[2:]
    return found


def addopts_expression() -> str:
    addopts = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["tool"]["pytest"]["ini_options"]["addopts"]
    return marker_expression(shlex.split(addopts), "")


def pytest_steps(workflow: dict) -> list[tuple[str, list[str]]]:
    """(job name, command) for every `pytest` invocation of the workflow."""
    found = []
    for job in (workflow.get("jobs") or {}).values():
        for step in job.get("steps") or []:
            for line in str(step.get("run") or "").replace("\\\n", " ").splitlines():
                words = shlex.split(line, comments=True)
                if "pytest" in words:
                    found.append((str(job.get("name")), words))
    return found


def canon_markers() -> set[str]:
    line = re.search(r"^pytestmark = \[(.*)\]$", CANON_TEST.read_text(encoding="utf-8"), re.MULTILINE)
    assert line, "test_canon.py declares its markers in one pytestmark line"
    return set(re.findall(r"pytest\.mark\.([a-z_]+)", line[1]))


class ContractTestsRunThroughTheGatesOnly(unittest.TestCase):
    def test_the_expression_reader_follows_pytest(self) -> None:
        self.assertEqual(marker_expression(["uv", "run", "pytest", "-m", "db"], "not contract"), "db")
        self.assertEqual(marker_expression(["pytest"], "not contract"), "not contract")
        self.assertFalse(selected("db and not contract", {"db", "contract"}))
        self.assertTrue(selected("db and not contract", {"db"}))
        self.assertTrue(selected("not (db or contract)", set()))
        self.assertTrue(selected("", {"db"}), "no -m selects every test")
        with self.assertRaises(ValueError):
            selected("db + 1", {"db"})

    def test_a_continued_line_is_one_command(self) -> None:
        workflow = {"jobs": {"x": {"name": "X", "steps": [{"run": "uv run pytest \\\n  -m 'db and not contract'\n"}]}}}
        self.assertEqual(pytest_steps(workflow), [("X", ["uv", "run", "pytest", "-m", "db and not contract"])])

    def test_the_canon_test_is_a_contract_test_on_the_database(self) -> None:
        self.assertEqual(canon_markers(), {"contract", "db"})
        self.assertFalse(selected(addopts_expression(), canon_markers()), "addopts leaves contract tests out")

    def test_no_workflow_step_collects_a_contract_test(self) -> None:
        workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        steps = pytest_steps(workflow)
        self.assertTrue(steps, "the workflow runs pytest")
        default = addopts_expression()
        for job, command in steps:
            expression = marker_expression(command, default)
            for markers in (canon_markers(), {"contract"}):
                with self.subTest(job=job, command=" ".join(command), markers=sorted(markers)):
                    self.assertFalse(
                        selected(expression, markers),
                        "gate 3 runs the contract tests (scripts/gates.py behaviour); exclude `contract` here",
                    )

    def test_the_database_job_still_runs_the_database_tests(self) -> None:
        workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        default = addopts_expression()
        database = [cmd for job, cmd in pytest_steps(workflow) if job == "API database"]
        self.assertTrue(database)
        self.assertTrue(all(selected(marker_expression(cmd, default), {"db"}) for cmd in database))


if __name__ == "__main__":
    unittest.main()
