"""The Playwright container pin agrees everywhere (spec 061 plan decision 4, ADR-0037).

Baselines are rendered only in `mcr.microsoft.com/playwright:<tag>@sha256:<digest>`: by
`web/scripts/baselines.mjs` (npm run e2e:update), by the product job `Web`, by core's
`Template smoke` and by core's dashboard (`dashboard/scripts/baselines.mjs`, job `Dashboard app`).
All must name the same digest, and the tag must be the version of
`@playwright/test` in the template's `package.json` and lockfile (the image carries the browser
build that version expects).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "stacks/react/template"
IMAGE = re.compile(r"mcr\.microsoft\.com/playwright:v(\d+\.\d+\.\d+)-noble@sha256:([0-9a-f]{64})")
DASHBOARD = ROOT / "dashboard"  # core's own application on the catalogue (ADR-0062, US-21)
FILES = (
    TEMPLATE / "scripts/baselines.mjs",
    ROOT / "stacks/react/managed/ci.yml",
    ROOT / ".github/workflows/ci.yml",
    ROOT / ".github/workflows/dashboard.yml",
    DASHBOARD / "scripts/baselines.mjs",
)
WORKFLOWS = FILES[1:4]


class PlaywrightPins(unittest.TestCase):
    def images(self, path: Path) -> set[tuple[str, str]]:
        found = set(IMAGE.findall(path.read_text(encoding="utf-8")))
        self.assertTrue(found, f"{path.relative_to(ROOT)} names no pinned Playwright image")
        return found

    def test_one_image_everywhere(self) -> None:
        pins = {path.relative_to(ROOT).as_posix(): self.images(path) for path in FILES}
        everything = set().union(*pins.values())
        self.assertEqual(len(everything), 1, f"different Playwright images: {pins}")

    def test_tag_matches_the_npm_pin(self) -> None:
        (tag, _digest), = self.images(FILES[0])
        for web in (TEMPLATE, DASHBOARD):
            package = json.loads((web / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(package["devDependencies"]["@playwright/test"], tag)
            lock = json.loads((web / "package-lock.json").read_text(encoding="utf-8"))
            for name in ("@playwright/test", "playwright", "playwright-core"):
                with self.subTest(web=web.name, package=name):
                    self.assertEqual(lock["packages"][f"node_modules/{name}"]["version"], tag)

    def test_jobs_with_baselines_run_in_the_container(self) -> None:
        for path in WORKFLOWS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(workflow=path.name):
                self.assertIn("options: --ipc=host", text)
                self.assertIn('AF_BASELINES: "1"', text)


if __name__ == "__main__":
    unittest.main()
