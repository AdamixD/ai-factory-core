"""Product sync from core tags (spec 199 US1–US4, SC-001; ADR-0005, ADR-0013, ADR-0020, ADR-0021, ADR-0060, ADR-0064).

The fixture: a throwaway core (the catalogue fixture of `test_catalogue`) committed on `main`
with an annotated tag, pushed to a local bare `origin` whose URL is a GitHub URL rewritten
with `url.<bare>.insteadOf`; a product made by `factory init --skip-speckit`, committed on
`develop` and pushed to its own bare `origin`; a fake `gh` on `PATH` that answers from JSON
files and logs its calls; a fake Spec Kit runner. No network, no GitHub.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from factory import product, speckit
from factory.init import Request, init

from .test_catalogue import CatalogueCase
from .test_init import CONSTITUTION, CORE, LOCK

SYNC = Path(__file__).resolve().parents[1] / "factory_sync.py"
REPOSITORY = "acme/ai-factory-core"
CORE_URL = f"https://github.com/{REPOSITORY}.git"
BLOCK = "## From ai-factory-core\n\nGenerated rules.\n"
CI = ".github/workflows/ci.yml"

FAKE_GH = """\
#!@PYTHON@
import json, os, sys
state = os.environ["FAKE_GH"]
args = sys.argv[1:]
with open(os.path.join(state, "calls.log"), "a") as log:
    log.write(json.dumps(args) + "\\n")


def load(name, default):
    try:
        with open(os.path.join(state, name)) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(name, data):
    with open(os.path.join(state, name), "w") as f:
        json.dump(data, f)


def value(flag):
    return args[args.index(flag) + 1] if flag in args else None


if args[:2] == ["release", "view"]:
    release = load("releases.json", {}).get(args[2])
    if release is None:
        print("release not found", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(release))
elif args[:1] == ["api"] and "/releases/tags/" in args[1]:  # the dashboard asset's digest (spec 541)
    if os.path.exists(os.path.join(state, "fail-assets")):
        print("HTTP 502", file=sys.stderr)
        sys.exit(1)
    release = load("releases.json", {}).get(args[1].rsplit("/", 1)[1])
    if release is None:
        print("gh: Not Found (HTTP 404)", file=sys.stderr)
        sys.exit(1)
    for asset in release.get("assets", []):
        print(f"{asset['name']}\\t{asset.get('digest') or ''}")
elif args[:2] == ["issue", "list"]:
    if os.path.exists(os.path.join(state, "fail-issue-list")):
        print("HTTP 502", file=sys.stderr)
        sys.exit(1)
    if os.path.exists(os.path.join(state, "garbage-issue-list")):
        print("<html>not json</html>")
        sys.exit(0)
    print(json.dumps(load("issues.json", [])))
elif args[:2] == ["issue", "create"]:
    if os.path.exists(os.path.join(state, "fail-issue-create")):
        print("HTTP 403: Resource not accessible", file=sys.stderr)
        sys.exit(1)
    if "--type" in args and os.path.exists(os.path.join(state, "no-types")):
        print("the owner has no issue types", file=sys.stderr)
        sys.exit(1)
    issues = load("issues.json", [])
    number = 40 + len(issues)
    issues.append({"number": number, "title": value("--title")})
    save("issue-bodies.json", load("issue-bodies.json", []) + [value("--body")])
    save("issues.json", issues)
    print(f"https://github.com/acme/ai-factory-demo/issues/{number}")
elif args[:2] == ["pr", "list"]:
    if os.path.exists(os.path.join(state, "garbage-pr-list")):
        print('[{"id": "no number"}]')
        sys.exit(0)
    if os.path.exists(os.path.join(state, "fail-pr-list")):
        print("HTTP 502", file=sys.stderr)
        sys.exit(1)
    print(json.dumps([{"number": p["number"]} for p in load("prs.json", []) if p["head"] == value("--head")]))
elif args[:2] in (["pr", "create"], ["pr", "edit"]):
    if os.path.exists(os.path.join(state, "fail-pr")):
        print("HTTP 401: Bad credentials", file=sys.stderr)
        sys.exit(1)
    prs = load("prs.json", [])
    with open(value("--body-file")) as f:
        body = f.read()
    if args[1] == "create":
        prs.append({"number": 90 + len(prs), "head": value("--head"), "base": value("--base"), "title": value("--title"), "body": body})
        print(f"https://github.com/acme/ai-factory-demo/pull/{prs[-1]['number']}")
    else:
        pr = next(p for p in prs if p["number"] == int(args[2]))
        pr.update(title=value("--title"), body=body)
    save("prs.json", prs)
else:
    print("unexpected gh call", args, file=sys.stderr)
    sys.exit(2)
