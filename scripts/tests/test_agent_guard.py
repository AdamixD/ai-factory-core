"""The agent guard `scripts/hooks/agent_guard.py` and its deny list (spec 464 US3, FR-008 to FR-010; core ADR-0088)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "scripts/hooks/agent_guard.py"
LIST = ROOT / "scripts/hooks/agent_guard.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_claude_settings import ROUTINE  # noqa: E402 – the commands a worker runs routinely

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def claude(command: str, cwd: str | None = None) -> dict:
    payload = {"session_id": "s", "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}
    if cwd:
        payload["cwd"] = cwd
    return payload


def copilot(command: str, cwd: str | None = None, as_string: bool = True) -> dict:
    args = {"command": command, "description": "x"}
    payload = {"sessionId": "s", "timestamp": 1, "toolName": "bash", "toolArgs": json.dumps(args) if as_string else args}
    if cwd:
        payload["cwd"] = cwd
    return payload


def compatible(command: str, cwd: str | None = None) -> dict:
    payload = {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "bash", "tool_input": {"command": command}}
    if cwd:
        payload["cwd"] = cwd
    return payload


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "seed")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=ENV, check=True, capture_output=True, text=True).stdout

    def run_guard(self, payload: object, form: str, *extra: str) -> subprocess.CompletedProcess[str]:
        text = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.run([sys.executable, str(GUARD), "--format", form, *extra], input=text, env=ENV,
                              cwd=self.repo, capture_output=True, text=True)

    def decide(self, payload: object, form: str = "claude", *extra: str) -> str | None:
        """The denying rule's id, or None; asserts exit 0 and the tool's output shape."""
        result = self.run_guard(payload, form, *extra)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout.strip()
        if form == "claude":
            if not out:
                return None
            body = json.loads(out)["hookSpecificOutput"]
            self.assertEqual(body["hookEventName"], "PreToolUse")
        else:
            body = json.loads(out)
            if body == {}:
                return None
        self.assertEqual(body["permissionDecision"], "deny")
        reason = body["permissionDecisionReason"]
        self.assertTrue(reason.startswith("agent guard, rule "), reason)
        return reason.split("rule ", 1)[1].split(":", 1)[0]


class DenyList(Base):
    def setUp(self) -> None:
        super().setUp()
        self.data = json.loads(LIST.read_text(encoding="utf-8"))

    def test_the_list_holds_the_set_of_adr_0088(self) -> None:
        self.assertEqual(self.data["schema"], 1)
        self.assertEqual(self.data["protected-branches"], ["main", "develop"])
        self.assertEqual([rule["id"] for rule in self.data["rules"]],
                         ["push-protected", "delete-protected", "force-push", "plus-refspec", "no-verify-push",
                          "hooks-path", "gh-pr-merge"])

    def test_every_example_is_denied_by_its_rule_in_every_shape(self) -> None:
        for rule in self.data["rules"]:
            for example in rule["examples"]:
                if "branch" in example:
                    self.git("switch", "-q", "-C", example["branch"])
                for form in ("claude", "copilot"):
                    for shape in (claude, compatible, copilot, lambda c, cwd=None: copilot(c, cwd, as_string=False)):
                        with self.subTest(rule=rule["id"], command=example["command"], form=form, shape=shape.__name__):
                            self.assertEqual(self.decide(shape(example["command"], str(self.repo)), form), rule["id"])

    def test_routine_commands_get_no_decision(self) -> None:
        self.git("switch", "-q", "-c", "feat/510-x")
        for command in ROUTINE:
            with self.subTest(command=command):
                self.assertIsNone(self.decide(claude(command, str(self.repo))))

    def test_a_broken_list_fails_open(self) -> None:
        broken = self.tmp / "broken.json"
        for text in ("{", json.dumps({"schema": 1, "protected-branches": ["develop"], "rules": [{"id": "x", "kind": "nope", "examples": [{}]}]}),
                     json.dumps({"schema": 1, "protected-branches": ["develop"], "rules": [{"id": "x", "kind": "command", "argv": ["gh"], "examples": []}]})):
            broken.write_text(text, encoding="utf-8")
            with self.subTest(text=text):
                self.assertIsNone(self.decide(claude("git push origin develop"), "claude", "--list", str(broken)))
                self.assertIsNone(self.decide(claude("git push origin develop"), "copilot", "--list", str(broken)))


class Matching(Base):
    """contracts/agent-guard.md."""

    def check(self, command: str, expected: str | None) -> None:
        with self.subTest(command=command):
            self.assertEqual(self.decide(claude(command, str(self.repo))), expected)

    def test_the_contract_table(self) -> None:
        self.git("switch", "-q", "-c", "feat/1-a")
        rows = {
            "git push origin develop": "push-protected",
            "git push origin HEAD:main": "push-protected",
            "git push origin x:refs/heads/develop": "push-protected",
            "git push origin feat/1-a develop": "push-protected",
            "git push origin :develop": "delete-protected",
            "git push origin --delete main": "delete-protected",
            "git push -d origin develop": "delete-protected",
            "git push --force origin feat/1-a": "force-push",
            "git push -uf origin feat/1-a": "force-push",
            "git push --force-with-lease=feat/1-a origin feat/1-a": "force-push",
            "git push origin +feat/1-a": "plus-refspec",
            "git push --no-verify origin feat/1-a": "no-verify-push",
            "git -c core.hooksPath=/dev/null push origin feat/1-a": "hooks-path",
            "git -c core.hookspath=/dev/null status": "hooks-path",
            "git --config-env=core.hooksPath=X status": "hooks-path",
            "git config core.hooksPath /tmp": "hooks-path",
            "git config --local core.hooksPath .git/hooks": "hooks-path",
            "git config --unset core.hooksPath": "hooks-path",
            "git config --file .git/config core.hooksPath /tmp": "hooks-path",
            "git config -f .git/config core.hooksPath /tmp": "hooks-path",
            "git config --type path core.hooksPath /tmp": "hooks-path",
            "git config --type=path core.hooksPath /tmp": "hooks-path",
            "git config set core.hooksPath /tmp": "hooks-path",
            "git config set --local core.hooksPath /tmp": "hooks-path",
            "git config unset core.hooksPath": "hooks-path",
            "git config --replace-all core.hooksPath /tmp": "hooks-path",
            "git config set core.hooksPath scripts/hooks": None,
            "git config get core.hooksPath": None,
            "git config --get core.hooksPath": None,
            "git config --get core.hooksPath scripts": None,
            "git config --get-all core.hooksPath x": None,
            "git config --get-regexp core.hooksPath x": None,
            "git config --unset-all core.hooksPath": "hooks-path",
            "git config --file .git/config core.hooksPath scripts/hooks": None,
            "git push --force-w origin feat/1-a": "force-push",
            "git push --forc origin feat/1-a": None,  # ambiguous: git itself refuses it
            "git push --force-with-l origin feat/1-a": "force-push",
            "git push --no-verif origin feat/1-a": "no-verify-push",
            "git push origin --del develop": "delete-protected",
            "git push --repo origin origin develop": "push-protected",
            "git push --repo=origin origin develop": "push-protected",
            "git push --follow-tags origin feat/1-a": None,
            "git push --force-if-includes origin feat/1-a": None,
            "gh pr merge 12 --squash": "gh-pr-merge",
            "gh -R o/r pr merge 12": "gh-pr-merge",
            "git push -u origin feat/464-session-start-guards": None,
            "git push origin feat/1-a:feat/1-b": None,
            "git push origin :feat/old": None,
            "git push -o ci.skip origin feat/1-a": None,
            "git config core.hooksPath scripts/hooks": None,
            "git config core.hooksPath": None,
            "git commit --no-verify -m x": None,
            "gh pr create --fill": None,
            "gh pr view 12": None,
            "git status": None,
            "echo develop --force": None,
        }
        for command, expected in rows.items():
            self.check(command, expected)

    def test_compound_and_wrapped_commands(self) -> None:
        self.git("switch", "-q", "-c", "feat/1-a")
        self.check("cd sub && git push --force origin feat/1-a", "force-push")
        self.check("git status; git push origin develop", "push-protected")
        self.check("git status\ngit push origin develop", "push-protected")
        self.check("git log | head -1 || gh pr merge 3", "gh-pr-merge")
        self.check('bash -c "git push origin develop"', "push-protected")
        self.check("env A=1 git push origin develop", "push-protected")
        self.check("GIT_TRACE=1 git push origin develop", "push-protected")
        self.check(f"git -C {self.repo} push --no-verify origin feat/1-a", "no-verify-push")
        self.check('git push origin "unbalanced', None)

    def test_a_bare_push_resolves_the_branch_and_its_upstream(self) -> None:
        remote = self.tmp / "origin.git"
        self.git("init", "-q", "--bare", str(remote))
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "-q", "origin", "develop")
        self.check("git push", "push-protected")  # on develop
        self.check("git push origin HEAD", "push-protected")
        self.git("switch", "-q", "-c", "feat/1-a")
        self.check("git push", None)  # no upstream: the current branch
        self.check("git push origin HEAD", None)
        self.git("branch", "-q", "--set-upstream-to=origin/develop")
        self.check("git push", "push-protected")  # its upstream is develop
        self.check("git push origin", "push-protected")

    def test_the_bootstrap_push_creates_both_branches(self) -> None:
        """Spec 464 R4-1 (GR-GIT-004, ADR-0042): the first push may create main and develop on a remote that
        lacks them, as `pre-push` allows; once they exist there, a push to them is denied again."""
        remote = self.tmp / "origin.git"
        self.git("init", "-q", "--bare", str(remote))
        self.git("remote", "add", "origin", str(remote))
        self.git("branch", "main")
        for command in ("git push -u origin develop main", "git push origin develop", "git push -u origin HEAD"):
            self.check(command, None)
        self.check("git push -u https://example.invalid/x.git develop main", "push-protected")  # not a remote
        self.git("push", "-q", "-u", "origin", "develop", "main")
        self.check("git push -u origin develop main", "push-protected")
        self.check("git push origin main", "push-protected")
        self.check("git push", "push-protected")

    def test_a_push_of_every_branch(self) -> None:
        self.check("git push --all origin", "push-protected")  # the local develop
        self.check("git push --mirror origin", "push-protected")
        self.git("switch", "-q", "-c", "feat/1-a")
        self.git("branch", "-q", "-D", "develop")
        self.check("git push --all origin", None)

    def test_a_directory_outside_a_repository(self) -> None:
        outside = self.tmp / "outside"
        outside.mkdir()
        self.assertIsNone(self.decide(claude("git push", str(outside))))
        self.assertEqual(self.decide(claude("git push origin develop", str(outside))), "push-protected")


class Inputs(Base):
    def test_input_without_a_command(self) -> None:
        for payload in ({}, {"tool_name": "Read", "tool_input": {"file_path": "x"}}, {"toolName": "edit", "toolArgs": "{}"},
                        {"toolName": "bash", "toolArgs": "not json"}, [], "null", ""):
            with self.subTest(payload=payload):
                self.assertIsNone(self.decide(payload, "claude"))
                self.assertIsNone(self.decide(payload, "copilot"))

    def test_input_that_is_not_json(self) -> None:
        self.assertIsNone(self.decide("{not json", "copilot"))

    def test_claude_prints_nothing_without_a_decision(self) -> None:
        result = self.run_guard(claude("git status"), "claude")
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_a_wrong_argument_never_blocks(self) -> None:
        result = self.run_guard(claude("git push origin develop"), "codex")
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
