"""Offline steps of scripts/ci/check_speckit_drift.py for presets and bundles (spec 045, ADR-0027)
and for the skills of both integrations (spec 463, ADR-0087).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "ci" / "check_speckit_drift.py"
spec = importlib.util.spec_from_file_location("check_speckit_drift", SCRIPT)
drift = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drift)

BUNDLE = """\
schema_version: "1.0"

bundle:
  id: ai-factory
  name: "AI Factory"
  version: "0.2.0"
  role: "product team"

provides:
  presets:
    - id: ai-factory-base
      version: "0.1.0"
"""
LOCK = {
    "extensions": [],
    "presets": [{"id": "ai-factory-base", "source": "speckit/presets/ai-factory-base", "priority": 10}],
    "bundles": [{"id": "ai-factory", "source": "speckit/bundles/ai-factory"}],
}


class DriftCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for base in ("speckit/presets/ai-factory-base", ".specify/presets/ai-factory-base"):
            self.write(f"{base}/preset.yml", "preset: base\n")
            self.write(f"{base}/templates/spec-sources.md", "## Sources\n")
        self.write("speckit/bundles/ai-factory/bundle.yml", BUNDLE)
        self.records([{"bundle_id": "ai-factory", "version": "0.2.0"}])

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def records(self, bundles: list[dict]) -> None:
        self.write(".specify/bundle-records.json", json.dumps({"schema_version": "1.0", "bundles": bundles}))


class Presets(DriftCase):
    def test_equal_copy(self) -> None:
        self.assertEqual(drift.check_extensions(self.root, LOCK), [])

    def test_differing_file(self) -> None:
        self.write("speckit/presets/ai-factory-base/templates/spec-sources.md", "## Sources (changed)\n")
        errors = drift.check_extensions(self.root, LOCK)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("preset ai-factory-base: installed templates/spec-sources.md differs", errors[0])
        self.assertIn("specify preset add --dev speckit/presets/ai-factory-base --priority 10", errors[0])

    def test_new_source_file_not_installed(self) -> None:
        self.write("speckit/presets/ai-factory-base/README.md", "# x\n")
        self.assertIn("README.md not installed", " ".join(drift.check_extensions(self.root, LOCK)))

    def test_installed_file_without_source(self) -> None:
        self.write(".specify/presets/ai-factory-base/extra.md", "x\n")
        self.assertIn("installed extra.md has no source", " ".join(drift.check_extensions(self.root, LOCK)))

    def test_preset_not_installed(self) -> None:
        for path in sorted((self.root / ".specify/presets").rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        errors = drift.check_extensions(self.root, LOCK)
        self.assertEqual(len(errors), 2, errors)

    def test_missing_source(self) -> None:
        lock = {"presets": [{"id": "x", "source": "speckit/presets/x"}]}
        self.assertEqual(drift.check_extensions(self.root, lock), ["preset source missing: speckit/presets/x"])


class Bundles(DriftCase):
    def test_recorded_at_source_version(self) -> None:
        self.assertEqual(drift.check_bundles(self.root, LOCK), [])

    def test_version_read_from_bundle_mapping_only(self) -> None:
        self.assertEqual(drift.bundle_version(self.root / "speckit/bundles/ai-factory/bundle.yml"), "0.2.0")

    def test_wrong_version(self) -> None:
        self.records([{"bundle_id": "ai-factory", "version": "0.1.0"}])
        errors = drift.check_bundles(self.root, LOCK)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("recorded version '0.1.0' != source '0.2.0'", errors[0])
        self.assertIn("--refresh", errors[0])

    def test_not_recorded(self) -> None:
        self.records([])
        self.assertIn("not recorded", " ".join(drift.check_bundles(self.root, LOCK)))

    def test_no_records_file(self) -> None:
        (self.root / ".specify/bundle-records.json").unlink()
        self.assertIn("not recorded", " ".join(drift.check_bundles(self.root, LOCK)))

    def test_no_bundles_in_lock(self) -> None:
        (self.root / ".specify/bundle-records.json").unlink()
        self.assertEqual(drift.check_bundles(self.root, {"bundles": []}), [])


class Files(DriftCase):
    def test_preset_files_include_records(self) -> None:
        found = drift.preset_files(self.root)
        self.assertIn(".specify/bundle-records.json", found)
        self.assertIn(".specify/presets/ai-factory-base/preset.yml", found)

    def test_record_timestamps_ignored(self) -> None:
        path = self.root / ".specify/bundle-records.json"
        before = drift.content_hash(path)
        self.records([{"bundle_id": "ai-factory", "version": "0.2.0", "installed_at": "2026-11-30T00:00:00Z"}])
        self.assertEqual(drift.content_hash(path), before)


class Integrations(DriftCase):
    """Spec 463: the extension skills of every integration are checked; they are in no manifest."""

    TWO = {**LOCK, "integrations": ["claude", "copilot"], "extensions": [{"id": "ai-factory", "source": "x"}]}
    SKILLS = (".claude/skills/speckit-ai-factory-feature/SKILL.md", ".github/skills/speckit-ai-factory-feature/SKILL.md")

    def setUp(self) -> None:
        super().setUp()
        for rel in self.SKILLS:
            self.write(rel, "feature\n")
        self.write(".github/skills/af-pr/SKILL.md", "generated\n")

    def test_extension_files_of_both_integrations(self) -> None:
        found = drift.extension_files(self.root, self.TWO)
        for rel in self.SKILLS:
            self.assertIn(rel, found)
        self.assertNotIn(".github/skills/af-pr/SKILL.md", found)

    def test_extension_files_of_one_integration(self) -> None:
        found = drift.extension_files(self.root, {**self.TWO, "integrations": ["claude"]})
        self.assertIn(self.SKILLS[0], found)
        self.assertNotIn(self.SKILLS[1], found)

    def test_unknown_integration_stops(self) -> None:
        with self.assertRaisesRegex(SystemExit, "no skills directory known for integration 'gemini'"):
            drift.extension_files(self.root, {**self.TWO, "integrations": ["claude", "gemini"]})

    def test_hand_edited_copilot_skills_fail(self) -> None:
        """A one-byte edit of a Copilot core skill fails integrity (manifest) and upstream; one of the
        Copilot extension skill fails upstream (SC-002, AC US3/2)."""
        task = ".github/skills/speckit-tasks/SKILL.md"
        self.write(task, "tasks\n")
        manifest = {"version": "1.5.0", "files": {task: drift.sha256(self.root / task)}}
        self.write(".specify/integrations/copilot.manifest.json", json.dumps(manifest))
        fresh_files = {task: "tasks\n", ".specify/integrations/copilot.manifest.json": json.dumps(manifest),
                       **{rel: "feature\n" for rel in self.SKILLS}}

        def fresh_install(lock: dict, target: Path, root: Path) -> None:
            for rel in drift.preset_files(root):  # the fixture's preset and bundle, as installed
                fresh_files.setdefault(rel, (root / rel).read_text(encoding="utf-8"))
            for rel, text in fresh_files.items():
                path = target / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")

        original, drift.fresh_install = drift.fresh_install, fresh_install
        self.addCleanup(setattr, drift, "fresh_install", original)
        self.assertEqual(drift.check_integrity(self.root), [])
        self.assertEqual(drift.check_upstream(self.root, self.TWO), [])
        self.write(task, "tasks\nx")
        self.write(self.SKILLS[1], "feature\nx")
        self.assertEqual(drift.check_integrity(self.root), [f"hand-edited managed file {task} (hash differs from manifest)"])
        errors = drift.check_upstream(self.root, self.TWO)
        self.assertIn(f"differs from pinned upstream: {task}", errors)
        self.assertIn(f"differs from pinned upstream: {self.SKILLS[1]}", errors)


if __name__ == "__main__":
    unittest.main()