"""


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {done.stderr}")
    return done.stdout.strip()


class ProductCase(CatalogueCase):
    """A tagged core, a product made by init from it, both with bare remotes, and a fake `gh`."""

    TAG = "v0.2.0"

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        # The fixture is built once per class and copied for each test to the same path, so
        # the absolute remote paths stay valid (git subprocesses dominate the run time).
        cls._base = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._base.cleanup)
        cls._template: Path | None = None

    def setUp(self) -> None:
        super().setUp()
        base = Path(self._base.name)
        self.work = base / "run"
        if self.work.exists():
            shutil.rmtree(self.work)
        self.state = self.work / "gh"
        bin_dir = self.work / "bin"
        identity = {f"GIT_{who}_{what}": value for who in ("AUTHOR", "COMMITTER") for what, value in (("NAME", "test"), ("EMAIL", "test@example.invalid"))}
        patcher = mock.patch.dict(os.environ, {**identity, "FAKE_GH": str(self.state), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.served: dict[str, bytes] = {}  # the dashboard archives by URL (spec 541), never the network
        self.fetched: list[str] = []
        self.fetch_failure: str | None = None
        no_network = mock.patch.object(product, "https_fetch", self.fetch)  # every path, init and stack add included
        no_network.start()
        self.addCleanup(no_network.stop)
        core = self.work / "core"
        self.product = self.target = self.work / "product"
        self.product_remote = self.work / "product.git"
        template = type(self)._template
        if template is not None:
            shutil.copytree(template, self.work, symlinks=True)
            self.root = core
            return
        shutil.copytree(self.root, core)  # the sources CatalogueCase wrote
        self.root = core
        self.state.mkdir()
        bin_dir.mkdir()
        fake = bin_dir / "gh"
        fake.write_text(FAKE_GH.replace("@PYTHON@", sys.executable), encoding="utf-8")
        fake.chmod(0o755)
        self.extra_core()
        # core: main + annotated tag, origin = a GitHub URL rewritten to a local bare repository
        core_remote = self.work / "core.git"
        git(self.work, "init", "--quiet", "--bare", str(core_remote))
        git(self.root, "init", "--quiet", "-b", "main")
        git(self.root, "config", f"url.{core_remote}.insteadOf", CORE_URL)
        git(self.root, "remote", "add", "origin", CORE_URL)
        self.release(self.TAG)
        # product: init from the tag, one commit on develop, pushed to its own bare origin
        self.assertEqual(self.run_init("ui"), [])
        git(self.work, "init", "--quiet", "--bare", str(self.product_remote))
        git(self.product, "add", "-A")
        git(self.product, "commit", "--quiet", "-m", "chore: #1 create product with factory init")
        git(self.product, "remote", "add", "origin", str(self.product_remote))
        git(self.product, "push", "--quiet", "-u", "origin", "develop")
        self.prepare()
        type(self)._template = base / "template"
        shutil.copytree(self.work, type(self)._template, symlinks=True)

    def prepare(self) -> None:
        """More setup after the product exists, kept in the class template (subclasses)."""

    def extra_core(self) -> None:
        """More core sources before the first commit (subclasses)."""

    def release(self, tag: str, changes: dict[str, str | None] | None = None, *, draft: bool | None = False,
                annotated: bool = True, push: bool = True) -> None:
        """Commit `changes` to core, tag HEAD and register the Release (`draft=None`: no Release)."""
        for rel, content in (changes or {}).items():
            if content is None:
                path = self.root / rel
                path.unlink()
                while path.parent != self.root and not any(path.parent.iterdir()):
                    path = path.parent
                    path.rmdir()
            else:
                self.write(rel, content)
        git(self.root, "add", "-A")
        git(self.root, "commit", "--quiet", "--allow-empty", "-m", f"release {tag}")
        git(self.root, "tag", *(["-a", "-m", tag] if annotated else []), tag)
        if push:
            git(self.root, "push", "--quiet", "origin", "HEAD:main", tag)
        if draft is not None:
            releases = self.gh_state("releases.json", {})
            releases[tag] = {"isDraft": draft, "url": f"https://github.com/{REPOSITORY}/releases/tag/{tag}"}
            (self.state / "releases.json").write_text(json.dumps(releases), encoding="utf-8")

    def gh_state(self, name: str, default):
        path = self.state / name
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default

    def gh_calls(self) -> list[list[str]]:
        path = self.state / "calls.log"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []

    def sync(self, **options) -> tuple[int, str]:
        lines: list[str] = []
        options.setdefault("skip_speckit", True)
        options.setdefault("fetch", self.fetch)
        code = product.run(self.root, self.product, out=lines.append, **options)
        return code, "\n".join(lines)

    def fetch(self, url: str) -> bytes | None:
        """The injected download of the dashboard asset (spec 541)."""
        self.fetched.append(url)
        if self.fetch_failure:
            raise OSError(self.fetch_failure)
        return self.served.get(url)

    def dashboard_archive(self, files: dict[str, str]) -> bytes:
        dist = self.work / "dist-src"
        if dist.exists():
            shutil.rmtree(dist)
        for rel, text in files.items():
            (dist / rel).parent.mkdir(parents=True, exist_ok=True)
            (dist / rel).write_text(text, encoding="utf-8")
        return product.dashboard_bundle.pack_bytes(dist, 1700000000)

    def publish_dashboard(self, tag: str, data: bytes, *, digest: str | None = None) -> str:
        """Attach `data` as the dashboard asset of the Release `tag` and serve it; returns its name."""
        name = product.dashboard_bundle.asset_name(tag)
        releases = self.gh_state("releases.json", {})
        releases[tag].setdefault("assets", []).append(
            {"name": name, "digest": "sha256:" + hashlib.sha256(data).hexdigest() if digest is None else digest})
        (self.state / "releases.json").write_text(json.dumps(releases), encoding="utf-8")
        self.served[f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}"] = data
        return name

    def commit_product(self, message: str = "docs: #2 local change") -> None:
        git(self.product, "add", "-A")
        git(self.product, "commit", "--quiet", "-m", message)
        git(self.product, "push", "--quiet", "origin", "HEAD:develop")

    def status(self) -> str:
        return git(self.product, "status", "--porcelain")

    def manifest(self) -> dict:
        return json.loads((self.product / product.MANIFEST).read_text(encoding="utf-8"))

    def lock(self) -> dict:
        return json.loads((self.product / product.CORE_LOCK).read_text(encoding="utf-8"))

    def pout(self, rel: str) -> str:
        return (self.product / rel).read_text(encoding="utf-8")

    def pwrite(self, rel: str, content: str) -> None:
        path = self.product / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class InitRecords(ProductCase):
    """Init writes the block, the manifest and the lock (FR-003, plan A.7)."""

    def test_manifest_lock_and_block(self) -> None:
        commit = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(self.lock(), {"schema": 1, "core": {"repository": REPOSITORY, "tag": self.TAG, "commit": commit}})
        manifest = self.manifest()
        self.assertEqual(manifest["core"], {"tag": self.TAG, "commit": commit})
        files = manifest["files"]
        self.assertEqual(list(files), sorted(files))
        for rel in (CI, ".github/workflows/ui.yml", ".factory/ui.lock.json", ".factory/speckit.lock.json",
                    "web/src/components/ui/button.tsx", "web/src/components/ui/README.md", "CLAUDE.md",
                    ".claude/skills/af-demo/SKILL.md", ".factory/capabilities.json"):
            self.assertEqual(files[rel], hashlib.sha256((self.product / rel).read_bytes()).hexdigest(), rel)
        for rel in (".factory/factory.yaml", product.MANIFEST, product.CORE_LOCK, "docs/tech.md", "web/package.json"):
            self.assertNotIn(rel, files)
        agents = self.pout("AGENTS.md")
        self.assertEqual(agents, f"# product\n\n{product.BEGIN}\n{BLOCK}{product.END}\n")
        self.assertEqual(files["AGENTS.md"], hashlib.sha256(f"{product.BEGIN}\n{BLOCK}{product.END}".encode()).hexdigest())
        self.assertEqual(json.loads(self.pout(".factory/ui.lock.json"))["core-commit"], commit)


class GitattributesBlock(ProductCase):
    """Core ADR-0073 (#360): sync owns a block of `.gitattributes` with the register merge driver."""

    ATTRS = ("docs/requirements/requirements.md merge=register\ndocs/roadmap.md merge=register\n"
             "docs/sources/README.md merge=union\n")
    OLD = "# Shared registers\ndocs/requirements/requirements.md merge=union\ndocs/sources/README.md merge=union\n"
    OWN = "\n# our own\n*.png binary\n"

    def block(self, body: str) -> str:
        return f"{product.ATTR_BEGIN}\n{body}{product.ATTR_END}\n"

    def test_first_sync_appends_the_block_after_the_old_union_lines(self) -> None:
        self.pwrite(".gitattributes", self.OLD + self.OWN)
        self.commit_product()
        self.release("v0.3.0", {"stacks/common/gitattributes-block": self.ATTRS})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout(".gitattributes"), self.OLD + self.OWN + "\n" + self.block(self.ATTRS))
        self.assertIn("  changed .gitattributes", out)
        self.assertIn("overridden by the .gitattributes block: docs/requirements/requirements.md merge=union", out)
        self.assertNotIn("docs/sources/README.md merge=union (the product", out)  # the same value: not overridden
        self.assertNotIn("*.png binary (the product", out)
        self.assertEqual(self.manifest()["files"][".gitattributes"],
                         hashlib.sha256(self.block(self.ATTRS).rstrip("\n").encode()).hexdigest())
        attr = git(self.product, "check-attr", "merge", "docs/requirements/requirements.md", "docs/sources/README.md")
        self.assertEqual(attr.splitlines(), ["docs/requirements/requirements.md: merge: register",
                                             "docs/sources/README.md: merge: union"])
        git(self.product, "add", "-A")
        git(self.product, "commit", "--quiet", "-m", "chore: #3 sync")
        code, out = self.sync()  # a second sync changes nothing
        self.assertEqual(code, 0, out)
        self.assertIn("(0 change(s), 0 conflict(s))", out)
        self.assertEqual(self.status(), "")
        self.assertEqual(self.sync(check=True)[0], 0)

    def test_block_is_replaced_in_place_and_own_lines_stay(self) -> None:
        self.release("v0.3.0", {"stacks/common/gitattributes-block": self.ATTRS})
        self.assertEqual(self.sync()[0], 0)
        self.pwrite(".gitattributes", "# before\n" + self.pout(".gitattributes") + "after merge=union\n")
        self.commit_product()
        self.release("v0.4.0", {"stacks/common/gitattributes-block": self.ATTRS + "docs/changes.md merge=register\n"})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        text = self.pout(".gitattributes")
        self.assertTrue(text.startswith("# before\n") and text.endswith("after merge=union\n"), text)
        self.assertIn("docs/changes.md merge=register\n" + product.ATTR_END, text)
        self.assertEqual(text.count(product.ATTR_BEGIN), 1)

    def test_hand_edit_inside_the_block_is_a_conflict(self) -> None:
        self.release("v0.3.0", {"stacks/common/gitattributes-block": self.ATTRS})
        self.assertEqual(self.sync()[0], 0)
        self.pwrite(".gitattributes", self.pout(".gitattributes").replace("merge=register", "merge=union", 1))
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .gitattributes: conflict", out)


