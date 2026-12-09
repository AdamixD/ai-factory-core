"""The bot tracker-sync reads the profile keys with the rules of the generator (spec 424 FR-002; spec 416).

scripts/tracker_sync.py runs without the generator (standard library only), so it mirrors the
rules of `generator/factory/profile.py`. This test keeps the two equal: the constants, and the
errors both readers give on a table of profiles written in block style with string values (the
form the product template uses).
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

from factory import profile as rules
from factory.profile import load_profile

from .helpers import RepoCase

CORE = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("tracker_sync", CORE / "scripts/tracker_sync.py")
bot = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault("tracker_sync", bot)  # dataclasses look their module up
_SPEC.loader.exec_module(bot)

BLOCK = "jira:\n  site: https://example.atlassian.net\n  project: FIN\n  label: af-demo\n"
CASES = {
    "absent": "",
    "none": "external-tracker: none\n",
    "jira": "external-tracker: jira\n" + BLOCK,
    "jira with comments and quotes": "external-tracker: jira   # on\n" + BLOCK.replace("FIN", '"FIN"  # key'),
    "unknown tracker": "external-tracker: github\n",
    "block without jira": "external-tracker: none\n" + BLOCK,
    "block missing": "external-tracker: jira\n",
    "key missing": "external-tracker: jira\n" + BLOCK.replace("  label: af-demo\n", ""),
    "unknown key": "external-tracker: jira\n" + BLOCK + "  token: x\n",
    "label without af-": "external-tracker: jira\n" + BLOCK.replace("af-demo", "demo"),
    "label with colon": "external-tracker: jira\n" + BLOCK.replace("af-demo", "af:demo"),
    "old technical name": "external-tracker: jira\n" + BLOCK.replace("af-demo", "af-wrong-product"),  # valid since ADR-0083
    "upper-case label": "external-tracker: jira\n" + BLOCK.replace("af-demo", "af-Demo"),
    "double hyphen": "external-tracker: jira\n" + BLOCK.replace("af-demo", "af--demo"),
    "long label": "external-tracker: jira\n" + BLOCK.replace("af-demo", "af-" + "a" * 253),
    "site with slash": "external-tracker: jira\n" + BLOCK.replace(".net", ".net/"),
    "site not cloud": "external-tracker: jira\n" + BLOCK.replace("example.atlassian.net", "jira.example.com"),
    "lower-case key": "external-tracker: jira\n" + BLOCK.replace("FIN", "fin"),
    "long key": "external-tracker: jira\n" + BLOCK.replace("FIN", "FINANCETRIAL"),
}


class MirroredRules(unittest.TestCase):
    def test_constants_are_equal(self) -> None:
        for name in ("TRACKERS", "JIRA_KEYS", "LABEL_MAX"):
            self.assertEqual(getattr(bot, name), getattr(rules, name), name)
        for name in ("LABEL", "JIRA_SITE", "JIRA_PROJECT"):
            self.assertEqual(getattr(bot, name).pattern, getattr(rules, name).pattern, name)

    def test_no_technical_label_is_a_repository_label(self) -> None:
        """ADR-0083: the bot's technical labels never pass the profile's label rules."""
        self.assertEqual(bot.TECHNICAL_LABELS, ("intake", "wrong-product", "outside-repo"))
        for label in bot.TECHNICAL_LABELS:
            self.assertIsNotNone(rules.label_error(label), label)


class BothReadersAgree(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", "schema: 1\n")

    def test_table(self) -> None:
        for case, body in CASES.items():
            with self.subTest(case=case):
                text = f"schema: 1\nproduct: demo\nkind: product\nstacks: []\n{body}"
                self.write(".factory/factory.yaml", text)
                profile, errors = load_profile(self.root)
                tracker, values, bot_errors = bot.profile_errors(text)
                self.assertEqual(bot_errors, errors)
                self.assertEqual(tracker, profile.tracker)
                if profile.jira is not None:
                    self.assertEqual(values, {"site": profile.jira.site, "project": profile.jira.project,
                                              "label": profile.jira.label})
                    self.assertEqual(bot.read_target(self.root), bot.Target(**values))


if __name__ == "__main__":
    unittest.main()
