"""CI job `Secrets`: core and the managed product CI stay the same (spec 168 FR-007; ADR-0057).

The product's job is core's job without the self-test step, so a fix or an upgrade of the
gitleaks pin cannot reach only one of them (docs/tech.md, "Pinned versions and upgrades").

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / ".github/workflows/ci.yml"
PRODUCT = ROOT / "stacks/common/managed/ci.yml"
SELF_TEST = "      - name: The scan catches a committed key"


def job(path: Path, name: str = "secrets") -> str:
    """The text of one job: from its `  <name>:` line to the next job or the end."""
    text = path.read_text()
    match = re.search(rf"^  {name}:\n(?:(?:    .*|)\n)+", text, re.MULTILINE)
    assert match, f"{path}: no job {name}"
    return match.group(0).rstrip("\n") + "\n"


def without_self_test(text: str) -> str:
    start = text.index(SELF_TEST)
    end = text.index("\n      - name: ", start + 1) + 1
    return text[:start] + text[end:]


class SecretsJob(unittest.TestCase):
    def test_product_job_is_core_job_without_the_self_test(self) -> None:
        self.assertEqual(job(PRODUCT), without_self_test(job(CORE)))

    def test_core_job_has_the_self_test(self) -> None:
        self.assertIn(SELF_TEST, job(CORE))
        self.assertNotIn(SELF_TEST, job(PRODUCT))

    def test_pin_is_a_version_and_a_sha256(self) -> None:
        body = job(CORE)
        self.assertRegex(body, r"GITLEAKS_VERSION: \d+\.\d+\.\d+\n")
        self.assertRegex(body, r"GITLEAKS_SHA256: [0-9a-f]{64} ")
        self.assertIn("sha256sum --check --strict", body)

    def test_both_rules_are_cited(self) -> None:
        for path in (CORE, PRODUCT):
            body = job(path)
            self.assertIn("(GR-SEC-001)", body, path)
            self.assertIn("(GR-SEC-002)", body, path)
            self.assertIn("python3 scripts/ci/check_env_files.py", body, path)


if __name__ == "__main__":
    unittest.main()
