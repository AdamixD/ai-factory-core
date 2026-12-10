"""The dashboard archive (spec 541 FR-003, FR-005; contracts/dashboard-archive.md): scripts/dashboard_bundle.py.

Run: python3 -m unittest discover -s scripts/tests -p 'test_dashboard_bundle.py'
"""

from __future__ import annotations

import gzip
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dashboard_bundle as bundle  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "dashboard_bundle.py"


def crafted(*members: tuple[str, bytes | None, bytes]) -> bytes:
    """A gzip tar of (name, kind, data) members: kind REGTYPE, SYMTYPE or DIRTYPE."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for name, kind, data in members:
            info = tarfile.TarInfo(name)
            info.type = kind or tarfile.REGTYPE
            if info.type == tarfile.SYMTYPE:
                info.linkname = "index.html"
                tar.addfile(info)
            elif info.type == tarfile.DIRTYPE:
                tar.addfile(info)
            else:
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
    return gzip.compress(raw.getvalue(), mtime=0)


INDEX = ("index.html", tarfile.REGTYPE, b"<html></html>")


class BundleCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="bundle-"))
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)], check=False))
        self.dist = self.tmp / "dist"
        (self.dist / "assets").mkdir(parents=True)
        (self.dist / ".vite").mkdir()
        (self.dist / "index.html").write_text("<html>dashboard</html>\n")
        (self.dist / "assets" / "app.js").write_text("console.log(1)\n")
        (self.dist / ".vite" / "manifest.json").write_text("{}\n")


class AssetName(unittest.TestCase):
    def test_name_from_the_tag(self) -> None:
        self.assertEqual(bundle.asset_name("v0.4.0"), "ai-factory-dashboard-v0.4.0.tar.gz")

    def test_refuses_a_non_release_tag(self) -> None:
        for tag in ("0.4.0", "v0.4", "v0.4.0-rc1", "", "../v0.4.0"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                bundle.asset_name(tag)


class Pack(BundleCase):
    def test_equal_files_give_equal_bytes(self) -> None:
        first, second = self.tmp / "a.tar.gz", self.tmp / "b.tar.gz"
        digest = bundle.pack(self.dist, first, 1700000000)
        os.utime(self.dist / "index.html", (1, 1))  # the files' own times never matter
        self.assertEqual(bundle.pack(self.dist, second, 1700000000), digest)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(bundle.sha256(first.read_bytes()), digest)

    def test_members_owner_mode_time_and_no_vite(self) -> None:
        data = bundle.pack_bytes(self.dist, 1700000000)
        self.assertEqual(data[4:8], b"\0\0\0\0")  # gzip header without a time
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            infos = tar.getmembers()
        self.assertEqual([i.name for i in infos], ["assets/app.js", "index.html"])
        for info in infos:
            self.assertEqual((info.uid, info.gid, info.uname, info.gname, info.mode, info.mtime),
                             (0, 0, "", "", 0o644, 1700000000))
        self.assertEqual(bundle.read(data)["index.html"], b"<html>dashboard</html>\n")

    def test_refuses_a_symbolic_link(self) -> None:
        (self.dist / "assets" / "link.js").symlink_to(self.dist / "assets" / "app.js")
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            bundle.pack_bytes(self.dist, 0)

    def test_refuses_no_index_and_empty(self) -> None:
        (self.dist / "index.html").unlink()
        with self.assertRaisesRegex(ValueError, "no index.html"):
            bundle.pack_bytes(self.dist, 0)
        empty = self.tmp / "empty"
        empty.mkdir()
        with self.assertRaisesRegex(ValueError, "no files"):
            bundle.pack_bytes(empty, 0)
        with self.assertRaisesRegex(ValueError, "not a directory"):
            bundle.pack_bytes(self.tmp / "missing", 0)


class Read(unittest.TestCase):
    def assertRefused(self, data: bytes, pattern: str) -> None:
        with self.assertRaisesRegex(ValueError, pattern):
            bundle.read(data)

    def test_reads_regular_files(self) -> None:
        members = bundle.read(crafted(INDEX, ("assets/a.js", None, b"x")))
        self.assertEqual(members, {"index.html": b"<html></html>", "assets/a.js": b"x"})

    def test_refuses_links_and_directories(self) -> None:
        self.assertRefused(crafted(INDEX, ("a.js", tarfile.SYMTYPE, b"")), "not a regular file")
        self.assertRefused(crafted(("assets", tarfile.DIRTYPE, b""), INDEX), "not a regular file")

    def test_refuses_paths_outside(self) -> None:
        for name in ("/etc/passwd", "../x.js", "assets/../../x.js", "./index2.html", "assets//a.js", "a\\b.js"):
            with self.subTest(name=name):
                self.assertRefused(crafted(INDEX, (name, None, b"x")), "relative path|component")

    def test_refuses_duplicates_and_case_collisions(self) -> None:
        self.assertRefused(crafted(INDEX, ("a.js", None, b"1"), ("a.js", None, b"2")), "duplicate")
        self.assertRefused(crafted(INDEX, ("A.js", None, b"1"), ("a.js", None, b"2")), "only by case")

    def test_refuses_too_many_members_and_bytes(self) -> None:
        many = [INDEX, *((f"f{i}.js", None, b"") for i in range(bundle.MAX_MEMBERS))]
        self.assertRefused(crafted(*many), "more than 2000 members")
        limit = bundle.MAX_BYTES
        try:
            bundle.MAX_BYTES = 10
            self.assertRefused(crafted(INDEX), "bytes unpacked")
        finally:
            bundle.MAX_BYTES = limit

    def test_refuses_non_archives_and_no_index(self) -> None:
        self.assertRefused(b"not gzip", "not a gzip tar")
        self.assertRefused(gzip.compress(b"not a tar"), "not a")
        self.assertRefused(crafted(("a.js", None, b"x")), "no index.html")
        self.assertRefused(crafted(), "empty archive")


class Cli(BundleCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_pack_and_read(self) -> None:
        out = self.tmp / "a.tar.gz"
        packed = self.run_cli("pack", "--dist", str(self.dist), "--out", str(out), "--mtime", "0")
        self.assertEqual(packed.returncode, 0, packed.stderr)
        self.assertEqual(packed.stdout.strip(), bundle.sha256(out.read_bytes()))
        listed = self.run_cli("read", str(out))
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual([line.split("\t")[0] for line in listed.stdout.splitlines()], ["assets/app.js", "index.html"])

    def test_refusal_and_usage(self) -> None:
        bad = self.tmp / "bad.tar.gz"
        bad.write_bytes(b"x")
        self.assertEqual(self.run_cli("read", str(bad)).returncode, 1)
        self.assertEqual(self.run_cli("pack", "--dist", str(self.dist)).returncode, 64)


if __name__ == "__main__":
    unittest.main()
