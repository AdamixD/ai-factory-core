"""The allowlist of routine commands in `.claude/settings.json` (spec 510 US5, FR-014, FR-014a; core ADR-0100),
and its hooks and deny rules beside the agent guard's deny list (spec 464 FR-006, FR-008a, FR-011; core ADR-0088).

A background worker stops on a permission prompt nobody sees, so routine commands are allowed;
gated steps are not, so a worker stops there and returns the step to the lead. The rules follow
Claude Code's documented syntax: `Bash(cmd)` matches exactly, a trailing `:*` means a space and
anything (or nothing), `*` elsewhere matches any text; deny is evaluated before allow.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = ROOT / ".claude/settings.json"
DENY_LIST = ROOT / "scripts/hooks/agent_guard.json"
HOOKS_DIR = ROOT / "scripts/hooks"
# git hooks a repository may ship in scripts/hooks/ -> the command whose `--no-verify` skips them (spec 464 FR-008a)
GIT_HOOK_COMMANDS = {
    "pre-push": "push",
    "pre-commit": "commit",
    "commit-msg": "commit",
    "prepare-commit-msg": "commit",
    "pre-merge-commit": "merge",
}
GUARD_FILES = {"agent_guard.py", "agent_guard.json"}
# Where a check is documented: core's and the template's `AGENTS.md`, and core's skills.
DOCUMENTS = (ROOT / "AGENTS.md", ROOT / "stacks/common/template/AGENTS.md", *sorted((ROOT / "skills").glob("*/SKILL.md")))

# The deny rules from before the allowlist (core ADR-0002): they must all stay.
ORIGINAL_DENY = [
    "Bash(git push origin main)",
    "Bash(git push origin main:*)",
    "Bash(git push origin develop)",
    "Bash(git push origin develop:*)",
    "Bash(git push origin HEAD:main:*)",
    "Bash(git push origin HEAD:develop:*)",
    "Bash(git push origin HEAD:refs/heads/main:*)",
    "Bash(git push origin HEAD:refs/heads/develop:*)",
    "Bash(git push origin --delete main:*)",
    "Bash(git push origin --delete develop:*)",
    "Bash(git push --force:*)",
    "Bash(git push -f:*)",
    "Bash(git push --force-with-lease:*)",
    "Bash(git push origin --force:*)",
    "Bash(git push origin -f:*)",
    "Bash(git push origin --force-with-lease:*)",
    "Bash(git push --no-verify:*)",
    "Bash(git push origin --no-verify:*)",
    "Bash(gh pr merge:*)",
]

# Commands a worker runs routinely: each must be allowed and not denied.
ROUTINE = [
    "git status --porcelain",
    "git diff origin/develop...HEAD",
    "git log --oneline -5",
    "git show HEAD",
    "git ls-files",
    "git rev-parse --git-dir",
    "git worktree list",
    "git fetch origin",
    "git add specs/510-x/spec.md",
    "git commit -m 'feat: #510 add x'",
    "git switch -c feat/510-x",
    "git merge origin/develop",
    "git push -u origin feat/510-orchestrate-one-repository",
    "git push origin fix/12-wrong-total",
    "git push origin docs/40-tech",
    "gh pr create --title 'feat: #510 add x' --body-file body.md",
    "gh pr view 42 --json state",
    "gh pr checks 42",
    "gh issue view 510",
    "gh run list --branch develop",
    "python3 scripts/factory_status.py --json",
    "python3 scripts/ci/check_doc_ids.py --base origin/develop",
    "python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch feat/510-x",
    "python3 -m unittest discover -s scripts/tests -p 'test_*.py'",
    "uv run generator/factory_sync.py --check",
    "npm run lint",
    "npm test",
    "uv run pytest",
    "uv run pytest tests/test_app.py",
    "uv run ruff check --ignore-noqa .",
]

# Gated steps and commands outside a worker's brief: none may be allowed without a deny.
GATED = [
    "scripts/merge-pr.sh 42",
    "bash scripts/merge-pr.sh 42",
    "python3 scripts/release.py prepare",
    "python3 scripts/next_id.py",
    "python3 scripts/clean_merged.py --yes",
    "gh pr merge 42",
    "gh issue create --type Task --title x",
    "gh issue edit 510 --add-label x",
    "gh issue close 510",
    "gh api repos/o/r/rulesets",
    "gh repo edit --enable-auto-merge",
    "git tag v1.0.0",
    "git push origin develop",
    "git push origin main",
    "git push origin feat/510-x:main",
    "git push origin feat/510-x develop",
    "git push origin feat/510-x:refs/heads/develop",
    "git push origin feat/510-x --force",
    "git push -u origin feat/510-x -f",
    "git push origin feat/510-x --no-verify",
    "git push origin +feat/510-x",
    "git push origin feat/510-x +feat/511-y",
    "git push origin feat/510-x refs/heads/develop",
    "git push origin feat/510-x:develop",
    "git push origin feat/510-x main~0",
    "git push origin feat/510-x refs/heads/main",
    "git push origin feat/510-x develop~0",
    "git push origin feat/510-x HEAD",
    "git push origin feat/510-x --all",
    "git push origin feat/510-x --mirror",
    "git push origin feat/510-x --tags",
    "git push origin feat/510-x --follow-tags",
    "git push origin feat/510-x v1.0.0",
    "git push origin feat/510-x refs/tags/v1.0.0",
    "git push origin feat/510-x --prune",
    "git push origin feat/510-x --delete",
    "git push origin feat/510-x -d feat/511-y",
    'git push origin feat/510-x "develop"',
    'git push origin feat/510-x "main"',
    "git push origin feat/510-x 'main'",
    "git push origin feat/510-x 'develop'",
    'git push origin feat/510-x "HEAD"',
    'git push origin feat/510-x "@"',
    'git push origin feat/510-x "v1.0.0"',
    "git push origin feat/510-x @",
    "git push origin feat/510-x @ feat/511-y",
]

# Smoke steps of the stack packages that are not routine checks of a worker (installs with system
# dependencies, images, shell one-liners, smokes against a running identity provider): no allow rule.
NOT_ROUTINE_STEPS = (
    "npx playwright install",
    "docker build",
    "docker image rm",
    "docker compose -f compose.yaml down",
    "test -f .env",
    "OIDC_SMOKE=1",
    "issuer=",
    "uv run python -m scripts.image_smoke",
)

BARE_PREFIXES = {"git", "gh", "npm", "npm run", "npx", "uv", "uv run", "python", "python3", "bash", "sh", "docker", "node"}


def smoke_steps(stacks: Path) -> list[str]:
    """The string steps of every stack package's `smoke:` list (read line by line, no PyYAML)."""
    steps: list[str] = []
    for path in sorted(stacks.glob("*/stack.yaml")):
        inside = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith((" ", "#")) and line.strip():
                inside = line.startswith("smoke:")
            elif inside and line.startswith("  - ") and not line.startswith("  - {"):
                steps.append(line[4:].strip())
    return steps


