"""The `**Jira**` line of a new spec's Sources, checked by CI `Spec artefacts` and the router's gate
`spec-artefacts` when the Jira overlay is on (core FR-57, ADR-0079; spec 449)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))
import check_spec_artifacts as rules  # noqa: E402

JIRA = """schema: 1
product: demo
kind: product
stacks: []
external-tracker: jira
jira:
  site: https://example.atlassian.net
  project: FIN
  label: af-demo
"""
OFF = "schema: 1\nproduct: demo\nkind: product\nstacks: []\n"
ROW = "| #4 | issue | scope |"


def spec(jira_line: str | None) -> str:
    line = f"{jira_line}\n\n" if jira_line is not None else ""
    return (f"# Spec\n\n## Sources *(mandatory)*\n\n{line}<!-- the template's comment -->\n\n"
            f"| Source | Reference | Used for |\n|---|---|---|\n{ROW}\n")


def problems(profile: str | None, text: str) -> list[str]:
    files = {"specs/004-x/spec.md": text, "specs/004-x/plan.md": "p", "specs/004-x/tasks.md": "t"}
    if profile is not None:
        files[".factory/factory.yaml"] = profile
    return rules.spec_problems({"specs/004-x"}, files.get)


class JiraLine(unittest.TestCase):
    def test_with_the_overlay_on_the_line_is_required(self) -> None:
        for line, ok in (("**Jira**: FIN-12", True), ("**Jira**: FIN-12, FIN-3", True), ("**Jira**: –", True),
                         ("**Jira**: -", True), (None, False), ("**Jira**: [KEY of the Jira intake ticket, or –]", False),
                         ("**Jira**: OTHER-1", False), ("**Jira**: FIN-0", False), ("**Jira**:", False)):
            with self.subTest(line=line):
                found = problems(JIRA, spec(line))
                self.assertEqual(found == [], ok, found)
                if not ok:
                    self.assertIn("**Jira**", found[0])

    def test_a_line_only_inside_a_comment_does_not_count(self) -> None:
        text = spec(None).replace("<!-- the template's comment -->", "<!--\n**Jira**: FIN-1\n-->")
        self.assertEqual(len(problems(JIRA, text)), 1)

    def test_without_the_overlay_nothing_is_checked(self) -> None:
        for profile in (OFF, None, OFF + "external-tracker: none\n"):
            with self.subTest(profile=profile):
                self.assertEqual(problems(profile, spec(None)), [])

    def test_the_overlay_on_without_a_project_fails_closed(self) -> None:
        found = problems("external-tracker: jira\n", spec("**Jira**: –"))
        self.assertEqual(len(found), 1)
        self.assertIn("without a valid jira.project", found[0])

    def test_the_project_is_read_as_the_profile_rules_read_it(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts"))
        import tracker_sync  # noqa: PLC0415  (the test may import it; CI's script never does)
        shapes = (JIRA, JIRA.replace("project: FIN", "project: FIN   # the key"), JIRA.replace("jira:\n", "jira:   # block\n"),
                  JIRA.replace("  project:", "# the project\n  project:"), JIRA.replace("  project:", "  # the project\n  project:"),
                  JIRA.replace("  project:", "\n  project:"), JIRA.replace("project: FIN", "project: \"FIN\""),
                  JIRA.replace("project: FIN", "project: 'FIN'  # quoted"),
                  JIRA.replace("external-tracker: jira", "external-tracker: \"jira\"  # on"),
                  "jira:\n  site: https://example.atlassian.net\n  project: FIN\n  label: af-demo\nexternal-tracker: jira\n")
        for profile in shapes:
            with self.subTest(profile=profile):
                tracker, values, errors = tracker_sync.profile_errors(profile)
                self.assertEqual((tracker, errors), ("jira", []))
                self.assertEqual(rules.jira_project(profile), values["project"])

    def test_the_template_line_is_a_placeholder_until_filled(self) -> None:
        template = (ROOT / "speckit/presets/ai-factory-base/templates/spec-sources.md").read_text(encoding="utf-8")
        line = next(l for l in template.splitlines() if l.startswith("**Jira**:"))
        self.assertTrue(problems(JIRA, spec(line)))
        self.assertTrue(template.lstrip().startswith("## Sources *(mandatory)*\n\n**Jira**:"))


if __name__ == "__main__":
    unittest.main()