class Applies(ProductCase):
    """US1.3–5, US2."""

    def test_repeated_sync_has_no_diff(self) -> None:
        for _ in range(2):
            code, out = self.sync()
            self.assertEqual(code, 0, out)
            self.assertIn(f"[ok] product sync {self.TAG} (0 change(s), 0 conflict(s))", out)
            self.assertEqual(self.status(), "")

    def test_new_tag_updates_managed_files_manifest_and_lock(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci v3\n", "stacks/ui/catalogue/ui/button.tsx": "export const Button = 3\n"})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout(CI), "name: ci v3\n")
        self.assertEqual(self.pout("web/src/components/ui/button.tsx"), "export const Button = 3\n")
        self.assertIn(f"  changed {CI}", out)
        commit = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(self.lock()["core"], {"repository": REPOSITORY, "tag": "v0.3.0", "commit": commit})
        self.assertEqual(self.manifest()["files"][CI], hashlib.sha256(b"name: ci v3\n").hexdigest())
        ui_lock = json.loads(self.pout(".factory/ui.lock.json"))
        self.assertEqual(ui_lock["core-commit"], commit)
        self.assertEqual(ui_lock["files"]["web/src/components/ui/button.tsx"], hashlib.sha256(b"export const Button = 3\n").hexdigest())
        self.assertEqual(self.sync()[0], 0)
        self.assertEqual(self.sync(check=True)[0], 0)

    def test_sync_regenerates_the_data_model_package(self) -> None:
        """ADR-0068 point 6, spec 312: sync runs the product's package script after the managed files."""
        self.pwrite("docs/data-model.md", "# Data model – product\n")
        self.pwrite("scripts/data_model_package.py", "from pathlib import Path\nout = Path('docs/generated/data-model')\n"
                    "out.mkdir(parents=True, exist_ok=True)\n(out / 'model.json').write_text('{}\\n')\n")
        self.commit_product()
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertIn("  changed docs/generated/data-model/model.json", out)
        self.assertEqual(self.pout("docs/generated/data-model/model.json"), "{}\n")
        self.pwrite("scripts/data_model_package.py", "import sys\nprint('ERROR GR-DATA-008 a.b: enum', file=sys.stderr)\nsys.exit(1)\n")
        code, out = self.sync()
        self.assertEqual(code, product.FAILED, out)
        self.assertIn("conflict docs/generated/data-model (scripts/data_model_package.py failed: ERROR GR-DATA-008", out)

    def test_local_skill_and_text_outside_the_block_untouched(self) -> None:
        self.pwrite(".factory/local/skills/x/SKILL.md", "local skill\n")
        self.pwrite("AGENTS.md", "# product\n\nOur own rule.\n\n" + self.pout("AGENTS.md").split("\n\n", 1)[1] + "\nAfter the block.\n")
        self.commit_product()
        before = self.pout("AGENTS.md")
        self.release("v0.3.0", {"stacks/common/agents-block.md": "## From ai-factory-core\n\nNew rules.\n"})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout(".factory/local/skills/x/SKILL.md"), "local skill\n")
        after = self.pout("AGENTS.md")
        self.assertEqual(after, before.replace("Generated rules.", "New rules."))
        self.assertTrue(after.startswith("# product\n\nOur own rule.\n\n") and after.endswith("\nAfter the block.\n"))

    def test_hand_edit_fails_check_and_becomes_a_conflict(self) -> None:
        old = self.manifest()["files"][CI]
        self.pwrite(CI, "name: ci\n# local edit\n")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {CI}: conflict", out)
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci v3\n", "stacks/ui/managed/ci.yml": "name: ui v3\n"})
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertIn(f"  conflict {CI}", out)
        self.assertIn("[FAIL] product sync v0.3.0", out)
        self.assertEqual(self.pout(CI), "name: ci\n# local edit\n")
        self.assertEqual(self.pout(".github/workflows/ui.yml"), "name: ui v3\n")  # everything else is written
        self.assertEqual(self.manifest()["files"][CI], old)
        self.assertEqual(self.lock()["core"]["tag"], "v0.3.0")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {CI}: conflict", out)

    def adopting_release(self, disk: str) -> tuple[int, str]:
        """A product file not from core; v0.3.0 makes it managed and adopts the stub (spec 303)."""
        stub = "stub\n"
        self.pwrite("web/auth.ts", disk)
        self.commit_product()
        yaml_text = self.read("stacks/ui/stack.yaml")
        entry = f"  - {{from: stacks/ui/managed/auth.ts, to: web/auth.ts, adopts: [{hashlib.sha256(stub.encode()).hexdigest()}]}}\n"
        yaml_text = yaml_text.replace("managed:\n", "managed:\n" + entry, 1)
        self.release("v0.3.0", {"stacks/ui/managed/auth.ts": "module\n", "stacks/ui/stack.yaml": yaml_text})
        return self.sync()

    def test_managed_file_adopts_the_earlier_stub(self) -> None:
        code, out = self.adopting_release("stub\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout("web/auth.ts"), "module\n")
        self.assertEqual(self.manifest()["files"]["web/auth.ts"], hashlib.sha256(b"module\n").hexdigest())
        self.assertEqual(self.sync(check=True)[0], 0)

    def test_managed_file_over_other_content_is_a_conflict(self) -> None:
        code, out = self.adopting_release("stub\n// product change\n")
        self.assertEqual(code, 1, out)
        self.assertIn("  conflict web/auth.ts (exists and is not from core)", out)
        self.assertEqual(self.pout("web/auth.ts"), "stub\n// product change\n")

    def test_adopts_must_be_sha256(self) -> None:
        yaml_text = self.read("stacks/ui/stack.yaml").replace("to: .github/workflows/ui.yml", "to: .github/workflows/ui.yml, adopts: [abc]")
        self.write("stacks/ui/stack.yaml", yaml_text)
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("SHA-256", out)

    def test_dropped_file_unchanged_is_removed(self) -> None:
        self.release("v0.3.0", {"stacks/ui/stack.yaml": "schema: 1\ndirectory: web\nprovides: [ui]\ncatalogue: catalogue/registry.json\n"})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertIn("  removed .github/workflows/ui.yml", out)
        self.assertFalse((self.product / ".github/workflows/ui.yml").exists())
        self.assertNotIn(".github/workflows/ui.yml", self.manifest()["files"])

    def test_dropped_file_changed_locally_is_a_conflict(self) -> None:
        self.pwrite(".github/workflows/ui.yml", "name: ui\n# ours\n")
        old = self.manifest()["files"][".github/workflows/ui.yml"]
        self.release("v0.3.0", {"stacks/ui/stack.yaml": "schema: 1\ndirectory: web\nprovides: [ui]\ncatalogue: catalogue/registry.json\n"})
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertIn("  conflict .github/workflows/ui.yml", out)
        self.assertEqual(self.pout(".github/workflows/ui.yml"), "name: ui\n# ours\n")
        self.assertEqual(self.manifest()["files"][".github/workflows/ui.yml"], old)

    def test_product_without_manifest_is_adopted(self) -> None:
        (self.product / product.MANIFEST).unlink()
        (self.product / product.CORE_LOCK).unlink()
        self.pwrite(CI, "name: ci\n# drifted\n")
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertIn(f"  adopted {CI}", out)
        self.assertIn("  adopted AGENTS.md", out)
        self.assertNotIn("  conflict ", out)
        self.assertEqual(self.pout(CI), "name: ci\n")
        self.assertEqual(self.sync(check=True)[0], 0)

    def test_hand_edit_inside_the_block_is_a_conflict(self) -> None:
        self.pwrite("AGENTS.md", self.pout("AGENTS.md").replace("Generated rules.", "Edited rules."))
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  AGENTS.md: conflict", out)
        self.release("v0.3.0", {"stacks/common/agents-block.md": "## From ai-factory-core\n\nNew rules.\n"})
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertIn("  conflict AGENTS.md", out)
        self.assertIn("Edited rules.", self.pout("AGENTS.md"))

    def test_hand_edit_outside_the_block_is_not(self) -> None:
        self.pwrite("AGENTS.md", "# product, edited\n" + self.pout("AGENTS.md").split("\n", 1)[1])
        code, out = self.sync(check=True)
        self.assertEqual(code, 0, out)

    def test_generated_file_dropped_by_core_is_removed(self) -> None:
        self.release("v0.3.0", {"skills/af-demo/SKILL.md": None, "skills/af-demo/references/notes.md": None})
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertIn("  removed .claude/skills/af-demo/SKILL.md", out)
        self.assertFalse((self.product / ".claude/skills/af-demo").exists())


class Confined(ProductCase):
    """R2-4: stack names and core paths cannot reach outside core."""

    def test_stack_name_with_path_parts(self) -> None:
        (self.work / "evil").mkdir()
        (self.work / "evil/stack.yaml").write_text("schema: 1\ndirectory: evil\n", encoding="utf-8")
        profile = self.pout(".factory/factory.yaml").replace("stacks: [ui]", "stacks: [ui, ../../evil]")
        self.pwrite(".factory/factory.yaml", profile)
        for options in ({"check": True}, {}):
            code, out = self.sync(**options)
            self.assertEqual(code, 1, out)
            self.assertIn("stack name '../../evil'", out)

    def test_managed_from_outside_core(self) -> None:
        (self.work / "outside.yml").write_text("name: weakened\n", encoding="utf-8")
        self.write("stacks/ui/stack.yaml", self.read("stacks/ui/stack.yaml").replace("from: stacks/ui/managed/ci.yml", "from: ../outside.yml"))
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("../outside.yml", out)
        self.assertIn("inside", out)

    def test_managed_from_symlink_out_of_core(self) -> None:
        (self.work / "outside.yml").write_text("name: weakened\n", encoding="utf-8")
        link = self.root / "stacks/ui/managed/ci.yml"
        link.unlink()
        link.symlink_to(self.work / "outside.yml")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("resolves outside core", out)

    def test_managed_to_outside_product(self) -> None:
        self.write("stacks/ui/stack.yaml", self.read("stacks/ui/stack.yaml").replace("to: .github/workflows/ui.yml", "to: ../escape.yml"))
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("../escape.yml", out)


class Guard(ProductCase):
    """US3: only an annotated release tag on main with a published Release."""

    def assertRefused(self, text: str, **options) -> None:
        code, out = self.sync(**options)
        self.assertEqual(code, 2, out)
        self.assertIn(text, out)
        self.assertEqual(self.status(), "", "nothing may be written")

    def test_untagged_head(self) -> None:
        self.write("stacks/common/managed/ci.yml", "name: ci next\n")
        git(self.root, "commit", "--quiet", "-am", "next")
        self.assertRefused("is not at a release tag vX.Y.Z")

    def test_other_tag_name(self) -> None:
        self.release("release-3", {"stacks/common/managed/ci.yml": "name: ci next\n"})
        self.assertRefused("is not at a release tag vX.Y.Z")

    def test_lightweight_tag(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"}, annotated=False)
        self.assertRefused("v0.3.0 is a lightweight tag")

    def test_tag_not_on_main(self) -> None:
        git(self.root, "switch", "--quiet", "-c", "feature")
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"}, push=False)
        self.assertRefused("v0.3.0 is not reachable from origin/main")

    def test_dirty_core(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"})
        self.write("skills/af-extra/SKILL.md", "---\nname: af-extra\ndescription: Not released.\n---\n")
        self.assertRefused("core working tree is not clean")

    def test_tag_differs_from_origin(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"})
        self.write("stacks/common/managed/ci.yml", "name: ci moved\n")
        git(self.root, "commit", "--quiet", "-am", "moved")
        git(self.root, "tag", "-f", "-a", "-m", "moved", "v0.3.0")
        git(self.root, "push", "--quiet", "origin", "HEAD:main")
        self.assertRefused("v0.3.0 differs from the tag on origin")

    def test_release_view_garbage(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"})
        releases = self.gh_state("releases.json", {})
        releases["v0.3.0"] = ["not", "an", "object"]
        (self.state / "releases.json").write_text(json.dumps(releases), encoding="utf-8")
        self.assertRefused("gh release view: unexpected output")

    def test_draft_release(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"}, draft=True)
        self.assertRefused("GitHub Release v0.3.0 is a draft (unpublished")

    def test_missing_release(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"}, draft=None)
        self.assertRefused(f"no GitHub Release v0.3.0 in {REPOSITORY}")

    def test_draft_release_refuses_the_pull_request_too(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci next\n"}, draft=True)
        self.assertRefused("is a draft", pr=True)
        self.assertFalse(any(call[:2] in (["issue", "create"], ["pr", "create"]) for call in self.gh_calls()))

    def test_unreleased_skips_the_guard_and_records_no_tag(self) -> None:
        self.write("stacks/common/managed/ci.yml", "name: ci next\n")
        git(self.root, "commit", "--quiet", "-am", "next")
        code, out = self.sync(unreleased=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.lock()["core"], {"repository": REPOSITORY, "tag": None, "commit": git(self.root, "rev-parse", "HEAD")})
        self.assertEqual(self.manifest()["core"]["tag"], None)
        self.assertEqual(self.pout(CI), "name: ci next\n")
        self.assertEqual(self.sync(check=True, unreleased=True)[0], 0)
        self.assertEqual(self.sync(check=True)[0], 1)  # a lock with tag: null is not a release


class Check(ProductCase):
    """US4: regeneration check."""

    def test_synced_product_passes(self) -> None:
        code, out = self.sync(check=True)
        self.assertEqual(code, 0, out)
        self.assertIn(f"[ok] product matches ai-factory-core {self.TAG}", out)

    def test_forged_manifest(self) -> None:
        self.pwrite(CI, "name: forged\n")
        manifest = self.manifest()
        manifest["files"][CI] = hashlib.sha256(b"name: forged\n").hexdigest()
        self.pwrite(product.MANIFEST, json.dumps(manifest, indent=2) + "\n")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {CI}: differs", out)
        self.assertIn(f"  {product.MANIFEST}: differs", out)

    def test_missing_managed_file(self) -> None:
        (self.product / CI).unlink()
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {CI}: missing", out)

    def test_lock_names_another_tag(self) -> None:
        self.release("v0.3.0", {})
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {product.CORE_LOCK}: names {self.TAG}, the core checkout is at v0.3.0", out)

    def test_orphaned_generated_file(self) -> None:
        self.pwrite(".claude/skills/af-ghost/SKILL.md", "---\nname: af-ghost\n---\n")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .claude/skills/af-ghost/SKILL.md: not regenerated", out)

    def test_mode_change(self) -> None:
        (self.product / "scripts/hooks/pre-push").chmod(0o644)
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  scripts/hooks/pre-push: mode differs", out)
        self.assertEqual(self.sync()[0], 0)
        self.assertTrue(os.access(self.product / "scripts/hooks/pre-push", os.X_OK))

    def test_mode_bits_other_than_executable_are_ignored(self) -> None:
        """Only the executable bit is compared, as git records it (R3-1): a group-writable file is no difference."""
        files = json.loads((self.product / ".factory/manifest.json").read_text(encoding="utf-8"))["files"]
        plain = next(self.product / rel for rel in sorted(files) if rel != "AGENTS.md" and not os.access(self.product / rel, os.X_OK))
        plain.chmod(0o664)
        (self.product / "scripts/hooks/pre-push").chmod(0o775)
        code, out = self.sync(check=True)
        self.assertEqual(code, 0, out)
        self.assertNotIn("mode differs", out)

    def test_symlink(self) -> None:
        self.pwrite("ci-copy.yml", self.pout(CI))
        (self.product / CI).unlink()
        (self.product / CI).symlink_to(self.product / "ci-copy.yml")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {CI}: conflict", out)

    def test_lightweight_tag_in_the_checkout_passes(self) -> None:
        git(self.root, "switch", "--quiet", "--detach", self.TAG)
        git(self.root, "tag", "-f", self.TAG, f"{self.TAG}^{{commit}}")
        code, out = self.sync(check=True)
        self.assertEqual(code, 0, out)

    def test_check_writes_nothing(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci v3\n"})
        git(self.product, "switch", "--quiet", "-c", "work")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertEqual(self.status(), "")


class PullRequest(ProductCase):
    """US1.1–2: the sync issue, the branch, the commit, the push and the pull request."""

    def prepare(self) -> None:
        self.release("v0.3.0", {"stacks/common/managed/ci.yml": "name: ci v3\n"})

    def prs(self) -> list[dict]:
        return self.gh_state("prs.json", [])

    def remote_log(self, branch: str) -> list[str]:
        return git(self.product_remote, "log", "--format=%s", f"develop..{branch}").splitlines()

    def test_body_lists_the_gitattributes_lines_the_block_overrides(self) -> None:  # core #360
        self.pwrite(".gitattributes", "docs/roadmap.md merge=union\n*.png binary\n")
        self.commit_product()
        self.release("v0.4.0", {"stacks/common/gitattributes-block": "docs/roadmap.md merge=register\n"})
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        body = self.prs()[0]["body"]
        self.assertIn("### `.gitattributes` lines the block overrides (1)\n- `docs/roadmap.md merge=union`\n", body)
        self.assertNotIn("*.png", body)
        self.assertNotRegex(body, r"\b(ADR|FR|NFR)-\d")

    def test_creates_issue_branch_commit_and_pull_request(self) -> None:
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.gh_state("issues.json", []), [{"number": 40, "title": "Sync ai-factory-core v0.3.0"}])
        create = next(c for c in self.gh_calls() if c[:2] == ["issue", "create"])
        self.assertEqual(create[create.index("--type") + 1], "Task")
        [issue_body] = self.gh_state("issue-bodies.json", [])
        self.assertIn("Opened by `factory sync --pr`.", issue_body)
        self.assertNotRegex(issue_body, r"\b(ADR|FR|NFR)-\d")  # plain bot text (spec 355)
        branch = "sync/40-core-v0.3.0"
        self.assertEqual(self.remote_log(branch), ["chore: #40 sync ai-factory-core v0.3.0"])
        self.assertEqual(git(self.product, "branch", "--show-current"), branch)
        [pr] = self.prs()
        self.assertEqual((pr["head"], pr["base"], pr["title"]), (branch, "develop", "chore: #40 sync ai-factory-core v0.3.0"))
        self.assertIn("Closes #40", pr["body"])
        self.assertIn(f"https://github.com/{REPOSITORY}/releases/tag/v0.3.0", pr["body"])
        self.assertIn(f"`{CI}`", pr["body"])
        self.assertIn("Opened by `factory sync --pr`", pr["body"])
        self.assertNotRegex(pr["body"], r"\b(ADR|FR|NFR)-\d")
        self.assertNotIn("T-11", pr["body"])
        self.assertNotIn("Catalogue", pr["body"])
        self.assertEqual(self.status(), "")

    def test_rerun_reuses_the_issue_and_the_pull_request(self) -> None:
        self.assertEqual(self.sync(pr=True)[0], 0)
        git(self.product, "switch", "--quiet", "develop")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.gh_state("issues.json", [])), 1)
        self.assertEqual(len(self.prs()), 1)
        self.assertIn(["pr", "edit", "90"], [c[:3] for c in self.gh_calls()])
        self.assertEqual(self.remote_log("sync/40-core-v0.3.0"), ["chore: #40 sync ai-factory-core v0.3.0"])

    def test_issue_reused_by_exact_title(self) -> None:
        (self.state / "issues.json").write_text(json.dumps([
            {"number": 5, "title": "Sync ai-factory-core v0.3.0 follow-up"},
            {"number": 12, "title": "Sync ai-factory-core v0.3.0"},
        ]), encoding="utf-8")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertFalse(any(c[:2] == ["issue", "create"] for c in self.gh_calls()))
        self.assertEqual(self.prs()[0]["head"], "sync/12-core-v0.3.0")
        self.assertIn("Closes #12", self.prs()[0]["body"])

    def test_issue_without_types(self) -> None:
        (self.state / "no-types").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        creates = [c for c in self.gh_calls() if c[:2] == ["issue", "create"]]
        self.assertEqual(len(creates), 2)
        self.assertNotIn("--type", creates[1])

    def test_nothing_to_sync_opens_no_pull_request(self) -> None:
        git(self.root, "switch", "--quiet", "--detach", self.TAG)
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertIn("no pull request", out)
        self.assertFalse(any(c[:2] in (["issue", "create"], ["pr", "create"]) for c in self.gh_calls()))
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")

    def test_conflicts_still_open_the_pull_request(self) -> None:
        self.pwrite(CI, "name: ci\n# ours\n")
        self.commit_product()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"`{CI}`", self.prs()[0]["body"].split("Conflicts", 1)[1])

    def test_missing_env_rules_are_a_required_product_change(self) -> None:
        """#299, spec 327 US1: sync names the GR-SEC-002 rules and never writes `.gitignore`."""
        self.pwrite(".gitignore", "node_modules/\n")
        self.commit_product("chore: #2 a gitignore without the env rules")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        body = self.prs()[0]["body"]
        self.assertIn("### Required product changes (1)", body)
        self.assertIn("`.env`, `.env.*` and `!.env.example` (GR-SEC-002", body.split("Required product changes", 1)[1])
        self.assertIn("required product change: `.gitignore`", out)
        changed = git(self.product_remote, "diff", "--name-only", "develop", "sync/40-core-v0.3.0").split()
        self.assertNotIn(".gitignore", changed)

    def test_local_run_names_the_required_product_change(self) -> None:
        """AC US1/3: the run without --pr prints the rules and leaves `.gitignore` as it was."""
        self.pwrite(".gitignore", "node_modules/\n")
        self.commit_product("chore: #2 a gitignore without the env rules")
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertIn("required product change: `.gitignore`: add `.env`, `.env.*` and `!.env.example`", out)
        self.assertEqual(self.pout(".gitignore"), "node_modules/\n")

    def test_env_rules_present_need_no_product_change(self) -> None:
        self.pwrite(".gitignore", ".env*\n!.env.example\n")  # git decides, not a text match
        self.commit_product("chore: #2 env rules")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Required product changes", self.prs()[0]["body"])
        self.assertNotIn("required product change", out)

    def test_dirty_tree_is_refused(self) -> None:
        self.pwrite("notes.txt", "wip\n")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("not clean", out)
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")

    def test_missing_origin_develop_is_refused(self) -> None:
        git(self.product, "remote", "remove", "origin")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("origin/develop", out)

    def test_push_refused_when_the_remote_branch_moved(self) -> None:
        self.assertEqual(self.sync(pr=True)[0], 0)
        other = self.work / "other"
        git(self.work, "clone", "--quiet", "-b", "sync/40-core-v0.3.0", str(self.product_remote), str(other))
        (other / "extra.txt").write_text("someone else\n", encoding="utf-8")
        git(other, "add", "-A")
        git(other, "commit", "--quiet", "-m", "chore: #40 someone else")
        git(other, "push", "--quiet", "origin", "sync/40-core-v0.3.0")
        git(self.product, "switch", "--quiet", "develop")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("push of sync/40-core-v0.3.0 failed", out)

    def test_gh_failure_names_the_step(self) -> None:
        (self.state / "fail-pr").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh pr create failed", out)

    def assertRestored(self) -> None:
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")
        self.assertEqual(self.status(), "")

    def test_gh_issue_list_failure_restores_the_product(self) -> None:
        (self.state / "fail-issue-list").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh issue list failed", out)
        self.assertRestored()

    def test_gh_issue_list_garbage_is_named(self) -> None:
        (self.state / "garbage-issue-list").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh issue list: unexpected output", out)
        self.assertRestored()

    def test_gh_issue_create_failure_restores_the_product(self) -> None:
        (self.state / "fail-issue-create").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh issue create failed", out)
        self.assertRestored()

    def test_gh_pr_list_failure_then_rerun(self) -> None:
        (self.state / "fail-pr-list").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh pr list failed", out)
        self.assertRestored()
        (self.state / "fail-pr-list").unlink()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.gh_state("issues.json", [])), 1)
        self.assertEqual(self.prs()[0]["head"], "sync/40-core-v0.3.0")

    def test_gh_pr_edit_failure(self) -> None:
        self.assertEqual(self.sync(pr=True)[0], 0)
        git(self.product, "switch", "--quiet", "develop")
        (self.state / "fail-pr").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh pr edit failed", out)
        self.assertRestored()

    def test_gh_pr_list_garbage_is_named(self) -> None:
        (self.state / "garbage-pr-list").touch()
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("gh pr list: unexpected output", out)
        self.assertRestored()

    def test_unexpected_exception_restores_the_product(self) -> None:
        with mock.patch.object(product.ProductSync, "stage", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.sync(pr=True)
        self.assertRestored()

    def test_push_failure_restores_the_product(self) -> None:
        git(self.product, "remote", "set-url", "--push", "origin", str(self.work / "missing.git"))
        code, out = self.sync(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("push of sync/40-core-v0.3.0 failed", out)
        self.assertRestored()

    def test_first_sync_names_the_catalogue_check_and_the_hand_merge(self) -> None:
        self.pwrite("scripts/ci/check_catalogue_changes.py", "# old check without the sync helper\n")
        self.commit_product()
        self.assertEqual(self.sync(pr=True)[0], 0)
        body = self.prs()[0]["body"]
        self.assertIn("`Catalogue`", body)
        self.assertIn("no supported sync path", body)  # no override, no merge with red checks (spec 327)
        self.assertNotRegex(body, r"\b(ADR|FR|NFR)-\d")
        self.assertIn("open an issue in ai-factory-core", body)
        self.assertNotIn("by hand", body)


class SpecKit(ProductCase):
    """FR-002, US4.3: Spec Kit reinstalled at the pin through init's installer (fake runner)."""

    def extra_core(self) -> None:
        self.write(".factory/speckit.lock.json", json.dumps(LOCK, indent=2) + "\n")
        self.write("speckit/extensions/ai-factory/extension.yml", "x\n")
        self.write("speckit/presets/ai-factory-base/preset.yml", "x\n")
        self.write("speckit/presets/ai-factory-base/templates/constitution-template.md", CONSTITUTION)
        self.write("speckit/bundles/ai-factory/bundle.yml", "x\n")

    def setUp(self) -> None:
        self.template = "spec template v1\n"
        self.installs = 0
        super().setUp()

    def runner(self, cmd: list[str], cwd: Path) -> None:
        if cmd[0] == "git":
            subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)
            return
        if cmd[3:5] != ["specify", "init"]:
            return
        self.installs += 1
        files = {
            ".specify/templates/spec-template.md": self.template,
            ".specify/memory/constitution.md": "upstream constitution\n",
            ".specify/init-options.json": json.dumps({"here": True, "installed_at": f"t{self.installs}"}),
            ".specify/extensions/.registry": json.dumps({"ai-factory": {"installed_at": f"t{self.installs}"}}),
            ".claude/skills/speckit-plan/SKILL.md": "plan\n",
            ".github/skills/speckit-plan/SKILL.md": "copilot plan\n",  # the copilot integration (spec 463)
        }
        for rel, content in files.items():
            path = cwd / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        # `specify extension add --dev` links the extension's skill (Spec Kit 1.4.5)
        dev = cwd / ".specify/extensions/ai-factory/.specify-dev/agent-commands/claude/speckit-ai-factory-feature/SKILL.md"
        dev.parent.mkdir(parents=True, exist_ok=True)
        dev.write_text("feature\n", encoding="utf-8")
        link = cwd / ".claude/skills/speckit-ai-factory-feature/SKILL.md"
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(Path("../../..") / dev.relative_to(cwd))

    def sync_speckit(self, **options) -> tuple[int, str]:
        return self.sync(skip_speckit=False, speckit_runner=self.runner, **options)

    def test_installs_replaces_and_keeps_product_files(self) -> None:
        self.pwrite(".specify/memory/constitution.md", "our constitution\n")
        self.pwrite(".specify/templates/overrides/spec-template.md", "our override\n")
        self.pwrite(".specify/templates/stale.md", "left over\n")
        self.pwrite(".gitignore", self.pout(".gitignore") + ".specify/feature.json\n")
        self.commit_product()
        self.pwrite(".specify/feature.json", '{"feature": "specs/007-x"}\n')  # machine-local, git-ignored in products
        code, out = self.sync_speckit()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout(".specify/templates/spec-template.md"), "spec template v1\n")
        self.assertEqual(self.pout(".claude/skills/speckit-plan/SKILL.md"), "plan\n")
        self.assertEqual(self.pout(".specify/memory/constitution.md"), "our constitution\n")
        self.assertEqual(self.pout(".specify/templates/overrides/spec-template.md"), "our override\n")
        self.assertFalse((self.product / ".specify/templates/stale.md").exists())
        self.assertNotIn(".specify/templates/spec-template.md", self.manifest()["files"])
        self.commit_product("chore: #3 spec kit")
        code, out = self.sync_speckit()  # new install timestamps: still no difference
        self.assertEqual(code, 0, out)
        self.assertEqual(self.status(), "")
        self.assertEqual(self.sync_speckit(check=True)[0], 0)
        self.assertTrue((self.product / ".specify/feature.json").is_file())

    def test_hand_edited_speckit_file_is_replaced_not_a_conflict(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        self.pwrite(".specify/templates/spec-template.md", "hand edit\n")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .specify/templates/spec-template.md: differs", out)
        self.assertEqual(self.sync(check=True)[0], 0)  # --skip-speckit: not compared
        code, out = self.sync_speckit()
        self.assertEqual(code, 0, out)
        self.assertNotIn("  conflict ", out)
        self.assertEqual(self.pout(".specify/templates/spec-template.md"), "spec template v1\n")

    def test_copilot_files_are_recorded_and_checked(self) -> None:
        """Spec 462 AC US2/3: the Copilot files are in the manifest, and product-mode `--check`
        reports a hand-edited one like a Claude file."""
        self.assertEqual(self.sync()[0], 0)
        files = json.loads(self.pout(".factory/manifest.json"))["files"]
        for rel in (".github/skills/af-demo/SKILL.md", ".claude/skills/af-demo/SKILL.md"):
            self.assertIn(rel, files)
        self.assertIn(".github/hooks/af-session.json", files)  # spec 464 FR-007
        # beside the Claude target no Copilot instructions (spec 464 FR-013, ADR-0103)
        self.assertFalse(any(rel.startswith(".github/instructions/af-") for rel in files), sorted(files))
        self.pwrite(".github/skills/af-demo/SKILL.md", "hand edit\n")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .github/skills/af-demo/SKILL.md: conflict", out)

    def test_agents_select_the_integrations_and_the_targets(self) -> None:
        """Spec 462 FR-007: a product with `agents: [claude]` reinstalls Spec Kit without the copilot
        integration and drops the Copilot files of the generator and of Spec Kit."""
        self.assertEqual(self.sync_speckit()[0], 0)
        self.assertTrue((self.product / ".github/skills/af-demo/SKILL.md").is_file())
        self.assertTrue((self.product / ".github/skills/speckit-plan/SKILL.md").is_file())
        self.pwrite(".factory/factory.yaml", self.pout(".factory/factory.yaml") + "agents: [claude]\n")
        self.commit_product()
        commands: list[list[str]] = []
        runner = self.runner

        def recording(cmd: list[str], cwd: Path) -> None:
            if cmd[0] != "git":
                commands.append(cmd[3:])
            runner(cmd, cwd)
            if cmd[3:5] == ["specify", "init"]:  # the fake runner installs both; drop what copilot would add
                shutil.rmtree(cwd / ".github/skills")

        code, out = self.sync(skip_speckit=False, speckit_runner=recording)
        self.assertEqual(code, 0, out)
        self.assertFalse(any("copilot" in cmd for cmd in commands), commands)
        self.assertIn(["specify", "init", "--here", "--integration", "claude"], [cmd[:5] for cmd in commands])
        self.assertFalse((self.product / ".github/skills").exists())
        self.assertTrue((self.product / ".claude/skills/af-demo/SKILL.md").is_file())
        self.assertNotIn(".github/skills/af-demo/SKILL.md", json.loads(self.pout(".factory/manifest.json"))["files"])

    def test_copilot_skills_are_installed_replaced_and_af_skills_kept(self) -> None:
        """Spec 463: `.github/skills/speckit-*` is a Spec Kit path; `.github/skills/af-*` and
        `.vscode/settings.json` are not (`af-*` belongs to the copilot target, spec 462)."""
        self.pwrite(".vscode/settings.json", "{}\n")
        self.commit_product()
        self.assertEqual(self.sync_speckit()[0], 0)
        self.assertEqual(self.pout(".github/skills/speckit-plan/SKILL.md"), "copilot plan\n")
        self.pwrite(".github/skills/speckit-plan/SKILL.md", "hand edit\n")
        self.pwrite(".github/skills/speckit-stale/SKILL.md", "left over\n")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .github/skills/speckit-plan/SKILL.md: differs", out)
        self.assertIn("  .github/skills/speckit-stale/SKILL.md: not installed by Spec Kit", out)
        code, out = self.sync_speckit()
        self.assertEqual(code, 0, out)
        self.assertNotIn("  conflict ", out)
        self.assertEqual(self.pout(".github/skills/speckit-plan/SKILL.md"), "copilot plan\n")
        self.assertFalse((self.product / ".github/skills/speckit-stale").exists())
        self.assertEqual(self.pout(".github/skills/af-demo/SKILL.md"), self.pout(".claude/skills/af-demo/SKILL.md"))
        self.assertEqual(self.pout(".vscode/settings.json"), "{}\n")

    def test_ignored_copilot_skill_file_is_kept(self) -> None:
        self.pwrite(".gitignore", self.pout(".gitignore") + ".DS_Store\n")
        self.commit_product()
        self.assertEqual(self.sync_speckit()[0], 0)
        self.pwrite(".github/skills/speckit-plan/.DS_Store", "finder\n")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.sync_speckit()[0], 0)
        self.assertTrue((self.product / ".github/skills/speckit-plan/.DS_Store").is_file())

    def test_ignored_files_are_kept_and_staging_works(self) -> None:
        self.pwrite(".gitignore", self.pout(".gitignore") + ".DS_Store\n")
        self.commit_product()
        self.pwrite(".specify/.DS_Store", "finder\n")
        code, out = self.sync_speckit(pr=True)
        self.assertEqual(code, 0, out)
        self.assertNotIn(".DS_Store", out)
        self.assertTrue((self.product / ".specify/.DS_Store").is_file())
        self.assertEqual(self.gh_state("prs.json", [])[0]["head"], "sync/40-core-v0.2.0")
        self.assertEqual(self.sync_speckit(check=True)[0], 0)

    def test_unreadable_pin_after_writes_restores_the_product(self) -> None:
        with mock.patch.object(speckit, "excluded", side_effect=ValueError(".factory/speckit.lock.json: unreadable")):
            code, out = self.sync_speckit(pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("speckit.lock.json: unreadable", out)
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")
        self.assertEqual(self.status(), "")

    def test_excluded_rejects_a_bad_pin(self) -> None:
        self.write(".factory/speckit.lock.json", "{not json")
        with self.assertRaisesRegex(ValueError, "unreadable"):
            speckit.excluded(self.root)

    def test_speckit_symlink_and_mode(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        target = self.product / ".specify/templates/spec-template.md"
        self.pwrite("copy.md", target.read_text(encoding="utf-8"))
        target.unlink()
        target.symlink_to(self.product / "copy.md")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .specify/templates/spec-template.md: differs", out)
        self.assertEqual(self.sync_speckit()[0], 0)
        self.assertFalse(target.is_symlink())
        target.chmod(0o755)
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .specify/templates/spec-template.md: mode differs", out)

    def test_install_failure_restores_the_product(self) -> None:
        def failing(cmd: list[str], cwd: Path) -> None:
            raise RuntimeError("uvx: network down")

        code, out = self.sync(skip_speckit=False, speckit_runner=failing, pr=True)
        self.assertEqual(code, 2, out)
        self.assertIn("Spec Kit install at core's pin failed", out)
        self.assertEqual(git(self.product, "branch", "--show-current"), "develop")
        self.assertEqual(self.status(), "")

    def test_symlinks_of_the_install_match(self) -> None:
        # the CI Init smoke regression: init with Spec Kit, then --check reinstalls and compares
        product_dir = self.work / "with-speckit"
        self.assertEqual(init(self.root, Request("demo", ("ui",), product_dir), run=self.runner), [])
        link = product_dir / ".claude/skills/speckit-ai-factory-feature/SKILL.md"
        self.assertTrue(link.is_symlink())
        lines: list[str] = []
        code = product.run(self.root, product_dir, check=True, speckit_runner=self.runner, out=lines.append)
        self.assertEqual(code, 0, "\n".join(lines))
        link.unlink()
        link.write_text("feature\n", encoding="utf-8")  # same content, but not the link
        lines.clear()
        code = product.run(self.root, product_dir, check=True, speckit_runner=self.runner, out=lines.append)
        self.assertEqual(code, 1, "\n".join(lines))
        self.assertIn("  .claude/skills/speckit-ai-factory-feature/SKILL.md: differs", lines)
        code = product.run(self.root, product_dir, speckit_runner=self.runner, out=lines.append)
        self.assertEqual(code, 0, "\n".join(lines))
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.read_text(encoding="utf-8"), "feature\n")

    # --- #268 R5-1: the branches of same() and owned() for links ---

    def test_same_for_links(self) -> None:
        ours, theirs = self.work / "ours", self.work / "theirs"
        for base in (ours, theirs):
            base.mkdir()
            (base / "file.md").write_text("x\n", encoding="utf-8")
        (theirs / "link").symlink_to("file.md")
        cases = {
            "same target": ("file.md", None),
            "different target": ("other.md", "differs"),
            "escaping with ..": ("../theirs/file.md", "differs"),
            "absolute": (str(theirs / "file.md"), "differs"),
            "dangling": ("missing.md", "differs"),
        }
        for name, (target, expected) in cases.items():
            with self.subTest(name):
                link = ours / "link"
                if link.is_symlink():
                    link.unlink()
                link.symlink_to(target)
                self.assertEqual(speckit.same(link, theirs / "link"), expected)
        self.assertEqual(speckit.same(ours / "link", theirs / "file.md"), "differs")  # Spec Kit installs a file
        self.assertEqual(speckit.same(ours / "file.md", theirs / "link"), "differs")  # Spec Kit installs a link

    def test_owned_records_links_without_following_them(self) -> None:
        root = self.work / "tree"
        (self.work / "outside").mkdir()
        (self.work / "outside/secret.md").write_text("x\n", encoding="utf-8")
        templates = root / ".specify/templates"
        templates.mkdir(parents=True)
        (templates / "dangling.md").symlink_to("missing.md")
        (templates / "escaping.md").symlink_to("../../../outside/secret.md")
        (templates / "absolute.md").symlink_to(self.work / "outside/secret.md")
        (root / ".specify/scripts").symlink_to(self.work / "outside")
        found = speckit.owned(root)
        for rel in ("dangling.md", "escaping.md", "absolute.md"):
            self.assertIn(f".specify/templates/{rel}", found)
        self.assertIn(".specify/scripts", found)
        self.assertNotIn(".specify/scripts/secret.md", found)

    def test_product_links_that_differ_from_the_install_are_replaced(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        rel = ".claude/skills/speckit-ai-factory-feature/SKILL.md"
        link = self.product / rel
        original = os.readlink(link)
        outside = self.work / "outside.md"
        outside.write_text("feature\n", encoding="utf-8")
        self.pwrite("copy.md", "feature\n")
        for target in ("../../../copy.md", os.path.relpath(outside, link.parent), str(outside), "missing.md"):
            with self.subTest(target=target):
                link.unlink()
                link.symlink_to(target)
                code, out = self.sync_speckit(check=True)
                self.assertEqual(code, 1, out)
                self.assertIn(f"  {rel}: differs", out)
                code, out = self.sync_speckit()
                self.assertEqual(code, 0, out)
                self.assertEqual(os.readlink(link), original)
                self.assertEqual(outside.read_text(encoding="utf-8"), "feature\n")

    def test_product_link_where_speckit_installs_a_file_is_replaced(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        target = self.product / ".specify/templates/spec-template.md"
        self.pwrite("copy.md", target.read_text(encoding="utf-8"))
        target.unlink()
        target.symlink_to("../../copy.md")  # relative, same content
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .specify/templates/spec-template.md: differs", out)
        self.assertEqual(self.sync_speckit()[0], 0)
        self.assertFalse(target.is_symlink())

    # --- #268 R5-2 and R4-6: linked Spec Kit directories ---

    def test_linked_skill_directory_is_not_followed(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        skill = self.product / ".claude/skills/speckit-plan"
        self.pwrite("tools/speckit-plan/SKILL.md", "plan\n")  # identical, product-owned
        shutil.rmtree(skill)
        skill.symlink_to("../../tools/speckit-plan")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .claude/skills/speckit-plan: not installed by Spec Kit", out)
        self.assertIn("  .claude/skills/speckit-plan/SKILL.md: missing", out)
        code, out = self.sync_speckit()
        self.assertEqual(code, 2, out)
        self.assertIn("Spec Kit directories are symbolic links: .claude/skills/speckit-plan", out)

    def test_linked_copilot_skills_directory_is_not_followed(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        skills = self.product / ".github/skills"
        shutil.move(str(skills), str(self.work / "skills-elsewhere"))
        skills.symlink_to(self.work / "skills-elsewhere")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .github/skills/speckit-plan/SKILL.md: missing", out)
        code, out = self.sync_speckit()
        self.assertEqual(code, 2, out)
        self.assertIn("Spec Kit directories are symbolic links: .github/skills", out)

    def test_linked_specify_directory_is_not_followed(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        shutil.move(str(self.product / ".specify"), str(self.work / "specify-elsewhere"))
        (self.product / ".specify").symlink_to(self.work / "specify-elsewhere")
        code, out = self.sync_speckit(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .specify: not installed by Spec Kit", out)

    def test_sync_refuses_a_linked_parent_directory(self) -> None:
        self.assertEqual(self.sync_speckit()[0], 0)
        outside = self.work / "outside-templates"
        outside.mkdir()
        shutil.rmtree(self.product / ".specify/templates")
        (self.product / ".specify/templates").symlink_to(outside)
        before = self.manifest()
        code, out = self.sync_speckit()
        self.assertEqual(code, 2, out)
        self.assertIn("Spec Kit directories are symbolic links: .specify/templates", out)
        self.assertEqual(list(outside.iterdir()), [])  # nothing written outside the product
        self.assertEqual(self.manifest(), before)
        with self.assertRaisesRegex(ValueError, ".specify/templates"):
            speckit.apply(self.product, self.product_install(), set())

    def product_install(self) -> Path:
        """A fake Spec Kit install in a fresh directory."""
        into = self.work / "fresh-install"
        into.mkdir()
        self.runner(["uvx", "--from", "x", "specify", "init"], into)
        return into

    def test_paths(self) -> None:
        self.assertTrue(speckit.is_speckit(".specify/templates/spec-template.md"))
        self.assertTrue(speckit.is_speckit(".claude/skills/speckit-plan/SKILL.md"))
        self.assertFalse(speckit.is_speckit(".specify/memory/constitution.md"))
        self.assertFalse(speckit.is_speckit(".specify/templates/overrides/spec-template.md"))
        self.assertFalse(speckit.is_speckit(".claude/skills/af-demo/SKILL.md"))
        self.assertTrue(speckit.is_speckit(".github/skills/speckit-plan/SKILL.md"))
        self.assertTrue(speckit.is_speckit(".specify/integrations/copilot.manifest.json"))
        for rel in (".github/skills/af-demo/SKILL.md", ".github/workflows/ci.yml", ".github/hooks/speckit.json",
                    ".vscode/settings.json"):
            self.assertFalse(speckit.is_speckit(rel), rel)

    @unittest.skipUnless((CORE / "scripts/ci/sync_exemption.py").is_file(), "scripts/ci/sync_exemption.py not written yet (T020)")
    def test_paths_equal_the_exemption_helper(self) -> None:
        spec = importlib.util.spec_from_file_location("sync_exemption", CORE / "scripts/ci/sync_exemption.py")
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        self.assertEqual(helper.SPECKIT_PATHS, speckit.SPECKIT_PATHS)


def unsafe_archive() -> bytes:
    """A dashboard archive with a member outside its directory (spec 541 FR-005)."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as tar:
        for name, data in (("index.html", b"<html></html>"), ("../../AGENTS.md", b"owned")):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return gzip.compress(raw.getvalue(), mtime=0)


class Dashboard(ProductCase):
    """Spec 541 US2 and US4: the dashboard bundle of the Release, installed, pinned and proven."""

    V3 = {"index.html": "<html>v3</html>", "assets/app.js": "app(3)", "assets/old.js": "old()"}
    V4 = {"index.html": "<html>v4</html>", "assets/app.js": "app(3)"}
    INDEX = ".factory/dashboard/index.html"

    def url(self, tag: str) -> str:
        return f"https://github.com/{REPOSITORY}/releases/download/{tag}/ai-factory-dashboard-{tag}.tar.gz"

    def synced(self, tag: str = "v0.3.0", files: dict[str, str] | None = None) -> bytes:
        """Release `tag` with a dashboard asset, sync and commit the product; returns the archive."""
        self.release(tag)
        data = self.dashboard_archive(files or self.V3)
        self.publish_dashboard(tag, data)
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.commit_product("chore: #3 sync")
        return data

    def test_sync_installs_and_pins_the_bundle(self) -> None:
        data = self.synced()
        digest = hashlib.sha256(data).hexdigest()
        self.assertEqual(self.pout(self.INDEX), "<html>v3</html>")
        self.assertEqual(self.pout(".factory/dashboard/assets/old.js"), "old()")
        files = self.manifest()["files"]
        for rel, text in self.V3.items():
            self.assertEqual(files[".factory/dashboard/" + rel], hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(self.lock()["assets"], {"dashboard": {"name": "ai-factory-dashboard-v0.3.0.tar.gz", "sha256": digest}})
        self.assertEqual(oct((self.product / self.INDEX).stat().st_mode & 0o777), oct(0o644))
        calls_before = len(self.gh_calls())
        self.fetched.clear()
        code, out = self.sync(check=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.fetched, [self.url("v0.3.0")])  # --check downloads the archive again …
        self.assertEqual(len(self.gh_calls()), calls_before)  # … without gh (no token in product CI)

    def test_report_and_pull_request_name_the_bundle(self) -> None:
        self.release("v0.3.0")
        data = self.dashboard_archive(self.V3)
        self.publish_dashboard("v0.3.0", data)
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        line = f"ai-factory-dashboard-v0.3.0.tar.gz (sha256 {hashlib.sha256(data).hexdigest()})"
        self.assertIn(f"  dashboard: {line}", out)
        [pr] = self.gh_state("prs.json", [])
        self.assertIn(f"Dashboard: {line} – installed in `.factory/dashboard/`", pr["body"])
        self.assertIn(f"`{self.INDEX}`", pr["body"])

    def test_a_new_release_replaces_and_removes_bundle_files(self) -> None:
        self.synced()
        self.release("v0.4.0")
        self.publish_dashboard("v0.4.0", self.dashboard_archive(self.V4))
        code, out = self.sync()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.pout(self.INDEX), "<html>v4</html>")
        self.assertFalse((self.product / ".factory/dashboard/assets/old.js").exists())
        self.assertIn("  removed .factory/dashboard/assets/old.js", out)
        self.assertNotIn(".factory/dashboard/assets/old.js", self.manifest()["files"])
        self.assertEqual(self.lock()["assets"]["dashboard"]["name"], "ai-factory-dashboard-v0.4.0.tar.gz")
        self.assertEqual(self.sync(check=True)[0], 0)

    def test_local_edit_is_a_conflict(self) -> None:
        self.synced()
        self.pwrite(self.INDEX, "<html>mine</html>")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {self.INDEX}: conflict", out)
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertIn(f"  conflict {self.INDEX} (changed locally)", out)
        self.assertEqual(self.pout(self.INDEX), "<html>mine</html>")

    def test_refusals_write_nothing(self) -> None:
        self.release("v0.3.0")
        good = self.dashboard_archive(self.V3)
        cases = {
            "digest mismatch": (good, "sha256:" + "0" * 64, None, "GitHub's digest is sha256:000"),
            "empty digest": (good, "", None, "reports no SHA-256 digest"),
            "unsafe member": (unsafe_archive(), None, None, "refused archive – '../../AGENTS.md'"),
            "download failure": (good, None, "connection reset", "cannot download https://github.com/"),
        }
        for label, (data, digest, failure, message) in cases.items():
            with self.subTest(label):
                releases = self.gh_state("releases.json", {})
                releases["v0.3.0"].pop("assets", None)
                (self.state / "releases.json").write_text(json.dumps(releases), encoding="utf-8")
                self.publish_dashboard("v0.3.0", data, digest=digest)
                self.fetch_failure = failure
                code, out = self.sync()
                self.fetch_failure = None
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)
                self.assertEqual(self.status(), "")
                self.assertFalse((self.product / ".factory/dashboard").exists())

    def test_listed_but_not_downloadable_and_failed_listing_refuse(self) -> None:
        self.release("v0.3.0")
        self.publish_dashboard("v0.3.0", self.dashboard_archive(self.V3))
        self.served.clear()
        code, out = self.sync()
        self.assertEqual(code, 2, out)
        self.assertIn("404, although the Release lists ai-factory-dashboard-v0.3.0.tar.gz", out)
        (self.state / "fail-assets").write_text("")
        code, out = self.sync()
        self.assertEqual(code, 2, out)
        self.assertIn("cannot list the assets of the Release v0.3.0", out)
        self.assertEqual(self.status(), "")

    def test_check_refuses_a_bundle_changed_with_its_manifest_and_lock(self) -> None:
        """Clarify 2026-12-10: a `sync/` pull request cannot swap the bundle past `Core sync`."""
        self.synced()
        forged = "<html><script>steal()</script></html>"
        self.pwrite(self.INDEX, forged)
        manifest = self.manifest()
        manifest["files"][self.INDEX] = hashlib.sha256(forged.encode()).hexdigest()
        self.pwrite(product.MANIFEST, json.dumps(manifest, indent=2) + "\n")
        lock = self.lock()
        lock["assets"]["dashboard"]["sha256"] = "f" * 64
        self.pwrite(product.CORE_LOCK, json.dumps(lock, indent=2) + "\n")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {self.INDEX}: differs", out)
        self.assertIn(f"  {product.CORE_LOCK}: differs", out)

    def test_check_fails_on_a_missing_file_and_on_a_download_error(self) -> None:
        self.synced()
        (self.product / ".factory/dashboard/assets/app.js").unlink()
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .factory/dashboard/assets/app.js: missing", out)
        self.fetch_failure = "HTTP 503 Service Unavailable"
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"[FAIL] product sync check: cannot download {self.url('v0.3.0')}: HTTP 503", out)

    def test_check_fails_when_lock_and_release_disagree_on_the_asset(self) -> None:
        self.synced()
        self.served.clear()  # the Release lost its asset (404): the installed bundle is not core's
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {product.CORE_LOCK}: differs", out)
        self.assertIn(f"  {self.INDEX}: not regenerated", out)
        self.release("v0.4.0")
        self.assertEqual(self.sync()[0], 0)  # synced without an asset …
        self.publish_dashboard("v0.4.0", self.dashboard_archive(self.V4))  # … then the Release gains one
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn(f"  {self.INDEX}: missing", out)

    def test_tag_without_the_asset(self) -> None:
        self.release("v0.3.0")
        code, out = self.sync(pr=True)
        self.assertEqual(code, 0, out)
        self.assertIn("  dashboard: none in v0.3.0", out)
        self.assertNotIn("assets", self.lock())
        [pr] = self.gh_state("prs.json", [])
        self.assertIn("Dashboard: none in v0.3.0\n", pr["body"])
        self.assertEqual(self.fetched, [])  # not listed: no download

    def test_a_tag_without_the_asset_removes_an_earlier_bundle(self) -> None:
        self.synced()
        self.pwrite(".factory/dashboard/assets/app.js", "mine()")
        self.release("v0.4.0")
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertFalse((self.product / self.INDEX).exists())
        self.assertIn(f"  removed {self.INDEX}", out)
        self.assertIn("  conflict .factory/dashboard/assets/app.js (dropped by core and changed locally)", out)
        self.assertNotIn("assets", self.lock())

    def test_unreleased_makes_no_request(self) -> None:
        self.release("v0.3.0")
        self.publish_dashboard("v0.3.0", self.dashboard_archive(self.V3))
        git(self.root, "commit", "--quiet", "--allow-empty", "-m", "next")
        calls = len(self.gh_calls())
        code, out = self.sync(unreleased=True)
        self.assertEqual(code, 0, out)
        self.assertIn("  dashboard: none (unreleased)", out)
        self.assertEqual(self.sync(unreleased=True, check=True)[0], 0)
        self.assertEqual(self.fetched, [])
        self.assertEqual(len(self.gh_calls()), calls)
        self.assertNotIn("assets", self.lock())

    def test_an_extra_file_in_the_bundle_directory_fails(self) -> None:
        """FR-008 (review R1-1): `.factory/dashboard/` holds exactly the archive's files."""
        self.synced()
        self.pwrite(".factory/dashboard/assets/extra.js", "steal()")
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .factory/dashboard/assets/extra.js: not in the dashboard archive", out)
        code, out = self.sync()
        self.assertEqual(code, 1, out)
        self.assertIn("  conflict .factory/dashboard/assets/extra.js (not in the dashboard archive)", out)
        self.assertEqual(self.pout(".factory/dashboard/assets/extra.js"), "steal()")  # kept, never deleted
        (self.product / ".factory/dashboard/assets/extra.js").unlink()
        (self.product / ".factory/dashboard/link.js").symlink_to(self.product / self.INDEX)
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .factory/dashboard/link.js: not in the dashboard archive", out)

    def test_linked_directories_are_listed_not_entered(self) -> None:
        """Review R2-1: a link to a directory is one stray path; `.factory/dashboard` itself must be a directory."""
        self.synced()
        outside = self.work / "outside"
        (outside / "deep").mkdir(parents=True)
        (outside / "deep" / "x.js").write_text("x()", encoding="utf-8")
        (self.product / ".factory/dashboard/vendor").symlink_to(outside, target_is_directory=True)
        code, out = self.sync(check=True)
        self.assertEqual(code, 1, out)
        self.assertIn("  .factory/dashboard/vendor: not in the dashboard archive", out)
        self.assertNotIn("deep/x.js", out)  # never entered
        (self.product / ".factory/dashboard/vendor").unlink()
        shutil.rmtree(self.product / ".factory/dashboard")
        for replace in ("link", "file"):
            with self.subTest(replace):
                root = self.product / ".factory/dashboard"
                if replace == "link":
                    root.symlink_to(outside, target_is_directory=True)
                else:
                    root.write_text("not a directory", encoding="utf-8")
                code, out = self.sync(check=True)
                self.assertEqual(code, 1, out)
                self.assertIn("  .factory/dashboard: not in the dashboard archive", out)
                root.unlink()

    def test_init_stops_when_the_bundle_is_refused(self) -> None:
        """FR-010, FR-004 (review R1-3): a refused bundle writes no bundle file, manifest or lock."""
        self.release("v0.3.0")
        self.publish_dashboard("v0.3.0", self.dashboard_archive(self.V3), digest="sha256:" + "0" * 64)
        target = self.work / "refused"
        errors = self.run_init("ui", target=target)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("dashboard bundle: ai-factory-dashboard-v0.3.0.tar.gz: the download has sha256:", errors[0])
        for rel in (".factory/dashboard", product.MANIFEST, product.CORE_LOCK):
            self.assertFalse((target / rel).exists(), rel)

    def test_init_from_a_release_tag_installs_the_bundle(self) -> None:
        """Spec 541 US4 (FR-010): init installs the bundle through the same code as sync."""
        self.release("v0.3.0")
        data = self.dashboard_archive(self.V3)
        self.publish_dashboard("v0.3.0", data)
        target = self.work / "fresh"
        self.assertEqual(self.run_init("ui", target=target), [])  # https_fetch is patched in setUp
        self.assertEqual((target / self.INDEX).read_text(encoding="utf-8"), "<html>v3</html>")
        lock = json.loads((target / product.CORE_LOCK).read_text(encoding="utf-8"))
        self.assertEqual(lock["assets"]["dashboard"]["sha256"], hashlib.sha256(data).hexdigest())
        files = json.loads((target / product.MANIFEST).read_text(encoding="utf-8"))["files"]
        self.assertIn(self.INDEX, files)
        lines: list[str] = []
        code = product.run(self.root, target, check=True, skip_speckit=True, fetch=self.fetch, out=lines.append)
        self.assertEqual(code, 0, "\n".join(lines))


class HttpsFetch(unittest.TestCase):
    """Spec 541 FR-008 (review R1-2): the real download maps 404 to None and every other failure to OSError."""

    URL = "https://github.com/o/c/releases/download/v1.0.0/a"

    def answer(self, body: bytes = b"", error: int | None = None):
        def urlopen(request, timeout):
            self.assertEqual((request.full_url, timeout), (self.URL, 60))
            if error is not None:
                raise urllib.error.HTTPError(request.full_url, error, "status", {}, io.BytesIO(b""))
            return io.BytesIO(body)
        return mock.patch.object(product.urllib.request, "urlopen", urlopen)

    def test_bytes_404_and_other_statuses(self) -> None:
        with self.answer(b"archive"):
            self.assertEqual(product.https_fetch(self.URL), b"archive")
        with self.answer(error=404):
            self.assertIsNone(product.https_fetch(self.URL))
        for status in (403, 500, 503):
            with self.subTest(status=status), self.answer(error=status), self.assertRaisesRegex(OSError, f"HTTP {status}"):
                product.https_fetch(self.URL)

    def test_size_cap_and_network_errors(self) -> None:
        with mock.patch.object(product, "MAX_DOWNLOAD", 4), self.answer(b"12345"), \
                self.assertRaisesRegex(OSError, "larger than 4 bytes"):
            product.https_fetch(self.URL)

        def unreachable(request, timeout):
            raise urllib.error.URLError("no route")
        with mock.patch.object(product.urllib.request, "urlopen", unreachable), self.assertRaises(OSError):
            product.https_fetch(self.URL)


class Cli(ProductCase):
    """I1: usage errors and the command line."""

    def cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SYNC), "--root", str(self.root), *args], capture_output=True, text=True)

    def test_usage_errors(self) -> None:
        product_dir = str(self.product)
        for args in (["--product", product_dir, "--pr", "--check"], ["--product", product_dir, "--pr", "--unreleased"],
                     ["--product", product_dir, "--target", product_dir], ["--pr"], ["--unreleased"], ["--skip-speckit"]):
            run = self.cli(*args)
            self.assertEqual(run.returncode, 64, (args, run.stdout, run.stderr))
        self.assertEqual(self.status(), "")

    def test_unreleased_sync_and_check(self) -> None:
        self.write("stacks/common/managed/ci.yml", "name: ci next\n")
        git(self.root, "commit", "--quiet", "-am", "next")
        run = self.cli("--product", str(self.product), "--unreleased", "--skip-speckit")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn(f"  changed {CI}", run.stdout)
        run = self.cli("--product", str(self.product), "--unreleased", "--skip-speckit", "--check")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("[ok] product matches ai-factory-core", run.stdout)
        self.pwrite(CI, "edited\n")
        run = self.cli("--product", str(self.product), "--unreleased", "--skip-speckit", "--check")
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn(f"{CI}: conflict", run.stdout)

    def test_guard_exit_code(self) -> None:
        git(self.root, "commit", "--quiet", "--allow-empty", "-m", "next")
        run = self.cli("--product", str(self.product), "--skip-speckit")
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)


class InitFromRealCore(unittest.TestCase):
    """Init from this core checkout records the block, the manifest and the lock."""

    def test_untagged_core(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "p"
            self.assertEqual(init(CORE, Request("demo", (), target, skip_speckit=True)), [])
            lock = json.loads((target / product.CORE_LOCK).read_text(encoding="utf-8"))
            self.assertEqual(lock["schema"], 1)
            self.assertEqual(set(lock["core"]), {"repository", "tag", "commit"})
            self.assertIn(product.BEGIN, (target / "AGENTS.md").read_text(encoding="utf-8"))

    def test_the_dashboard_script_is_managed_and_runs_in_the_product(self) -> None:
        """Spec 541 US3 (review R1-4): the script and every module it imports reach the product."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "p"
            self.assertEqual(init(CORE, Request("demo", (), target, skip_speckit=True)), [])
            files = json.loads((target / product.MANIFEST).read_text(encoding="utf-8"))["files"]
            self.assertIn("scripts/factory_dashboard.py", files)
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
            git(target, "init", "--quiet", "-b", "develop")
            subprocess.run(["git", "add", "-A"], cwd=target, env=env, check=True)
            subprocess.run(["git", "commit", "--quiet", "-m", "chore: #1 init"], cwd=target, env=env, check=True)
            done = subprocess.run([sys.executable, "-I", "scripts/factory_dashboard.py", "--json", "--offline"],
                                  cwd=target, env=env, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)  # an unmanaged import would fail here
            self.assertEqual(json.loads(done.stdout)["schema"], 2)


if __name__ == "__main__":
    unittest.main()