def is_stack_command(text: str) -> bool:
    """A command of a stack package (React in `web/`, FastAPI in `api/`), not one of core's."""
    if text.startswith(("npm --prefix ", "uv run generator/", "uv run --no-project ")):
        return False
    return text.startswith(("npm ", "npx ", "uv ", "docker "))


def stale_rules(allow: list[str], documented: str, steps: list[str]) -> list[str]:
    """Allow rules whose check is no longer documented.

    A stack command (run inside `web/` or `api/`) must be a step of a stack package's `smoke:`;
    any other check must appear in core's or the template's `AGENTS.md` or in a core skill; git
    and gh commands are judged by the routine and gated lists instead.
    """
    stale = []
    for rule in allow:
        text = stem(rule)
        if text.startswith(("git ", "gh ")):
            continue
        if is_stack_command(text):
            if not any(step == text or step.startswith(text + " ") for step in steps):
                stale.append(rule)
        elif text not in documented:
            stale.append(rule)
    return stale


def command(rule: str) -> str:
    match = re.fullmatch(r"Bash\((.*)\)", rule)
    if match is None:
        raise AssertionError(f"not a Bash rule: {rule}")
    return match.group(1)


def matches(rule: str, cmd: str) -> bool:
    """Claude Code's matching of one Bash rule (exact; trailing `:*`; `*` anywhere)."""
    pattern = command(rule)
    if pattern.endswith(":*"):
        pattern = pattern[:-2] + " *"
    regex = "".join(".*" if part == "*" else re.escape(part) for part in re.split(r"(\*)", pattern))
    if pattern.endswith(" *"):  # `ls *` also matches a bare `ls`
        regex = regex[: -len(re.escape(" ") + ".*")] + "(?: .*)?"
    return re.fullmatch(regex, cmd, re.DOTALL) is not None


def stem(rule: str) -> str:
    """The rule's command without its trailing `:*` or ` *`."""
    text = command(rule)
    for suffix in (":*", " *"):
        if text.endswith(suffix):
            return text[: -len(suffix)]
    return text


