"""Release versioning (spec 198 US1–US3, FR-32, ADR-0060 Confirmation): scripts/release.py.

Throwaway repositories with a local bare remote and a fake `gh` that keeps the Releases in a
JSON file. The version and section cases run the pinned git-cliff through uv; outside CI they
are skipped where uv (or the tag v0.1.0) is missing, in CI (`Sources` installs uv and fetches
the tags) they always run.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "release.py"
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
HAVE_UV = shutil.which("uv") is not None
IN_CI = bool(os.environ.get("CI"))  # CI `Sources` installs uv and fetches the tags: nothing is skipped there

spec = importlib.util.spec_from_file_location("release", SCRIPT)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

FAKE_GH = r'''#!PYTHON
"""Fake gh for test_release.py: Releases in $FAKE_GH_STATE, every call logged to $FAKE_GH_LOG."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
state_path = Path(os.environ["FAKE_GH_STATE"])
state = json.loads(state_path.read_text()) if state_path.exists() else {"releases": {}, "next_id": 100}
with open(os.environ["FAKE_GH_LOG"], "a") as log:
    log.write(" ".join(args) + "\n")

def save():
    state_path.write_text(json.dumps(state))

def option(name):
    return args[args.index(name) + 1] if name in args else None

def by_id(ident):
    return next((tag for tag, rel in state["releases"].items() if str(rel["id"]) == str(ident)), None)

def remote_has_tag(tag):
    return subprocess.run(["git", "--git-dir", os.environ["FAKE_REMOTE"], "rev-parse", "-q", "--verify",
                           f"refs/tags/{tag}"], capture_output=True).returncode == 0

if args[:2] == ["release", "view"]:
    rel = state["releases"].get(args[2])
    if rel is None:
        print("release not found", file=sys.stderr); sys.exit(1)
    if option("--jq") == ".databaseId":
        print(rel["id"])
    else:
        print(json.dumps({"isDraft": rel["draft"], "tagName": args[2], "databaseId": rel["id"]}))
elif args[:2] == ["release", "create"]:
    if os.environ.get("FAKE_GH_CREATE_FAIL"):
        print("HTTP 500", file=sys.stderr); sys.exit(1)
    tag = args[2]
    skip = {"--repo", "--target", "--title", "--notes-file"}
    files, i = [], 3
    while i < len(args):
        if args[i] in skip: i += 2; continue
        if args[i].startswith("--"): i += 1; continue
        files.append(args[i]); i += 1
    assets = {Path(f).name: "sha256:" + hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files}
    bad = os.environ.get("FAKE_GH_BAD_DIGEST")
    if bad in assets:
        assets[bad] = "sha256:" + "0" * 64
    state["releases"][tag] = {"id": state["next_id"], "draft": "--draft" in args, "target": option("--target"),
                              "title": option("--title"), "notes": Path(option("--notes-file")).read_text(),
                              "assets": assets}
    state["next_id"] += 1
    save()
elif args[0] == "api" and "-X" in args and option("-X") == "DELETE":
    tag = by_id(args[-1].rsplit("/", 1)[1])
    state["releases"].pop(tag, None)
    save()
elif args[0] == "api" and args[-3].endswith("/assets"):
    if os.environ.get("FAKE_GH_ASSETS_FAIL"):
        print("HTTP 502", file=sys.stderr); sys.exit(1)
    tag = by_id(args[-3].split("/")[-2])
    for name, digest in state["releases"][tag]["assets"].items():
        print(f"{name}\t{digest}")
elif args[:2] == ["issue", "view"]:
    issues = state.setdefault("issues", json.loads(os.environ.get("FAKE_GH_ISSUES", "{}")))
    if os.environ.get("FAKE_GH_ISSUE_FAIL"):
        print("HTTP 502", file=sys.stderr); sys.exit(1)
    print(issues.get(args[2], {}).get("state", "OPEN"))
    save()
elif args[:2] == ["issue", "close"]:
    if os.environ.get("FAKE_GH_CLOSE_FAIL"):
        print("HTTP 403: Resource not accessible", file=sys.stderr); sys.exit(1)
    issues = state.setdefault("issues", json.loads(os.environ.get("FAKE_GH_ISSUES", "{}")))
    issues.setdefault(args[2], {})["state"] = "CLOSED"
    issues[args[2]]["comment"] = option("--comment")
    save()
elif args[:2] == ["api", "--paginate"]:
    if os.environ.get("FAKE_GH_DRIFT_FAIL"):
        print("HTTP 503", file=sys.stderr); sys.exit(1)
    for issue in json.loads(os.environ.get("FAKE_GH_LIST", "[]")):
        print(json.dumps(issue))
elif args[:2] == ["api", "repos/{owner}/{repo}"]:
    print("true")
elif args[:2] == ["pr", "view"] and "FAKE_GH_PRS" in os.environ:
    pr = json.loads(os.environ["FAKE_GH_PRS"]).get(args[2])
    if pr is None:
        print("pull request not found", file=sys.stderr); sys.exit(1)
    print(json.dumps(pr))
elif args[:2] == ["pr", "view"]:
    pr = os.environ.get("FAKE_GH_PR")
    if pr is None:
        print("pull request not found", file=sys.stderr); sys.exit(1)
    print(pr)
elif args[:2] == ["release", "edit"]:
    tag, rel = args[2], state["releases"].get(args[2])
    if rel is None:
        print("release not found", file=sys.stderr); sys.exit(1)
    if "--draft=false" in args:
        if os.environ.get("FAKE_GH_PUBLISH_FAIL"):
            print("HTTP 502", file=sys.stderr); sys.exit(1)
        if "--verify-tag" in args and not remote_has_tag(tag):
            print("tag not found", file=sys.stderr); sys.exit(1)
        rel["draft"] = False
    if "--notes-file" in args:
        rel["notes"] = Path(option("--notes-file")).read_text()
    save()
else:
    print("fake gh: unexpected: " + " ".join(args), file=sys.stderr); sys.exit(1)
'''

FAKE_NODE = r'''#!PYTHON
import os
print(os.environ.get("FAKE_NODE_VERSION", "v26.13.0"))
'''

FAKE_NPM = r'''#!PYTHON
# Fake npm for test_release.py: logs `<cwd>\t<args>`; refuses --prefix (#637); `run build` writes a dist into the cwd.
import os, sys
from pathlib import Path
args = sys.argv[1:]
with open(os.environ["FAKE_NPM_LOG"], "a") as log:
    log.write(os.getcwd() + "\t" + " ".join(args) + "\n")
if "--prefix" in args:
    print("npm ERR! Missing: dashboard@0.0.0 from lock file", file=sys.stderr); sys.exit(1)
app = Path.cwd()
if os.environ.get("FAKE_NPM_FAIL") and os.environ["FAKE_NPM_FAIL"] in args:
    print("npm ERR! build broke", file=sys.stderr); sys.exit(1)
if args == ["run", "build"]:
    (app / "dist" / "assets").mkdir(parents=True, exist_ok=True)
    (app / "dist" / ".vite").mkdir(exist_ok=True)
    (app / "dist" / "index.html").write_text("<html>" + (app / "package.json").read_text() + "</html>")
    (app / "dist" / "assets" / "app.js").write_text("console.log(1)")
    (app / "dist" / ".vite" / "manifest.json").write_text("{}")
