"""Dashboard contract `dashboard.json` (spec 200 US1–US5, SC-001, SC-002; FR-33, FR-34, ADR-0062).

Builds the document in temporary repositories with a `gh` stub and validates it against
dashboard/dashboard.schema.json with the small JSON Schema subset below (standard library only).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "factory_dashboard.py"
STATUS = REPO / "scripts" / "factory_status.py"
SCHEMA = json.loads((REPO / "dashboard" / "dashboard.schema.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "ci"))
import factory_dashboard  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "SOURCE_DATE_EPOCH": "1765000000"}
TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
REQ = "| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |\n|---|---|---|---|---|---|---|\n"

PROFILE = "schema: 1\nproduct: demo-core\nkind: core\nui: none\nstacks: []\n"
ROADMAP = f"""# Roadmap

## Stage
- Current: KM3
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: KM3b – tag v0.2.0
- Done when: every Now item is done

## Now
{TABLE}| E3 | Core v0.2.0 | FR-90, FR-91 | – | in-progress | #3 | – |
| US-04 | Edit formulas (ADR-0001) | FR-90 | – | in-progress | #4 | – |
| T-05 | Accept ADR-0001 | – | US-04 | ready | #5 | – |

## Next
{TABLE}| US-06 | Later formulas | FR-90 | US-04 | planned | #6 | – |

## Later
{TABLE}"""
REGISTER = f"""# Requirements

## Functional requirements

{REQ}| FR-90 | Formulas | Must | F1 | WHEN x THE SYSTEM SHALL y | ADR-0001 | accepted |
| FR-91 | Old formulas | Must | F1 | WHEN x THE SYSTEM SHALL y | CR-001 | deprecated (→ FR-90) |

## Non-functional requirements

{REQ}| NFR-90 | Fast | Should | F1 | WHEN x THE SYSTEM SHALL y | – | proposed |
"""
CHANGES = """# Change requests

| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |
|---|---|---|---|---|---|---|---|
| CR-001 | Formulas replace old formulas | change | FR-91 → FR-90 | maintainer 2026-12-01 | roadmap US-04 | #5 | accepted |
"""
ADR = """---
status: {status}
date: 2026-12-01
---
# ADR-0001 Formulas as data

