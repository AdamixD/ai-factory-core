"""Fixture repositories for generator tests, written into a temporary directory."""

from __future__ import annotations

import tempfile
import textwrap
import unittest
from pathlib import Path

SKILL = """\
---
name: {name}
description: Test skill {name}. Use when testing the generator.
---
# {name}
"""

AGENT = """\
---
name: {name}
description: Test agent {name}. Use when testing the generator.
{extra}---
You review the change and report findings.
"""


def agent(name: str, extra: str = "") -> str:
    """An agent source; `extra` is frontmatter lines (each ending in a newline)."""
    return AGENT.format(name=name, extra=extra)


RULE = """\
### {id}
**{severity}** – {sentence}

```text
# Incorrect
bad
# Correct
good
```
Rationale: because.
"""


def policy(domain: str, applies_to: str, rules: list[tuple[str, str, str]], *, intro: str = "", scope: str = "org") -> str:
    head = f"---\ndomain: {domain}\nscope: {scope}\napplies-to: {applies_to}\nversion: 0.1.0\n---\n# Policy: {domain}\n\n"
    if intro:
        head += intro + "\n\n"
    return head + "\n".join(RULE.format(id=i, severity=s, sentence=t) for i, s, t in rules)


class RepoCase(unittest.TestCase):
    """A test case with a temporary repository at `self.root`."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write(".factory/factory.yaml", "schema: 1\nproduct: demo\nstacks: [py]\n")
        self.write("stacks/py/stack.yaml", 'schema: 1\ndirectory: py\nfile-classes:\n  source: ["src/**/*.py"]\n  contract: ["contracts/**/*.yaml"]\n')
        self.write("AGENTS.md", "# AGENTS\n")
        self.write(
            "policies/logging/POLICY.md",
            policy("logging", "[source]", [("GR-LOG-001", "MUST", "Log JSON."), ("GR-LOG-002", "SHOULD", "Name events.")]),
        )
        self.write(
            "policies/secrets/POLICY.md",
            policy("secrets", "always", [("GR-SEC-001", "MUST", "Never commit secrets.")], intro="Always on: no path to match."),
        )
        self.write("skills/af-demo/SKILL.md", SKILL.format(name="af-demo"))
        self.write("skills/af-demo/references/notes.md", "notes\n")
        self.write(".claude/skills/speckit-plan/SKILL.md", "installed by Spec Kit\n")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, content: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content) if content.startswith("\n") else content, encoding="utf-8")
        return path

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")
