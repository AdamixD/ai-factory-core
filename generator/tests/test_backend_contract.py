"""The backend contract (ADR-0047 rule 6): every package providing `api` declares each proof.

The keys come from the table "The backend contract" in `stacks/README.md`; each package that
provides `api` maps every key in `backend-contract:` to a file of the package, or to
`{pending: "#<issue>"}` while an open item adds the proof (spec 195, plan decision 15).
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

CORE = Path(__file__).resolve().parents[2]
STACKS = CORE / "stacks"
ROW = re.compile(r"^\| `([a-z-]+)` \|", re.MULTILINE)
PENDING = re.compile(r"^#[1-9][0-9]*$")


def contract_keys(readme: str) -> list[str]:
    section = readme.split("## The backend contract", 1)[1].split("\n## ", 1)[0]
    return ROW.findall(section)


def problems(package: Path, keys: list[str]) -> list[str]:
    spec = yaml.safe_load((package / "stack.yaml").read_text(encoding="utf-8"))
    if "api" not in (spec.get("provides") or []):
        return []
    declared = spec.get("backend-contract")
    if not isinstance(declared, dict):
        return [f"{package.name}: provides api but has no backend-contract mapping"]
    found = [f"{package.name}: backend-contract lacks {key!r}" for key in keys if key not in declared]
    found += [f"{package.name}: backend-contract has unknown key {key!r}" for key in declared if key not in keys]
    smoke = [str(command) for command in spec.get("smoke") or []]
    for key, value in declared.items():
        if isinstance(value, dict) and set(value) == {"pending"}:
            if not PENDING.match(str(value["pending"])):
                found.append(f"{package.name}: {key} is pending without an issue (#<number>)")
            continue
        if not isinstance(value, dict) or set(value) != {"file", "step"}:
            found.append(f"{package.name}: {key} must be {{file: <path>, step: <smoke command>}} or {{pending: \"#<issue>\"}}")
            continue
        if not (package / str(value["file"])).is_file():
            found.append(f"{package.name}: {key} names {value['file']!r}, which is not a file of the package")
        if value["step"] not in smoke:
            found.append(f"{package.name}: {key} names the step {value['step']!r}, which its smoke does not run")
    return found


class BackendContract(unittest.TestCase):
    def test_the_readme_lists_the_proofs(self) -> None:
        keys = contract_keys((STACKS / "README.md").read_text(encoding="utf-8"))
        self.assertIn("contract-gates", keys)
        self.assertIn("compose-db", keys)
        self.assertEqual(len(keys), len(set(keys)))

    def test_every_backend_package_declares_every_proof(self) -> None:
        keys = contract_keys((STACKS / "README.md").read_text(encoding="utf-8"))
        backends = [p for p in sorted(STACKS.iterdir()) if (p / "stack.yaml").is_file() and p.name != "common"]
        self.assertTrue(any("api" in (yaml.safe_load((p / "stack.yaml").read_text()).get("provides") or []) for p in backends))
        for package in backends:
            with self.subTest(package=package.name):
                self.assertEqual(problems(package, keys), [])

    def test_a_missing_proof_is_named(self) -> None:
        import tempfile

        keys = ["contract-gates", "compose-db"]
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "backend"
            package.mkdir()
            (package / "gates.py").write_text("")
            (package / "stack.yaml").write_text(
                "provides: [api]\nsmoke: [run gates]\nbackend-contract:\n"
                "  contract-gates: {file: gates.py, step: run gates}\n  vectors: {pending: soon}\n"
            )
            self.assertEqual(
                problems(package, keys),
                [
                    "backend: backend-contract lacks 'compose-db'",
                    "backend: backend-contract has unknown key 'vectors'",
                    "backend: vectors is pending without an issue (#<number>)",
                ],
            )

    def test_a_proof_that_the_smoke_never_runs_is_named(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "backend"
            package.mkdir()
            (package / "gates.py").write_text("")
            (package / "stack.yaml").write_text(
                "provides: [api]\nsmoke: [uv run pytest]\nbackend-contract:\n"
                "  contract-gates: {file: gates.py, step: run gates}\n  compose-db: {file: missing.yaml, step: uv run pytest}\n"
            )
            self.assertEqual(
                problems(package, ["contract-gates", "compose-db"]),
                [
                    "backend: contract-gates names the step 'run gates', which its smoke does not run",
                    "backend: compose-db names 'missing.yaml', which is not a file of the package",
                ],
            )


if __name__ == "__main__":
    unittest.main()
