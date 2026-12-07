"""The process rules module and the copies pinned to it (spec 203 FR-001, FR-003, FR-004; plan D1, D2).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

CI = Path(__file__).resolve().parents[1] / "ci"
ROOT = CI.parents[1]
sys.path.insert(0, str(CI))
import check_catalogue_changes as catalogue  # noqa: E402
import process_rules as rules  # noqa: E402
import sync_exemption  # noqa: E402

BRANCH_SCRIPT = ROOT / "speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def exempt_helper(exempt: bool) -> SimpleNamespace:
    return SimpleNamespace(exemption=lambda base, head, head_branch: (exempt, "reason"))


class BranchNames(unittest.TestCase):
    def test_accepts_work_branches(self) -> None:
        for name, parsed in (("feat/42-formula-versions", ("feat", 42)),
                             ("chore/204-release-v0.2.0", ("chore", 204)),
                             ("sync/57-core-v0.2.0", ("sync", 57)),
                             ("hotfix/9-crash", ("hotfix", 9)),
                             ("fix/7-a-1.2.3-b", ("fix", 7))):
            with self.subTest(name=name):
                self.assertTrue(rules.BRANCH.match(name))
                self.assertEqual(rules.parse_branch(name), parsed)

    def test_slug_group(self) -> None:
        self.assertEqual(rules.BRANCH.match("chore/204-release-v0.2.0").group(3), "release-v0.2.0")

    def test_rejects_other_names(self) -> None:
        for name in ("feat/042-x", "feat/0-x", "Feat/4-x", "feat/4-X", "feature/4-x", "release/4-x",
                     "feat/4-", "feat/4-a--b", "feat/4-a.b", "feat/x", "develop", "main", "", None):
            with self.subTest(name=name):
                self.assertIsNone(rules.parse_branch(name))

    def test_branch_base(self) -> None:
        self.assertEqual(rules.branch_base("hotfix"), "main")
        for branch_type in rules.BRANCH_TYPES:
            if branch_type != "hotfix":
                self.assertEqual(rules.branch_base(branch_type), "develop")

    def test_created_types_are_branch_types_without_sync(self) -> None:
        self.assertEqual(rules.CREATED_TYPES, tuple(t for t in rules.BRANCH_TYPES if t != "sync"))

    def test_allowed_types_cover_every_branch_type(self) -> None:
        self.assertEqual(set(rules.ALLOWED_TYPES), set(rules.BRANCH_TYPES))

    def test_sync_branch(self) -> None:
        match = rules.SYNC_BRANCH.match("sync/57-core-v0.2.0")
        self.assertEqual(match.groups(), ("57", "0.2.0"))
        for name in ("sync/core-v0.2.0", "sync/core-0.2.0", "sync/057-core-v0.2.0", "sync/57-core-0.2.0", "sync/57-x"):
            with self.subTest(name=name):
                self.assertIsNone(rules.SYNC_BRANCH.match(name))
        self.assertEqual(rules.parse_branch("sync/12-x"), ("sync", 12))  # a valid name, never exempt


class SpecDirectories(unittest.TestCase):
    def test_new_spec_dirs(self) -> None:
        changed = ["specs/203-x/spec.md", "specs/203-x/sub/a.md", "specs/100-old/plan.md", "specs/x", "docs/a.md"]
        self.assertEqual(rules.new_spec_dirs(changed, {"specs/100-old"}), {"specs/203-x"})
        self.assertEqual(rules.new_spec_dirs(["specs/x"], set()), set())
        self.assertEqual(rules.new_spec_dirs([], set()), set())

    def test_existing_spec_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            def git(*args: str) -> None:
                subprocess.run(["git", *args], cwd=temp, env=ENV, check=True, capture_output=True)
            git("init", "-q", "-b", "develop")
            (Path(temp) / "specs/001-a").mkdir(parents=True)
            (Path(temp) / "specs/001-a/spec.md").write_text("x\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-q", "-m", "seed")
            cwd = os.getcwd()
            os.chdir(temp)
            try:
                self.assertEqual(rules.existing_spec_dirs("HEAD"), {"specs/001-a"})
            finally:
                os.chdir(cwd)


class SkipReason(unittest.TestCase):
    def test_target_other_than_develop(self) -> None:
        with mock.patch.object(rules, "sync_exemption", exempt_helper(True)):
            self.assertEqual(rules.skip_reason("b", "h", "main", "hotfix/9-crash"), "target main")

    def test_exempt_sync(self) -> None:
        with mock.patch.object(rules, "sync_exemption", exempt_helper(True)):
            self.assertEqual(rules.skip_reason("b", "h", "develop", "sync/57-core-v0.2.0"),
                             "sync pull request from core, ADR-0064")

    def test_none(self) -> None:
        with mock.patch.object(rules, "sync_exemption", exempt_helper(False)):
            self.assertIsNone(rules.skip_reason("b", "h", "develop", "feat/4-x"))

    def test_no_helper_exempts_nothing(self) -> None:
        with mock.patch.object(rules, "sync_exemption", None):
            self.assertIsNone(rules.skip_reason("b", "h", "develop", "sync/57-core-v0.2.0"))


class DevelopPullRequest(unittest.TestCase):
    """The one rule of "a pull request of issue N into develop" (merge train --hotfix and the router, ADR-0065)."""

    def run_cli(self, out: str, code: int = 0, *args: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temp:
            stub = Path(temp) / "gh"
            stub.write_text(f"#!{sys.executable}\nimport sys\nsys.stdout.write({out!r})\n"
                            f"sys.stderr.write('gh: Server Error (HTTP 502)' if {code} else '')\nsys.exit({code})\n",
                            encoding="utf-8")
            stub.chmod(0o755)
            env = {**os.environ, "PATH": f"{temp}{os.pathsep}{os.environ['PATH']}", "PYTHONDONTWRITEBYTECODE": "1"}
            return subprocess.run([sys.executable, str(CI / "process_rules.py"), "develop-pr", *args], env=env,
                                  capture_output=True, text=True)

    def test_found_by_issue_whatever_the_head(self) -> None:
        listed = '[{"number": 40, "headRefName": "fix/10-crash"}, {"number": 41, "headRefName": "feat/9-other"}]'
        done = self.run_cli(listed, 0, "--issue", "9", "--repo", "o/r")
        self.assertEqual((done.returncode, done.stdout), (0, "41\tfeat/9-other\n"))

    def test_none(self) -> None:
        self.assertEqual(self.run_cli('[{"number": 40, "headRefName": "hotfix/9"}]', 0, "--issue", "9").returncode, 1)

    def test_gh_error_and_bad_output(self) -> None:
        done = self.run_cli("", 1, "--issue", "9")
        self.assertEqual(done.returncode, 2)
        self.assertIn("HTTP 502", done.stderr)
        self.assertEqual(self.run_cli("not json", 0, "--issue", "9").returncode, 2)


class PinnedCopies(unittest.TestCase):
    """The copies that stay outside the module (spec 203 FR-003, FR-004)."""

    def test_sync_exemption_branch_equals_the_module(self) -> None:
        self.assertEqual(sync_exemption.SYNC_BRANCH.pattern, rules.SYNC_BRANCH.pattern,
                         "scripts/ci/sync_exemption.py SYNC_BRANCH differs from process_rules.SYNC_BRANCH")

    def test_catalogue_constants_equal_the_module(self) -> None:
        self.assertEqual(catalogue.RELEASE_HEAD, rules.RELEASE_HEAD,
                         "scripts/ci/check_catalogue_changes.py RELEASE_HEAD differs from the module")
        self.assertEqual(catalogue.SYNC_TARGET, rules.INTEGRATION,
                         "scripts/ci/check_catalogue_changes.py SYNC_TARGET differs from the module")

    def test_catalogue_skip_agrees_with_the_module(self) -> None:
        # The catalogue check skips the release into main and an exempt sync pull request into develop;
        # a hotfix into main is checked (ADR-0031, ADR-0064). The module's skip covers both of its skips.
        table = [(target, head, exempt)
                 for target in (rules.INTEGRATION, rules.PRODUCTION, "other")
                 for head in (rules.RELEASE_HEAD, "hotfix/9-crash", "feat/4-x", "sync/57-core-v0.2.0", "sync/12-x")
                 for exempt in (False, True)]
        for target, head, exempt in table:
            with self.subTest(target=target, head=head, exempt=exempt):
                helper = exempt_helper(exempt)
                with mock.patch.object(rules, "sync_exemption", helper), \
                        mock.patch.object(catalogue, "sync_exemption", helper):
                    module = rules.skip_reason("b", "h", target, head)
                    copy = catalogue.skip_reason("b", "h", target, head)
                expected = ((target == rules.PRODUCTION and head == rules.RELEASE_HEAD)
                            or (target == rules.INTEGRATION and module == rules.SYNC_REASON))
                self.assertEqual(copy is not None, expected,
                                 "scripts/ci/check_catalogue_changes.py skip_reason differs from the module")
                if copy is not None:
                    self.assertIsNotNone(module)

    def test_branch_script_types_equal_created_types(self) -> None:
        text = BRANCH_SCRIPT.read_text(encoding="utf-8")
        found = re.search(r'^TYPES="([^"]*)"$', text, re.M)
        self.assertIsNotNone(found, f"{BRANCH_SCRIPT.name}: no TYPES line")
        self.assertEqual(tuple(found.group(1).split()), rules.CREATED_TYPES,
                         f"{BRANCH_SCRIPT.name} TYPES differs from process_rules.CREATED_TYPES")

    def test_branch_script_base_equals_branch_base(self) -> None:
        text = BRANCH_SCRIPT.read_text(encoding="utf-8")
        found = re.search(r'if \[ "\$TYPE" = (\w+) \]; then BASE=(\w+); else BASE=(\w+); fi', text)
        self.assertIsNotNone(found, f"{BRANCH_SCRIPT.name}: no base line")
        special, base, other = found.groups()
        self.assertEqual(rules.branch_base(special), base, f"{BRANCH_SCRIPT.name}: base of {special}")
        for branch_type in rules.CREATED_TYPES:
            expected = base if branch_type == special else other
            self.assertEqual(rules.branch_base(branch_type), expected, f"{BRANCH_SCRIPT.name}: base of {branch_type}")


if __name__ == "__main__":
    unittest.main()
