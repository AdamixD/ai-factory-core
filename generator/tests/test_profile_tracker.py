"""The external tracker keys of `.factory/factory.yaml` (spec 416, FR-49, ADR-0078, ADR-0079)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from factory.init import Request, render_profile
from factory.profile import Jira, label_error, load_profile

from .helpers import RepoCase

CORE = Path(__file__).resolve().parents[2]
VALID = "external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: INV\n  label: af-invoices\n"


class TrackerCase(RepoCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("stacks/common/stack.yaml", "schema: 1\n")

    def load(self, body: str, kind: str = "product"):
        self.write(".factory/factory.yaml", f"schema: 1\nproduct: demo\nkind: {kind}\nstacks: []\n{body}")
        return load_profile(self.root)

    def one_error(self, body: str, *needles: str) -> str:
        profile, errors = self.load(body)
        self.assertEqual(len(errors), 1, errors)
        for needle in needles:
            self.assertIn(needle, errors[0])
        self.assertIsNone(profile.jira)
        return errors[0]


class ValidProfiles(TrackerCase):
    """User Story 1."""

    def test_jira_in_a_product(self) -> None:
        profile, errors = self.load(VALID)
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "jira")
        self.assertEqual(profile.jira, Jira("https://example.atlassian.net", "INV", "af-invoices"))

    def test_jira_in_core(self) -> None:
        profile, errors = self.load(VALID, kind="core")
        self.assertEqual(errors, [])
        self.assertEqual(profile.jira, Jira("https://example.atlassian.net", "INV", "af-invoices"))

    def test_absent_keys_mean_none(self) -> None:
        profile, errors = self.load("")
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "none")
        self.assertIsNone(profile.jira)

    def test_explicit_none(self) -> None:
        profile, errors = self.load("external-tracker: none\n")
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "none")

    def test_quoted_values_and_boundaries(self) -> None:
        label = "af-" + "a" * 252  # 255 characters
        body = f'external-tracker: "jira"\njira:\n  site: "https://my-team-2.atlassian.net"\n  project: "A_1234567B"\n  label: "{label}"\n'
        profile, errors = self.load(body)
        self.assertEqual(errors, [])
        self.assertEqual(profile.jira, Jira("https://my-team-2.atlassian.net", "A_1234567B", label))

    def test_digits_and_groups_in_a_label(self) -> None:
        profile, errors = self.load(VALID.replace("af-invoices", "af-invoices-2-eu"))
        self.assertEqual(errors, [])
        self.assertEqual(profile.jira.label, "af-invoices-2-eu")


class TrackerValue(TrackerCase):
    """User Story 2, scenarios 7 and 8, and the null tracker."""

    def test_unknown_value(self) -> None:
        self.one_error("external-tracker: github\n", "external-tracker", "none | jira")

    def test_null_value(self) -> None:
        self.one_error("external-tracker:\n", "external-tracker", "none | jira")

    def test_block_without_tracker(self) -> None:
        self.one_error(VALID.replace("external-tracker: jira\n", ""), "jira", "only with `external-tracker: jira`")

    def test_block_with_none(self) -> None:
        self.one_error(VALID.replace("external-tracker: jira", "external-tracker: none"), "jira", "only with `external-tracker: jira`")

    def test_empty_block_with_none(self) -> None:
        self.one_error("external-tracker: none\njira:\n", "jira", "only with `external-tracker: jira`")


class JiraBlock(TrackerCase):
    """User Story 2, scenarios 1, 2, 9 and 10."""

    def test_missing_block(self) -> None:
        self.one_error("external-tracker: jira\n", "jira:", "required")

    def test_null_block(self) -> None:
        self.one_error("external-tracker: jira\njira:\n", "jira", "mapping")

    def test_block_not_a_mapping(self) -> None:
        self.one_error("external-tracker: jira\njira: [INV]\n", "jira", "mapping")

    def test_missing_keys(self) -> None:
        for key in ("site", "project", "label"):
            with self.subTest(key=key):
                body = "".join(line + "\n" for line in VALID.splitlines() if not line.strip().startswith(f"{key}:"))
                self.one_error(body, f"jira.{key}", "required")

    def test_unknown_key(self) -> None:
        self.one_error(VALID + "  token: secret\n", "jira.token", "unknown")

    def test_value_not_a_string(self) -> None:
        self.one_error(VALID.replace("project: INV", "project: 123"), "jira.project", "string")

    def test_several_errors_one_per_key(self) -> None:
        body = "external-tracker: jira\njira:\n  site: http://x\n  project: inv\n  label: invoices\n"
        _, errors = self.load(body)
        self.assertEqual(len(errors), 3, errors)
        for key, error in zip(("jira.site", "jira.project", "jira.label"), errors):
            self.assertIn(key, error)


class Label(TrackerCase):
    """User Story 2, scenarios 3 and 4 (ADR-0079)."""

    def label(self, label: str, *needles: str) -> None:
        with self.subTest(label=label):
            self.one_error(VALID.replace("label: af-invoices", f'label: "{label}"'), "jira.label", *needles)

    def test_rules(self) -> None:
        self.label("invoices", "af-")
        self.label("af-Invoices", "lower-case")
        self.label("af:invoices", "colon")
        self.label("af-inv:oices", "colon")
        self.label("af-", "kebab-case")
        self.label("af--invoices", "kebab-case")
        self.label("af-invoices-", "kebab-case")
        self.label("af-invoices ", "kebab-case")
        self.label("af-inv_oices", "kebab-case")
        self.label("af-" + "a" * 253, "255")

    def test_technical_labels_cannot_be_repository_labels(self) -> None:
        """ADR-0083: the technical labels have no prefix, so the `af-` rule keeps them out; the old
        reserved names are ordinary repository labels now."""
        for label in ("intake", "wrong-product", "outside-repo"):
            self.label(label, "af-")
        for label in ("af-intake", "af-wrong-product", "af-outside-repo"):
            self.assertIsNone(label_error(label), label)


class SiteAndProject(TrackerCase):
    """User Story 2, scenarios 5 and 6."""

    def test_sites(self) -> None:
        for site in ("http://example.atlassian.net", "https://example.atlassian.net/", "https://example.atlassian.net/jira",
                     "https://Example.atlassian.net", "https://jira.example.com", "https://example.atlassian.net:443",
                     "https://-example.atlassian.net", "https://a.b.atlassian.net"):
            with self.subTest(site=site):
                self.one_error(VALID.replace("https://example.atlassian.net", site), "jira.site", "https://<name>.atlassian.net")

    def test_projects(self) -> None:
        for project in ("inv", "I", "1NV", "INV-1", "ABCDEFGHIJK", "_INV"):
            with self.subTest(project=project):
                self.one_error(VALID.replace("project: INV", f'project: "{project}"'), "jira.project", "upper-case letter")


class TemplateProfile(unittest.TestCase):
    """User Story 3: the product template's profile (spec FR-011)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.product = Path(self._tmp.name)
        text = (CORE / "stacks/common/template/.factory/factory.yaml").read_text(encoding="utf-8")
        self.text = render_profile(text, Request("smoke", (), self.product), "unknown")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def load(self, text: str):
        (self.product / ".factory").mkdir(exist_ok=True)
        (self.product / ".factory/factory.yaml").write_text(text, encoding="utf-8")
        return load_profile(CORE, self.product)

    def test_shows_the_setting_and_loads(self) -> None:
        self.assertRegex(self.text, r"(?m)^external-tracker: none\s+# none \| jira.*ADR-0078")
        for key in ("# jira:", "#   site:", "#   project:", "#   label:"):
            self.assertIn(key, self.text)
        profile, errors = self.load(self.text)
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "none")

    def test_uncommented_example_loads(self) -> None:
        lines = []
        for line in self.text.splitlines():
            if line.startswith("external-tracker:"):
                line = "external-tracker: jira"
            elif line.startswith("# jira:") or line.startswith("#   "):
                line = line[2:]
            lines.append(line)
        profile, errors = self.load("\n".join(lines) + "\n")
        self.assertEqual(errors, [])
        self.assertEqual(profile.tracker, "jira")
        self.assertIsNotNone(profile.jira)


if __name__ == "__main__":
    unittest.main()