'''

ROADMAP = """\
# Roadmap – test

## Stage
- Current: KM2
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: g
- Done when: d

## Now
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E2 | Core v0.2.0 | – | – | in-progress | #300 | – |
| US-05 | A story | – | – | done | #205 | – |
| T-12 | Release `v0.2.0` | – | – | in-progress | #204 | – |

## Next
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|

## Later
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
"""

CHANGELOG_010 = release.HEADER + textwrap.dedent("""
    ## [0.1.0] - 2026-12-05

    ### Added

    - First thing (#1, #2)

    [0.1.0]: https://github.com/example/repo/releases/tag/v0.1.0
    """)


class Repo:
    """A clone `work` of a bare `origin` holding main (with an annotated v0.1.0 on the release
    merge commit) and develop, like core after its first release."""

    def __init__(self, root: Path):
        self.root = root
        self.origin = root / "origin.git"
        self.work = root / "work"
        self.git_at(root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.git_at(root, "init", "-q", "-b", "main", str(self.work))
        self.git("remote", "add", "origin", str(self.origin))
        self.commit("chore: #1 bootstrap")
        self.git("switch", "-q", "-c", "develop")
        shutil.copy(ROOT / "cliff.toml", self.work / "cliff.toml")
        (self.work / ".github/PULL_REQUEST_TEMPLATE").mkdir(parents=True)
        shutil.copy(ROOT / release.PR_TEMPLATE, self.work / release.PR_TEMPLATE)
        self.write("CHANGELOG.md", CHANGELOG_010)
        (self.work / "docs").mkdir()
        self.write("docs/roadmap.md", ROADMAP)
        (self.work / "dashboard").mkdir()
        self.write("dashboard/package.json", '{"name": "dashboard"}')
        self.git("add", "-A")
        self.commit("feat: #2 first thing (#3)")
        self.release_merge("chore(release): #192 v0.1.0 (#215)")
        self.git("tag", "-a", "v0.1.0", "-m", "v0.1.0")
        self.git("push", "-q", "origin", "main", "develop", "v0.1.0")
        self.git("switch", "-q", "develop")

    def git_at(self, cwd: Path, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def git(self, *args: str) -> str:
        return self.git_at(self.work, *args)

    def write(self, path: str, text: str) -> None:
        (self.work / path).write_text(text)

    def commit(self, message: str) -> None:
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def release_merge(self, subject: str) -> None:
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "develop", "-m", subject)

    def push(self) -> None:
        self.git("push", "-q", "origin", "main", "develop")

    def tag_type(self, tag: str, where: str = "work") -> str | None:
        cwd = self.work if where == "work" else self.origin
        result = subprocess.run(["git", "cat-file", "-t", tag], cwd=cwd, env=ENV, capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None


class ReleaseCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = Repo(self.tmp)
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        fake = bin_dir / "gh"
        fake.write_text(FAKE_GH.replace("PYTHON", sys.executable, 1))
        fake.chmod(0o755)
        for tool, text in (("node", FAKE_NODE), ("npm", FAKE_NPM)):  # the dashboard build of publish (US-17)
            (bin_dir / tool).write_text(text.replace("PYTHON", sys.executable, 1))
            (bin_dir / tool).chmod(0o755)
        self.bin_dir = bin_dir
        self.npm_log = self.tmp / "npm.log"
        self.state = self.tmp / "gh-state.json"
        self.gh_log = self.tmp / "gh.log"
        self.env = {**ENV, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "FAKE_GH_STATE": str(self.state),
                    "FAKE_GH_LOG": str(self.gh_log), "FAKE_REMOTE": str(self.repo.origin),
                    "FAKE_NPM_LOG": str(self.npm_log)}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_release(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.repo.work, env={**self.env, **env},
                              stdin=subprocess.DEVNULL, capture_output=True, text=True)

    def releases(self) -> dict:
        return json.loads(self.state.read_text())["releases"] if self.state.exists() else {}

    def gh_calls(self) -> str:
        return self.gh_log.read_text() if self.gh_log.exists() else ""


class PureFunctions(unittest.TestCase):
    """The 0.x version rule and the CHANGELOG.md editing."""

    def test_computed_version_is_used_by_default(self) -> None:
        self.assertEqual(release.choose_version((0, 1, 0), (0, 2, 0), None), (0, 2, 0))

    def test_no_bump_takes_the_next_patch(self) -> None:
        self.assertEqual(release.choose_version((0, 1, 0), (0, 1, 0), None), (0, 1, 1))

    def test_maintainer_may_raise_never_lower(self) -> None:
        self.assertEqual(release.choose_version((0, 1, 0), (0, 1, 1), "0.2.0"), (0, 2, 0))
        with self.assertRaises(release.Stop) as stop:
            release.choose_version((0, 1, 0), (0, 2, 0), "0.1.5")
        self.assertIn("never lower", str(stop.exception))

    def test_one_point_zero_only_through_an_adr(self) -> None:
        with self.assertRaises(release.Stop) as stop:
            release.choose_version((0, 9, 0), (0, 10, 0), "1.0.0")
        self.assertIn("only through an ADR", str(stop.exception))

    def test_section_reads_one_version(self) -> None:
        text = CHANGELOG_010.replace("## [0.1.0]", "## [0.2.0] - 2026-12-10\n\n### Fixed\n\n- Bug (#9)\n\n## [0.1.0]", 1)
        self.assertEqual(release.section(text, "0.2.0"), "### Fixed\n\n- Bug (#9)")
        self.assertEqual(release.section(text, "0.1.0"), "### Added\n\n- First thing (#1, #2)")
        self.assertIsNone(release.section(text, "0.3.0"))

    def test_insert_section_keeps_newest_first(self) -> None:
        out = release.insert_section(CHANGELOG_010, "## [0.2.0] - 2026-12-10\n\n### Fixed\n\n- Bug (#9)\n",
                                     "[0.2.0]: https://github.com/example/repo/compare/v0.1.0...v0.2.0")
        self.assertLess(out.index("## [0.2.0]"), out.index("## [0.1.0]"))
        self.assertLess(out.index("[0.2.0]: "), out.index("[0.1.0]: "))
        self.assertEqual(release.section(out, "0.1.0"), "### Added\n\n- First thing (#1, #2)")
        self.assertTrue(out.startswith("# Changelog\n"))


@unittest.skipUnless(HAVE_UV or IN_CI, "uv is missing: git-cliff runs through uv (CI `Sources` has it)")
class Prepare(ReleaseCase):
    """US1: the version from the commits and the section in a release-prep commit."""

    def prepare(self, *extra: str) -> subprocess.CompletedProcess:
        return self.run_release("prepare", "--issue", "204", "--repo-url", "https://github.com/example/repo", *extra)

    def commits(self, *subjects: str) -> None:
        for subject in subjects:
            self.repo.commit(subject)
        self.repo.push()

    def test_feature_raises_the_minor_version(self) -> None:
        self.commits("docs: #5 a decision (#6)", "feat: #7 new skill (#8)", "fix: #9 a bug (#10)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.git("branch", "--show-current"), "chore/204-release-v0.2.0")
        self.assertEqual(self.repo.git("log", "-1", "--format=%s"), "chore(release): #204 v0.2.0")
        self.assertEqual(self.repo.git("diff", "--name-only", "origin/develop..HEAD"), "CHANGELOG.md\ndocs/roadmap.md")
        roadmap = (self.repo.work / "docs/roadmap.md").read_text()
        self.assertIn("| E2 | Core v0.2.0 | – | – | done | #300 | – |", roadmap)  # a minor release closes the epic
        self.assertIn("| T-12 | Release `v0.2.0` | – | – | done | #204 | – |", roadmap)
        self.assertIn("set E2, T-12 done in docs/roadmap.md", result.stdout)
        text = (self.repo.work / "CHANGELOG.md").read_text()
        notes = release.section(text, "0.2.0")
        self.assertIn("### Added\n\n- New skill (#7, #8)", notes)
        self.assertIn("### Fixed\n\n- A bug (#9, #10)", notes)
        self.assertNotIn("decision", notes)
        self.assertIn("[0.2.0]: https://github.com/example/repo/compare/v0.1.0...v0.2.0\n[0.1.0]: ", text)
        self.assertLess(text.index("## [0.2.0]"), text.index("## [0.1.0]"))
        self.assertEqual(self.repo.git("ls-remote", "--heads", "origin", "chore/204-release-v0.2.0"), "")

    def test_fix_raises_the_patch_version(self) -> None:
        self.commits("fix: #9 a bug (#10)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## [0.1.1] - ", (self.repo.work / "CHANGELOG.md").read_text())

    def test_breaking_change_raises_the_minor_version_and_is_marked(self) -> None:
        self.commits("fix!: #9 drop the old flag (#10)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        notes = release.section((self.repo.work / "CHANGELOG.md").read_text(), "0.2.0")
        self.assertEqual(notes, "### Changed\n\n- **Breaking:** Drop the old flag (#9, #10)")

    def test_only_docs_takes_the_next_patch_and_warns(self) -> None:
        self.commits("docs: #5 a decision (#6)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: no commit", result.stdout)
        self.assertEqual(release.section((self.repo.work / "CHANGELOG.md").read_text(), "0.1.1"), "")

    def test_maintainer_raises_the_version(self) -> None:
        self.commits("fix: #9 a bug (#10)")
        result = self.prepare("--version", "0.2.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.git("branch", "--show-current"), "chore/204-release-v0.2.0")

    def test_lower_or_major_version_is_refused(self) -> None:
        self.commits("feat: #7 new skill (#8)")
        for version, text in (("0.1.1", "never lower"), ("1.0.0", "only through an ADR")):
            result = self.prepare("--version", version)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(text, result.stderr)
        self.assertEqual(self.repo.git("branch", "--show-current"), "develop")

    def test_existing_section_or_tag_is_refused(self) -> None:
        self.commits("fix: #9 a bug (#10)")
        self.repo.git("tag", "-a", "v0.1.1", "-m", "x", "develop")
        result = self.prepare()
        self.assertEqual(result.returncode, 1)
        self.assertIn("tag v0.1.1 already exists", result.stderr)
        self.repo.git("tag", "-d", "v0.1.1")
        self.repo.write("CHANGELOG.md", CHANGELOG_010.replace("## [0.1.0]", "## [0.1.1] - 2026-12-06\n\n## [0.1.0]"))
        self.repo.git("commit", "-q", "-am", "chore: #9 by hand")
        self.repo.push()
        result = self.prepare()
        self.assertEqual(result.returncode, 1)
        self.assertIn("already has a section [0.1.1]", result.stderr)

    def test_patch_release_sets_only_the_release_row(self) -> None:
        self.repo.write("docs/roadmap.md", ROADMAP.replace("| A story | – | – | done |", "| A story | – | – | planned |"))
        self.repo.git("commit", "-q", "-am", "docs: #5 plan (#6)")
        self.commits("fix: #9 a bug (#10)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        roadmap = (self.repo.work / "docs/roadmap.md").read_text()
        self.assertIn("| E2 | Core v0.2.0 | – | – | in-progress | #300 | – |", roadmap)
        self.assertIn("| T-12 | Release `v0.2.0` | – | – | done | #204 | – |", roadmap)

    def assertGateRefuses(self, *fragments: str, **env: str) -> None:
        result = self.run_release("prepare", "--issue", "204", "--repo-url", "https://github.com/example/repo", **env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("the release gate refuses", result.stderr)
        for fragment in fragments:
            self.assertIn(fragment, result.stderr)
        self.assertEqual(self.repo.git("branch", "--show-current"), "develop")
        self.assertEqual(self.repo.git("branch", "--list", "chore/*"), "")

    def test_gate_refuses_without_a_row_or_an_open_issue(self) -> None:
        self.repo.write("docs/roadmap.md", ROADMAP.replace("| #204 |", "| #999 |"))
        self.repo.git("commit", "-q", "-am", "docs: #5 plan (#6)")
        self.commits("fix: #9 a bug (#10)")
        self.assertGateRefuses("issue #204 has no row in docs/roadmap.md", "issue #204 is closed",
                               FAKE_GH_ISSUES=json.dumps({"204": {"state": "CLOSED"}}))

    def test_minor_release_refuses_an_unfinished_epic_item(self) -> None:
        self.repo.write("docs/roadmap.md", ROADMAP.replace("| A story | – | – | done |", "| A story | – | – | planned |"))
        self.repo.git("commit", "-q", "-am", "docs: #5 plan (#6)")
        self.commits("feat: #7 new skill (#8)")
        self.assertGateRefuses("a minor release closes epic E2, and its items US-05 (planned) are not finished")

    def test_gate_refuses_on_drift_or_without_github(self) -> None:
        self.commits("fix: #9 a bug (#10)")
        listed = json.dumps([[205, "open", "", "User Story", False, "A story"], [204, "open", "", "Task", False, "R"]])
        self.assertGateRefuses("drift: issue-open US-05: the row is done but #205 is open", FAKE_GH_LIST=listed)
        self.assertGateRefuses("the consistency check could not read GitHub", FAKE_GH_DRIFT_FAIL="1")

    def test_gate_refuses_without_gh_and_leaves_no_branch(self) -> None:
        """A missing gh is a refusal like any GitHub failure, never a traceback (FR-47)."""
        self.commits("fix: #9 a bug (#10)")
        bare = self.tmp / "bin-without-gh"  # only git and uv: no system directory, which may hold gh
        bare.mkdir()
        for tool in ("git", "uv"):
            found = shutil.which(tool)
            if found is None:
                self.skipTest(f"{tool} is not installed")
            (bare / tool).symlink_to(found)
        self.assertIsNone(shutil.which("gh", path=str(bare)))
        self.assertGateRefuses("issue #204 cannot be read: gh could not run",
                               "the consistency check could not read GitHub: gh (GitHub CLI) is not installed",
                               PATH=str(bare))

    def test_dirty_tree_is_refused(self) -> None:
        self.commits("fix: #9 a bug (#10)")
        self.repo.write("CHANGELOG.md", "edited\n")
        result = self.prepare()
        self.assertEqual(result.returncode, 1)
        self.assertIn("uncommitted changes", result.stderr)


class PublishCase(ReleaseCase):
    """A merged release pull request for v0.2.0 on main, its section on main."""

    NOTES = "### Added\n\n- New skill (#7, #8)\n\n### Fixed\n\n- A bug (#9, #10)"
    MERGE_SUBJECT = "chore(release): #204 v0.2.0 (#232)"

    def setUp(self) -> None:
        super().setUp()
        self.repo.write("CHANGELOG.md", release.insert_section(
            CHANGELOG_010, f"## [0.2.0] - 2026-12-10\n\n{self.NOTES}\n",
            "[0.2.0]: https://github.com/example/repo/compare/v0.1.0...v0.2.0"))
        self.repo.git("commit", "-q", "-am", "chore(release): #204 v0.2.0 (#231)")
        self.repo.release_merge(self.MERGE_SUBJECT)
        self.repo.push()
        self.target = self.repo.git("rev-parse", "main")
        self.repo.git("switch", "-q", "develop")

    def publish(self, *extra: str, **env: str) -> subprocess.CompletedProcess:
        return self.run_release("publish", "--version", "0.2.0", "--repo", "example/repo", *extra, **env)

    def asset(self, name: str, content: bytes) -> str:
        path = self.tmp / name
        path.write_bytes(content)
        return str(path)

    def assert_nothing_created(self) -> None:
        self.assertEqual(self.releases(), {})
        self.assertIsNone(self.repo.tag_type("v0.2.0"))
        self.assertIsNone(self.repo.tag_type("v0.2.0", "origin"))


class PublishClosesTheEpic(PublishCase):
    """A minor release whose prep commit set the epic row done: publish closes the epic's issue."""

    def setUp(self) -> None:
        ReleaseCase.setUp(self)
        self.repo.write("docs/roadmap.md", ROADMAP.replace("| in-progress | #300 |", "| done | #300 |")
                        .replace("| in-progress | #204 |", "| done | #204 |"))
        self.repo.write("CHANGELOG.md", release.insert_section(
            CHANGELOG_010, f"## [0.2.0] - 2026-12-10\n\n{self.NOTES}\n",
            "[0.2.0]: https://github.com/example/repo/compare/v0.1.0...v0.2.0"))
        self.repo.git("commit", "-q", "-am", "chore(release): #204 v0.2.0 (#231)")
        self.repo.release_merge(self.MERGE_SUBJECT)
        self.repo.push()
        self.target = self.repo.git("rev-parse", "main")
        self.repo.git("switch", "-q", "develop")

    def test_publish_closes_the_release_issue_and_the_epic(self) -> None:
        result = self.run_release("publish", "--version", "0.2.0", "--repo", "example/repo", "--yes",
                                  FAKE_GH_ISSUES=json.dumps({"205": {"state": "CLOSED"}}))
        self.assertEqual(result.returncode, 0, result.stderr)
        issues = json.loads(self.state.read_text())["issues"]
        self.assertEqual(issues["204"]["state"], "CLOSED")
        self.assertEqual(issues["300"], {"state": "CLOSED", "comment": "Released in v0.2.0."})
        self.assertEqual(issues["205"], {"state": "CLOSED"})


class Publish(PublishCase):
    """US2: draft Release, digests, annotated tag, push, publication – on one yes."""

    def test_no_tag_and_no_release_without_the_yes(self) -> None:
        result = self.publish()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no terminal to confirm", result.stderr)
        self.assert_nothing_created()
        self.assertNotIn("release create", self.gh_calls())

    def test_release_with_the_yes(self) -> None:
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.tag_type("v0.2.0"), "tag")
        self.assertEqual(self.repo.tag_type("v0.2.0", "origin"), "tag")
        self.assertEqual(self.repo.git("rev-parse", "v0.2.0^{commit}"), self.target)
        rel = self.releases()["v0.2.0"]
        self.assertFalse(rel["draft"])
        self.assertEqual((rel["target"], rel["title"], list(rel["assets"])),
                         (self.target, "v0.2.0", ["ai-factory-dashboard-v0.2.0.tar.gz"]))
        calls = self.gh_calls()
        self.assertLess(calls.index("release create v0.2.0"), calls.index("release edit v0.2.0"))
        self.assertIn("--draft ", calls)

    def issues(self) -> dict:
        return json.loads(self.state.read_text()).get("issues", {}) if self.state.exists() else {}

    def test_publish_closes_the_release_issue(self) -> None:
        """Core FR-47, ADR-0076 (spec 373 US4): the release Task closes at publish; the epic row is not done here."""
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.issues()["204"], {"state": "CLOSED", "comment": "Released in v0.2.0."})
        self.assertNotIn("300", self.issues())
        self.assertIn("closed #204", result.stdout)

    def test_failed_close_is_a_warning(self) -> None:
        result = self.publish("--yes", FAKE_GH_CLOSE_FAIL="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.releases()["v0.2.0"]["draft"])
        self.assertIn("published the Release v0.2.0", result.stdout)
        self.assertIn("warning: could not close #204: HTTP 403: Resource not accessible; close it by hand", result.stdout)
        self.assertNotIn("204", self.issues())

    def test_notes_of_tag_release_and_section_are_identical(self) -> None:
        self.assertEqual(self.publish("--yes").returncode, 0)
        message = self.repo.git("tag", "-l", "--format=%(contents)", "v0.2.0")
        title, blank, *body = message.splitlines()
        self.assertEqual((title, blank), ("v0.2.0", ""))
        section = release.section(self.repo.git("show", "main:CHANGELOG.md"), "0.2.0")
        self.assertEqual("\n".join(body), section)
        self.assertEqual(self.releases()["v0.2.0"]["notes"].strip(), section)
        self.assertEqual(section, self.NOTES)

    def test_assets_are_attached_with_matching_digests(self) -> None:
        a, b = self.asset("a.tar.gz", b"bundle"), self.asset("b.json", b"{}")
        result = self.publish("--yes", "--asset", a, "--asset", b)
        self.assertEqual(result.returncode, 0, result.stderr)
        assets = self.releases()["v0.2.0"]["assets"]
        self.assertEqual(list(assets), ["ai-factory-dashboard-v0.2.0.tar.gz", "a.tar.gz", "b.json"])
        self.assertEqual({k: v for k, v in assets.items() if not k.startswith("ai-factory-dashboard-")},
                         {"a.tar.gz": "sha256:" + hashlib.sha256(b"bundle").hexdigest(),
                          "b.json": "sha256:" + hashlib.sha256(b"{}").hexdigest()})
        self.assertIn("3 asset digest(s) match", result.stdout)

    def test_missing_asset_stops_before_the_draft_and_the_tag(self) -> None:
        result = self.publish("--yes", "--asset", str(self.tmp / "missing.tar.gz"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing.tar.gz does not exist", result.stderr)
        self.assert_nothing_created()

    def test_digest_mismatch_deletes_the_draft_and_creates_no_tag(self) -> None:
        a = self.asset("a.tar.gz", b"bundle")
        result = self.publish("--yes", "--asset", a, FAKE_GH_BAD_DIGEST="a.tar.gz")
        self.assertEqual(result.returncode, 2)
        self.assertIn("a.tar.gz: digest sha256:000", result.stderr)
        self.assert_nothing_created()
        self.assertIn("api -X DELETE repos/example/repo/releases/100", self.gh_calls())
        rerun = self.publish("--yes", "--asset", a)
        self.assertEqual(rerun.returncode, 0, rerun.stderr)
        self.assertEqual(self.repo.tag_type("v0.2.0", "origin"), "tag")

    def test_failed_asset_read_deletes_the_draft(self) -> None:
        result = self.publish("--yes", "--asset", self.asset("a.tar.gz", b"bundle"), FAKE_GH_ASSETS_FAIL="1")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("gh api --paginate failed", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assert_nothing_created()

    def test_existing_tag_is_refused(self) -> None:
        self.repo.git("tag", "-a", "v0.2.0", "-m", "by hand", "main")
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("tag v0.2.0 already exists locally", result.stderr)
        self.repo.git("push", "-q", "origin", "v0.2.0")
        self.repo.git("tag", "-d", "v0.2.0")
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("tag v0.2.0 already exists", result.stderr)
        self.assertEqual(self.releases(), {})

    def test_existing_release_is_refused(self) -> None:
        self.state.write_text(json.dumps({"releases": {"v0.2.0": {"id": 7, "draft": True, "notes": "", "assets": {}}},
                                          "next_id": 8}))
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("a Release v0.2.0 already exists", result.stderr)
        self.assertIsNone(self.repo.tag_type("v0.2.0"))

    def test_failed_push_deletes_the_local_tag_and_the_draft(self) -> None:
        hook = self.repo.origin / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\necho rejected >&2\nexit 1\n")
        hook.chmod(0o755)
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("pushing v0.2.0 failed", result.stderr)
        self.assertIn("no tag left", result.stderr)
        self.assert_nothing_created()

    def test_failed_push_names_the_local_tag_to_delete_by_hand_when_it_cannot_be_deleted(self) -> None:
        hook = self.repo.origin / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\necho rejected >&2\nexit 1\n")
        hook.chmod(0o755)
        real_git = shutil.which("git")
        wrapper = self.tmp / "bin" / "git"  # first on PATH: refuses `git tag -d`, passes everything else through
        wrapper.write_text(f'#!/bin/sh\ncase "$1 $2" in "tag -d") echo "cannot lock ref" >&2; exit 1;; esac\n'
                           f'exec "{real_git}" "$@"\n')
        wrapper.chmod(0o755)
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("pushing v0.2.0 failed", result.stderr)
        self.assertIn("delete the local tag by hand (git tag -d v0.2.0: cannot lock ref)", result.stderr)
        self.assertNotIn("no tag left", result.stderr)
        self.assertEqual(self.repo.tag_type("v0.2.0"), "tag")
        self.assertEqual(self.releases(), {})  # the draft is still deleted

    def test_failed_publication_keeps_the_tag_and_the_draft(self) -> None:
        result = self.publish("--yes", FAKE_GH_PUBLISH_FAIL="1")
        self.assertEqual(result.returncode, 3)
        self.assertIn("docs/runbooks/release.md", result.stderr)
        self.assertEqual(self.repo.tag_type("v0.2.0", "origin"), "tag")
        self.assertTrue(self.releases()["v0.2.0"]["draft"])

    def test_main_must_be_the_release_merge_commit(self) -> None:
        self.repo.git("switch", "-q", "main")
        self.repo.commit("fix: #9 a hotfix (#11)")
        self.repo.git("push", "-q", "origin", "main")
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not the merge commit of the release pull request for v0.2.0", result.stderr)
        self.assert_nothing_created()


class DashboardAsset(PublishCase):
    """Spec 541 US1 (FR-001–FR-003): the dashboard archive, built from the tagged commit, first in the asset list."""

    NAME = "ai-factory-dashboard-v0.2.0.tar.gz"

    def test_archive_is_built_from_the_tagged_commit_and_attached_first(self) -> None:
        self.repo.write("dashboard/package.json", '{"name": "dirty working tree"}')  # never what is built
        result = self.publish("--yes", "--asset", self.asset("extra.txt", b"x"))
        self.assertEqual(result.returncode, 0, result.stderr)
        assets = self.releases()["v0.2.0"]["assets"]
        self.assertEqual(list(assets), [self.NAME, "extra.txt"])
        create = next(line for line in self.gh_calls().splitlines() if line.startswith("release create"))
        archive = Path(create.split()[-2])
        self.assertEqual(archive.name, self.NAME)
        self.assertIn(f"asset {self.NAME}: sha256 {assets[self.NAME][len('sha256:'):]} (dashboard, built from "
                      f"{self.target[:7]})", result.stdout)
        npm = [line.split("\t") for line in self.npm_log.read_text().splitlines()]
        # #637: both steps run in the temporary worktree's dashboard directory, with no --prefix
        self.assertEqual([args for _, args in npm], ["ci --no-audit --no-fund", "run build"])
        app = Path(npm[0][0])
        self.assertEqual(Path(npm[1][0]), app)
        self.assertEqual(app.name, "dashboard")
        self.assertNotEqual(app.resolve(), (self.repo.work / "dashboard").resolve())
        self.assertFalse(app.exists())  # the temporary worktree is gone …
        self.assertNotIn(str(app.parent), self.repo.git("worktree", "list"))  # … and unregistered

    def test_archive_holds_the_build_without_vite_and_is_reproducible(self) -> None:
        self.assertEqual(self.publish("--yes").returncode, 0)
        digest = self.releases()["v0.2.0"]["assets"][self.NAME]
        tree = self.tmp / "again"
        self.repo.git("worktree", "add", "-q", "--detach", str(tree), self.target)
        dist = tree / "dashboard" / "dist"
        (dist / "assets").mkdir(parents=True)
        (dist / "index.html").write_text('<html>{"name": "dashboard"}</html>')
        (dist / "assets" / "app.js").write_text("console.log(1)")
        mtime = int(self.repo.git("log", "-1", "--format=%ct", self.target))
        data = release.dashboard_bundle.pack_bytes(dist, mtime)
        self.assertEqual("sha256:" + hashlib.sha256(data).hexdigest(), digest)
        self.assertEqual(sorted(release.dashboard_bundle.read(data)), ["assets/app.js", "index.html"])

    def test_an_asset_named_like_the_archive_is_refused(self) -> None:
        result = self.publish("--yes", "--asset", self.asset(self.NAME, b"x"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("two assets share a file name", result.stderr)
        self.assert_nothing_created()

    def test_node_other_than_26_refuses_before_anything_is_created(self) -> None:
        result = self.publish("--yes", FAKE_NODE_VERSION="v25.2.0")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("the dashboard asset needs Node 26 (found v25.2.0)", result.stderr)
        self.assertNotIn("release create", self.gh_calls())
        self.assertFalse(self.npm_log.exists())
        self.assert_nothing_created()

    def test_no_node_refuses_before_anything_is_created(self) -> None:
        (self.bin_dir / "node").write_text("#!/bin/sh\nexit 127\n")  # as if node were not installed
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("the dashboard asset needs Node 26 (found no node)", result.stderr)
        self.assert_nothing_created()

    def test_failed_build_refuses_and_leaves_no_worktree(self) -> None:
        result = self.publish("--yes", FAKE_NPM_FAIL="build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("npm run build of the dashboard failed: npm ERR! build broke", result.stderr)
        self.assertNotIn("release create", self.gh_calls())
        self.assert_nothing_created()
        self.assertEqual(len(self.repo.git("worktree", "list").splitlines()), 1)

    def test_failed_ci_refuses_before_the_build(self) -> None:
        """#637 review R1-1: a failing `npm ci` refuses with its own step in the message and never builds."""
        result = self.publish("--yes", FAKE_NPM_FAIL="ci")
        self.assertEqual(result.returncode, 1)
        self.assertIn("npm ci --no-audit --no-fund of the dashboard failed: npm ERR! build broke; nothing created",
                      result.stderr)
        self.assertEqual([line.split("\t")[1] for line in self.npm_log.read_text().splitlines()],
                         ["ci --no-audit --no-fund"])
        self.assertNotIn("release create", self.gh_calls())
        self.assert_nothing_created()
        self.assertEqual(len(self.repo.git("worktree", "list").splitlines()), 1)

    def test_missing_npm_refuses_and_leaves_no_worktree(self) -> None:
        """#637 review R1-1: no npm on PATH refuses with the npm message (the worktree's dashboard exists)."""
        (self.bin_dir / "npm").unlink()
        tools = self.tmp / "tools"  # PATH without any npm: the fakes and git only
        tools.mkdir()
        (tools / "git").symlink_to(shutil.which("git"))
        result = self.publish("--yes", PATH=f"{self.bin_dir}{os.pathsep}{tools}")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("the dashboard asset needs npm; nothing created", result.stderr)
        self.assertNotIn("release create", self.gh_calls())
        self.assert_nothing_created()
        self.assertEqual(len(self.repo.git("worktree", "list").splitlines()), 1)

    def test_a_worktree_that_cannot_be_removed_is_named(self) -> None:
        """Review R1-5: the release says so instead of claiming the worktree is gone."""
        real_git = shutil.which("git")
        wrapper = self.bin_dir / "git"  # refuses `git worktree remove`, passes everything else through
        wrapper.write_text(f'#!/bin/sh\ncase "$1 $2" in "worktree remove") echo "locked" >&2; exit 1;; esac\n'
                           f'exec "{real_git}" "$@"\n')
        wrapper.chmod(0o755)
        result = self.publish("--yes", FAKE_NPM_FAIL="build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("warning: the temporary worktree", result.stdout)
        self.assertIn("is still registered (locked); remove it with `git worktree remove --force", result.stdout)

    def test_a_commit_without_the_dashboard_is_refused(self) -> None:
        self.repo.git("switch", "-q", "main")
        self.repo.git("rm", "-q", "dashboard/package.json")
        self.repo.git("commit", "-q", "--amend", "--no-edit")
        self.repo.git("push", "-q", "-f", "origin", "main")
        self.target = self.repo.git("rev-parse", "main")
        self.repo.git("switch", "-q", "develop")
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("has no dashboard/package.json", result.stderr)
        self.assert_nothing_created()


class BodyAndNotes(PublishCase):
    """US3: the release pull request description and the notes of v0.1.0."""

    def test_pr_body_holds_the_notes_and_the_checklist(self) -> None:
        result = self.run_release("pr-body", "--issue", "204", "--version", "0.2.0", "--ref", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Refs #204", result.stdout)
        self.assertIn(f"Since `v0.1.0`; the section `[0.2.0]`", result.stdout)
        self.assertIn(self.NOTES, result.stdout)
        self.assertIn("- [ ] Title `chore(release): #204 v0.2.0`, base `main`, head `develop`", result.stdout)
        self.assertNotIn("{{", result.stdout)

    def test_pr_body_needs_the_section(self) -> None:
        result = self.run_release("pr-body", "--issue", "204", "--version", "0.3.0", "--ref", "main")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no notes for [0.3.0]", result.stderr)

    def seed_v010(self) -> None:
        self.state.write_text(json.dumps({"releases": {"v0.1.0": {"id": 5, "draft": False, "notes": "by hand\n",
                                                                  "assets": {}}}, "next_id": 6}))

    def test_notes_of_v010_with_the_yes(self) -> None:
        self.seed_v010()
        tag_before = self.repo.git("rev-parse", "v0.1.0")
        result = self.run_release("notes", "--version", "0.1.0", "--repo", "example/repo", "--yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.releases()["v0.1.0"]["notes"].strip(), "### Added\n\n- First thing (#1, #2)")
        self.assertEqual(self.repo.git("ls-remote", "--tags", "origin", "refs/tags/v0.1.0").split()[0], tag_before)

    def test_notes_without_the_yes_change_nothing(self) -> None:
        self.seed_v010()
        result = self.run_release("notes", "--version", "0.1.0", "--repo", "example/repo")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.releases()["v0.1.0"]["notes"], "by hand\n")


class PublishAfterDefaultMerge(PublishCase):
    """#290: a release pull request merged with GitHub's default merge subject is accepted only when it is one."""

    MERGE_SUBJECT = "Merge pull request #232 from example/develop"

    def pr(self, **fields: str) -> str:
        pr = {"title": "chore(release): #204 v0.2.0", "baseRefName": "main", "headRefName": "develop",
              "state": "MERGED", "mergeCommit": {"oid": self.target}}
        pr.update(fields)
        return json.dumps(pr)

    def test_default_subject_of_the_release_pull_request_is_accepted(self) -> None:
        result = self.publish("--yes", FAKE_GH_PR=self.pr())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.git("rev-parse", "v0.2.0^{commit}"), self.target)
        self.assertFalse(self.releases()["v0.2.0"]["draft"])
        self.assertIn("pr view 232 --repo example/repo", self.gh_calls())

    def test_default_subject_of_another_pull_request_is_refused(self) -> None:
        for fields in ({"title": "feat: #7 something else"}, {"title": "chore(release): #204 v0.3.0"},
                       {"baseRefName": "develop"}, {"state": "OPEN"}, {"mergeCommit": {"oid": "0" * 40}}):
            with self.subTest(fields=fields):
                result = self.publish("--yes", FAKE_GH_PR=self.pr(**fields))
                self.assertEqual(result.returncode, 1)
                self.assertIn("is not the merge commit of the release pull request", result.stderr)
                self.assert_nothing_created()

    def test_unreadable_pull_request_is_refused(self) -> None:
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("gh pr view 232 failed", result.stderr)
        self.assert_nothing_created()


class PublishAfterUnrelatedMerge(PublishCase):
    """An unrelated merge on main is refused without asking GitHub."""

    MERGE_SUBJECT = "Merge branch 'develop'"

    def test_unrelated_subject_is_refused(self) -> None:
        result = self.publish("--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not the merge commit of the release pull request", result.stderr)
        self.assertNotIn("pr view", self.gh_calls())
        self.assert_nothing_created()


class HotfixCase(ReleaseCase):
    """FR-56, ADR-0085: v0.1.0 on main, a breaking change on develop, hotfix squash commits on main."""

    SECTION = "## [0.1.1] - 2026-12-10\n\n### Fixed\n\n- A production bug (#30, #31)\n"

    def setUp(self) -> None:
        super().setUp()
        self.prs: dict[str, dict] = {}
        self.repo.commit("feat!: #20 drop the old flag (#21)")
        self.repo.commit("fix: #30 a production bug (#32)")  # the hotfix's pull request into develop (ADR-0065)
        self.repo.push()

    def hotfix(self, issue: int, pr: int, subject: str | None = None, **pull: object) -> str:
        """A squash commit on main, as merge-pr.sh --hotfix leaves it, and its pull request on the fake GitHub."""
        self.repo.git("switch", "-q", "main")
        self.repo.commit(subject or f"fix: #{issue} a production bug (#{pr})")
        sha = self.repo.git("rev-parse", "HEAD")
        self.repo.git("push", "-q", "origin", "main")
        self.repo.git("switch", "-q", "develop")
        self.prs[str(pr)] = {"state": "MERGED", "baseRefName": "main", "headRefName": f"hotfix/{issue}-production-bug",
                             "mergeCommit": {"oid": sha}, **pull}
        return sha

    def run_hotfix(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        return self.run_release(*args, **{"FAKE_GH_PRS": json.dumps(self.prs), **env})

    def prepare(self, *extra: str, **env: str) -> subprocess.CompletedProcess:
        return self.run_hotfix("prepare", "--hotfix", "--issue", "204", "--repo-url", "https://github.com/example/repo",
                               *extra, **env)

    def prep_merged(self, section: str | None = None) -> None:
        """The patch's release-prep pull request squashed into develop."""
        self.repo.write("CHANGELOG.md", release.insert_section(
            CHANGELOG_010, section or self.SECTION, "[0.1.1]: https://github.com/example/repo/compare/v0.1.0...v0.1.1"))
        self.repo.git("commit", "-q", "-am", "chore(release): #204 v0.1.1 (#40)")
        self.repo.push()

    def publish(self, *extra: str, version: str = "0.1.1", **env: str) -> subprocess.CompletedProcess:
        return self.run_hotfix("publish", "--hotfix", "--version", version, "--repo", "example/repo", "--yes",
                               *extra, **env)

    def assert_nothing_left(self, version: str = "0.1.1") -> None:
        self.assertEqual(self.repo.git("branch", "--show-current"), "develop")
        self.assertEqual(self.repo.git("branch", "--list", "chore/*"), "")
        self.assertEqual(self.releases(), {})
        self.assertIsNone(self.repo.tag_type(f"v{version}", "origin"))


@unittest.skipUnless(HAVE_UV or IN_CI, "uv is missing: git-cliff runs through uv (CI `Sources` has it)")
class HotfixPrepare(HotfixCase):
    """US1: the next patch's section, from main's hotfixes, on develop's release-prep branch."""

    def test_patch_from_main_while_develop_holds_a_breaking_change(self) -> None:
        self.hotfix(30, 31)
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 hotfix(es) on origin/main since it: #30 (#31); preparing the patch v0.1.1", result.stdout)
        self.assertEqual(self.repo.git("branch", "--show-current"), "chore/204-release-v0.1.1")
        self.assertEqual(self.repo.git("rev-parse", "HEAD~1"), self.repo.git("rev-parse", "origin/develop"))
        self.assertEqual(self.repo.git("diff", "--name-only", "origin/develop..HEAD"), "CHANGELOG.md\ndocs/roadmap.md")
        text = (self.repo.work / "CHANGELOG.md").read_text()
        self.assertEqual(release.section(text, "0.1.1"), "### Fixed\n\n- A production bug (#30, #31)")
        self.assertIn("[0.1.1]: https://github.com/example/repo/compare/v0.1.0...v0.1.1", text)
        roadmap = (self.repo.work / "docs/roadmap.md").read_text()
        self.assertIn("| E2 | Core v0.2.0 | – | – | in-progress | #300 | – |", roadmap)  # a patch closes no epic
        self.assertIn("| done | #204 |", roadmap)
        self.assertIn("publish --hotfix --version 0.1.1", result.stdout)

    def test_two_hotfixes_in_one_patch_with_a_scope(self) -> None:
        self.hotfix(30, 31)
        self.hotfix(33, 34, "fix(fastapi): #33 another bug (#34)")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        notes = release.section((self.repo.work / "CHANGELOG.md").read_text(), "0.1.1")
        self.assertIn("(#30, #31)", notes)
        self.assertIn("(#33, #34)", notes)


@unittest.skipUnless(HAVE_UV or IN_CI, "uv is missing: git-cliff runs through uv (CI `Sources` has it)")
class HotfixRefusals(HotfixCase):
    """US2: nothing but hotfix squash commits on main, the next patch only, the section naming every hotfix."""

    def assertRefuses(self, result: subprocess.CompletedProcess, *fragments: str) -> None:
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for fragment in fragments:
            self.assertIn(fragment, result.stderr)
        self.assert_nothing_left()

    def test_no_hotfix_since_the_tag(self) -> None:
        self.assertRefuses(self.prepare(), "origin/main has no commit since v0.1.0")
        self.prep_merged()
        self.assertRefuses(self.publish(), "origin/main has no commit since v0.1.0")

    def test_a_commit_that_is_not_a_hotfix_squash(self) -> None:
        self.hotfix(30, 31)
        self.repo.git("switch", "-q", "main")
        self.repo.commit("docs: #5 a note (#6)")
        self.repo.git("push", "-q", "origin", "main")
        self.repo.git("switch", "-q", "develop")
        self.assertRefuses(self.prepare(), "('docs: #5 a note (#6)') since v0.1.0, not the squash of a hotfix")
        self.prep_merged()
        self.assertRefuses(self.publish(), "not the squash of a hotfix")

    def test_a_merge_commit(self) -> None:
        self.repo.git("switch", "-q", "-c", "side", "main")
        self.repo.commit("fix: #30 a production bug")
        self.repo.git("switch", "-q", "main")
        self.repo.git("merge", "-q", "--no-ff", "side", "-m", "fix: #30 a production bug (#31)")
        self.repo.git("push", "-q", "origin", "main")
        self.repo.git("switch", "-q", "develop")
        self.repo.git("branch", "-q", "-D", "side")
        self.assertRefuses(self.prepare(), "a merge commit")

    def test_a_breaking_hotfix(self) -> None:
        self.hotfix(30, 31, "fix!: #30 drop a field (#31)")
        self.assertRefuses(self.prepare(), "a breaking change is never a patch")

    def test_pull_requests_that_are_not_merged_hotfixes(self) -> None:
        self.hotfix(30, 31)
        for change, text in (({"headRefName": "feat/30-production-bug"}, "head feat/30-production-bug"),
                             ({"state": "OPEN"}, "state OPEN"), ({"baseRefName": "develop"}, "base develop"),
                             ({"mergeCommit": {"oid": "0" * 40}}, "is not a hotfix/30-<slug> -> main merged")):
            saved = dict(self.prs["31"])
            self.prs["31"].update(change)
            self.assertRefuses(self.prepare(), text)
            self.prs["31"] = saved
        self.assertRefuses(self.prepare(FAKE_GH_PRS="{}"), "gh pr view 31 failed: pull request not found")

    def test_version_is_only_the_next_patch(self) -> None:
        self.hotfix(30, 31)
        self.assertRefuses(self.prepare("--version", "0.1.1"), "--version: a patch release after a hotfix")
        self.prep_merged()
        self.assertRefuses(self.publish(version="0.2.0"), "v0.2.0 is not the next patch of v0.1.0 (v0.1.1)")

    def test_publish_needs_the_section_on_develop(self) -> None:
        self.hotfix(30, 31)
        self.assertRefuses(self.publish(), "CHANGELOG.md on origin/develop has no notes for [0.1.1]",
                           "chore(release): #<issue> v0.1.1")

    def test_publish_needs_every_hotfix_in_the_section(self) -> None:
        self.hotfix(30, 31)
        self.prep_merged()
        sha = self.hotfix(33, 34)  # merged after the release-prep pull request
        self.assertRefuses(self.publish(), f"does not name the hotfix(es) #33 (#34, {sha[:7]})")


class HotfixPublish(HotfixCase):
    """US1: the tag on main's tip with the notes from develop; the release issue closes, no epic."""

    def test_publish_tags_the_tip_of_main(self) -> None:
        target = self.hotfix(30, 31)
        self.prep_merged()
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.git("rev-parse", "v0.1.1^{commit}"), target)
        self.assertEqual(self.repo.tag_type("v0.1.1", "origin"), "tag")
        message = self.repo.git("for-each-ref", "refs/tags/v0.1.1", "--format=%(contents)")
        notes = "### Fixed\n\n- A production bug (#30, #31)"
        self.assertEqual(message, f"v0.1.1\n\n{notes}")
        rel = self.releases()["v0.1.1"]
        self.assertEqual((rel["draft"], rel["target"], rel["notes"]), (False, target, notes + "\n"))
        self.assertEqual(list(rel["assets"]), ["ai-factory-dashboard-v0.1.1.tar.gz"])  # spec 541: hotfixes too
        issues = json.loads(self.state.read_text())["issues"]
        self.assertEqual(issues["204"], {"state": "CLOSED", "comment": "Released in v0.1.1."})
        self.assertNotIn("300", issues)

    def test_without_hotfix_main_is_not_a_release_merge(self) -> None:
        self.hotfix(30, 31)
        self.prep_merged()
        result = self.run_release("publish", "--version", "0.1.1", "--repo", "example/repo", "--yes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not the merge commit of the release pull request", result.stderr)


@unittest.skipUnless(HAVE_UV or IN_CI, "uv is missing: git-cliff runs through uv (CI `Sources` has it)")
class LeavesOutReleasedFixes(HotfixCase):
    """US3: the next release from develop does not list a fix a patch already released, and only that fix."""

    def released_patch(self) -> str:
        """v0.1.1 tags the hotfix of #30 on main; its twin `fix: #30 … (#32)` is on develop (HotfixCase)."""
        sha_main = self.hotfix(30, 31)
        self.prep_merged()
        self.repo.git("tag", "-a", "v0.1.1", "-m", "v0.1.1", sha_main)
        self.repo.git("push", "-q", "origin", "v0.1.1")
        return sha_main

    def later(self, subject: str, date: str = "2099-01-01T00:00:00Z") -> None:
        """A develop commit dated `date` (by default after everything else)."""
        env = {**ENV, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date}
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", subject], cwd=self.repo.work, env=env, check=True)
        self.repo.push()

    def prepare_usual(self) -> subprocess.CompletedProcess:
        return self.run_release("prepare", "--issue", "204", "--repo-url", "https://github.com/example/repo")

    def notes(self, version: str = "0.2.0") -> str:
        return release.section((self.repo.work / "CHANGELOG.md").read_text(), version)

    def test_next_release_leaves_out_the_released_hotfix(self) -> None:
        sha_main = self.released_patch()
        self.repo.commit("fix: #40 another bug (#41)")
        self.repo.push()
        twin = self.repo.git("log", "--format=%H", "--grep=^fix: #30 ", "origin/develop")
        result = self.prepare_usual()
        self.assertEqual(result.returncode, 0, result.stderr)
        line = f"{twin[:7]} 'fix: #30 a production bug (#32)': #30 was released in v0.1.1 as {sha_main[:7]}"
        self.assertIn(f"left out {line}", result.stdout)
        self.assertIn(f"Left out of the notes, released in a patch (ADR-0085):\n- {line}",
                      self.repo.git("log", "-1", "--format=%B"))
        notes = self.notes()
        self.assertNotIn("#30", notes)
        self.assertIn("- Another bug (#40, #41)", notes)
        self.assertIn("**Breaking:** Drop the old flag (#20, #21)", notes)
        self.assertIn("compare/v0.1.1...v0.2.0", (self.repo.work / "CHANGELOG.md").read_text())

    def test_a_later_fix_of_the_same_issue_stays(self) -> None:
        self.released_patch()
        self.later("fix: #30 a follow-up of the bug (#42)")
        result = self.prepare_usual()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("left out ", result.stdout)  # the twin (#32) only
        notes = self.notes()
        self.assertIn("A follow-up of the bug (#30, #42)", notes)
        self.assertNotIn("#32", notes)

    def test_a_breaking_fix_is_never_left_out(self) -> None:
        self.repo.commit("fix!: #30 drop the field (#43)")
        self.repo.push()
        self.released_patch()
        result = self.prepare_usual()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("**Breaking:** Drop the field (#30, #43)", self.notes())

    def test_nothing_is_left_out_after_a_usual_release(self) -> None:
        self.released_patch()
        self.repo.release_merge("chore(release): #205 v0.2.0 (#50)")
        self.repo.git("tag", "-a", "v0.2.0", "-m", "v0.2.0")
        self.repo.git("push", "-q", "origin", "main", "v0.2.0")
        self.repo.git("switch", "-q", "develop")
        # Dated before the hotfix, so the time rule alone would leave it out: only the stop at the release merge keeps it.
        self.later("fix: #30 a regression of the bug (#44)", "2000-01-01T00:00:00Z")
        result = self.prepare_usual()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("left out", result.stdout)
        self.assertIn("A regression of the bug (#30, #44)", self.notes("0.2.1"))



class ReleaseBranch(ReleaseCase):
    """#635: main holds a hotfix whose twin develop changed again; release-branch writes develop plus a merge of main."""

    SECTION = "## [0.2.0] - 2026-12-11\n\n### Added\n\n- Check the fix (#33, #34)\n"

    def setUp(self) -> None:
        super().setUp()
        self.file("fix.txt", "fixed\n", "fix: #30 a production bug (#32)", "2026-12-10T10:00:00Z")  # the twin
        self.repo.git("switch", "-q", "main")
        self.file("fix.txt", "fixed\n", "fix: #30 a production bug (#31)", "2026-12-10T11:00:00Z")  # the hotfix
        self.repo.git("switch", "-q", "develop")
        self.repo.push()

    def file(self, path: str, text: str, message: str, date: str = "2026-12-11T00:00:00Z") -> None:
        self.repo.write(path, text)
        self.repo.git("add", path)
        env = {**ENV, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=self.repo.work, env=env, check=True)

    def extend(self) -> None:
        """develop changes the hotfix's lines again (#484, #490 in v0.4.0)."""
        self.file("fix.txt", "fixed\nand checked\n", "feat: #33 check the fix (#34)")
        self.repo.push()

    def prep_merged(self) -> None:
        self.repo.write("CHANGELOG.md", release.insert_section(
            CHANGELOG_010, self.SECTION, "[0.2.0]: https://github.com/example/repo/compare/v0.1.0...v0.2.0"))
        self.repo.git("commit", "-q", "-am", "chore(release): #204 v0.2.0 (#40)")
        self.repo.push()

    def release_branch(self, issue: str = "204", version: str = "0.2.0") -> subprocess.CompletedProcess:
        return self.run_release("release-branch", "--issue", issue, "--version", version)

    def test_creates_develop_plus_a_merge_of_main_and_pushes_nothing(self) -> None:
        self.extend()
        self.prep_merged()
        develop, main = self.repo.git("rev-parse", "origin/develop"), self.repo.git("rev-parse", "origin/main")
        result = self.release_branch()
        self.assertEqual(result.returncode, 0, result.stderr)
        head = self.repo.git("rev-parse", "chore/204-release-v0.2.0")
        self.assertEqual(self.repo.git("rev-list", "--parents", "-n", "1", head).split()[1:], [develop, main])
        self.assertEqual(self.repo.git("rev-parse", f"{head}^{{tree}}"), self.repo.git("rev-parse", f"{develop}^{{tree}}"))
        self.assertEqual(self.repo.git("log", "-1", "--format=%s", head), "chore: #204 merge main into the release v0.2.0")
        self.assertIn("the same patch", self.repo.git("log", "-1", "--format=%b", head))
        self.assertIn("the same patch", result.stdout)
        self.assertIn("gh pr create --base main --head chore/204-release-v0.2.0 --title 'chore(release): #204 v0.2.0'",
                      result.stdout)
        self.assertEqual(self.repo.git("ls-remote", "--heads", "origin", "chore/*"), "")
        self.assertEqual(self.repo.git("branch", "--show-current"), "develop")

    def test_refusals_create_nothing(self) -> None:
        self.extend()
        result = self.release_branch()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("has no notes for [0.2.0]", result.stderr)
        self.prep_merged()
        for name, message, extra in (("another issue", "no release-prep commit 'chore(release): #205 v0.2.0", {"issue": "205"}),
                                     ("another version", "has no notes for [0.3.0]", {"version": "0.3.0"})):
            with self.subTest(name):
                result = self.release_branch(**extra)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(message, result.stderr)
        self.repo.git("tag", "-a", "v0.2.0", "-m", "v0.2.0")
        result = self.release_branch()
        self.assertIn("tag v0.2.0 already exists", result.stderr)
        self.repo.git("tag", "-d", "v0.2.0")
        self.repo.git("branch", "chore/204-release-v0.2.0")
        result = self.release_branch()
        self.assertIn("branch chore/204-release-v0.2.0 already exists", result.stderr)
        self.repo.git("branch", "-D", "chore/204-release-v0.2.0")
        self.assertEqual(self.repo.git("branch", "--list", "chore/*"), "")

    def test_a_clean_merge_releases_from_develop(self) -> None:
        self.prep_merged()
        result = self.release_branch()
        self.assertEqual(result.returncode, 1)
        self.assertIn("release from develop as usual", result.stderr)
        self.assertEqual(self.repo.git("branch", "--list", "chore/*"), "")

    def test_without_the_proof_it_refuses(self) -> None:
        self.repo.git("switch", "-q", "main")
        self.file("other.txt", "main\n", "fix: #50 a crash develop never saw (#51)", "2026-12-10T12:00:00Z")
        self.repo.git("switch", "-q", "develop")
        self.file("other.txt", "develop\n", "feat: #52 its own other (#53)")
        self.prep_merged()
        result = self.release_branch()
        self.assertEqual(result.returncode, 1)
        self.assertIn("has no twin 'fix: #50 …' on develop", result.stderr)
        self.assertIn("back-merge pull request", result.stderr)
        self.assertEqual(self.repo.git("branch", "--list", "chore/*"), "")

    def test_one_hotfix_pattern_and_twin_finder(self) -> None:
        self.assertIs(release.HOTFIX_SUBJECT, release.base_check.HOTFIX_SUBJECT)
        candidates = [["c", "30", "fix!: #7 breaking (#9)"], ["b", "20", "fix: #7 later (#8)"], ["a", "10", "fix: #7 x (#6)"]]
        self.assertEqual(release.base_check.find_twin(candidates, 7, 25, set()), ("b", "fix: #7 later (#8)"))
        self.assertEqual(release.base_check.find_twin(candidates, 7, 35, set()), ("c", "fix!: #7 breaking (#9)"))
        self.assertEqual(release.base_check.find_twin(candidates, 7, 35, set(), release.FIX_SUBJECT),
                         ("b", "fix: #7 later (#8)"))
        self.assertEqual(release.base_check.find_twin(candidates, 7, 25, {"b"}), ("a", "fix: #7 x (#6)"))
        self.assertIsNone(release.base_check.find_twin(candidates, 7, 5, set()))


class PublishAfterDefaultMergeOfReleaseBranch(PublishCase):
    """#635: GitHub's default merge subject of the release branch's pull request."""

    MERGE_SUBJECT = "Merge pull request #232 from example/chore/204-release-v0.2.0"

    def pr(self, **fields: str) -> str:
        pr = {"title": "chore(release): #204 v0.2.0", "baseRefName": "main", "headRefName": "chore/204-release-v0.2.0",
              "state": "MERGED", "mergeCommit": {"oid": self.target}}
        pr.update(fields)
        return json.dumps(pr)

    def test_default_subject_of_the_release_branch_is_accepted(self) -> None:
        result = self.publish("--yes", FAKE_GH_PR=self.pr())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.repo.git("rev-parse", "v0.2.0^{commit}"), self.target)

    def test_a_release_branch_of_another_version_is_refused(self) -> None:
        result = self.publish("--yes", FAKE_GH_PR=self.pr(headRefName="chore/204-release-v0.3.0"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not the merge commit of the release pull request", result.stderr)
        self.assert_nothing_created()


@unittest.skipUnless(IN_CI or (HAVE_UV and subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/tags/v0.1.0"],
                                                           cwd=ROOT, capture_output=True).returncode == 0),
                     "needs uv and the tag v0.1.0 in this clone (CI `Sources` has both)")
class ChangelogOfTheFirstRelease(unittest.TestCase):
    """SC-003: the root CHANGELOG.md [0.1.0] is what cliff.toml renders up to v0.1.0."""

    def test_section_010_matches_git_cliff(self) -> None:
        first = subprocess.run(["git", "rev-list", "--max-parents=0", "v0.1.0"], cwd=ROOT, check=True,
                               capture_output=True, text=True).stdout.split()[0]
        rendered = release.git_cliff(ROOT / "cliff.toml", f"{first}..v0.1.0", cwd=ROOT)
        self.assertEqual(release.section((ROOT / "CHANGELOG.md").read_text(), "0.1.0"),
                         release.section(rendered, "0.1.0"))


if __name__ == "__main__":
    unittest.main()
