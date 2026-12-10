"""The managed workflow of the `fastapi` package: contract tests through the gates only (#396), the Blob emulator opt-in (T-74).

`pytest` keeps the last `-m` it is given, so a step's own `-m` replaces the template's
`addopts = -m 'not contract'`. The canon test (gate 3, ADR-0050) must stay with
`scripts/gates.py behaviour`, which skips it while every operation of the canon is planned
(`x-planned`): collected anywhere else, schemathesis gets no operation at P3 of an API-only product
and fails `API database`.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import yaml

CORE = Path(__file__).resolve().parents[2]
PACKAGE = CORE / "stacks" / "fastapi"
WORKFLOW = PACKAGE / "managed" / "fastapi.yml"
CANON_TEST = PACKAGE / "managed" / "api" / "tests" / "contract" / "test_canon.py"
PYPROJECT = PACKAGE / "template" / "pyproject.toml"
COMPOSE = PACKAGE / "managed" / "compose.yaml"
TEMPLATE_LOCK = PACKAGE / "template" / "uv.lock"
GOLDEN = PACKAGE / "golden" / "golden.py"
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


def golden():
    """golden.py as a module: its step name and its reader of a workflow step's script."""
    spec = importlib.util.spec_from_file_location("fastapi_golden", GOLDEN)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BlobEmulatorIsOptIn(unittest.TestCase):
    """The Azurite service of the managed compose file and the step of `API database` (core T-74)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.compose = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))
        cls.workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        cls.golden = golden()

    def blob_steps(self) -> list[tuple[str, int, dict]]:
        found = []
        for job in self.workflow["jobs"].values():
            for index, step in enumerate(job.get("steps") or []):
                if "azurite" in str(step.get("run") or ""):
                    found.append((str(job.get("name")), index, step))
        return found

    def test_the_service_is_under_the_profile_blob_and_pinned(self) -> None:
        service = self.compose["services"]["azurite"]
        self.assertEqual(service["profiles"], ["blob"])
        self.assertRegex(service["image"], r"^mcr\.microsoft\.com/azure-storage/azurite:[0-9.]+@sha256:[0-9a-f]{64}$")
        self.assertEqual(service["command"][0], "azurite-blob", "the Blob service only")
        self.assertIn("--inMemoryPersistence", service["command"])
        self.assertEqual(service["ports"], ["${BLOB_PORT:-10000}:10000"])
        self.assertIn("test", service["healthcheck"], "`up --wait` needs a health check")
        self.assertNotIn("volumes", service)

    def test_its_comment_tells_a_product_how_to_opt_in(self) -> None:
        """AC US4/1: the comment above the service is what a synced product reads."""
        lines = COMPOSE.read_text(encoding="utf-8").splitlines()
        service = lines.index("  azurite:")
        start = service
        while lines[start - 1].lstrip().startswith("#"):
            start -= 1
        comment = " ".join(line.strip().lstrip("#").strip() for line in lines[start:service])
        for fragment in (
            "profile `blob`",
            "locks `azure-storage-blob` in api/uv.lock",
            "`API database`",
            "`up -d --wait db idp azurite`",
            "`--profile blob down`",
            "BLOB_CONNECTION_STRING=UseDevelopmentStorage=true",
            "BLOB_CONTAINER",
            "BLOB_ACCOUNT_URL",
            "US-31",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, comment)

    def test_the_default_services_start_without_it(self) -> None:
        for name in ("db", "idp"):
            self.assertNotIn("profiles", self.compose["services"][name])
        for name, service in self.compose["services"].items():
            self.assertNotIn("azurite", service.get("depends_on") or {}, name)

    def test_only_api_database_starts_it_before_the_db_tests(self) -> None:
        steps = self.blob_steps()
        self.assertEqual([job for job, _, _ in steps], ["API database"])
        _, index, step = steps[0]
        self.assertEqual(step["name"], self.golden.BLOB_STEP, "golden.py runs this step by its name")
        self.assertEqual(step.get("if"), "needs.scope.outputs.api != 'skip'")
        self.assertIn("docker compose -f compose.yaml up -d --wait azurite", step["run"])
        database = next(job for job in self.workflow["jobs"].values() if job.get("name") == "API database")
        tests = next(i for i, s in enumerate(database["steps"]) if "pytest" in str(s.get("run") or ""))
        install = next(i for i, s in enumerate(database["steps"]) if s.get("name") == "Install from the lock file")
        self.assertLess(install, index)
        self.assertLess(index, tests)
        self.assertNotIn("azurite", str(database.get("services")), "compose is the one pin")

    def test_golden_reads_the_same_script(self) -> None:
        _, _, step = self.blob_steps()[0]
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertEqual(self.golden.workflow_step(text, self.golden.BLOB_STEP), step["run"])
        with self.assertRaises(ValueError):
            self.golden.workflow_step(text, "no such step")

    def run_step(self, lock: str) -> tuple[subprocess.CompletedProcess[str], str, str]:
        """The step's script as the runner runs it (bash -e), with a `docker` that records its arguments."""
        _, _, step = self.blob_steps()[0]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "bin").mkdir()
            docker = root / "bin" / "docker"
            docker.write_text(f'#!/bin/sh\necho "$*" >> "{root / "calls"}"\n', encoding="utf-8")
            docker.chmod(docker.stat().st_mode | stat.S_IXUSR)
            (root / "uv.lock").write_text(lock, encoding="utf-8")
            (root / "github_env").touch()
            env = {**os.environ, "PATH": f"{root / 'bin'}{os.pathsep}{os.environ['PATH']}", "GITHUB_ENV": str(root / "github_env")}
            result = subprocess.run(["bash", "-e", "-c", step["run"]], cwd=root, env=env, capture_output=True, text=True, check=False)
            calls = (root / "calls").read_text(encoding="utf-8") if (root / "calls").exists() else ""
            return result, calls, (root / "github_env").read_text(encoding="utf-8")

    def test_a_lock_with_the_blob_sdk_starts_the_emulator(self) -> None:
        lock = TEMPLATE_LOCK.read_text(encoding="utf-8") + '\n[[package]]\nname = "azure-storage-blob"\nversion = "12.31.1"\n'
        result, calls, github_env = self.run_step(lock)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, "compose -f compose.yaml up -d --wait azurite\n")
        self.assertEqual(github_env, "BLOB_CONNECTION_STRING=UseDevelopmentStorage=true\n")

    def test_the_template_lock_starts_nothing(self) -> None:
        for lock in (TEMPLATE_LOCK.read_text(encoding="utf-8"), '[[package]]\nname = "azure-storage-blob-extra"\n'):
            result, calls, github_env = self.run_step(lock)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((calls, github_env), ("", ""))
            self.assertIn("no Blob emulator", result.stdout)


if __name__ == "__main__":
    unittest.main()