class ClaudeSettings(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        self.allow = self.settings["permissions"]["allow"]
        self.deny = self.settings["permissions"]["deny"]
        self.rules = json.loads(DENY_LIST.read_text(encoding="utf-8"))["rules"]
        self.covered = [e["command"] for rule in self.rules for e in rule["examples"] if e["settings"]]

    def allowed(self, cmd: str) -> bool:
        if any(matches(rule, cmd) for rule in self.deny):
            return False
        return any(matches(rule, cmd) for rule in self.allow)

    def test_matcher_follows_the_documented_syntax(self) -> None:
        self.assertTrue(matches("Bash(ls:*)", "ls -la"))
        self.assertTrue(matches("Bash(ls:*)", "ls"))
        self.assertFalse(matches("Bash(ls:*)", "lsof"))
        self.assertTrue(matches("Bash(git push origin feat/*)", "git push origin feat/1-x"))
        self.assertFalse(matches("Bash(npm run build)", "npm run build --watch"))

    def test_original_deny_rules_stay(self) -> None:
        missing = [rule for rule in ORIGINAL_DENY if rule not in self.deny]
        self.assertEqual(missing, [])

    def test_no_bare_tool_prefix(self) -> None:
        bare = [rule for rule in self.allow if stem(rule).rstrip("*").strip() in BARE_PREFIXES]
        self.assertEqual(bare, [])

    def test_every_added_deny_rule_is_needed(self) -> None:
        """Each deny rule added beside the original ones is the only rule that stops some gated push,
        so the list grows only by rules a test needs (a worker is not restricted further)."""
        unneeded = []
        for rule in self.deny:
            if rule in ORIGINAL_DENY:
                continue
            others = [other for other in self.deny if other != rule]
            if any(any(matches(a, cmd) for a in self.allow) and not any(matches(o, cmd) for o in others) for cmd in GATED):
                continue
            if any(matches(rule, cmd) and not any(matches(o, cmd) for o in others) for cmd in self.covered):
                continue  # it covers an example of the agent guard's deny list (spec 464 FR-011)
            unneeded.append(rule)
        self.assertEqual(unneeded, [])

    def test_routine_commands_are_allowed(self) -> None:
        self.assertEqual([cmd for cmd in ROUTINE if not self.allowed(cmd)], [])

    def test_gated_commands_are_not_allowed(self) -> None:
        self.assertEqual([cmd for cmd in GATED if self.allowed(cmd)], [])

    def test_every_check_command_is_documented(self) -> None:
        """FR-014a: an allowed check still appears where it is documented, so the list cannot drift silently."""
        documented = "\n".join(path.read_text(encoding="utf-8") for path in DOCUMENTS)
        self.assertEqual(stale_rules(self.allow, documented, smoke_steps(ROOT / "stacks")), [])

    def test_every_documented_stack_check_is_allowed(self) -> None:
        """US5/2: each routine `smoke:` step of a stack package runs without a prompt."""
        steps = [step for step in smoke_steps(ROOT / "stacks") if not step.startswith(NOT_ROUTINE_STEPS)]
        self.assertTrue(steps)
        self.assertEqual([step for step in steps if not self.allowed(step)], [])

    def test_a_removed_smoke_step_is_caught(self) -> None:
        documented = "\n".join(path.read_text(encoding="utf-8") for path in DOCUMENTS)
        steps = [step for step in smoke_steps(ROOT / "stacks") if step != "npm run typecheck"]
        self.assertEqual(stale_rules(self.allow, documented, steps), ["Bash(npm run typecheck)"])

    def test_every_deny_list_rule_is_covered(self) -> None:
        """Spec 464 FR-011, SC-005: `permissions.deny` stays a second layer under the guard for every rule."""
        uncovered = [rule["id"] for rule in self.rules if not any(e["settings"] for e in rule["examples"])]
        self.assertEqual(uncovered, [])
        self.assertEqual([cmd for cmd in self.covered if not any(matches(rule, cmd) for rule in self.deny)], [])

    def test_every_git_hook_has_its_no_verify_rule(self) -> None:
        """Spec 464 FR-008a: `--no-verify` is denied for the command of every git hook the repository ships."""
        unknown, missing = [], []
        for path in sorted(HOOKS_DIR.iterdir()):
            if path.name in GUARD_FILES:
                continue
            command = GIT_HOOK_COMMANDS.get(path.name)
            if command is None:
                unknown.append(path.name)
                continue
            if not any("--no-verify" in rule.get("options", []) and any(e["command"].startswith(f"git {command} ")
                                                                      for e in rule["examples"]) for rule in self.rules):
                missing.append(path.name)
        self.assertEqual(unknown, [], "a new file in scripts/hooks/: name its git command in GIT_HOOK_COMMANDS")
        self.assertEqual(missing, [])

    def test_hooks_run_the_guard_and_the_brief_state(self) -> None:
        """Spec 464 FR-006, contracts/hook-files.md: the guard before every shell command, the state at a new session."""
        hooks = self.settings["hooks"]
        [guard] = hooks["PreToolUse"]
        self.assertEqual(guard["matcher"], "Bash")
        self.assertEqual(guard["hooks"][0]["command"],
                         'python3 "$CLAUDE_PROJECT_DIR/scripts/hooks/agent_guard.py" --format claude')
        [start] = hooks["SessionStart"]
        self.assertEqual(start["matcher"], "startup")
        command = start["hooks"][0]["command"]
        for part in ("scripts/factory_status.py", "--brief", "--format claude", "--offline"):
            self.assertIn(part, command)
        self.assertNotIn("prompt", {hook["type"] for entry in hooks.values() for group in entry for hook in group["hooks"]})


if __name__ == "__main__":
    unittest.main()
