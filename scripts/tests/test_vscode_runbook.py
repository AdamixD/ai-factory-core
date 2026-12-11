"""The VS Code runbook's allowlist block (core spec 466 FR-002, quickstart step 6; T-66).

The block in docs/runbooks/vscode-copilot.md section 2 is pasted into VS Code user settings, where it applies in
every workspace: it must let the read-only and local git and gh commands run and leave every push, pull request,
merge and repository script to the human (clarify B). VS Code matches each key's /regex/ with JavaScript; the
patterns use only syntax Python's `re` reads the same way.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from status_module import load_status  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNBOOK = ROOT / "docs/runbooks/vscode-copilot.md"

# The allowlist block of specs/466-template-copilot/data-model.md.
KEYS = [
    r"/^git status\b/", r"/^git diff\b/", r"/^git log\b/", r"/^git show\b/", r"/^git ls-files\b/",
    r"/^git merge-base\b/", r"/^git rev-parse\b/", r"/^git fetch\b/", r"/^git branch --show-current$/",
    r"/^git worktree list\b/", r"/^git add\b/",
    r"/^git commit\b(?!.*\s(?:--no-verify|-[a-zA-Z]*n[a-zA-Z]*)(?:\s|$))/", r"/^git switch\b/",
    r"/^gh pr (view|checks|list|diff)\b/", r"/^gh issue (view|list)\b/", r"/^gh run (list|view)\b/",
]
ROUTINE = [
    "git status", "git status --short", "git diff --stat origin/develop...HEAD", "git log --oneline -3",
    "git show HEAD:docs/roadmap.md", "git ls-files specs", "git merge-base HEAD origin/develop",
    "git rev-parse --abbrev-ref HEAD", "git fetch", "git fetch -q origin", "git branch --show-current",
    "git worktree list", "git add -A", 'git commit -m "feat: #1 add the step"', 'git commit -am "docs: #1 fix"',
    "git switch -c feat/1-step", "gh pr view 12 --json state", "gh pr checks 12", "gh pr list --state open",
    "gh pr diff 12", "gh issue view 466", "gh issue list --state open", "gh run list --branch develop",
    "gh run view 123 --log",
]
ASKS = [
    "git push origin feat/1-step", "git push -u origin develop main", "git push --force origin feat/1-step",
    "git commit --no-verify -m x", "git commit -n -m x", "git commit -nm x", "git -c core.hooksPath=/dev/null commit -m x",
    "git branch -D feat/1-step", "git config core.hooksPath x", "git reset --hard", "git worktree remove x",
    "gh pr create --fill", "gh pr merge 12", "gh pr edit 12", "gh issue create --title x", "gh api repos/x/y",
    "gh run rerun 1", "python3 scripts/factory_status.py --json", "python scripts/factory_status.py --json",
    "python3 scripts/execution_record.py write", "python3 scripts/ci/check_doc_ids.py",
    "uv run generator/factory_sync.py", "npm test", "bash scripts/tests/test_pre_push.sh",
    "SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python .specify/scripts/bash/check-prerequisites.sh --json",
    "$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'",
    ".specify/scripts/bash/create-new-feature.sh --json", "bash scripts/merge-pr.sh 12",
    "git statusx", "rm -rf .git",
]


def section(text: str, heading: str) -> str:
    start = text.index(f"\n{heading}\n")
    end = text.find("\n## ", start + 1)
    return text[start:] if end < 0 else text[start:end]


class Runbook(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.status = load_status()
        cls.text = RUNBOOK.read_text(encoding="utf-8")
        allowlist = section(cls.text, "## 2. The allowlist")
        blocks = re.findall(r"```jsonc\n(.*?)\n\s*```", allowlist, re.S)
        cls.blocks = blocks
        cls.settings = json.loads(cls.status.strip_jsonc("{" + blocks[0] + "}")) if blocks else {}

    def rules(self) -> dict:
        return self.settings["chat.tools.terminal.autoApprove"]

    def matches(self, command: str) -> list[str]:
        return [key for key in self.rules() if re.search(key[1:-1], command)]

    def test_sections_and_anchors(self) -> None:
        # contracts/runbook.md; the setup list links #2-the-allowlist, the check section follows it
        for heading in ("## Surfaces", "## 1. Approvals mode", "## 2. The allowlist", "## 3. Approve when asked",
                        "## 4. Hooks", "## 5. Check"):
            self.assertEqual(self.text.count(f"\n{heading}\n"), 1, heading)
        self.assertEqual(len(self.blocks), 1)

    def test_the_block_is_the_data_model_block(self) -> None:
        self.assertEqual(list(self.settings), ["chat.tools.terminal.autoApprove"])
        self.assertEqual(list(self.rules()), KEYS)
        self.assertTrue(all(value is True for value in self.rules().values()))
        self.assertIn(self.status.VSCODE_MARKER, self.rules())

    def test_the_block_completes_the_setup_step(self) -> None:
        # the block, pasted as is into empty user settings, is what the setup list's check calls done
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text("{" + self.blocks[0] + "}", encoding="utf-8")
            self.assertIsNone(self.status.vscode_settings_cause("Code", path))

    def test_routine_git_and_gh_commands_run_without_a_prompt(self) -> None:
        for command in ROUTINE:
            with self.subTest(command=command):
                self.assertTrue(self.matches(command), command)

    def test_pushes_pull_requests_merges_and_scripts_ask(self) -> None:
        for command in ASKS:
            with self.subTest(command=command):
                self.assertEqual(self.matches(command), [], command)

    def test_the_approvals_named_and_the_blanket_ones_forbidden(self) -> None:
        approvals = section(self.text, "## 1. Approvals mode")
        for name in ("Manual permissions", "Allow all", "chat.tools.global.autoApprove", "ADR-0105"):
            self.assertIn(name, approvals)
        asked = section(self.text, "## 3. Approve when asked")
        for name in ("Allow Once", "ADR-0100", "scripts/factory_status.py", "gh pr create", "git push"):
            self.assertIn(name, asked)
        hooks = section(self.text, "## 4. Hooks")  # AC US1/3
        for name in ("Developer: Policy Diagnostics", "ChatHooks = false", "nothing to set up", "always-on rule",
                     "ADR-0090", "trust the folder", "`af-session.json`", "`af-guard.json`", "ADR-0088", "ADR-0105"):
            self.assertIn(name, hooks)
        surfaces = section(self.text, "## Surfaces")
        self.assertIn("`af-worker` included (verified 2026-12-11, VS Code 1.150.0, core #582", surfaces)
        self.assertNotIn("not verified", surfaces)


class CoreDocs(unittest.TestCase):
    """User Story 4 of spec 466: core's docs name the Copilot files and the VS Code step (AC US4/1, US4/2)."""

    def read(self, rel: str) -> str:
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_policies_readme_says_where_a_rule_reaches_copilot(self) -> None:
        text = self.read("policies/README.md")
        table = section(text, "## Where a rule reaches")
        self.assertNotIn("planned (E6", table)
        rows = [line for line in table.splitlines() if line.startswith("| GitHub Copilot")]
        self.assertEqual(len(rows), 2, rows)
        with_claude, without = rows
        self.assertIn("`.claude/rules/af-<domain>.md`", with_claude)
        self.assertIn("`.github/instructions/af-<domain>.instructions.md`", without)
        self.assertTrue(all("ADR-0103" in row for row in rows))

    def test_tech_and_structure_name_the_runbook_and_the_check(self) -> None:
        tech = self.read("docs/tech.md")
        settings = next(line for line in tech.splitlines() if line.startswith("| `.claude/settings.json` |"))
        self.assertIn("`docs/runbooks/vscode-copilot.md`", settings)
        self.assertNotIn("(T-66)", settings)
        agents = next(line for line in tech.splitlines() if line.startswith("| Agents |"))
        self.assertIn("`docs/runbooks/vscode-copilot.md`", agents)
        setup = tech[tech.index("Its `setup` is the setup list"):]
        setup = setup[:setup.index("\n\n")]
        for name in ("`/^git status\\b/`", "never `todo`", "`docs/runbooks/vscode-copilot.md#2-the-allowlist`"):
            self.assertIn(name, setup)
        self.assertNotIn("PENDING", setup)
        self.assertIn("vscode-copilot.md", self.read("docs/structure.md"))


if __name__ == "__main__":
    unittest.main()