Decides FR-90; replaces vault:ADR-0002 (not this repository's ADR-0002); see ADR-0009 (unknown).
"""
SPEC = """# Feature Specification: Edit formulas

## Clarifications
Cites FR-90, ADR-0001 and its own FR-001 and FR-002.

## Sources

None – test fixture
"""
REVIEW = """# Review record: 004-edit-formulas

## Round 1 – 2026-12-02 – `abc1234`

Axes: spec, standards

Reviewers: subagent, model

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | x.py:1 | FR-90 | Missing case. | fixed in def5678 |
| R1-2 | P3 | standards | x.py:2 | – | Name. | open |

Verdict: blocked

## Round 2 – 2026-12-03 – `def5678`

Axes: spec, standards

Reviewers: subagent, model

No findings.

Verdict: pass
"""
REVIEW_COMMENT = ("<!-- af-review -->\n### AI review: passed with remarks\n\nCI `Review record`: **gate passed**\n\n"
                  "Record: [`specs/007-x/review.md`](u) · round 2 at `abc1234` · verdict **pass with remarks**\n")


# --- JSON Schema subset ----------------------------------------------------

TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def problems(value, schema: dict, path: str = "$", root: dict = SCHEMA) -> list[str]:
    if "$ref" in schema:
        return problems(value, root["$defs"][schema["$ref"].rsplit("/", 1)[-1]], path, root)
    if "anyOf" in schema:
        return [] if any(not problems(value, s, path, root) for s in schema["anyOf"]) else [f"{path}: matches no anyOf"]
    out: list[str] = []
    if "const" in schema and value != schema["const"]:
        return [f"{path}: {value!r} != {schema['const']!r}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{path}: {value!r} not in {schema['enum']}"]
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        ok = any((n == "integer" and isinstance(value, int) and not isinstance(value, bool))
                 or (n != "integer" and n in TYPES and isinstance(value, TYPES[n])
                     and not (n != "boolean" and isinstance(value, bool)))
                 for n in names)
        if not ok:
            return [f"{path}: {value!r} is not {names}"]
    if isinstance(value, int) and not isinstance(value, bool) and "minimum" in schema and value < schema["minimum"]:
        out.append(f"{path}: {value} < {schema['minimum']}")
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        out.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                out.append(f"{path}: missing {key}")
        props = schema.get("properties", {})
        for key, item in value.items():
            if key in props:
                out += problems(item, props[key], f"{path}.{key}", root)
            elif schema.get("additionalProperties") is False:
                out.append(f"{path}: unexpected {key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", len(value)):
            out.append(f"{path}: {len(value)} items")
        for index, item in enumerate(value):
            out += problems(item, schema.get("items", {}), f"{path}[{index}]", root)
    return out


# --- fixture -----------------------------------------------------------------


class Base(unittest.TestCase):
    env = ENV  # FixtureTest fixes the commit dates

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        self.bin = Path(self._tmp.name) / "bin"
        self.bin.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.git("remote", "add", "origin", "git@github.com:acme/demo-core.git")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def seed(self) -> None:
        """Core with a roadmap, registers, an ADR, a release tag and two merged pull requests after it."""
        self.write(".factory/factory.yaml", PROFILE)
        self.write(".gitattributes", "docs/requirements/requirements.md merge=union\n# comment merge=union\n")
        self.write("docs/roadmap.md", ROADMAP)
        self.write("docs/requirements/requirements.md", REGISTER)
        self.write("docs/requirements/changes.md", CHANGES)
        self.write("docs/adr/ADR-0001-formulas-as-data.md", ADR.format(status="proposed"))
        self.commit("chore: #1 bootstrap (#2)")
        self.git("tag", "-a", "v0.1.0", "-m", "v0.1.0")
        for name, text in (("spec.md", SPEC), ("plan.md", "# Plan\n"), ("tasks.md", "- [x] T001 a\n- [ ] T002 b\n"),
                           ("review.md", REVIEW)):
            self.write(f"specs/004-edit-formulas/{name}", text)
        self.write("scripts/formulas.py", "x = 1\n")
        self.write("docs/requirements/requirements.md", REGISTER + "\n")
        self.write("docs/adr/ADR-0001-formulas-as-data.md", ADR.format(status="accepted"))
        self.commit("feat: #4 edit formulas (#10)")
        self.write("docs/tech.md", "# Tech\n")
        self.commit("docs: #5 accept ADR-0001 (#11)")
        self.write("README.md", "direct\n")
        self.commit("direct commit without a pull request")

    def gh_stub(self, prs: list | None = None, fail: bool = False, untyped: bool = False) -> str:
        data = {"fail": fail, "untyped": untyped, "prs": prs or [], "repo": {"nameWithOwner": "acme/demo-core", "url": "https://github.com/acme/demo-core",
                                                          "visibility": "PUBLIC"},
                "issues": [{"number": 20, "title": "Deferred review findings of #10", "url": "u20", "issueType": {"name": "Task"}},
                           {"number": 21, "title": "Crash", "url": "u21", "issueType": {"name": "Bug"}}]}
        (self.bin / "data.json").write_text(json.dumps(data), encoding="utf-8")
        stub = self.bin / "gh"
        stub.write_text(
            f"#!{sys.executable}\n"
            "import json, sys\n"
            f"data = json.load(open({str(self.bin / 'data.json')!r}))\n"
            f"open({str(self.bin / 'calls.log')!r}, 'a').write(' '.join(sys.argv[1:3]) + '\\n')\n"
            "if data['fail']:\n"
            "    print('gh: authentication required', file=sys.stderr); sys.exit(4)\n"
            "args = sys.argv[1:]\n"
            "if args[:2] == ['repo', 'view']: print(json.dumps(data['repo']))\n"
            "elif args[:2] == ['pr', 'list'] and '--head' in args: print('[]')\n"
            "elif args[:2] == ['pr', 'list']: print(json.dumps(data['prs'] if 'files' in ','.join(args) else [{'number': p['number']} for p in data['prs']]))\n"
            "elif args[:2] == ['issue', 'list'] and data['untyped'] and 'issueType' in ','.join(args):\n"
            "    print('unknown field issueType', file=sys.stderr); sys.exit(1)\n"
            "elif args[:2] == ['issue', 'list']: print(json.dumps([{k: v for k, v in i.items() if not (data['untyped'] and k == 'issueType')} for i in data['issues']]))\n"
            "elif args[:2] == ['issue', 'view']: print(json.dumps({'number': 1, 'issueType': None, 'parent': None}))\n"
            "elif args[:1] == ['api']:  # the consistency check (core ADR-0076): unknown, so the scenario has no gate\n"
            "    print('HTTP 404: Not Found', file=sys.stderr); sys.exit(1)\n"
            "else: print('[]')\n", encoding="utf-8")
        stub.chmod(0o755)
        return f"{self.bin}{os.pathsep}{os.environ['PATH']}"

    def run_dashboard(self, *extra: str, path: str | None = None) -> subprocess.CompletedProcess[str]:
        env = {**self.env, "PATH": path if path is not None else os.environ["PATH"]}
        return subprocess.run([sys.executable, str(SCRIPT), "--json", "--root", str(self.root), *extra],
                              cwd=self.root, env=env, capture_output=True, text=True)

    def doc(self, *extra: str, path: str | None = None) -> dict:
        result = self.run_dashboard(*extra, path=path)
        self.assertEqual(result.returncode, 0, result.stderr)
        document = json.loads(result.stdout)
        self.assertEqual(problems(document, SCHEMA), [])
        return document


class patched:
    """Set module constants of factory_dashboard for one block."""

    def __init__(self, **values: int) -> None:
        self.values, self.saved = values, {}

    def __enter__(self) -> None:
        for name, value in self.values.items():
            self.saved[name] = getattr(factory_dashboard, name)
            setattr(factory_dashboard, name, value)

    def __exit__(self, *_: object) -> None:
        for name, value in self.saved.items():
            setattr(factory_dashboard, name, value)


class inside:
    """Run in-process builds in `root` with `path` as PATH."""

    def __init__(self, root: Path, path: str) -> None:
        self.root, self.path = root, path

    def __enter__(self) -> None:
        self.saved = (os.getcwd(), os.environ["PATH"])
        os.chdir(self.root)
        os.environ["PATH"] = self.path

    def __exit__(self, *_: object) -> None:
        os.chdir(self.saved[0])
        os.environ["PATH"] = self.saved[1]


def pr(number: int, branch: str, files: list[str], comments: list[dict] | None = None, draft: bool = False) -> dict:
    return {"number": number, "title": f"feat: #{branch.split('/')[1].split('-')[0]} change", "url": f"https://x/pull/{number}",
            "author": {"login": "dev"}, "headRefName": branch, "isDraft": draft, "createdAt": "2026-12-05T10:00:00Z",
            "updatedAt": "2026-12-06T10:00:00Z", "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"}],
            "files": [{"path": f} for f in files], "comments": comments or []}


# --- tests -----------------------------------------------------------------


class Document(Base):
    def test_offline_document_holds_the_repository_state(self) -> None:
        self.seed()
        doc = self.doc("--offline")
        self.assertEqual(doc["schema"], 1)
        self.assertEqual(doc["generated"], {"at": "2025-12-06T05:46:40Z", "branch": "develop",
                                            "head": self.git("rev-parse", "--short", "HEAD"), "mode": "local"})
        self.assertEqual(doc["repository"], {"kind": "core", "name": "demo-core", "url": "https://github.com/acme/demo-core",
                                             "visibility": None})
        self.assertEqual(doc["stage"]["current"], "KM3")
        self.assertEqual(doc["stage"]["stages"], ["KM2", "KM3", "KM3b", "KM4", "KM5"])
        items = {item["id"]: item for item in doc["items"]}
        self.assertEqual(items["US-04"]["horizon"], "Now")
        self.assertEqual(items["US-04"]["kind"], "story")
        self.assertEqual(items["US-04"]["pull_requests"], [10])
        self.assertEqual(items["US-04"]["cites"], ["ADR-0001", "FR-90"])
        self.assertEqual(items["US-06"]["horizon"], "Next")
        self.assertEqual(items["E3"]["kind"], "epic")
        self.assertEqual({r["id"]: r["status"] for r in doc["requirements"]},
                         {"FR-90": "accepted", "FR-91": "deprecated (→ FR-90)", "NFR-90": "proposed"})
        self.assertEqual(doc["adrs"][0]["status"], "accepted")
        self.assertEqual(doc["adrs"][0]["title"], "Formulas as data")
        self.assertEqual(doc["changes"][0]["requirements"], ["FR-90", "FR-91"])
        spec = doc["specs"][0]
        self.assertEqual((spec["directory"], spec["issue"], spec["pull_request"], spec["title"]),
                         ("004-edit-formulas", 4, 10, "Edit formulas"))
        self.assertEqual(spec["tasks"], {"done": 1, "total": 2})
        self.assertEqual([(r["number"], r["verdict"], r["findings"]["P1"], r["findings"]["P3"]) for r in spec["review"]],
                         [(1, "blocked", 1, 1), (2, "pass", 0, 0)])
        self.assertEqual(doc["release"]["latest"]["tag"], "v0.1.0")
        self.assertEqual([c["pull_request"] for c in doc["release"]["since"]], [None, 11, 10])
        self.assertEqual([c["pull_request"] for c in doc["merged"]], [11, 10, 2])
        self.assertFalse(doc["github"]["available"])
        self.assertEqual(doc["github"]["reason"], "offline")

    def test_the_document_is_deterministic(self) -> None:
        self.seed()
        self.assertEqual(self.run_dashboard("--offline").stdout, self.run_dashboard("--offline").stdout)

    def test_status_is_the_factory_status_document(self) -> None:
        self.seed()
        self.git("switch", "-q", "-c", "feat/4-edit-formulas")
        self.write("specs/004-more/spec.md", SPEC)
        self.write("specs/004-more/plan.md", "# Plan\n")
        self.write("specs/004-more/tasks.md", "- [ ] T001 a\n")
        self.commit("feat: #4 more")
        status = subprocess.run([sys.executable, str(STATUS), "--json", "--offline", "--root", str(self.root)],
                                cwd=self.root, env=ENV, capture_output=True, text=True)
        self.assertEqual(self.doc("--offline")["status"], json.loads(status.stdout))

    def test_outside_a_repository_with_a_profile_exits_2(self) -> None:
        result = self.run_dashboard("--offline")
        self.assertEqual(result.returncode, 2)
        self.assertIn("factory dashboard:", result.stderr)

    def test_output_writes_the_file(self) -> None:
        self.seed()
        target = Path(self._tmp.name) / "out" / "public" / "dashboard.json"  # the directory does not exist yet
        result = subprocess.run([sys.executable, str(SCRIPT), "--output", str(target), "--offline", "--mode", "snapshot",
                                 "--root", str(self.root)], cwd=REPO, env=ENV, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["generated"]["mode"], "snapshot")

    def test_no_roadmap_and_no_tag(self) -> None:
        self.write(".factory/factory.yaml", PROFILE)
        for n in range(3):
            self.commit(f"feat: #{n + 1} step (#{n + 10})")
        doc = self.doc("--offline")
        self.assertEqual(doc["items"], [])
        self.assertIsNotNone(doc["stage"]["reason"])
        self.assertIsNone(doc["release"]["latest"])
        self.assertEqual([c["pull_request"] for c in doc["release"]["since"]], [12, 11, 10])


class GitHub(Base):
    def test_github_answers(self) -> None:
        self.seed()
        prs = [pr(30, "feat/4-edit-formulas", ["scripts/formulas.py", "specs/004-x/spec.md", "specs/004-x/plan.md"],
                  comments=[{"body": "hello"}, {"body": REVIEW_COMMENT}]),
               pr(31, "docs/5-accept", ["docs/adr/README.md"], draft=True)]
        doc = self.doc(path=self.gh_stub(prs))
        github = doc["github"]
        self.assertTrue(github["available"])
        self.assertEqual(doc["repository"]["visibility"], "public")
        first, second = github["pull_requests"]
        self.assertEqual((first["author"], first["checks"], first["issue"], first["item"], first["spec"], first["path"]),
                         ("dev", "failure", 4, "US-04", "004-x", "full"))
        self.assertEqual(first["artefacts"], {"plan": True, "review": False, "spec": True, "tasks": False})
        self.assertEqual(first["review"], {"gate": "passed", "round": 2, "verdict": "pass with remarks"})
        self.assertEqual((second["path"], second["draft"], second["review"], second["artefacts"]), ("lean", True, None, None))
        self.assertEqual([d["number"] for d in github["deferred"]], [20])
        self.assertEqual([b["number"] for b in github["bugs"]], [21])
        self.assertEqual({i["id"]: i["pull_requests"] for i in doc["items"]}["US-04"], [10, 30])

    def test_github_failing_or_missing_is_data(self) -> None:
        self.seed()
        failing = self.doc(path=self.gh_stub(fail=True))
        self.assertFalse(failing["github"]["available"])
        self.assertIn("authentication required", failing["github"]["reason"])
        self.assertEqual(failing["github"]["pull_requests"], [])
        empty = Path(self._tmp.name) / "empty"
        empty.mkdir()
        git = subprocess.run(["which", "git"], capture_output=True, text=True).stdout.strip()
        (empty / "git").symlink_to(git)
        missing = self.doc(path=str(empty))
        self.assertEqual(missing["github"]["reason"], "gh (GitHub CLI) is not installed")
        self.assertEqual(len(missing["specs"]), 1)

    def test_gh_without_issue_types(self) -> None:
        self.seed()
        github = self.doc(path=self.gh_stub(untyped=True))["github"]
        self.assertTrue(github["available"])
        self.assertEqual(([d["number"] for d in github["deferred"]], github["bugs"]), ([20], []))

    def test_malformed_gh_output_is_data(self) -> None:
        self.seed()
        for prs in ([{"title": "no number"}], [{"number": 5, "files": "x"}], [{"number": 5, "author": "dev"}]):
            github = self.doc(path=self.gh_stub(prs))["github"]
            self.assertFalse(github["available"])
            self.assertTrue(github["reason"].startswith("unexpected gh output: "), github["reason"])

    def test_truncated_lists(self) -> None:
        self.seed()
        many = self.doc(path=self.gh_stub([pr(30, "feat/4-x", [f"f{n}.py" for n in range(100)])]))["github"]
        self.assertTrue(many["truncated"])
        few = self.doc(path=self.gh_stub([pr(30, "feat/4-x", ["a.py"])]))["github"]
        self.assertFalse(few["truncated"])
        with patched(PR_LIMIT=2, SINCE_LIMIT=1), inside(self.root, self.gh_stub([pr(30, "feat/4-x", ["a.py"]),
                                                                                pr(31, "feat/5-y", ["b.py"])])):
            doc = factory_dashboard.build()
        self.assertTrue(doc["github"]["truncated"])
        self.assertEqual(len(doc["release"]["since"]), 1)

    def test_review_comment_of_review_summary(self) -> None:
        """The verdict, gate and round are read from what scripts/ci/review_summary.py renders."""
        import review_summary
        full = review_summary.render_full("specs/004-edit-formulas/review.md", REVIEW, "success", "u")
        lean = review_summary.render_lean("Review: round 3 at abc1234, verdict pass with remarks", "failure")
        self.assertEqual(factory_dashboard.review_of([{"body": full}]), {"gate": "passed", "round": 2, "verdict": "pass"})
        self.assertEqual(factory_dashboard.review_of([{"body": lean}]),
                         {"gate": "failed", "round": 3, "verdict": "pass with remarks"})

    def test_register_driver_files_count_as_union_files(self) -> None:  # #360
        self.write(".gitattributes", "docs/roadmap.md merge=register\ndocs/a.md merge=union\n# x merge=register\n")
        cwd = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, cwd)
        self.assertEqual(factory_dashboard.union_patterns(), ["docs/roadmap.md", "docs/a.md"])

    def test_collisions(self) -> None:
        self.seed()
        prs = [pr(40, "feat/4-a", ["scripts/formulas.py", "docs/requirements/requirements.md"]),
               pr(41, "feat/7-b", ["scripts/formulas.py"]),
               pr(42, "feat/8-c", ["docs/requirements/requirements.md", "specs/008-c/spec.md"]),
               pr(43, "fix/4-d", ["README.md"]),
               pr(44, "feat/9-e", ["specs/008-c/plan.md"])]
        found = {tuple(c["pull_requests"]): c for c in self.doc(path=self.gh_stub(prs))["collisions"]}
        self.assertEqual(set(found), {(40, 41), (40, 42), (40, 43), (42, 44)})
        self.assertEqual((found[(40, 41)]["kind"], found[(40, 41)]["files"]), ("conflict", ["scripts/formulas.py"]))
        self.assertEqual((found[(40, 42)]["kind"], found[(40, 42)]["union_files"]),
                         ("union", ["docs/requirements/requirements.md"]))
        self.assertEqual((found[(40, 43)]["kind"], found[(40, 43)]["issue"], found[(40, 43)]["item"]), ("same-item", 4, "US-04"))
        self.assertEqual((found[(42, 44)]["kind"], found[(42, 44)]["specs"]), ("conflict", ["008-c"]))

    def test_cache_calls_gh_once_within_the_ttl(self) -> None:
        self.seed()
        path = self.gh_stub([pr(30, "feat/4-edit-formulas", ["a.py"])])
        clock = [0.0]
        cache = factory_dashboard.GitHubCache(ttl=60, clock=lambda: clock[0])
        with inside(self.root, path):
            factory_dashboard.build(cache=cache)
            calls = (self.bin / "calls.log").read_text().count("\n")
            clock[0] = 59
            factory_dashboard.build(cache=cache)
            self.assertEqual((self.bin / "calls.log").read_text().count("\n"), calls)
            clock[0] = 61
            factory_dashboard.build(cache=cache)
            self.assertGreater((self.bin / "calls.log").read_text().count("\n"), calls)


class Graph(Base):
    def test_nodes_edges_and_horizons(self) -> None:
        self.seed()
        graph = self.doc(path=self.gh_stub([pr(30, "feat/4-edit-formulas", ["scripts/formulas.py"])]))["graph"]
        nodes = {n["id"]: n for n in graph["nodes"]}
        edges = {(e["source"], e["target"], e["kind"]) for e in graph["edges"]}
        for expected in [("ADR-0001", "FR-90", "cites"), ("spec:004-edit-formulas", "ADR-0001", "cites"),
                         ("spec:004-edit-formulas", "issue:4", "issue"), ("spec:004-edit-formulas", "pr:10", "pull-request"),
                         ("pr:10", "issue:4", "issue"), ("pr:10", "file:scripts/formulas.py", "file"),
                         ("pr:11", "ADR-0001", "cites"), ("US-04", "FR-90", "cites"), ("T-05", "US-04", "after"),
                         ("US-04", "issue:4", "issue"), ("pr:30", "issue:4", "issue"), ("FR-91", "FR-90", "cites"),
                         ("CR-001", "FR-91", "cites"), ("CR-001", "issue:5", "issue")]:
            self.assertIn(expected, edges)
        targets = {target for _, target, _ in edges}
        self.assertFalse({"FR-001", "FR-002", "ADR-0002", "ADR-0009"} & (targets | set(nodes)))
        self.assertTrue(all(source != target for source, target, _ in edges))
        files = {key for key in nodes if key.startswith("file:")}
        self.assertEqual(files, {"file:scripts/formulas.py"})  # no specs/, union, ADR files; docs PR #11 has none
        self.assertEqual(nodes["FR-90"]["horizons"], ["Next", "Now"])
        self.assertEqual(nodes["ADR-0001"]["horizons"], ["Now"])
        self.assertEqual(nodes["spec:004-edit-formulas"]["horizons"], ["Now"])
        self.assertEqual(nodes["pr:30"]["horizons"], ["Now"])
        self.assertEqual(nodes["NFR-90"]["horizons"], [])
        self.assertEqual(nodes["pr:10"]["url"], "https://github.com/acme/demo-core/pull/10")
        self.assertEqual((nodes["issue:4"]["label"], nodes["issue:4"]["title"]), ("#4", "US-04 Edit formulas (ADR-0001)"))
        self.assertEqual(nodes["FR-90"]["type"], "requirement")


    def test_item_ids_are_cited_only_by_the_plan(self) -> None:
        self.seed()
        self.write("docs/adr/ADR-0003-rules.md", "---\nstatus: accepted\n---\n# ADR-0003 Rules\n\nAesthetic rules E3 and US-04 of a product.\n")
        self.write("specs/009-orphan/spec.md", "# Feature Specification: Orphan\n\nT-05 and US-06 of another repository.\n")
        self.commit("feat: #9 orphan (#12)")
        graph = self.doc("--offline")["graph"]
        edges = {(e["source"], e["target"], e["kind"]) for e in graph["edges"]}
        self.assertFalse({e for e in edges if e[0] in ("ADR-0003", "spec:009-orphan") and e[2] == "cites"})
        self.assertIn(("spec:009-orphan", "issue:9", "issue"), edges)  # no roadmap item names #9
        self.assertIn(("pr:11", "ADR-0001", "cites"), edges)
        self.assertIn(("CR-001", "FR-90", "cites"), edges)


FIXTURE = REPO / "dashboard" / "src" / "test" / "dashboard.fixture.json"
FIXTURE_UPDATE = "DASHBOARD_FIXTURE_UPDATE=1 python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'"
# the plan after `docs: #5 plan (#13)`: every item state the application shows
PLANNED = f"""# Roadmap

## Stage
- Current: KM3
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: KM3b – tag v0.2.0
- Done when: every Now item is done

## Now
{TABLE}| E3 | Core v0.2.0 | FR-90 | – | in-progress | #3 | – |
| US-04 | Edit formulas (ADR-0001) | FR-90 | – | in-progress | #4 | – |
| T-05 | Accept ADR-0001 | – | US-04 | planned | #5 | – |
| T-10 | Document the formulas | – | – | ready | #10 | – |
| US-08 | Import formulas | FR-90 | – | done | #8 | – |
| T-09 | Clean up the old formulas | – | – | dropped | – | CR-001 |

## Next
{TABLE}| US-06 | Later formulas | FR-90 | US-04 | planned | #6 | – |
| US-07 | Export formulas | FR-90 | – | needs-clarification | – | which format? decide-at: KM3 |

## Later
{TABLE}"""


class FixtureTest(Base):
    """dashboard/src/test/dashboard.fixture.json is this scenario's document (the application's unit
    tests, e2e scenarios and visual baselines read it). Regenerate: DASHBOARD_FIXTURE_UPDATE=1 python3 -m
    unittest discover -s scripts/tests -p 'test_factory_dashboard.py'."""

    def commit(self, message: str) -> None:
        moment = "2026-12-06T12:11:28+01:00" if "bootstrap" in message else "2026-12-06T12:11:29+01:00"
        self.env = {**ENV, "GIT_AUTHOR_DATE": moment, "GIT_COMMITTER_DATE": moment,
                    "SOURCE_DATE_EPOCH": "1768467000"}  # generated.at 2026-01-15T08:50:00Z
        super().commit(message)

    def test_dashboard_fixture_is_built_from_the_synthetic_repository(self) -> None:
        self.seed()
        self.write("docs/roadmap.md", PLANNED)
        self.commit("docs: #5 plan (#13)")
        self.git("switch", "-q", "-c", "feat/4-edit-formulas")
        for name, text in (("spec.md", SPEC), ("plan.md", "# Plan\n"), ("tasks.md", "- [x] T001 a\n- [x] T002 b\n- [ ] T003 c\n")):
            self.write(f"specs/004-edit-more/{name}", text)
        self.commit("feat: #4 edit more")
        checks = {"success": [{"status": "COMPLETED", "conclusion": "SUCCESS"}],
                  "pending": [{"status": "IN_PROGRESS", "conclusion": ""}]}
        prs = [pr(30, "feat/4-edit-formulas", ["scripts/formulas.py", "specs/004-edit-more/plan.md",
                                               "specs/004-edit-more/spec.md", "specs/004-edit-more/tasks.md"],
                  comments=[{"body": REVIEW_COMMENT}]),
               {**pr(31, "feat/7-export", ["docs/requirements/requirements.md", "scripts/formulas.py"]),
                "statusCheckRollup": checks["success"]},
               {**pr(32, "docs/5-accept-adr", ["docs/requirements/requirements.md"], draft=True),
                "statusCheckRollup": checks["pending"]},
               pr(33, "fix/4-formula-rounding", ["scripts/rounding.py"])]
        result = self.run_dashboard(path=self.gh_stub(prs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(problems(json.loads(result.stdout), SCHEMA), [])
        if os.environ.get("DASHBOARD_FIXTURE_UPDATE") == "1":
            FIXTURE.write_text(result.stdout, encoding="utf-8")
            return
        committed = FIXTURE.read_text(encoding="utf-8")
        self.assertTrue(result.stdout == committed, f"{FIXTURE.relative_to(REPO)} is not this scenario's document; run {FIXTURE_UPDATE}")


class History(Base):
    """Paths of the history as written (spec 352 US1, US2, #203 E-3)."""

    def test_non_ascii_path_as_written(self) -> None:
        self.git("config", "core.quotepath", "true")
        self.write("docs/sources/Wymagania – ł.md", "x\n")
        self.commit("docs: #5 sources")
        with inside(self.root, os.environ["PATH"]):
            commits = factory_dashboard.history("HEAD")
        self.assertEqual((commits[0]["added"], commits[0]["paths"]), (["docs/sources/Wymagania – ł.md"],) * 2)

    def test_quoted_path_fails_closed(self) -> None:
        self.write('docs/a"b.md', "x\n")
        self.commit("docs: #5 quoted")
        with inside(self.root, os.environ["PATH"]), self.assertRaises(ValueError):
            factory_dashboard.history("HEAD")

    def test_the_command_reports_a_quoted_path_with_exit_2(self) -> None:  # spec 352 AC US2/1
        self.seed()
        self.write('docs/a"b.md', "x\n")
        self.commit("docs: #5 quoted")
        result = self.run_dashboard("--offline")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertRegex(result.stderr, r'^factory dashboard: git printed the quoted path "docs/a\\"b.md"')
        self.assertNotIn("Traceback", result.stderr)


class Errors(unittest.TestCase):
    def test_a_root_that_cannot_be_entered_exits_2(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "--json", "--root", "/nonexistent/dashboard"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot enter", result.stderr)


class LocalMode(Base):
    """`factory dashboard` (spec 235): the built application and a fresh dashboard.json."""

    def app(self) -> Path:
        app = Path(self._tmp.name) / "dist"
        (app / "assets").mkdir(parents=True)
        (app / "index.html").write_text("<!doctype html><title>Dashboard</title>", encoding="utf-8")
        (app / "assets" / "index-abc.js").write_text("console.log(1)", encoding="utf-8")
        return app

    def test_not_built_refuses_with_the_build_command(self) -> None:
        self.seed()
        result = self.run_serve("--app", str(Path(self._tmp.name) / "missing"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("npm --prefix dashboard ci && npm --prefix dashboard run build", result.stderr)

    def run_serve(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "--offline", *extra],
                              cwd=self.root, env=ENV, capture_output=True, text=True, timeout=30)

    def test_outside_a_repository_exits_2(self) -> None:
        result = self.run_serve("--app", str(self.app()))
        self.assertEqual(result.returncode, 2)
        self.assertIn("factory dashboard:", result.stderr)

    def test_serves_the_application_and_a_fresh_document(self) -> None:
        import threading
        import urllib.error
        import urllib.request
        self.seed()
        app = self.app()
        started: list = []
        ready = threading.Event()

        def on_ready(server) -> None:
            started.append(server)
            ready.set()

        old = os.getcwd()
        os.chdir(self.root)
        thread = threading.Thread(target=factory_dashboard.serve, args=(app, 0, True, on_ready), daemon=True)
        try:
            thread.start()
            self.assertTrue(ready.wait(20))
            base = f"http://127.0.0.1:{started[0].server_address[1]}"
            self.assertEqual(started[0].server_address[0], "127.0.0.1")
            with urllib.request.urlopen(f"{base}/") as response:
                self.assertIn("<title>Dashboard</title>", response.read().decode())
                self.assertEqual(response.headers["Cache-Control"], "no-cache")
            with urllib.request.urlopen(f"{base}/dashboard.json") as response:
                first = json.loads(response.read())
            self.assertEqual(problems(first, SCHEMA), [])
            self.assertEqual(first["generated"]["mode"], "local")
            self.write("README.md", "changed\n")
            self.commit("docs: #5 more (#14)")
            with urllib.request.urlopen(f"{base}/dashboard.json") as response:
                second = json.loads(response.read())
            self.assertNotEqual(first["generated"]["head"], second["generated"]["head"])  # rebuilt per request
            with self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(f"{base}/../../etc/passwd")
            self.assertEqual(caught.exception.code, 404)
            # another host name (DNS rebinding) is refused
            request = urllib.request.Request(f"{base}/dashboard.json", headers={"Host": "attacker.example:80"})
            with self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(request)
            self.assertEqual(caught.exception.code, 403)
            with urllib.request.urlopen(f"http://localhost:{started[0].server_address[1]}/dashboard.json") as response:
                self.assertEqual(response.status, 200)
            # a failing build answers 500 with a fixed reason and keeps serving
            original = factory_dashboard.build
            factory_dashboard.build = lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("broken – en dash\nnewline"))
            try:
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    urllib.request.urlopen(f"{base}/dashboard.json")
                self.assertEqual((caught.exception.code, caught.exception.reason), (500, "dashboard.json could not be built"))
            finally:
                factory_dashboard.build = original
            with urllib.request.urlopen(f"{base}/dashboard.json") as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers.get_all("Cache-Control"), ["no-store"])
        finally:
            if started:
                started[0].shutdown()
            thread.join(10)
            os.chdir(old)


class Core(unittest.TestCase):
    def test_core_itself_fits_the_schema(self) -> None:
        """SC-002: the contract holds core's real documents (offline, so CI needs no token)."""
        result = subprocess.run([sys.executable, str(SCRIPT), "--json", "--offline", "--root", str(REPO)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(problems(json.loads(result.stdout), SCHEMA), [])


if __name__ == "__main__":
    unittest.main()
