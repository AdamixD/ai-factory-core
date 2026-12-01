"""The catalogue's post-processing of shadcn CLI output (spec 063 plan decision 6, ADR-0036).

`stacks/react/catalogue/postprocess.py` applies the motion patches, replaces literal motion
values, moves the `use-mobile` import and drops unused `React` imports. These tests run it on a
temporary catalogue, so the paths an upgrade of the CLI depends on are exercised.
"""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

from .test_init import CORE

SPEC = importlib.util.spec_from_file_location("postprocess", CORE / "stacks/react/catalogue/postprocess.py")
assert SPEC and SPEC.loader
postprocess = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(postprocess)

CLI = '''import * as React from "react"
import { Dialog as DialogPrimitive } from "@base-ui/react/dialog"

function DialogContent() {
  return <DialogPrimitive.Popup className="fixed duration-100" />
}

export { DialogContent }
'''
PATCHED = CLI.replace('className="fixed duration-100"', 'className="fixed inset-0"').replace(
    "function DialogContent() {\n", "function DialogContent() {\n  const open = React.useContext(OpenContext)\n"
)


def diff(name: str, before: str, after: str) -> str:
    import difflib

    lines = difflib.unified_diff(
        before.splitlines(keepends=True), after.splitlines(keepends=True), f"a/ui/{name}", f"b/ui/{name}"
    )
    return "".join(lines)


class PostProcess(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "ui").mkdir()
        (self.root / "patches").mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        (self.root / rel).write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def test_applies_a_patch_once_and_check_then_passes(self) -> None:
        self.write("ui/dialog.tsx", CLI)
        self.write("patches/dialog.tsx.patch", diff("dialog.tsx", CLI, PATCHED))
        self.assertIn("dialog.tsx: not post-processed; run postprocess.py", postprocess.process(check=True, root=self.root))
        self.assertEqual(postprocess.process(check=False, root=self.root), [])
        self.assertEqual(self.read("ui/dialog.tsx"), PATCHED)
        self.assertEqual(postprocess.process(check=False, root=self.root), [])  # idempotent
        self.assertEqual(postprocess.process(check=True, root=self.root), [])

    def test_reports_a_patch_that_no_longer_applies(self) -> None:
        self.write("ui/dialog.tsx", CLI.replace("fixed duration-100", "fixed duration-150 shadow"))
        self.write("patches/dialog.tsx.patch", diff("dialog.tsx", CLI, PATCHED))
        problems = "\n".join(postprocess.process(check=False, root=self.root))
        self.assertIn("patches/dialog.tsx.patch does not apply", problems)

    def test_rejects_a_patch_named_after_another_file(self) -> None:
        self.write("ui/dialog.tsx", CLI)
        self.write("patches/sheet.tsx.patch", diff("dialog.tsx", CLI, PATCHED))
        self.assertIn("must patch ui/dialog.tsx", "\n".join(postprocess.process(check=True, root=self.root)))

    def test_reports_a_malformed_patch_without_crashing(self) -> None:
        self.write("ui/dialog.tsx", CLI)
        self.write("patches/dialog.tsx.patch", "not a diff\n")
        problems = "\n".join(postprocess.process(check=True, root=self.root))
        self.assertIn("patches/dialog.tsx.patch: not a unified diff", problems)

    def test_drops_an_unused_react_import_only(self) -> None:
        self.write("ui/kbd.tsx", 'import * as React from "react"\nexport const Kbd = () => <kbd />\n')
        self.write("ui/used.tsx", 'import * as React from "react"\nexport const X = React.useId\n')
        postprocess.process(check=False, root=self.root)
        self.assertNotIn("import * as React", self.read("ui/kbd.tsx"))
        self.assertIn("import * as React", self.read("ui/used.tsx"))

    def test_rewrites_the_use_mobile_import_and_flags_other_hooks(self) -> None:
        self.write("ui/sidebar.tsx", 'import { useIsMobile } from "@/hooks/use-mobile"\nexport const s = useIsMobile\n')
        self.write("ui/other.tsx", 'import { useThing } from "@/hooks/use-thing"\nexport const o = useThing\n')
        problems = "\n".join(postprocess.process(check=False, root=self.root))
        self.assertIn('"@/components/ui/use-mobile"', self.read("ui/sidebar.tsx"))
        self.assertIn("other.tsx:1: imports from src/hooks/", problems)
        self.assertNotIn("sidebar.tsx", problems)

    def test_flags_a_literal_duration(self) -> None:
        self.write("ui/new.tsx", 'export const N = () => <div className="transition duration-300" />\n')
        self.assertIn("literal motion value 'duration-300'", "\n".join(postprocess.process(check=True, root=self.root)))


if __name__ == "__main__":
    unittest.main()
