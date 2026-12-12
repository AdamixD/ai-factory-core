"""Dashboard contract `dashboard.json` (spec 200 US1–US5, SC-001, SC-002; FR-33, FR-34, ADR-0062).

Builds the document in temporary repositories with a `gh` stub and validates it against
dashboard/dashboard.schema.json with the small JSON Schema subset below (standard library only).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "factory_dashboard.py"
# Fixed rates for the cost rules (spec 524): a routine update of scripts/model_prices.json changes no test.
TEST_PRICES = REPO / "scripts" / "tests" / "fixtures" / "model_prices.json"
STATUS = REPO / "scripts" / "factory_status.py"
SCHEMA = json.loads((REPO / "dashboard" / "dashboard.schema.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "ci"))
import factory_dashboard  # noqa: E402

# A scratch home: the state's setup step `vscode` reads the VS Code user settings under the home, so the fixture
# must not depend on the machine that builds it (core spec 466).
HOME = Path(tempfile.mkdtemp(prefix="factory-dashboard-home-"))
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
ENV = {**{key: value for key, value in os.environ.items() if key not in ("XDG_CONFIG_HOME", "APPDATA")},
       "HOME": str(HOME), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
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

TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None), "number": (int, float)}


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
        props, extra, names = schema.get("properties", {}), schema.get("additionalProperties"), schema.get("propertyNames")
        for key, item in value.items():
            if names is not None:
                out += problems(key, names, f"{path}.{key} (name)", root)
            if key in props:
                out += problems(item, props[key], f"{path}.{key}", root)
            elif extra is False:
                out.append(f"{path}: unexpected {key}")
            elif isinstance(extra, dict):
                out += problems(item, extra, f"{path}.{key}", root)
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

    def gh_stub(self, prs: list | None = None, fail: bool = False, untyped: bool = False, delivery: dict | None = None,
                issues: list | None = None, all_files: dict | None = None, files_fail: bool = False,
                parentless: bool = False) -> str:
        """`gh` answering from data; `delivery` adds the delivery's answers (spec 237): `graphql` (pages),
        `all_issues`, `runs` (by status) and `runs_fail`. `--limit` cuts the lists; `all_files` maps a pull request
        number to its whole file list for `gh api --paginate …/pulls/N/files`, which `files_fail` fails (spec 601);
        `parentless` is a `gh` that does not know the field `parent` (spec 620)."""
        data = {"fail": fail, "untyped": untyped, "parentless": parentless, "prs": prs or [], **(delivery or {}),
                "all_files": {str(k): v for k, v in (all_files or {}).items()}, "files_fail": files_fail,
                "repo": {"nameWithOwner": "acme/demo-core", "url": "https://github.com/acme/demo-core", "visibility": "PUBLIC"},
                "issues": issues if issues is not None else [
                    {"number": 20, "title": "Deferred review findings of #10", "url": "u20", "issueType": {"name": "Task"},
                     "body": "| ID | Severity | Axis | Location | Finding |\n|---|---|---|---|---|\n| F1 | P3 | ui | a | b |\n"},
                    {"number": 21, "title": "Crash", "url": "u21", "issueType": {"name": "Bug"}}]}
        (self.bin / "data.json").write_text(json.dumps(data), encoding="utf-8")
        stub = self.bin / "gh"
        stub.write_text(
            f"#!{sys.executable}\n"
            "import json, sys\n"
            f"data = json.load(open({str(self.bin / 'data.json')!r}))\n"
            f"open({str(self.bin / 'calls.log')!r}, 'a').write(' '.join(sys.argv[1:3])"
            " + (' (setup issue types)' if any('issueTypes' in a for a in sys.argv) else '') + '\\n')\n"
            "if data['fail']:\n"
            "    print('gh: authentication required', file=sys.stderr); sys.exit(4)\n"
            "args = sys.argv[1:]\n"
            "limit = int(args[args.index('--limit') + 1]) if '--limit' in args else None\n"
            "if args[:2] == ['repo', 'view']: print(json.dumps(data['repo']))\n"
            "elif args[:2] == ['pr', 'list'] and '--head' in args: print('[]')\n"
            "elif args[:2] == ['pr', 'list']:\n"
            "    fields = args[args.index('--json') + 1].split(',') if '--json' in args else ['number']\n"
            "    prs = data['prs'][:limit]\n"
            "    print(json.dumps(prs if 'files' in fields else [{k: p.get(k) for k in fields} for p in prs]))\n"
            "elif args[:2] == ['issue', 'list'] and data['untyped'] and 'issueType' in ','.join(args):\n"
            "    print('unknown field issueType', file=sys.stderr); sys.exit(1)\n"
            "elif args[:2] == ['issue', 'list'] and data['parentless'] and 'parent' in ','.join(args):\n"
            "    print('unknown field parent', file=sys.stderr); sys.exit(1)\n"
            "elif args[:2] == ['issue', 'list']:\n"
            "    issues = data.get('all_issues', data['issues']) if 'all' in args else data['issues']\n"
            "    fields = args[args.index('--json') + 1].split(',')\n"
            "    print(json.dumps([{k: v for k, v in i.items() if k in fields} for i in issues[:limit]]))\n"
            "elif args[:2] == ['api', '--paginate'] and args[2].endswith('/files'):\n"
            f"    open({str(self.bin / 'files.log')!r}, 'a').write(args[2] + '\\n')\n"
            "    if data['files_fail']: print('HTTP 502: Bad Gateway', file=sys.stderr); sys.exit(1)\n"
            "    print('\\n'.join(data['all_files'].get(args[2].split('/')[-2], [])))\n"
            "elif args[:2] == ['api', 'graphql']:\n"
            "    cursor = next((a.split('=', 1)[1] for a in args if a.startswith('cursor=')), '0')\n"
            "    pages = data.get('graphql') or [{'data': {'repository': {'pullRequests': {'nodes': [], 'pageInfo': {'hasNextPage': False, 'endCursor': None}}}}}]\n"
            "    print(json.dumps(pages[int(cursor)]))\n"
            "elif args[:2] == ['run', 'list']:\n"
            "    if data.get('runs_fail'): print('HTTP 403: Resource not accessible by integration', file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps(data.get('runs', {}).get(args[args.index('--status') + 1], [])))\n"
            "elif args[:2] == ['run', 'download']:\n"
            "    if 'report' not in data: print('no valid artifacts found to download', file=sys.stderr); sys.exit(1)\n"
            "    open(args[args.index('--dir') + 1] + '/tracker-sync-report.json', 'w').write(json.dumps(data['report']))\n"
            "elif args[:2] == ['issue', 'view']: print(json.dumps({'number': 1, 'issueType': None, 'parent': None}))\n"
            "elif args[:1] in (['api'], ['variable'], ['secret']):  # the consistency check (core ADR-0076) and the\n"
            "    # setup list's settings (spec 513): unknown, so the scenario has no gate and the baselines stay\n"
            "    print('HTTP 404: Not Found', file=sys.stderr); sys.exit(1)\n"
            "else: print('[]')\n", encoding="utf-8")
        stub.chmod(0o755)
        return f"{self.bin}{os.pathsep}{os.environ['PATH']}"

    def run_dashboard(self, *extra: str, path: str | None = None) -> subprocess.CompletedProcess[str]:
        env = {**self.env, "PATH": path if path is not None else os.environ["PATH"]}
        return subprocess.run([sys.executable, str(SCRIPT), "--json", "--root", str(self.root), "--prices", str(TEST_PRICES), *extra],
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
        self.assertEqual(doc["schema"], 2)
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
                         {"FR-90": "accepted", "FR-91": "deprecated", "NFR-90": "proposed"})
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
        self.assertEqual(doc["release"]["since_total"], 3)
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
        self.assertEqual(doc["release"]["since_total"], 3)

    def test_release_caps_keep_the_true_total(self) -> None:  # spec 575 US2
        self.assertEqual((factory_dashboard.SINCE_LIMIT, factory_dashboard.SINCE_LIMIT_UNTAGGED), (1000, 100))
        self.seed()  # v0.1.0, then #10, #11 and a direct commit
        with patched(SINCE_LIMIT=2, SINCE_LIMIT_UNTAGGED=1), inside(self.root, os.environ["PATH"]):
            _, release, _ = factory_dashboard.read_history()
        self.assertEqual(release["latest"]["tag"], "v0.1.0")
        self.assertEqual([c["pull_request"] for c in release["since"]], [None, 11])  # the newest first
        self.assertEqual(release["since_total"], 3)
        with patched(SINCE_LIMIT=3), inside(self.root, os.environ["PATH"]):
            _, release, _ = factory_dashboard.read_history()
        self.assertEqual((len(release["since"]), release["since_total"]), (3, 3))  # at the cap: nothing cut

    def test_without_a_tag_the_newest_up_to_the_untagged_cap(self) -> None:  # spec 575 US2
        self.write(".factory/factory.yaml", PROFILE)
        for n in range(3):
            self.commit(f"feat: #{n + 1} step (#{n + 10})")
        with patched(SINCE_LIMIT=1, SINCE_LIMIT_UNTAGGED=2), inside(self.root, os.environ["PATH"]):
            _, release, _ = factory_dashboard.read_history()
        self.assertIsNone(release["latest"])
        self.assertEqual([c["pull_request"] for c in release["since"]], [12, 11])
        self.assertEqual(release["since_total"], 3)

    def test_an_unborn_branch_has_no_change(self) -> None:  # spec 575 edge case
        self.write(".factory/factory.yaml", PROFILE)  # nothing committed: develop does not resolve
        with inside(self.root, os.environ["PATH"]):
            merged, release, _ = factory_dashboard.read_history()
        self.assertEqual((merged, release), ([], {"latest": None, "since": [], "since_total": 0, "tags": []}))

    def test_each_merge_names_the_first_release_that_contains_it(self) -> None:  # spec 687 FR-007, research R1
        self.seed()  # v0.1.0 on #2, then #10, #11 and a direct commit
        doc = self.doc("--offline")
        self.assertEqual([t["tag"] for t in doc["release"]["tags"]], ["v0.1.0"])
        self.assertRegex(doc["release"]["tags"][0]["date"], r"Z$")
        released = {m["pull_request"]: m["released_in"] for m in doc["merged"]}
        self.assertEqual(released, {2: "v0.1.0", 10: None, 11: None})

    def test_release_is_containment_not_a_date(self) -> None:  # spec 687 research R1: the v0.3.x line
        self.seed()
        self.git("switch", "-q", "-c", "line", "v0.1.0")  # a fix line beside develop, tagged after #10 and #11
        self.commit("fix: #7 hot fix (#12)")
        self.git("tag", "-a", "v0.1.1", "-m", "v0.1.1")
        self.git("switch", "-q", "develop")
        self.commit("feat: #8 more (#13)")
        self.git("tag", "-a", "v0.2.0", "-m", "v0.2.0")
        self.commit("feat: #9 after (#14)")
        with inside(self.root, os.environ["PATH"]):
            merged, release, _ = factory_dashboard.read_history()
        self.assertEqual([t["tag"] for t in release["tags"]], ["v0.1.0", "v0.1.1", "v0.2.0"])
        released = {m["pull_request"]: m["released_in"] for m in merged}
        self.assertEqual(released, {2: "v0.1.0", 10: "v0.2.0", 11: "v0.2.0", 13: "v0.2.0", 14: None})

    def test_no_tag_no_release(self) -> None:  # spec 687 data-model.md: `[]` without tags
        self.write(".factory/factory.yaml", PROFILE)
        self.commit("feat: #1 step (#10)")
        with inside(self.root, os.environ["PATH"]):
            merged, release, _ = factory_dashboard.read_history()
        self.assertEqual((release["tags"], [m["released_in"] for m in merged]), ([], [None]))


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
        self.assertEqual(github["deferred"][0]["findings"], {"P0": 0, "P1": 0, "P2": 0, "P3": 1})  # spec 643
        self.assertEqual([b["number"] for b in github["bugs"]], [21])
        self.assertNotIn("findings", github["bugs"][0])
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

    def files_read(self) -> bool:
        """Whether the stub was asked for a pull request's whole file list since the last build_with."""
        return (self.bin / "files.log").exists()

    def build_with(self, limits: dict, **stub: object) -> dict:
        (self.bin / "files.log").unlink(missing_ok=True)
        with patched(**limits), inside(self.root, self.gh_stub(**stub)):
            return factory_dashboard.build()

    def test_lists_at_their_limit_are_not_cut(self) -> None:
        """A list that only fills its limit raises no notice (spec 601, US1)."""
        self.seed()
        issues = [{"number": n, "title": f"Issue {n}", "url": f"u{n}", "issueType": {"name": "Bug"}} for n in (40, 41)]
        doc = self.build_with({"PR_LIMIT": 2, "ISSUE_LIMIT": 2, "FILES_LIMIT": 3, "SINCE_LIMIT": 1},
                              prs=[{**pr(30, "feat/4-x", ["a.py", "b.py", "c.py"]), "changedFiles": 3},
                                   pr(31, "feat/5-y", ["d.py"])], issues=issues)
        github = doc["github"]
        self.assertEqual(github["cut"], {"files": [], "issues": False, "pull_requests": False})
        self.assertFalse(github["truncated"])
        self.assertEqual(([p["number"] for p in github["pull_requests"]], [b["number"] for b in github["bugs"]]),
                         ([30, 31], [40, 41]))
        self.assertFalse(self.files_read())
        self.assertEqual(len(doc["release"]["since"]), 1)

    def test_lists_past_their_limit_are_cut(self) -> None:
        """One record past the limit marks the list as cut and is not shown (spec 601, US3)."""
        self.seed()
        issues = [{"number": n, "title": f"Issue {n}", "url": f"u{n}", "issueType": {"name": "Bug"}} for n in (40, 41, 42)]
        github = self.build_with({"PR_LIMIT": 2, "ISSUE_LIMIT": 2},
                                 prs=[pr(32, "feat/6-z", ["e.py"]), pr(30, "feat/4-x", ["a.py"]), pr(31, "feat/5-y", ["b.py"])],
                                 issues=issues)["github"]
        self.assertEqual(github["cut"], {"files": [], "issues": True, "pull_requests": True})
        self.assertTrue(github["truncated"])
        self.assertEqual(([p["number"] for p in github["pull_requests"]], [b["number"] for b in github["bugs"]]),
                         ([30, 32], [40, 41]))

    def test_large_pull_request_gets_all_its_files(self) -> None:
        """gh lists the first files only; the rest are read so collisions see them all (spec 601, US2)."""
        self.seed()
        every = ["a.py", "b.py", "c.py", "d.py", "specs/007-big/spec.md"]
        doc = self.build_with({"FILES_LIMIT": 3},
                              prs=[{**pr(30, "feat/4-x", every[:3]), "changedFiles": 5}, pr(31, "feat/5-y", ["d.py"])],
                              all_files={30: every})
        big = next(p for p in doc["github"]["pull_requests"] if p["number"] == 30)
        self.assertEqual((big["files"], big["specs"]), (every, ["007-big"]))
        self.assertEqual(doc["github"]["cut"]["files"], [])
        self.assertFalse(doc["github"]["truncated"])
        self.assertIn("d.py", next(c for c in doc["collisions"] if c["pull_requests"] == [30, 31])["files"])
        # with no count from gh, a full first list is read in full as well
        github = self.build_with({"FILES_LIMIT": 3}, prs=[pr(30, "feat/4-x", every[:3])], all_files={30: every})["github"]
        self.assertEqual((github["pull_requests"][0]["files"], github["cut"]["files"]), (every, []))
        self.assertTrue(self.files_read())

    def test_unread_files_name_their_pull_request(self) -> None:
        """When the full read fails, the pull request is named and the document still validates (spec 601)."""
        self.seed()
        github = self.doc(path=self.gh_stub([{**pr(30, "feat/4-x", ["a.py"]), "changedFiles": 5}, pr(31, "feat/5-y", ["b.py"])],
                                            files_fail=True))["github"]
        self.assertEqual(github["cut"], {"files": [30], "issues": False, "pull_requests": False})
        self.assertTrue(github["truncated"])
        self.assertEqual(github["pull_requests"][0]["files"], ["a.py"])
        # a count gh still exceeds after the full read (GitHub lists at most 3,000 files) names it too
        github = self.build_with({}, prs=[{**pr(30, "feat/4-x", ["a.py"]), "changedFiles": 3}],
                                 all_files={30: ["a.py", "b.py"]})["github"]
        self.assertEqual(github["cut"]["files"], [30])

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


# --- delivery (spec 237, ADR-0097) ---------------------------------------------------------

DELIVERY_EPOCH = "1796904000"  # generated.at 2026-12-10T12:00:00Z
DELIVERY_REVIEW = """# Review record: 004-edit-formulas

## Round 1 – 2026-11-30 – `abc1234`

Axes: spec, standards

Reviewers: subagent, model

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | x.py:1 | FR-90 | Missing case. | fixed in def5678 |
| R1-2 | P3 | standards | x.py:2 | – | Name. | open |

Verdict: blocked

## Round 2 – 2026-12-01 – `def5678`

Axes: spec, standards

Reviewers: subagent, model

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | x.py:2 | – | Name. | carried: R1-2 |

Verdict: pass with remarks
"""


def review_record(*rounds: tuple[str, str, str]) -> str:
    """A review record of rounds (sha, verdict, extra lines such as `Kind:`, `Scope:`, `Escalated:`)."""
    out = ["# Review record: 004-edit-formulas", ""]
    for number, (sha, verdict, extra) in enumerate(rounds, start=1):
        out += [f"## Round {number} – 2026-11-30 – `{sha}`", "", *([extra, ""] if extra else []),
                "Axes: spec, standards", "", "Reviewers: subagent, model", "", f"Verdict: {verdict}", ""]
    return "\n".join(out)


CI_ROUND = "Kind: technical – ci: CI `Roadmap` fails on FR-34\n\nScope: narrow"
# PR #553's shape (bug #564): review rounds 1–3, a technical round, then review round 4 (escalated)
TECHNICAL_REVIEW = review_record(("a000001", "blocked", ""), ("a000002", "blocked", ""), ("a000003", "pass", ""),
                                 ("a000004", "blocked", CI_ROUND),
                                 ("a000005", "pass", "Escalated: 1. Zgoda\n\nScope: narrow"))
# the last round is technical after two review rounds; one more technical round before it
TECHNICAL_LAST = review_record(("b000001", "blocked", ""), ("b000002", "pass", ""), ("b000003", "pass", CI_ROUND),
                               ("b000004", "pass", "Kind: technical – base merge: develop conflicted"))
STEP_TIMES = {"specify": ("2026-11-29T09:00:00Z", "claude-code"), "clarify": (None, None),
              "plan": ("2026-11-29T10:00:00Z", "commits"), "tasks": ("2026-11-29T11:00:00Z", "commits"),
              "analyze": (None, None), "implement": ("2026-11-29T12:00:00Z", "commits")}


def tokens(i: int, o: int, r: int, w: int, five: int | None = None, hour: int | None = None, requests: int = 1) -> dict:
    usage = {"input_tokens": i, "output_tokens": o, "cache_read_tokens": r, "cache_write_tokens": w, "requests": requests}
    if five is not None or hour is not None:
        usage.update(cache_write_5m_tokens=five, cache_write_1h_tokens=hour)
    return usage


def measured(models: object, tool: str = "claude-code", status: str = "measured") -> dict:
    return {"tool": tool, "status": status, "attributed": {"models": models}}


def blank(usage: dict, value: object = 0) -> dict:
    return {key: value for key in usage}


def usage_record(models: dict | None = None, **change: object) -> str:
    """A synthetic execution record (spec 238 data-model.md; the usage blocks of spec 524 with the cache-write split).
    Its Claude Code tool used Claude Opus 5.5 with 10 input, 20 output, 30 cache-read and 40 1-hour cache-write
    tokens: 40 + 400 + 6 + 320 micro-dollars."""
    usage = {"input_tokens": 10, "output_tokens": 20, "cache_read_tokens": 30, "cache_write_tokens": 40, "requests": 5,
             "cache_write_5m_tokens": 0, "cache_write_1h_tokens": 40}
    if models is None:
        models = {"claude-opus-5-5": {"main": usage, "subagent": blank(usage)}}
    else:  # the attributed `all` totals of the given models
        usage = {key: sum(slot[part][key] or 0 for slot in models.values() for part in ("main", "subagent"))
                 for key in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "requests")}
    record = {
        "schema": "af-execution-record", "version": 1, "feature": "004-edit-formulas", "branch": "feat/4-edit-formulas",
        "base": "origin/develop", "head": "a" * 40, "measured_at": "2026-11-30T09:00:00Z", "away_minutes": 15,
        "summary_version": 1,
        "tools": [{"tool": "claude-code", "status": "measured", "steps": None,
                   "attributed": {"sessions": 1, "models": models, "totals": {"all": usage},
                                  "active_seconds": 600, "waiting_seconds": 60},
                   "unattributed": {"sessions": 1, "models": {}, "totals": {}, "active_seconds": 120, "waiting_seconds": 0}},
                  {"tool": "copilot", "status": "unavailable", "steps": None, "attributed": None, "unattributed": None}],
        "steps": [{"step": step, "at": at, "source": src} for step, (at, src) in STEP_TIMES.items()],
        "gaps": [],
    }
    record.update(change)
    return json.dumps(record, indent=2) + "\n"


def node(number: int, created: str, branch: str, first: str | None, size: tuple[int, int, int] = (1, 1, 1)) -> dict:
    return {"number": number, "createdAt": created, "mergedAt": None, "headRefName": branch, "additions": size[0],
            "deletions": size[1], "changedFiles": size[2],
            "commits": {"nodes": [{"commit": {"authoredDate": first}}] if first else []}}


def pages(*groups: list[dict]) -> list[dict]:
    return [{"data": {"repository": {"pullRequests": {"nodes": nodes, "pageInfo": {
        "hasNextPage": index + 1 < len(groups), "endCursor": str(index + 1) if index + 1 < len(groups) else None}}}}}
            for index, nodes in enumerate(groups)]


GITHUB_DELIVERY = {
    "graphql": pages([node(30, "2026-12-09T09:00:00Z", "feat/4-edit-more", "2026-12-08T09:00:00Z", (5, 1, 2)),
                      node(12, "2026-12-04T12:00:00Z", "fix/21-crash", "2026-12-04T11:00:00Z")],
                     [node(11, "2026-12-02T08:00:00Z", "docs/5-accept-adr", None),
                      node(10, "2026-11-30T10:00:00Z", "feat/4-edit-formulas", "2026-11-29T09:00:00Z")]),
    "all_issues": [{"number": 4, "createdAt": "2026-11-20T00:00:00Z", "issueType": {"name": "User Story"}},
                   {"number": 5, "createdAt": "2026-11-21T00:00:00Z", "issueType": {"name": "Task"}},
                   {"number": 21, "createdAt": "2026-12-04T00:00:00Z", "issueType": {"name": "Bug"}},
                   {"number": 22, "createdAt": "2026-12-09T00:00:00Z", "issueType": {"name": "Bug"}},
                   {"number": 23, "createdAt": "2026-10-01T00:00:00Z", "issueType": {"name": "Bug"}}],
    "runs": {"failure": [{"headBranch": "feat/4-edit-formulas", "event": "pull_request", "createdAt": "2026-11-30T12:00:00Z"},
                         {"headBranch": "feat/4-edit-formulas", "event": "push", "createdAt": "2026-11-30T12:00:00Z"},
                         {"headBranch": "feat/4-edit-formulas", "event": "pull_request", "createdAt": "2026-12-01T11:00:00Z"},
                         {"headBranch": "feat/4-edit-more", "event": "pull_request", "createdAt": "2026-12-09T13:00:00Z"}],
             "timed_out": [{"headBranch": "fix/21-crash", "event": "pull_request", "createdAt": "2026-12-04T13:00:00Z"}]},
}


class LeanSeed(Base):
    """seed() whose lean pull request #11 has its review and usage lines in its squash body (the merge
    train writes the description there)."""

    def seed(self) -> None:
        super().seed()
        self.git("reset", "-q", "--soft", "HEAD~2")
        self.git("reset", "-q")
        self.git("add", "docs/tech.md")
        self.commit("docs: #5 accept ADR-0001 (#11)\n\nReview: round 2 at def5678, verdict pass\n"
                    "Usage: claude-code m1 1000 tokens, 10 requests, active 1h05m, waiting 0h10m, unattributed 0h00m")
        self.write("README.md", "direct\n")
        self.commit("direct commit without a pull request")


class Delivery(LeanSeed):
    """The `delivery` part of the document: fact records and windows (spec 237 US1–US3, SC-001)."""

    DATES = {"bootstrap": "2026-10-01T10:00:00Z", "#10": "2026-12-01T10:00:00Z", "#11": "2026-12-02T10:00:00Z",
             "#12": "2026-12-05T12:00:00Z", "direct": "2026-12-06T10:00:00Z"}

    def commit(self, message: str) -> None:
        moment = next((d for key, d in self.DATES.items() if key in message), "2026-12-06T10:00:00Z")
        self.env = {**ENV, "GIT_AUTHOR_DATE": moment, "GIT_COMMITTER_DATE": moment, "SOURCE_DATE_EPOCH": DELIVERY_EPOCH}
        super().commit(message)

    def scenario(self) -> None:
        """seed() with a record and a carried finding, a lean pull request, a release and a fix of Bug #21."""
        self.seed()
        self.write("specs/004-edit-formulas/usage.json", usage_record())
        self.write("specs/004-edit-formulas/review.md", DELIVERY_REVIEW)
        self.commit("chore: #4 records without a pull request")
        self.git("tag", "-a", "v0.2.0", "-m", "v0.2.0", "HEAD~2")  # on #11
        self.write("scripts/crash.py", "fixed = True\n")
        self.commit("fix: #21 crash (#12)\n\nReview: round 1 at abc1234, verdict pass\nUsage: unknown (claude-code none)")

    def delivery(self, *extra: str, prs: list | None = None, **data: object) -> dict:
        path = None if "--offline" in extra else self.gh_stub(prs, delivery={**GITHUB_DELIVERY, **data})
        return self.doc(*extra, path=path)["delivery"]

    def open_pr(self) -> dict:
        return {**pr(30, "feat/4-edit-more", ["specs/004-edit-more/spec.md", "x.py"], comments=[{"body": REVIEW_COMMENT}]),
                "body": "Usage: claude-code m2 5 tokens, unknown requests, active unknown, waiting 0h01m, unattributed 0h00m"}

    def test_fact_of_a_full_path_pull_request_with_its_record(self) -> None:
        self.scenario()
        facts = {f["number"]: f for f in self.delivery(prs=[self.open_pr()])["pull_requests"]}
        fact = facts[10]
        self.assertEqual((fact["state"], fact["path"], fact["spec"], fact["item"], fact["type"]),
                         ("merged", "full", "004-edit-formulas", "US-04", "feat"))
        self.assertEqual(fact["times"], {"issue_opened": "2026-11-20T00:00:00Z", "first_commit": "2026-11-29T09:00:00Z",
                                         "opened": "2026-11-30T10:00:00Z", "merged": "2026-12-01T10:00:00Z"})
        self.assertEqual(fact["failed_runs"], 1)  # the push run and the run after the merge do not count
        self.assertEqual(fact["tasks"], {"done": 1, "total": 2})
        self.assertEqual(fact["size"]["files"], 7)
        review = fact["review"]
        self.assertEqual((review["source"], review["first_pass"], review["last"]), ("record", False, {"round": 2, "verdict": "pass with remarks"}))
        self.assertEqual(review["findings"], {"P0": 0, "P1": 1, "P2": 0, "P3": 1})  # the carried row is not counted twice
        usage = fact["usage"]
        self.assertEqual((usage["source"], usage["head"], usage["measured_at"]), ("record", "aaaaaaa", "2026-11-30T09:00:00Z"))
        self.assertEqual([(s["step"], s["seconds"], s["source"]) for s in usage["steps"]],
                         [("specify", 3600, "claude-code"), ("clarify", None, None), ("plan", 3600, "commits"),
                          ("tasks", 3600, "commits"), ("analyze", None, None), ("implement", 165600, "commits")])
        exact = {"as_of": "2026-12-01", "high": 0.000766, "low": 0.000766, "reason": None}
        self.assertEqual(usage["tools"][0], {"active_seconds": 600, "cache_read_tokens": 30, "cache_write_tokens": 40,
                                             "cost": exact, "input_tokens": 10, "models": ["claude-opus-5-5"],
                                             "output_tokens": 20, "requests": 5, "status": "measured",
                                             "tokens": 100, "tool": "claude-code", "unattributed_seconds": 120, "waiting_seconds": 60})
        self.assertEqual(usage["tools"][1], {"active_seconds": None, "cache_read_tokens": None, "cache_write_tokens": None,
                                             "cost": {"as_of": None, "high": None, "low": None, "reason": "not measured"},
                                             "input_tokens": None, "models": [], "output_tokens": None, "requests": None,
                                             "status": "unavailable", "tokens": None, "tool": "copilot",
                                             "unattributed_seconds": None, "waiting_seconds": None})
        self.assertEqual(usage["cost"], exact)  # copilot was not measured, so it does not count

    def test_technical_rounds_are_not_review_rounds(self) -> None:  # bug #564, spec 564 US1/US2, ADR-0071
        self.scenario()
        self.write("specs/004-edit-formulas/review.md", TECHNICAL_REVIEW)
        found = self.delivery("--offline")
        review = next(f for f in found["pull_requests"] if f["number"] == 10)["review"]
        self.assertEqual((review["source"], review["last"], review["first_pass"]),
                         ("record", {"round": 4, "verdict": "pass"}, False))  # #553 counted 5
        self.assertEqual([(r["number"], r["verdict"]) for r in review["rounds"]],
                         [(1, "blocked"), (2, "blocked"), (3, "pass"), (4, "blocked"), (5, "pass")])  # the card keeps headings
        quarter = next(w for w in found["windows"] if w["id"] == "90")
        self.assertEqual(quarter["review"]["rounds"], {"n": 3, "total": 7})  # #10 4, lean #11 2, #12 1
        self.write("specs/004-edit-formulas/review.md", TECHNICAL_LAST)
        review = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["review"]
        self.assertEqual((review["last"], len(review["rounds"])), ({"round": 2, "verdict": "pass"}, 4))

    def test_rounds_carry_their_kind_scope_and_escalation(self) -> None:  # spec 565 FR-001, FR-002, US1, US2
        self.scenario()
        self.write("specs/004-edit-formulas/review.md", TECHNICAL_REVIEW)
        rounds = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["review"]["rounds"]
        self.assertEqual([(r["number"], r["review"], r["kind"]) for r in rounds],
                         [(1, 1, None), (2, 2, None), (3, 3, None), (4, None, "ci"), (5, 4, None)])
        self.assertEqual([(r["reason"], r["scope"], r["escalated"]) for r in rounds[3:]],
                         [("CI `Roadmap` fails on FR-34", "narrow", None), (None, "narrow", "1. Zgoda")])
        self.assertEqual([(r["reason"], r["scope"], r["escalated"]) for r in rounds[:3]], [(None, None, None)] * 3)
        self.write("specs/004-edit-formulas/review.md", TECHNICAL_LAST)
        rounds = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["review"]["rounds"]
        self.assertEqual([(r["review"], r["kind"], r["reason"]) for r in rounds],
                         [(1, None, None), (2, None, None), (None, "ci", "CI `Roadmap` fails on FR-34"),
                          (None, "base merge", "develop conflicted")])

    def test_lean_and_unknown_usage_lines(self) -> None:
        self.scenario()
        facts = {f["number"]: f for f in self.delivery()["pull_requests"]}
        lean = facts[11]
        self.assertEqual((lean["path"], lean["review"]["source"], lean["review"]["first_pass"], lean["review"]["findings"]),
                         ("lean", "line", False, None))
        line_cost = {"as_of": None, "high": None, "low": None, "reason": "the `Usage:` line has no per-model tokens"}
        self.assertEqual(lean["usage"], {"cost": line_cost, "head": None, "measured_at": None, "reason": None, "source": "line",
                                         "steps": None,
                                         "tools": [{"active_seconds": 3900, "cache_read_tokens": None, "cache_write_tokens": None,
                                                    "cost": line_cost, "input_tokens": None, "models": ["m1"],
                                                    "output_tokens": None, "requests": 10, "status": "measured",
                                                    "tokens": 1000, "tool": "claude-code", "unattributed_seconds": 0,
                                                    "waiting_seconds": 600}]})
        self.assertEqual((lean["times"]["first_commit"], lean["failed_runs"]), (None, 0))
        fix = facts[12]
        self.assertEqual((fix["usage"]["source"], fix["usage"]["reason"]), (None, "Usage: unknown (claude-code none)"))
        self.assertEqual(fix["usage"]["cost"]["reason"], "Usage: unknown (claude-code none)")
        self.assertEqual((fix["review"]["first_pass"], fix["failed_runs"]), (True, 1))  # timed_out counts
        bootstrap = facts[2]
        self.assertEqual((bootstrap["path"], bootstrap["review"]["source"], bootstrap["usage"]["reason"], bootstrap["failed_runs"]),
                         (None, None, "no execution record and no Usage: line", None))  # GitHub does not know it

    def test_an_invalid_record_is_no_data(self) -> None:
        self.scenario()
        for change, reason in (({"version": 3}, "the record is invalid: schema 'af-execution-record' version 3"),
                               ({"head": "abc"}, "the record is invalid: head is not a full SHA")):
            self.write("specs/004-edit-formulas/usage.json", usage_record(**change))
            usage = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["usage"]
            self.assertEqual((usage["source"], usage["steps"], usage["tools"]), (None, None, []))
            self.assertTrue(usage["reason"].startswith(reason), usage["reason"])
        self.write("specs/004-edit-formulas/usage.json", "{not json")
        usage = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["usage"]
        self.assertEqual(usage["reason"], "the record is not JSON")

    def test_a_version_2_record_ends_implement_at_review(self) -> None:  # spec 525 US3/4, SC-004
        self.scenario()
        steps = [{"step": step, "at": at, "source": src} for step, (at, src) in STEP_TIMES.items()]
        steps.append({"step": "review", "at": "2026-11-30T08:00:00Z", "source": "review.md"})
        self.write("specs/004-edit-formulas/usage.json", usage_record(version=2, steps=steps))
        usage = next(f for f in self.delivery("--offline")["pull_requests"] if f["number"] == 10)["usage"]
        self.assertEqual([(s["step"], s["seconds"], s["source"]) for s in usage["steps"]][-2:],
                         [("implement", 72000, "commits"), ("review", 93600, "review.md")])  # to the merge 2026-12-01T10:00Z

    def test_open_pull_request(self) -> None:
        self.scenario()
        fact = next(f for f in self.delivery(prs=[self.open_pr()])["pull_requests"] if f["number"] == 30)
        self.assertEqual((fact["state"], fact["merge_sha"], fact["times"]["merged"], fact["times"]["opened"]),
                         ("open", None, None, "2026-12-09T09:00:00Z"))
        self.assertEqual((fact["size"], fact["failed_runs"]), ({"additions": 5, "deletions": 1, "files": 2}, 1))
        self.assertEqual((fact["review"]["source"], fact["review"]["last"], fact["review"]["first_pass"]),
                         ("comment", {"round": 2, "verdict": "pass with remarks"}, False))
        self.assertEqual(fact["usage"]["tools"][0]["tokens"], 5)
        self.assertIsNone(fact["usage"]["tools"][0]["requests"])
        self.assertIsNone(fact["usage"]["tools"][0]["active_seconds"])

    def test_windows(self) -> None:
        self.scenario()
        found = self.delivery(prs=[self.open_pr()])
        self.assertEqual(found["sources"], {"issues": {"available": True, "reason": None, "typed": True},
                                            "pull_requests": {"available": True, "reason": None, "truncated": False},
                                            "runs": {"available": True, "oldest": None, "reason": None}})
        windows = {w["id"]: w for w in found["windows"]}
        self.assertEqual([w["id"] for w in found["windows"]], ["release", "1", "7", "30", "90"])  # CR-030
        release, day, week, month, quarter = (windows[i] for i in ("release", "1", "7", "30", "90"))
        self.assertEqual((day["start"], day["seconds"], day["merges"], day["releases"], day["release"]),
                         ("2026-12-09T12:00:00Z", 86400, 0, 0, None))
        self.assertEqual(day["lead_time"], {"median": None, "n": 0, "reason": None})
        self.assertEqual(day["change_failure"], {"bugs": 0, "features": 0, "reason": None})  # Bug #22 opened before the start
        self.assertEqual(day["cost"], {"median": None, "n": 0, "reason": None, "total": None, "without": 0})
        self.assertEqual((week["start"], week["seconds"], week["merges"], week["releases"]), ("2026-12-03T12:00:00Z", 604800, 1, 0))
        self.assertEqual(week["lead_time"], {"median": 86400, "n": 1, "reason": None})  # #12 only
        self.assertEqual(week["change_failure"], {"bugs": 2, "features": 0, "reason": None})  # Bugs #21 and #22
        self.assertEqual(week["restore"], {"median": 129600, "n": 1, "reason": None})
        self.assertEqual(week["review"], {"findings": {"P0": 0, "P1": 0, "n": 0}, "first_pass": {"n": 1, "passed": 1},
                                          "rounds": {"n": 1, "total": 1}})
        self.assertEqual((release["start"], release["end"], release["release"]["tag"], release["seconds"]),
                         ("2026-12-02T10:00:00Z", "2026-12-10T12:00:00Z", "v0.2.0", 698400))
        self.assertEqual((release["merges"], release["releases"]), (1, 0))
        self.assertEqual((month["start"], month["merges"], month["releases"], month["release"]), ("2026-11-10T12:00:00Z", 3, 1, None))
        self.assertEqual((quarter["merges"], quarter["releases"]), (4, 2))  # the bootstrap and v0.1.0 are older than 30 days
        self.assertEqual(release["lead_time"], {"median": 86400, "n": 1, "reason": None})
        self.assertEqual(month["lead_time"], {"median": 86400, "n": 3, "reason": None})  # 86400, 7200, 86400
        self.assertEqual(quarter["lead_time"], {"median": 86400, "n": 3, "reason": None})  # the bootstrap has no opening time
        self.assertEqual(release["change_failure"], {"bugs": 2, "features": 0, "reason": None})
        self.assertEqual(month["change_failure"], {"bugs": 2, "features": 1, "reason": None})
        self.assertEqual(quarter["change_failure"], {"bugs": 3, "features": 1, "reason": None})
        self.assertEqual(month["restore"], {"median": 129600, "n": 1, "reason": None})  # Bug #21 → #12; #22 has no fix
        self.assertEqual(release["review"], {"findings": {"P0": 0, "P1": 0, "n": 0}, "first_pass": {"n": 1, "passed": 1},
                                             "rounds": {"n": 1, "total": 1}})
        self.assertEqual(quarter["review"], {"findings": {"P0": 0, "P1": 1, "n": 1}, "first_pass": {"n": 3, "passed": 1},
                                             "rounds": {"n": 3, "total": 5}})
        # #10 has a priced record; #11 a Usage: line, #12 an unknown line, the bootstrap nothing (spec 524 FR-012)
        self.assertEqual(quarter["cost"], {"median": {"high": 0.000766, "low": 0.000766}, "n": 1, "reason": None,
                                           "total": {"high": 0.000766, "low": 0.000766}, "without": 3})
        self.assertEqual(release["cost"], {"median": None, "n": 0, "reason": None, "total": None, "without": 1})
        self.assertEqual(found["prices"], {"as_of": "2026-12-01", "available": True, "reason": None})
        for window in found["windows"]:  # spec 643: the previous window of the same length (ADR-0115)
            previous = window["previous"]
            self.assertEqual(sorted(previous), sorted(factory_dashboard.PREVIOUS_FIELDS))
            self.assertEqual((previous["end"], previous["seconds"]), (window["start"], window["seconds"]))
        self.assertEqual((week["previous"]["start"], week["previous"]["merges"]), ("2026-11-26T12:00:00Z", 2))
        self.assertEqual(month["previous"]["start"], "2026-10-11T12:00:00Z")

    def test_offline_keeps_git_and_files(self) -> None:
        self.scenario()
        found = self.delivery("--offline")
        self.assertEqual({k: v["reason"] for k, v in found["sources"].items()}, {"issues": "offline", "pull_requests": "offline", "runs": "offline"})
        quarter = next(w for w in found["windows"] if w["id"] == "90")
        self.assertEqual((quarter["merges"], quarter["releases"]), (4, 2))
        self.assertEqual(quarter["lead_time"], {"median": None, "n": None, "reason": "offline"})
        self.assertEqual(quarter["change_failure"], {"bugs": None, "features": 1, "reason": "offline"})
        fact = next(f for f in found["pull_requests"] if f["number"] == 10)
        self.assertEqual((fact["failed_runs"], fact["times"]["opened"], fact["times"]["merged"], fact["usage"]["source"]),
                         (None, None, "2026-12-01T10:00:00Z", "record"))

    def test_failing_runs_and_untyped_issues(self) -> None:
        self.scenario()
        path = self.gh_stub([], untyped=True, delivery={**GITHUB_DELIVERY, "runs_fail": True})
        found = self.doc(path=path)["delivery"]
        self.assertEqual(found["sources"]["runs"], {"available": False, "oldest": None,
                                                     "reason": "HTTP 403: Resource not accessible by integration"})
        self.assertEqual(found["sources"]["issues"]["typed"], False)
        self.assertTrue(all(f["failed_runs"] is None for f in found["pull_requests"]))
        month = next(w for w in found["windows"] if w["id"] == "30")
        self.assertEqual(month["change_failure"], {"bugs": None, "features": 1, "reason": "the issues have no types"})
        self.assertEqual(month["restore"], {"median": None, "n": None, "reason": "the issues have no types"})
        self.assertEqual(month["lead_time"]["n"], 3)

    def test_no_release_tag(self) -> None:
        self.scenario()
        for tag in ("v0.1.0", "v0.2.0"):
            self.git("tag", "-d", tag)
        windows = {w["id"]: w for w in self.delivery("--offline")["windows"]}
        release = windows["release"]
        self.assertEqual((release["start"], release["merges"], release["releases"], release["release"]), (None, None, None, None))
        self.assertEqual((windows["1"]["start"], windows["7"]["start"]), ("2026-12-09T12:00:00Z", "2026-12-03T12:00:00Z"))
        self.assertEqual(release["lead_time"], {"median": None, "n": None, "reason": "no release tag"})
        self.assertEqual(release["review"], {"findings": None, "first_pass": None, "rounds": None})
        self.assertEqual(release["cost"], {"median": None, "n": None, "reason": "no release tag", "total": None, "without": None})
        self.assertIsNone(release["previous"])  # spec 643: no start, no previous window
        self.assertEqual(windows["1"]["previous"]["end"], windows["1"]["start"])

    def test_short_window_bounds(self) -> None:
        """A day window is (generated.at − 1 day, generated.at]: a merge at its start is outside (CR-030, ADR-0097)."""
        def merged(number: int, at: str) -> dict:
            return {"number": number, "state": "merged", "type": "docs", "issue": None,
                    "times": {"opened": "2026-12-08T12:00:00Z", "merged": at}, "usage": {"cost": {"reason": "none"}},
                    "review": {"last": None, "findings": None, "first_pass": None}}
        doc = {"generated": {"at": "2026-12-10T12:00:00Z"}, "release": {"latest": None}}
        gh_part = {"pull_requests": {"available": True, "reason": None},
                   "issues": {"available": True, "reason": None, "typed": True, "issues": []}}
        facts = [merged(1, "2026-12-09T12:00:00Z"), merged(2, "2026-12-09T12:00:01Z"), merged(3, "2026-12-10T12:00:00Z")]
        day = factory_dashboard.delivery_window("1", 1, doc, facts, [], gh_part)
        week = factory_dashboard.delivery_window("7", 7, doc, facts, [], gh_part)
        self.assertEqual((day["start"], day["end"], day["seconds"], day["merges"]), ("2026-12-09T12:00:00Z", "2026-12-10T12:00:00Z", 86400, 2))
        self.assertEqual((week["start"], week["merges"]), ("2026-12-03T12:00:00Z", 3))

    def test_previous_window_bounds(self) -> None:
        """The previous window is (start − seconds, start] with the same measures (spec 643, ADR-0115)."""
        def merged(number: int, at: str, opened: str = "2026-12-01T12:00:00Z") -> dict:
            return {"number": number, "state": "merged", "type": "feat", "issue": None,
                    "times": {"opened": opened, "merged": at}, "usage": {"cost": {"reason": "none"}},
                    "review": {"last": {"round": 2}, "findings": {"P0": 0, "P1": 1}, "first_pass": False}}
        doc = {"generated": {"at": "2026-12-10T12:00:00Z"}, "release": {"latest": None}}
        gh_part = {"pull_requests": {"available": True, "reason": None},
                   "issues": {"available": True, "reason": None, "typed": True,
                              "issues": [{"number": 9, "createdAt": "2026-12-08T13:00:00Z", "issueType": {"name": "Bug"}}]}}
        facts = [merged(1, "2026-12-08T12:00:00Z"), merged(2, "2026-12-08T12:00:01Z", "2026-12-08T11:00:01Z"),
                 merged(3, "2026-12-09T12:00:00Z", "2026-12-09T09:00:00Z"), merged(4, "2026-12-10T12:00:00Z")]
        tags = [{"date": "2026-12-09T00:00:00Z"}]
        day = factory_dashboard.delivery_window("1", 1, doc, facts, tags, gh_part)
        previous = factory_dashboard.previous_window(day, doc, facts, tags, gh_part)
        self.assertEqual((previous["start"], previous["end"], previous["seconds"]), ("2026-12-08T12:00:00Z", "2026-12-09T12:00:00Z", 86400))
        self.assertEqual((previous["merges"], previous["releases"]), (2, 1))  # #2 and #3; #1 at the start is outside
        self.assertEqual(previous["lead_time"], {"median": 7200, "n": 2, "reason": None})  # 3600 and 10800
        self.assertEqual(previous["change_failure"], {"bugs": 1, "features": 2, "reason": None})
        self.assertEqual(previous["review"], {"findings": {"P0": 0, "P1": 2, "n": 2}, "first_pass": {"n": 2, "passed": 0},
                                              "rounds": {"n": 2, "total": 4}})
        self.assertNotIn("cost", previous)
        self.assertNotIn("id", previous)
        self.assertEqual(day["merges"], 1)  # the bounds change nothing for the window itself (#4)
        self.assertIsNone(factory_dashboard.previous_window({**day, "start": None}, doc, facts, tags, gh_part))
        late = factory_dashboard.previous_window(day, doc, facts[2:], tags, gh_part)  # the history starts inside it, at #3
        self.assertEqual((late["merges"], late["releases"], late["review"]["rounds"]), (None, None, None))
        self.assertEqual(late["lead_time"], {"median": 10800, "n": 1, "reason": None})  # a median keeps its own sample
        early = factory_dashboard.previous_window(day, doc, facts[3:], tags, gh_part)  # the history starts after it
        self.assertEqual((early["merges"], early["releases"], early["review"]), (None, None, {"findings": None, "first_pass": None, "rounds": None}))
        self.assertEqual(early["lead_time"], {"median": None, "n": 0, "reason": None})

    def test_finding_counts(self) -> None:
        """The severity column is found by its header; only P0–P3 rows count (spec 643 data-model.md)."""
        table = ("Deferred from the review of #10.\n\n| ID | Severity | Axis | Location | Finding |\n|---|---|---|---|---|\n"
                 "| F1 | P3 | ui | a | b |\n| F2 | P3 | ui | a | b |\n| F3 | **P1** | spec | a | b |\n| F4 | note | x | a | b |\n")
        self.assertEqual(factory_dashboard.finding_counts(table), {"P0": 0, "P1": 1, "P2": 0, "P3": 2})
        reordered = "| Severity | ID |\n|---|---|\n| P0 | F1 |\n| P2 | F2 |\n"
        self.assertEqual(factory_dashboard.finding_counts(reordered), {"P0": 1, "P1": 0, "P2": 1, "P3": 0})
        self.assertIsNone(factory_dashboard.finding_counts("No table here.\n- P1 something"))
        self.assertIsNone(factory_dashboard.finding_counts("| ID | Finding |\n|---|---|\n| P1 | x |\n"))  # no Severity column

    def test_graphql_pages_and_truncation(self) -> None:
        self.scenario()
        with patched(DELIVERY_PAGES=1):
            with inside(self.root, self.gh_stub([], delivery=GITHUB_DELIVERY)):
                found = factory_dashboard.read_pull_request_nodes("acme/demo-core")
        self.assertEqual((found["truncated"], [n["number"] for n in found["nodes"]]), (True, [30, 12]))
        with inside(self.root, self.gh_stub([], delivery={"graphql": [{"errors": [{"message": "Bad credentials"}]}]})):
            found = factory_dashboard.read_pull_request_nodes("acme/demo-core")
        self.assertEqual((found["available"], found["reason"]), (False, "GitHub GraphQL: Bad credentials"))

    def test_rules(self) -> None:
        self.assertEqual([factory_dashboard.median(v) for v in ([], [5], [3, 1, 2], [4, 1, 2, 3], [1, 2])], [None, 5, 2, 2, 1])
        runs = {"available": True, "oldest": "2026-11-01T00:00:00Z", "reason": None,
                "runs": [{"event": "pull_request", "headBranch": "b", "createdAt": "2026-11-02T00:00:00Z"}]}
        end = "2026-12-10T12:00:00Z"
        self.assertEqual(factory_dashboard.failed_runs(runs, "b", "2026-11-03T00:00:00Z", end), 1)
        self.assertIsNone(factory_dashboard.failed_runs(runs, "b", "2026-10-31T00:00:00Z", end))  # before the oldest listed run
        self.assertIsNone(factory_dashboard.failed_runs({**runs, "oldest": None}, "b", "2026-09-01T00:00:00Z", end))  # > 90 days
        self.assertIsNone(factory_dashboard.failed_runs(runs, None, "2026-11-03T00:00:00Z", end))
        self.assertEqual(factory_dashboard.usage_from_line("x\nUsage: claude-code m 1 tokens, 2 requests, active 1h, waiting 0h00m, "
                                                           "unattributed 0h00m\n")["reason"], "the Usage: line does not follow its contract")
        self.assertIsNone(factory_dashboard.usage_from_line("no line"))

    def test_the_history_is_read_once_per_tip(self) -> None:
        self.scenario()
        with inside(self.root, os.environ["PATH"]):
            first = factory_dashboard.read_squashes("HEAD")
            self.assertIs(factory_dashboard.read_squashes("HEAD"), first)
            self.write("x.txt", "x\n")
            self.commit("chore: #4 another (#15)")
            self.assertIsNot(factory_dashboard.read_squashes("HEAD"), first)

    def test_cache_reads_the_delivery_every_ten_minutes(self) -> None:
        self.scenario()
        path = self.gh_stub([], delivery=GITHUB_DELIVERY)
        clock = [0.0]
        cache = factory_dashboard.GitHubCache(ttl=60, clock=lambda: clock[0])
        # the delivery's pages only: the state's setup list reads the issue types through graphql too (spec 513)
        graphql = lambda: (self.bin / "calls.log").read_text().splitlines().count("api graphql")  # noqa: E731
        with inside(self.root, path):
            factory_dashboard.build(cache=cache)
            self.assertEqual(graphql(), 2)  # two pages
            clock[0] = 61
            factory_dashboard.build(cache=cache)
            self.assertEqual(graphql(), 2)
            clock[0] = 601
            factory_dashboard.build(cache=cache)
            self.assertEqual(graphql(), 4)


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


FIXTURE_DATES = {"bootstrap": "2025-11-20T10:00:00Z", "#10": "2026-01-05T10:00:00Z", "#11": "2026-01-08T10:00:00Z",
                 "direct": "2026-01-09T10:00:00Z", "#13": "2026-01-12T10:00:00Z", "#14": "2026-01-07T10:00:00Z",
                 "edit more": "2026-01-14T09:00:00Z"}
# Opus 5.5 with the cache-write split and Haiku 5.5 subagents without it: a range (spec 524).
FIXTURE_OPUS = tokens(12_000, 310_000, 41_200_000, 1_150_000, 150_000, 1_000_000, requests=410)
FIXTURE_HAIKU = tokens(80_000, 25_000, 900_000, 60_000, requests=120)
FIXTURE_MODELS = {"claude-opus-5-5": {"main": FIXTURE_OPUS, "subagent": blank(FIXTURE_OPUS)},
                  "claude-haiku-5-5": {"main": blank(FIXTURE_HAIKU), "subagent": FIXTURE_HAIKU}}
FIXTURE_STEPS = {"specify": ("2026-01-02T09:00:00Z", "claude-code"), "clarify": ("2026-01-02T09:40:00Z", "claude-code"),
                 "plan": ("2026-01-02T10:00:00Z", "commits"), "tasks": ("2026-01-02T11:00:00Z", "commits"),
                 "analyze": (None, None), "implement": ("2026-01-02T12:00:00Z", "commits"),
                 "review": ("2026-01-03T12:00:00Z", "review.md")}
FIXTURE_GITHUB = {
    "graphql": pages([node(33, "2026-01-14T11:00:00Z", "fix/4-formula-rounding", "2026-01-14T10:30:00Z", (12, 3, 1)),
                      node(32, "2026-01-13T09:00:00Z", "docs/5-accept-adr", "2026-01-13T08:00:00Z", (4, 0, 1)),
                      node(31, "2026-01-13T08:00:00Z", "feat/7-export", "2026-01-12T16:00:00Z", (40, 6, 2)),
                      node(30, "2026-01-14T08:00:00Z", "feat/4-edit-formulas", "2026-01-14T07:00:00Z", (120, 8, 4)),
                      node(13, "2026-01-12T08:00:00Z", "docs/5-plan", "2026-01-12T07:00:00Z"),
                      node(11, "2026-01-08T08:00:00Z", "docs/5-accept-adr", "2026-01-08T07:30:00Z"),
                      node(14, "2026-01-06T15:00:00Z", "fix/24-rounding", "2026-01-06T14:00:00Z"),
                      node(10, "2026-01-03T10:00:00Z", "feat/4-edit-formulas", "2026-01-02T09:00:00Z")]),
    # parents (spec 620): E3's issue #3 holds the stories, the tasks and the Bug #21 of US-04; the Bug #24 sits under
    # the epic #40, which has no roadmap row
    "all_issues": [{"number": 3, "createdAt": "2025-12-01T09:00:00Z", "issueType": {"name": "Epic"}, "parent": None,
                    "title": "Core v0.2.0"},
                   {"number": 4, "createdAt": "2025-12-20T09:00:00Z", "issueType": {"name": "User Story"}, "parent": {"number": 3},
                    "title": "Edit formulas"},
                   {"number": 5, "createdAt": "2025-12-21T09:00:00Z", "issueType": {"name": "Task"}, "parent": {"number": 3},
                    "title": "Accept ADR-0001"},
                   {"number": 7, "createdAt": "2026-01-11T09:00:00Z", "issueType": {"name": "User Story"}, "parent": {"number": 3},
                    "title": "Export formulas"},
                   {"number": 20, "createdAt": "2026-01-03T09:00:00Z", "issueType": {"name": "Task"}, "parent": {"number": 3},
                    "title": "Deferred review findings of #10"},
                   {"number": 21, "createdAt": "2026-01-10T09:00:00Z", "issueType": {"name": "Bug"}, "parent": {"number": 4},
                    "title": "Crash"},
                   {"number": 24, "createdAt": "2026-01-06T08:00:00Z", "issueType": {"name": "Bug"}, "parent": {"number": 40},
                    "title": "Rounding error"},
                   {"number": 40, "createdAt": "2025-11-25T09:00:00Z", "issueType": {"name": "Epic"}, "parent": None,
                    "title": "Maintenance"}],
    # the open issues with their claims (spec 622): US-04 by alice, the Task #20 by bob; E3, T-05, US-06 and T-10
    # unclaimed; #8 (US-08) and #24 are closed, so the open list leaves them out
    # the deferred-findings issue #20 holds a findings table with one P3 (spec 643)
    "open_issues": [{"number": n, "title": t, "url": f"u{n}", "issueType": {"name": k},
                     "assignees": [{"login": a} for a in who], "labels": [],
                     "body": "| ID | Severity | Axis | Location | Finding |\n|---|---|---|---|---|\n| F1 | P3 | ui | a | b |\n" if n == 20 else ""}
                    for n, t, k, who in ((3, "Core v0.2.0", "Epic", ()), (4, "Edit formulas", "User Story", ("alice",)),
                                         (5, "Accept ADR-0001", "Task", ()), (6, "Later formulas", "User Story", ()),
                                         (7, "Export formulas", "User Story", ()), (10, "Document the formulas", "Task", ()),
                                         (20, "Deferred review findings of #10", "Task", ("bob",)), (21, "Crash", "Bug", ()))],
    "runs": {"failure": [{"headBranch": "feat/4-edit-formulas", "event": "pull_request", "createdAt": "2026-01-04T12:00:00Z"},
                         {"headBranch": "feat/7-export", "event": "pull_request", "createdAt": "2026-01-13T10:00:00Z"}],
             "timed_out": [{"headBranch": "fix/24-rounding", "event": "pull_request", "createdAt": "2026-01-06T16:00:00Z"}]},
}


class FixtureTest(LeanSeed):
    """dashboard/src/test/dashboard.fixture.json is this scenario's document (the application's unit
    tests, e2e scenarios and visual baselines read it). Regenerate: DASHBOARD_FIXTURE_UPDATE=1 python3 -m
    unittest discover -s scripts/tests -p 'test_factory_dashboard.py'."""

    def commit(self, message: str) -> None:
        moment = next(d for key, d in FIXTURE_DATES.items() if key in message)
        self.env = {**ENV, "GIT_AUTHOR_DATE": moment, "GIT_COMMITTER_DATE": moment,
                    "SOURCE_DATE_EPOCH": "1768467000"}  # generated.at 2026-01-15T08:50:00Z
        super().commit(message)

    def test_dashboard_fixture_is_built_from_the_synthetic_repository(self) -> None:
        self.seed()
        self.write("scripts/rounding.py", "digits = 2\n")
        self.commit("fix: #24 round formulas (#14)\n\nReview: round 1 at abc1234, verdict pass\n"
                    "Usage: claude-code claude-opus-5-5 120000 tokens, 40 requests, active 0h25m, waiting 0h05m, unattributed 0h00m")
        self.write("docs/roadmap.md", PLANNED)
        self.write("specs/004-edit-formulas/usage.json", usage_record(models=FIXTURE_MODELS, steps=[
            {"step": step, "at": at, "source": src} for step, (at, src) in FIXTURE_STEPS.items()], measured_at="2026-01-04T09:00:00Z",
            version=2))
        self.commit("docs: #5 plan (#13)")
        self.git("switch", "-q", "-c", "feat/4-edit-formulas")
        for name, text in (("spec.md", SPEC), ("plan.md", "# Plan\n"), ("tasks.md", "- [x] T001 a\n- [x] T002 b\n- [ ] T003 c\n")):
            self.write(f"specs/004-edit-more/{name}", text)
        self.commit("feat: #4 edit more")
        self.git("branch", "feat/6-later-formulas")  # US-06's work branch, no claim (spec 622)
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
        prs[1]["body"] = "Closes #21"  # the Bug #21 is in review by a closing keyword (spec 622)
        prs[0]["body"] = "Usage: claude-code claude-opus-5-5 2400000 tokens, 310 requests, active 1h40m, waiting 0h20m, unattributed 0h10m"
        result = self.run_dashboard(path=self.gh_stub(prs, delivery=FIXTURE_GITHUB, issues=FIXTURE_GITHUB["open_issues"]))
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
        self.assertIn("in a product, sync it from a core release that ships the dashboard", result.stderr)

    def test_default_application_is_core_build_else_the_product_bundle(self) -> None:
        """Spec 541 US3 (FR-011): one script for core and products."""
        repo = Path(self._tmp.name) / "repo"
        self.assertEqual(factory_dashboard.default_app(repo), repo / "dashboard" / "dist")  # neither: core's hint
        bundle = repo / ".factory" / "dashboard"
        bundle.mkdir(parents=True)
        (bundle / "index.html").write_text("<html></html>", encoding="utf-8")
        self.assertEqual(factory_dashboard.default_app(repo), bundle)  # a product
        dist = repo / "dashboard" / "dist"
        dist.mkdir(parents=True)
        (dist / "index.html").write_text("<html></html>", encoding="utf-8")
        self.assertEqual(factory_dashboard.default_app(repo), dist)  # core wins when built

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


class Registers(Base):
    """Register rows, status words and relations (spec 576: Bug #574, T-89 #576)."""

    REGISTER = (
        "# Requirements\n\n## Functional requirements\n\n" + REQ +
        "| FR-90 | Formulas | Must | F1 | WHEN `a\\|b` THE SYSTEM SHALL y | ADR-0001; issue #4; US-04 | implemented |\n"
        "| FR-91 | Old `x\\|y` formulas | Must | F1 | WHEN `Kind: technical – <ci|base merge>: x` THE SYSTEM SHALL y "
        "| CR-001; replaces FR-93; issue #5; ADR-0001, ADR-0002 | deprecated (→ FR-90) |\n"
        "| FR-92 | Withdrawn | Should | F2 | WHEN x THE SYSTEM SHALL y | CR-002; issues #6, #7; withdrawn: not needed | deprecated |\n"
        "| FR-93 | Oldest | Could | F1 | WHEN x THE SYSTEM SHALL y | vault hub; spec 429 FR-009; FR-93 itself; FR-90 and replaces FR-90 | deprecated (→ FR-91) |\n"
        "| FR-94 | Verified | Must | F1 | WHEN x THE SYSTEM SHALL y | grilling of #8; E3, T-99 | verified |\n"
        "| FR-95 | Accepted | Must | F1 | WHEN x THE SYSTEM SHALL y | – | accepted |\n"
        "| FR-96 | Broken | Must | F1 | WHEN x THE SYSTEM SHALL y | – | done (soon) |\n"
        "| FR-97 | Short | CR-002 | implemented |\n"
        "\n## Non-functional requirements\n\n" + REQ +
        "| NFR-90 | Fast | Should | F1 | WHEN x THE SYSTEM SHALL y | – | proposed |\n"
        "| NFR-91 | Slow | Should | F1 | WHEN x THE SYSTEM SHALL y | replaces NFR-90 | deprecated (→ NFR-90) |\n")
    CHANGES = (
        "# Change requests\n\n| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |\n|---|---|---|---|---|---|---|---|\n"
        "| CR-001 | Formulas `a\\|b` replace old formulas | change | FR-91 → FR-90 | maintainer | roadmap US-04 | #5 | accepted |\n"
        "| CR-002 | Withdraw `a|b` | withdraw | FR-92, FR-77 | maintainer | – | – | rejected |\n"
        "| CR-003 | Proposed | add | NFR-90 | maintainer | – | #9 | proposed |\n")
    ADRS = {
        "ADR-0001-formulas-as-data.md": "---\nstatus: accepted\ndate: 2026-12-01\nsupersedes: ADR-0003\nrefines: ADR-0002, ADR-0009\n---\n# ADR-0001 Formulas as data\n",
        "ADR-0002-rules.md": "---\nstatus: proposed\nrefines:\n---\n# ADR-0002 Rules\n",
        "ADR-0003-old.md": "---\nstatus: superseded\nsuperseded-by: ADR-0001\n---\n# ADR-0003 Old\n",
        "ADR-0004-self.md": "---\nstatus: accepted\nrefines: ADR-0004, ADR-0002\n---\n# ADR-0004 Self\n",
    }

    def registers(self) -> dict:
        self.seed()
        self.write("docs/requirements/requirements.md", self.REGISTER)
        self.write("docs/requirements/changes.md", self.CHANGES)
        for name, text in self.ADRS.items():
            self.write(f"docs/adr/{name}", text)
        self.commit("docs: #5 registers (#12)")
        return self.doc("--offline")

    def test_rows_are_never_shifted(self) -> None:  # US1 scenarios 1-3, #574
        doc = self.registers()
        rows = {row["id"]: row for row in doc["requirements"]}
        self.assertEqual((rows["FR-90"]["title"], rows["FR-90"]["status"], rows["FR-90"]["source"]),
                         ("Formulas", "implemented", "ADR-0001; issue #4; US-04"))
        self.assertEqual((rows["FR-91"]["title"], rows["FR-91"]["priority"], rows["FR-91"]["phase"]),
                         ("Old `x|y` formulas", "Must", "F1"))
        self.assertEqual((rows["FR-91"]["status"], rows["FR-91"]["source"]),
                         ("deprecated", "CR-001; replaces FR-93; issue #5; ADR-0001, ADR-0002"))
        self.assertEqual(rows["FR-91"]["cites"], ["ADR-0001", "ADR-0002", "CR-001", "FR-90", "FR-93"])
        self.assertEqual((rows["FR-97"]["title"], rows["FR-97"]["priority"], rows["FR-97"]["phase"],
                          rows["FR-97"]["source"], rows["FR-97"]["status"]), ("Short", "", "", "CR-002", "implemented"))
        changes = {row["id"]: row for row in doc["changes"]}
        self.assertEqual((changes["CR-001"]["title"], changes["CR-001"]["type"], changes["CR-001"]["requirements"],
                          changes["CR-001"]["issue"], changes["CR-001"]["status"]),
                         ("Formulas `a|b` replace old formulas", "change", ["FR-90", "FR-91"], 5, "accepted"))
        self.assertEqual((changes["CR-002"]["type"], changes["CR-002"]["requirements"], changes["CR-002"]["issue"],
                          changes["CR-002"]["status"]), ("withdraw", ["FR-77", "FR-92"], None, "rejected"))
        self.assertEqual(changes["CR-003"]["status"], "proposed")

    def test_status_words(self) -> None:  # FR-005, FR-012
        rows = {row["id"]: row for row in self.registers()["requirements"]}
        self.assertEqual({ident: (row["status"], row["replaced_by"]) for ident, row in rows.items()}, {
            "FR-90": ("implemented", None), "FR-91": ("deprecated", "FR-90"), "FR-92": ("deprecated", None),
            "FR-93": ("deprecated", "FR-91"), "FR-94": ("verified", None), "FR-95": ("accepted", None),
            "FR-96": ("done (soon)", None), "FR-97": ("implemented", None), "NFR-90": ("proposed", None),
            "NFR-91": ("deprecated", "NFR-90")})

    def test_requirement_relations(self) -> None:  # FR-005, US3 scenarios 1-3, edge cases
        rows = {row["id"]: [(r["kind"], r["target"]) for r in row["relations"]] for row in self.registers()["requirements"]}
        self.assertEqual(rows["FR-90"], [("adr", "ADR-0001"), ("item", "US-04"), ("issue", "#4")])
        self.assertEqual(rows["FR-91"], [("replaced-by", "FR-90"), ("replaces", "FR-93"), ("change", "CR-001"),
                                         ("adr", "ADR-0001"), ("adr", "ADR-0002"), ("issue", "#5")])
        self.assertEqual(rows["FR-92"], [("change", "CR-002"), ("issue", "#6"), ("issue", "#7"), ("withdrawn", None)])
        # unresolved IDs (spec-local FR-009, vault), no self-relation, the specific kind wins over a plain mention
        self.assertEqual(rows["FR-93"], [("replaced-by", "FR-91"), ("replaces", "FR-90")])
        self.assertEqual(rows["FR-94"], [("item", "E3"), ("issue", "#8")])  # T-99 is no roadmap item
        self.assertEqual(rows["NFR-91"], [("replaced-by", "NFR-90")])
        self.assertEqual(rows["FR-95"], [])

    def test_adr_and_change_relations(self) -> None:  # FR-006, US3 scenarios 4-5
        doc = self.registers()
        adrs = {row["id"]: (row["status"], [(r["kind"], r["target"]) for r in row["relations"]]) for row in doc["adrs"]}
        self.assertEqual(adrs, {
            "ADR-0001": ("accepted", [("supersedes", "ADR-0003"), ("refines", "ADR-0002")]),  # ADR-0009 does not exist
            "ADR-0002": ("proposed", [("refined-by", "ADR-0001"), ("refined-by", "ADR-0004")]),
            "ADR-0003": ("superseded", [("superseded-by", "ADR-0001")]),
            "ADR-0004": ("accepted", [("refines", "ADR-0002")])})  # never itself
        changes = {row["id"]: [(r["kind"], r["target"]) for r in row["relations"]] for row in doc["changes"]}
        self.assertEqual(changes, {"CR-001": [("requirement", "FR-90"), ("requirement", "FR-91"), ("issue", "#5")],
                                   "CR-002": [("requirement", "FR-92")],  # FR-77 has no row
                                   "CR-003": [("requirement", "NFR-90"), ("issue", "#9")]})

    def test_graph_node_status_is_the_word(self) -> None:  # FR-007
        nodes = {node["id"]: node for node in self.registers()["graph"]["nodes"]}
        self.assertEqual((nodes["FR-91"]["status"], nodes["NFR-91"]["status"]), ("deprecated", "deprecated"))
        edges = {(e["source"], e["target"]) for e in self.doc("--offline")["graph"]["edges"] if e["kind"] == "cites"}
        self.assertIn(("FR-91", "FR-90"), edges)  # the cites still come from the raw status


class Core(unittest.TestCase):
    def test_core_itself_fits_the_schema(self) -> None:
        """SC-002: the contract holds core's real documents (offline, so CI needs no token)."""
        result = subprocess.run([sys.executable, str(SCRIPT), "--json", "--offline", "--root", str(REPO)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        doc = json.loads(result.stdout)
        self.assertEqual(problems(doc, SCHEMA), [])
        # spec 576 SC-001, SC-004: one-word statuses, the three rows of #574 read whole, relations point to what exists
        rows = {row["id"]: row for row in doc["requirements"]}
        self.assertEqual([(rows[i]["status"], rows[i]["replaced_by"]) for i in ("FR-43", "FR-46", "FR-48")],
                         [("deprecated", "FR-46"), ("deprecated", "FR-48"), ("implemented", None)])
        lines = (REPO / "docs/requirements/requirements.md").read_text(encoding="utf-8").splitlines()
        # each of them keeps its whole Source, the register's Source cell (AC US1/4)
        for ident in ("FR-43", "FR-46", "FR-48"):
            cells = factory_dashboard.doc_rules.cells(next(line for line in lines if line.startswith(f"| {ident} |")))
            self.assertEqual((len(cells), rows[ident]["source"]), (7, cells[-2]))
            self.assertTrue(rows[ident]["source"].startswith("CR-"), rows[ident]["source"])
        for register in ("requirements", "adrs", "changes"):
            self.assertFalse([row["id"] for row in doc[register] if " " in (row["status"] or "")], register)
        known = {row["id"] for register in ("requirements", "adrs", "changes") for row in doc[register]}
        known |= {item["id"] for item in doc["items"]}
        dangling = [(row["id"], r["target"]) for register in ("requirements", "adrs", "changes") for row in doc[register]
                    for r in row["relations"] if r["kind"] not in ("issue", "withdrawn") and r["target"] not in known]
        self.assertEqual(dangling, [])

    def test_core_rounds_agree_with_the_review_gate(self) -> None:
        """Spec 565 SC-002: every round of core's own review records gets the gate's review/technical split."""
        result = subprocess.run([sys.executable, str(SCRIPT), "--json", "--offline", "--root", str(REPO)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        seen = 0
        for spec in json.loads(result.stdout)["specs"]:
            text = (REPO / "specs" / spec["directory"] / "review.md").read_text(encoding="utf-8") if spec["review"] else ""
            found = factory_dashboard.review_rules.rounds(text)
            expected = [None if r.technical else review for r, (review, _) in zip(found, factory_dashboard.review_rules.counts(found))]
            with self.subTest(spec=spec["directory"]):
                self.assertEqual([r["review"] for r in spec["review"]], expected)
                self.assertEqual([r["kind"] is not None for r in spec["review"]], [r.technical for r in found])
            seen += len(found)
        self.assertGreater(seen, 0)


class RoundFields(unittest.TestCase):
    """`review_rounds` reads kind, reason, scope and escalation with the gate's parser (spec 565 FR-001, edge cases)."""

    def test_a_kind_line_the_gate_rejects_is_technical_without_a_reason(self) -> None:
        rounds = factory_dashboard.review_rounds(review_record(
            ("c000001", "pass", ""), ("c000002", "pass", "Kind: technical, CI was red\n\nScope: narrow")))
        self.assertEqual([(r["review"], r["kind"], r["reason"], r["scope"]) for r in rounds],
                         [(1, None, None, None), (None, "technical", None, "narrow")])

    def test_round_one_with_a_kind_line_is_not_counted(self) -> None:  # the gate rejects it; the card still agrees
        rounds = factory_dashboard.review_rounds(review_record(
            ("d000001", "pass", "Kind: technical - ci: CI failed"), ("d000002", "pass", "")))
        self.assertEqual([(r["number"], r["review"], r["kind"], r["reason"]) for r in rounds],
                         [(1, None, "ci", "CI failed"), (2, 1, None, None)])

    def test_empty_lines_read_as_absent_and_an_escalated_technical_round_keeps_its_words(self) -> None:
        rounds = factory_dashboard.review_rounds(review_record(
            ("e000001", "pass", "Scope:\n\nEscalated:   "),
            ("e000002", "pass", "Kind: technical – base merge: develop moved\n\nScope: wide\n\nEscalated: Tak, ostatni raz.")))
        self.assertEqual([(r["scope"], r["escalated"]) for r in rounds], [(None, None), ("wide", "Tak, ostatni raz.")])
        self.assertEqual((rounds[1]["kind"], rounds[1]["reason"]), ("base merge", "develop moved"))


# --- agent cost (spec 524, ADR-0106) -----------------------------------------------------------


class Cost(unittest.TestCase):
    """The price table and the cost rules (spec 524 FR-001–FR-012, data-model.md)."""

    PRICES = factory_dashboard.read_prices(TEST_PRICES)

    def write_table(self, table: object) -> Path:
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        path = folder / "model_prices.json"
        path.write_text(json.dumps(table) if not isinstance(table, str) else table, encoding="utf-8")
        return path

    def cost(self, models: object, **kw: str) -> dict:
        return factory_dashboard.tool_cost(measured(models, **kw), self.PRICES)

    def test_the_committed_table_is_complete(self) -> None:  # the only test that reads the committed rates (FR-003)
        table = json.loads(factory_dashboard.PRICES.read_text(encoding="utf-8"))
        self.assertEqual(factory_dashboard.price_problems(table), [])
        committed = factory_dashboard.read_prices()
        self.assertTrue(committed["available"])
        for model in ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5:fast"):
            self.assertIn(model, committed["models"])
        self.assertEqual(factory_dashboard.price_problems(json.loads(TEST_PRICES.read_text(encoding="utf-8"))), [])

    def test_problems_of_a_table(self) -> None:
        good = {"input": 1, "output": 2, "cache_read": 0.1, "cache_write_5m": 1.25, "cache_write_1h": 2,
                "as_of": "2026-12-01", "source": "https://example.com/pricing"}
        table = {"schema": "af-model-prices", "version": 1, "currency": "USD", "unit": "per million tokens", "models": {"m": good}}
        self.assertEqual(factory_dashboard.price_problems(table), [])
        cases = [({**table, "version": 2}, "schema 'af-model-prices' version 2"),
                 ({**table, "currency": "EUR"}, "currency 'EUR'"),
                 ({**table, "models": {}}, "models is not a non-empty object"),
                 ({**table, "models": {"m": {k: v for k, v in good.items() if k != "output"}}}, "m: output is not a non-negative number"),
                 ({**table, "models": {"m": {**good, "input": -1}}}, "m: input is not a non-negative number"),
                 ({**table, "models": {"m": {**good, "as_of": "10.12.2026"}}}, "m: as_of is not a date"),
                 ({**table, "models": {"m": {**good, "source": "http://x"}}}, "m: source is not an https URL"),
                 ({**table, "models": {"m": {**good, "alias": "x"}}}, "m: unknown key alias"),
                 ({**table, "models": {"m": {**good, "long_context": {"input": 1}}}}, "m: long_context needs"),
                 ({**table, "models": {"m": {**good, "long_context": {"above_prompt_tokens": 0, "input": 1, "output": 1,
                                                                     "cache_read": 1, "cache_write_5m": 1, "cache_write_1h": 1}}}},
                  "m: long_context.above_prompt_tokens")]
        for broken, start in cases:
            found = factory_dashboard.price_problems(broken)
            self.assertTrue(found and found[0].startswith(start), (start, found))

    def test_a_missing_or_invalid_table_makes_every_cost_unknown(self) -> None:
        missing = factory_dashboard.read_prices(Path(tempfile.gettempdir()) / "no-such-dir" / "model_prices.json")
        self.assertEqual(missing, {"as_of": None, "available": False, "models": {}, "reason": "no price table"})
        invalid = factory_dashboard.read_prices(self.write_table({"schema": "x"}))
        self.assertTrue(invalid["reason"].startswith("the price table is invalid: schema 'x'"))
        self.assertEqual(factory_dashboard.read_prices(self.write_table("{"))["reason"], "the price table is invalid: not JSON")
        usage = tokens(1, 1, 1, 0, 0, 0)
        for prices in (missing, invalid):
            found = factory_dashboard.tool_cost(measured({"claude-opus-5-5": {"main": usage, "subagent": blank(usage)}}), prices)
            self.assertEqual(found, {"as_of": None, "high": None, "low": None, "reason": prices["reason"]})

    def test_exact_cost_with_the_split(self) -> None:
        # US-19 at Opus 5.5: 1M input, 0.1M output, 92.3M cache reads, 1M 1-hour writes
        usage = tokens(1_000_000, 100_000, 92_300_000, 1_000_000, 0, 1_000_000)
        found = self.cost({"claude-opus-5-5": {"main": usage, "subagent": blank(usage)}})
        self.assertEqual(found, {"as_of": "2026-12-01", "high": 32.46, "low": 32.46, "reason": None})

    def test_a_record_without_the_split_is_a_range(self) -> None:
        usage = tokens(1_000_000, 100_000, 92_300_000, 1_000_000)  # written before spec 524
        found = self.cost({"claude-opus-5-5": {"main": usage, "subagent": blank(usage)}})
        self.assertEqual((found["low"], found["high"]), (29.46, 32.46))  # all at 5 m ($5) – all at 1 h ($8)
        inconsistent = tokens(0, 0, 0, 100, 10, 10)  # a split that does not add up is no split
        self.assertEqual(self.cost({"claude-opus-5-5": {"main": inconsistent, "subagent": blank(inconsistent)}})["low"], 0.0005)

    def test_subagents_are_added_where_the_tool_tells_them_apart(self) -> None:
        main, sub = tokens(1_000_000, 0, 0, 0, 0, 0), tokens(0, 1_000_000, 0, 0, 0, 0)
        self.assertEqual(self.cost({"claude-opus-5-5": {"main": main, "subagent": sub}})["low"], 24.0)
        self.assertEqual(self.cost({"claude-opus-5-5": {"main": main, "subagent": blank(sub, None)}})["low"], 4.0)

    def test_the_long_prompt_tier_is_a_range(self) -> None:
        usage = tokens(1_000_000, 1_000_000, 0, 0, 0, 0)
        found = self.cost({"claude-haiku-5-5": {"main": usage, "subagent": blank(usage)}})
        self.assertEqual((found["low"], found["high"]), (0.6, 3.0))

    def test_fast_mode_has_its_own_entry(self) -> None:
        usage = tokens(1_000_000, 0, 0, 0, 0, 0)
        self.assertEqual(self.cost({"claude-opus-5-5:fast": {"main": usage, "subagent": blank(usage)}})["low"], 8.0)

    def test_unknown_costs_say_why(self) -> None:
        usage = tokens(1, 1, 1, 0, 0, 0)
        self.assertEqual(self.cost({"gpt-5": {"main": usage, "subagent": blank(usage)}})["reason"], "no price for model gpt-5")
        self.assertEqual(self.cost({"unknown": {"main": usage, "subagent": blank(usage)}})["reason"], "no price for model unknown")
        self.assertEqual(self.cost(None)["reason"], "no per-model usage")
        nothing = tokens(1, 1, 1, 0)
        nothing["input_tokens"] = None
        self.assertEqual(self.cost({"claude-opus-5-5": {"main": nothing, "subagent": blank(nothing, None)}}, tool="copilot")["reason"],
                         "tokens unknown for claude-opus-5-5")
        self.assertEqual(self.cost({}, status="none")["reason"], "not measured")
        zero = tokens(0, 0, 0, 0, 0, 0)
        self.assertEqual(self.cost({"claude-opus-5-5": {"main": zero, "subagent": blank(zero)}}),
                         {"as_of": "2026-12-01", "high": 0.0, "low": 0.0, "reason": None})  # a measured zero is a value

    def test_the_total_is_unknown_when_a_measured_tool_is(self) -> None:
        known = {"tool": "claude-code", "status": "measured", "cost": {"as_of": "2026-12-01", "high": 2.0, "low": 1.0, "reason": None}}
        other = {"tool": "claude-code-2", "status": "measured", "cost": {"as_of": "2026-12-01", "high": 0.5, "low": 0.5, "reason": None}}
        lost = {"tool": "copilot", "status": "measured", "cost": factory_dashboard.unknown_cost("tokens unknown for gpt-5")}
        idle = {"tool": "copilot", "status": "unavailable", "cost": factory_dashboard.unknown_cost("not measured")}
        self.assertEqual(factory_dashboard.total_cost([known, other, idle]),
                         {"as_of": "2026-12-01", "high": 2.5, "low": 1.5, "reason": None})  # the earliest date
        self.assertEqual(factory_dashboard.total_cost([known, lost])["reason"], "copilot: tokens unknown for gpt-5")
        self.assertEqual(factory_dashboard.total_cost([idle])["reason"], "no measured tool")

    def test_window_cost(self) -> None:
        def fact(low: float | None, high: float | None) -> dict:
            cost = {"as_of": "2026-12-01", "high": high, "low": low, "reason": None if low is not None else "no record"}
            return {"usage": {"cost": cost}}
        merges = [fact(10.0, 10.0), fact(20.0, 24.0), fact(None, None)]  # the spec's example (US2 scenario 1)
        self.assertEqual(factory_dashboard.window_cost(merges), {"median": {"high": 17.0, "low": 15.0}, "n": 2, "reason": None,
                                                                 "total": {"high": 34.0, "low": 30.0}, "without": 1})
        self.assertEqual(factory_dashboard.window_cost([fact(None, None)]),
                         {"median": None, "n": 0, "reason": None, "total": None, "without": 1})
        odd = [fact(0.000001, 0.000001), fact(0.000002, 0.000002)]  # the even median floors in micro-dollars
        self.assertEqual(factory_dashboard.window_cost(odd)["median"], {"high": 0.000001, "low": 0.000001})

    def test_a_price_change_rewrites_no_record(self) -> None:
        # SC-003: the cost is computed when the record is read; the record file is never written
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        record = folder / "usage.json"
        record.write_text(usage_record(), encoding="utf-8")
        before = record.read_bytes()
        table = json.loads(TEST_PRICES.read_text(encoding="utf-8"))
        first = factory_dashboard.usage_from_record(record, None, self.PRICES)["cost"]
        table["models"]["claude-opus-5-5"]["output"] = 40
        second = factory_dashboard.usage_from_record(record, None, factory_dashboard.read_prices(self.write_table(table)))["cost"]
        self.assertEqual((first["low"], second["low"]), (0.000766, 0.001166))
        self.assertEqual(record.read_bytes(), before)


# --- owners (spec 620) ---------------------------------------------------------------------------

def row(ident: str, issue: int | None, kind: str = "story") -> dict:
    return {"id": ident, "issue": issue, "kind": kind, "title": f"Row {ident}"}


def gh_issue(number: int, kind: str | None, parent: int | None = None, title: str | None = None) -> dict:
    return {"number": number, "title": title or f"Issue {number}", "issueType": {"name": kind} if kind else None,
            "parent": {"number": parent} if parent else None}


OWNER_ROWS = [row("E8", 414, "epic"), row("US-18", 18), row("T-95", 620, "task")]
OWNER_ISSUES = [gh_issue(414, "Epic", 534), gh_issue(534, "Epic"), gh_issue(18, "User Story", 414), gh_issue(620, "Task", 534),
                gh_issue(619, "Bug", 414), gh_issue(700, "Bug", 18), gh_issue(800, "Bug", 900), gh_issue(900, "Epic"),
                gh_issue(950, "Task", 951), gh_issue(951, "Task", 950), gh_issue(960, "Task", 999), gh_issue(1000, "Bug")]


class Owners(unittest.TestCase):
    """The item and the epic of an issue (spec 620 data-model.md, FR-001 to FR-003)."""

    def owners(self, numbers: set[int], open_issues: list | None = None, all_issues: list | None = None,
               items: list | None = None) -> dict[int, dict]:
        found = factory_dashboard.issue_owners(OWNER_ROWS if items is None else items, open_issues or [],
                                               OWNER_ISSUES if all_issues is None else all_issues, numbers)
        return {issue["number"]: issue for issue in found}

    def test_a_row_owns_its_issue_and_its_epic_comes_from_the_parent(self) -> None:
        story = self.owners({18})[18]
        self.assertEqual((story["item"], story["epic"], story["type"], story["parent"], story["title"]),
                         ({"id": "US-18", "issue": 18}, {"id": "E8", "issue": 414}, "User Story", 414, "Issue 18"))

    def test_a_bug_under_a_story_belongs_to_the_story(self) -> None:
        bug = self.owners({700})[700]
        self.assertEqual((bug["item"], bug["epic"]), ({"id": "US-18", "issue": 18}, {"id": "E8", "issue": 414}))

    def test_a_rowless_bug_owns_itself_under_its_epic_row(self) -> None:
        bug = self.owners({619})[619]
        self.assertEqual((bug["item"], bug["epic"], bug["type"]), ({"id": None, "issue": 619}, {"id": "E8", "issue": 414}, "Bug"))

    def test_an_epic_without_a_row_is_named_by_its_issue(self) -> None:
        self.assertEqual(self.owners({800})[800]["epic"], {"id": None, "issue": 900})
        self.assertEqual(self.owners({620})[620]["epic"], {"id": None, "issue": 534})

    def test_an_epic_row_owns_itself(self) -> None:
        epic = self.owners({414})[414]
        self.assertEqual((epic["item"], epic["epic"]), ({"id": "E8", "issue": 414}, {"id": "E8", "issue": 414}))

    def test_a_loop_an_unknown_parent_and_no_epic_end_without_one(self) -> None:
        found = self.owners({950, 960, 1000})
        self.assertEqual([found[n]["epic"] for n in (950, 951, 960, 1000)], [None, None, None, None])
        self.assertEqual(found[960]["parent"], 999)
        self.assertNotIn(999, found)  # an unknown parent is not listed

    def test_the_listed_issues_are_the_open_named_ones_and_their_ancestors(self) -> None:
        found = self.owners({700}, open_issues=[{"number": 1000, "title": "Open bug", "issueType": {"name": "Bug"}}])
        self.assertEqual(sorted(found), [18, 414, 534, 700, 1000])
        self.assertEqual(found[1000]["title"], "Open bug")

    def test_without_github_the_roadmap_still_gives_the_item(self) -> None:
        found = self.owners({18, 5}, all_issues=[])
        self.assertEqual((found[18]["item"], found[18]["epic"], found[18]["type"], found[18]["parent"], found[18]["title"]),
                         ({"id": "US-18", "issue": 18}, None, None, None, "Row US-18"))
        self.assertEqual((found[5]["item"], found[5]["title"]), ({"id": None, "issue": 5}, ""))


class OwnersInTheDocument(Base):
    def setUp(self) -> None:
        super().setUp()
        self.seed()
        self.prs = [pr(30, "feat/4-edit-formulas", ["a.py"]), pr(31, "fix/21-crash", ["b.py"]),
                    pr(32, "dependabot/npm/vite-8", ["c.json"])]
        self.issues = [{"number": 3, "createdAt": "2026-11-01T00:00:00Z", "issueType": {"name": "Epic"}, "parent": None, "title": "E3"},
                       {"number": 4, "createdAt": "2026-11-20T00:00:00Z", "issueType": {"name": "User Story"}, "parent": {"number": 3},
                        "title": "Edit formulas"},
                       {"number": 21, "createdAt": "2026-12-04T00:00:00Z", "issueType": {"name": "Bug"}, "parent": {"number": 3},
                        "title": "Crash"}]

    def test_every_issue_of_a_pull_request_has_its_owner(self) -> None:
        doc = self.doc(path=self.gh_stub(self.prs, delivery={"all_issues": self.issues}))
        issues = {issue["number"]: issue for issue in doc["issues"]}
        self.assertEqual(issues[4]["item"], {"id": "US-04", "issue": 4})
        self.assertEqual(issues[21]["item"], {"id": None, "issue": 21})
        self.assertEqual((issues[4]["epic"], issues[21]["epic"]), ({"id": "E3", "issue": 3}, {"id": "E3", "issue": 3}))
        self.assertIsNone(issues[5]["epic"])  # T-05's issue has no parent in this read
        self.assertEqual(problems(doc, SCHEMA), [])
        self.assertIsNone(next(p for p in doc["github"]["pull_requests"] if p["number"] == 32)["issue"])

    def test_a_gh_without_parents_keeps_the_items_and_the_types(self) -> None:
        doc = self.doc(path=self.gh_stub(self.prs, delivery={"all_issues": self.issues}, parentless=True))
        issues = {issue["number"]: issue for issue in doc["issues"]}
        self.assertEqual((issues[4]["item"]["id"], issues[4]["type"], issues[4]["parent"]), ("US-04", "User Story", None))
        self.assertEqual(issues[3]["epic"], {"id": "E3", "issue": 3})  # an epic row is its own epic
        self.assertIsNone(issues[4]["epic"])
        self.assertTrue(doc["delivery"]["sources"]["issues"]["typed"])

    def test_offline_the_rows_give_the_items(self) -> None:
        doc = self.doc("--offline")
        issues = {issue["number"]: issue for issue in doc["issues"]}
        self.assertEqual(issues[4]["item"], {"id": "US-04", "issue": 4})
        self.assertEqual(issues[3]["epic"], {"id": "E3", "issue": 3})
        self.assertEqual(problems(doc, SCHEMA), [])


JIRA = PROFILE + "external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: FIN\n  label: af-demo-core\n"
BOT_RUN = {"databaseId": 77, "conclusion": "success", "event": "schedule", "headBranch": "develop",
           "updatedAt": "2026-12-11T15:02:11Z", "url": "https://github.com/acme/demo-core/actions/runs/77"}
RAW = {"available": True, "reason": None, "repository": {"nameWithOwner": "acme/demo-core"}}


def bot_report(tickets: dict | None, mode: str = "project", project: str = "FIN") -> dict:
    report = {"schema": 1, "mode": mode, "status": "ok", "target": {"project": project}, "alarms": [], "warnings": []}
    return report if tickets is None else {**report, "tickets": tickets}


class Tracker(unittest.TestCase):
    """The `tracker` part (spec 621 FR-002 to FR-005, ADR-0116)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / ".factory").mkdir()
        (self.root / ".factory/factory.yaml").write_text(JIRA, encoding="utf-8")
        self.calls: list[list[str]] = []
        self.runs: list[dict] = [BOT_RUN]
        self.report: dict | None = None

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def gh(self, *args: str) -> subprocess.CompletedProcess[str]:
        self.calls.append(list(args))
        if args[:2] == ("run", "list"):
            return subprocess.CompletedProcess(args, 0, json.dumps(self.runs), "")
        if args[:2] == ("run", "download"):
            if self.report is None:
                return subprocess.CompletedProcess(args, 1, "", "no valid artifacts found to download")
            Path(args[args.index("--dir") + 1], "tracker-sync-report.json").write_text(json.dumps(self.report))
            return subprocess.CompletedProcess(args, 0, "", "")
        return subprocess.CompletedProcess(args, 1, "", f"unexpected {args}")

    def tracker(self, offline: bool = False, raw: dict | None = None) -> dict | None:
        with mock.patch.object(factory_dashboard, "gh", self.gh):
            return factory_dashboard.read_tracker(offline, RAW if raw is None else raw, self.root)

    def test_the_keys_by_the_dashboards_labels(self) -> None:
        self.report = bot_report({"acme/demo-core/US-04": {"key": "FIN-2", "state": "In Progress"},
                                  "Acme/Demo-Core/E3": {"key": "FIN-1", "state": None},
                                  "acme/demo-core#21": {"key": "FIN-7", "state": "Done"},
                                  "acme/demo-core#new-FIN-9": {"key": "FIN-9", "state": None},  # a dry-run's intake
                                  "acme/other/US-04": {"key": "FIN-3", "state": None},  # another repository
                                  "acme/demo-core-2/T-05": {"key": "FIN-4", "state": None},
                                  "acme/demo-core/T-05": {"key": "OPS-4", "state": None},  # another project's key
                                  "acme/demo-core/US-06": {"key": "FIN-06", "state": None}})  # not a Jira key
        found = self.tracker()
        self.assertEqual(found, {"available": True, "kind": "jira", "project": "FIN", "reason": None,
                                 "run": {"number": 77, "updated": "2026-12-11T15:02:11Z",
                                         "url": "https://github.com/acme/demo-core/actions/runs/77"},
                                 "site": "https://example.atlassian.net",
                                 "tickets": {"#21": {"key": "FIN-7", "state": "Done"}, "E3": {"key": "FIN-1", "state": None},
                                             "US-04": {"key": "FIN-2", "state": "In Progress"}}})
        self.assertEqual(problems({"tracker": found}, {"properties": {"tracker": SCHEMA["properties"]["tracker"]}}), [])
        listed = next(call for call in self.calls if call[:2] == ["run", "list"])
        self.assertIn("tracker-sync.yml", listed)

    def test_an_empty_map_is_available(self) -> None:
        self.report = bot_report({})
        found = self.tracker()
        self.assertEqual((found["available"], found["tickets"], found["reason"]), (True, {}, None))

    def test_every_unavailable_case_names_its_reason(self) -> None:
        cases = {
            "offline": (dict(offline=True), "offline"),
            "github": (dict(raw={"available": False, "reason": "gh: authentication required"}),
                       "GitHub cannot be read (gh: authentication required)"),
            "no report": ({}, "no report (no valid artifacts found to download)"),
            "bootstrap": ({"report": bot_report(None, mode="bootstrap")}, "the latest report (mode bootstrap) has no tickets"),
            "older bot": ({"report": bot_report(None)}, "the latest report (mode project) has no tickets"),
            "project": ({"report": bot_report({}, project="OPS")}, "the latest report is of project OPS, the profile names FIN"),
            "no run": ({"runs": []}, "no finished tracker-sync run of the bot"),
        }
        for name, (setup, reason) in cases.items():
            with self.subTest(name):
                self.calls, self.runs, self.report = [], [BOT_RUN], None
                self.runs = setup.get("runs", self.runs)
                self.report = setup.get("report")
                found = self.tracker(**{k: v for k, v in setup.items() if k in ("offline", "raw")})
                self.assertEqual((found["available"], found["tickets"]), (False, {}))
                self.assertTrue(found["reason"].startswith(reason), found["reason"])
                if name not in ("offline", "github"):  # FR-005: a report's reason says what brings the keys back
                    self.assertIn(factory_dashboard.NEXT_RUN, found["reason"])
                if name in ("offline", "github"):
                    self.assertEqual((self.calls, found["run"]), ([], None))
                self.assertEqual(problems({"tracker": found}, {"properties": {"tracker": SCHEMA["properties"]["tracker"]}}), [])

    def test_gh_missing_or_silent(self) -> None:
        for error, reason in ((FileNotFoundError("gh"), "gh (GitHub CLI) is not installed"),
                              (subprocess.TimeoutExpired("gh", 1), "gh did not answer within")):
            with self.subTest(reason=reason), mock.patch.object(factory_dashboard, "gh", side_effect=error):
                found = factory_dashboard.read_tracker(False, RAW, self.root)
                self.assertEqual(found["available"], False)
                self.assertTrue(found["reason"].startswith(reason))

    def test_without_the_overlay_nothing_is_read(self) -> None:
        for profile in (PROFILE, PROFILE + "external-tracker: none\n"):
            with self.subTest(profile=profile[-40:]):
                (self.root / ".factory/factory.yaml").write_text(profile, encoding="utf-8")
                self.assertIsNone(self.tracker())
        (self.root / ".factory/factory.yaml").unlink()
        self.assertIsNone(self.tracker())
        self.assertEqual(self.calls, [])

    def test_an_unreadable_jira_profile_says_why(self) -> None:  # FR-60: never shown as "no overlay"
        (self.root / ".factory/factory.yaml").write_text(JIRA.replace("af-demo-core", "demo"), encoding="utf-8")
        found = self.tracker()
        self.assertEqual((found["available"], found["project"], found["tickets"], found["run"]), (False, "FIN", {}, None))
        self.assertIn("jira.label", found["reason"])
        self.assertTrue(found["reason"].endswith("fix .factory/factory.yaml"))
        self.assertEqual(self.calls, [])
        self.assertEqual(problems({"tracker": found}, {"properties": {"tracker": SCHEMA["properties"]["tracker"]}}), [])


class TrackerInTheDocument(Base):
    def setUp(self) -> None:
        super().setUp()
        self.seed()

    def test_without_the_overlay_tracker_is_null_and_no_run_is_read(self) -> None:
        doc = self.doc(path=self.gh_stub())
        self.assertIsNone(doc["tracker"])
        self.assertNotIn("run download", (self.bin / "calls.log").read_text(encoding="utf-8"))

    def test_with_the_overlay_the_keys_of_the_latest_report(self) -> None:
        self.write(".factory/factory.yaml", JIRA)
        self.commit("chore: #1 turn the overlay on")
        report = bot_report({"acme/demo-core/US-04": {"key": "FIN-2", "state": "In Progress"}})
        doc = self.doc(path=self.gh_stub(delivery={"runs": {"completed": [BOT_RUN]}, "report": report}))
        self.assertEqual((doc["tracker"]["available"], doc["tracker"]["tickets"]),
                         (True, {"US-04": {"key": "FIN-2", "state": "In Progress"}}))
        offline = self.doc("--offline")
        self.assertEqual((offline["tracker"]["available"], offline["tracker"]["reason"]), (False, "offline"))

    def test_the_local_mode_reads_the_report_once_per_ttl(self) -> None:  # FR-009
        self.write(".factory/factory.yaml", JIRA)
        self.commit("chore: #1 turn the overlay on")
        path = self.gh_stub(delivery={"runs": {"completed": [BOT_RUN]}, "report": bot_report({})})
        cache, read = factory_dashboard.GitHubCache(), factory_dashboard.tracker_read.read_report
        with inside(self.root, path), mock.patch.object(factory_dashboard.tracker_read, "read_report", wraps=read) as spy:
            for _ in range(2):
                doc = factory_dashboard.build(cache=cache, prices=TEST_PRICES)
        self.assertTrue(doc["tracker"]["available"])
        self.assertEqual(sum(1 for call in spy.call_args_list if call.kwargs.get("tickets")), 1)  # the status reads its own


class LiveStates(Base):
    """Items and issues in their live states by the tracker's rule (spec 622, ADR-0117)."""

    def setUp(self) -> None:
        super().setUp()
        self.seed()

    def open_issue(self, number: int, *who: str, labels: tuple[str, ...] = ()) -> dict:
        return {"number": number, "title": f"Issue {number}", "url": f"u{number}", "issueType": {"name": "User Story"},
                "assignees": [{"login": w} for w in who], "labels": [{"name": n} for n in labels]}

    def build(self, *extra: str, prs: list | None = None, open_issues: list | None = None, all_issues: list | None = None) -> dict:
        found = [self.open_issue(n) for n in (3, 4, 5, 6)] if open_issues is None else open_issues
        doc = self.doc(*extra, path=self.gh_stub(prs or [], issues=found, delivery={"all_issues": all_issues or []}))
        self.assertEqual(problems(doc, SCHEMA), [])
        return doc

    @staticmethod
    def states(doc: dict) -> dict[str, tuple[str, str]]:
        return {item["id"]: (item["row_state"], item["state"]) for item in doc["items"]}

    @staticmethod
    def signals(doc: dict, number: int) -> dict:
        return next(issue for issue in doc["issues"] if issue["number"] == number)["signals"]

    def test_a_claim_puts_a_planned_item_in_progress(self) -> None:
        doc = self.build(open_issues=[self.open_issue(n) for n in (3, 4, 5)] + [self.open_issue(6, "alice", "bob")])
        self.assertEqual(self.states(doc)["US-06"], ("planned", "in-progress"))
        self.assertEqual(self.signals(doc, 6)["claim"], ["alice", "bob"])
        self.assertEqual(self.states(doc)["T-05"], ("ready", "ready"))  # no rule applies: the row's state

    def test_an_open_pull_request_a_draft_or_a_closing_keyword_is_in_review(self) -> None:
        draft = pr(32, "docs/6-later", ["a.md"], draft=True)
        body = {**pr(33, "chore/99-tidy", ["b.py"]), "body": "Tidy up.\n\nFixes #5"}
        doc = self.build(prs=[draft, body])
        self.assertEqual((self.states(doc)["US-06"], self.states(doc)["T-05"]), (("planned", "in-review"), ("ready", "in-review")))
        self.assertEqual((self.signals(doc, 6)["pull_requests"], self.signals(doc, 5)["pull_requests"]), ([32], [33]))
        self.assertEqual(next(p for p in doc["github"]["pull_requests"] if p["number"] == 33)["closes"], [5])

    def test_a_work_branch_alone_is_in_progress(self) -> None:
        self.git("branch", "feat/6-later-formulas")
        doc = self.build()
        self.assertEqual(self.states(doc)["US-06"], ("planned", "in-progress"))
        self.assertEqual(self.signals(doc, 6)["branch"], "feat/6-later-formulas")
        self.assertEqual(self.signals(doc, 6)["claim"], [])

    def test_a_closed_issue_takes_its_reason(self) -> None:
        closed = [{"number": 6, "createdAt": "2026-11-01T00:00:00Z", "state": "CLOSED", "stateReason": "NOT_PLANNED",
                   "assignees": [], "labels": []}]
        doc = self.build(open_issues=[self.open_issue(n) for n in (3, 4, 5)], all_issues=closed)
        self.assertEqual(self.states(doc)["US-06"], ("planned", "dropped"))
        self.assertEqual(next(i for i in doc["issues"] if i["number"] == 6)["state"], "dropped")

    def test_a_row_issue_neither_read_lists_is_closed_when_the_open_list_is_complete(self) -> None:
        doc = self.build(open_issues=[self.open_issue(n) for n in (3, 4, 5)])  # #6 is in no read
        self.assertEqual(self.states(doc)["US-06"], ("planned", "done"))

    def test_a_done_row_with_an_open_issue_is_in_progress(self) -> None:
        self.write("docs/roadmap.md", ROADMAP.replace("| planned | #6 |", "| done | #6 |"))
        self.commit("docs: #6 mark done")
        self.assertEqual(self.states(self.build())["US-06"], ("done", "in-progress"))

    def test_an_intake_assignee_is_no_claim(self) -> None:
        doc = self.build(open_issues=[self.open_issue(n) for n in (3, 4, 5)] + [self.open_issue(6, "alice", labels=("intake",))])
        self.assertEqual(self.states(doc)["US-06"], ("planned", "planned"))
        self.assertEqual(self.signals(doc, 6)["claim"], [])
        self.assertIsNone(next(i for i in doc["issues"] if i["number"] == 6)["state"])

    def test_an_epic_whose_items_are_all_done_is_done(self) -> None:
        self.write("docs/roadmap.md", ROADMAP.replace("| in-progress | #4 |", "| done | #4 |").replace("| ready | #5 |", "| done | #5 |"))
        self.commit("docs: #5 all done")
        doc = self.build(open_issues=[self.open_issue(3), self.open_issue(6)])  # #4 and #5 closed
        self.assertEqual(self.states(doc)["E3"], ("in-progress", "done"))

    def test_offline_the_row_decides_and_a_local_branch_moves_it(self) -> None:
        self.git("branch", "feat/6-later-formulas")
        doc = self.doc("--offline")
        self.assertEqual(self.states(doc)["US-06"], ("planned", "in-progress"))
        self.assertEqual(self.states(doc)["T-05"], ("ready", "ready"))
        self.assertIsNone(next(i for i in doc["issues"] if i["number"] == 6)["state"])

    def test_the_local_mode_reads_no_more_from_github(self) -> None:
        self.build()
        calls = sorted((self.bin / "calls.log").read_text().splitlines())
        # the calls of develop's collector before spec 622, the same list (FR-012): only more fields per read
        self.assertEqual(calls, ["api --paginate", "api graphql", "api graphql (setup issue types)",
                                 "api repos/acme/demo-core/rulesets?includes_parents=true", *["issue list"] * 4,
                                 *["pr list"] * 3, *["repo view"] * 2, *["run list"] * 4, "variable list"])

    def test_a_worker_session_runs_until_its_report(self) -> None:
        worktree = Path(self._tmp.name) / "wt"
        self.git("worktree", "add", "-q", "--detach", str(worktree))
        git_dir = Path(subprocess.run(["git", "-C", str(worktree), "rev-parse", "--absolute-git-dir"], capture_output=True,
                                      text=True, check=True).stdout.strip())
        (git_dir / "af-brief.md").write_text("# Brief: US-06 #6 Later formulas\n\n## Item\n", encoding="utf-8")
        self.assertEqual(self.signals(self.build(), 6)["session"], "running")
        self.assertIsNone(self.signals(self.build("--mode", "snapshot"), 6)["session"])  # never in a snapshot
        (git_dir / "af-report.md").write_text("done\n", encoding="utf-8")
        self.assertIsNone(self.signals(self.build(), 6)["session"])

    def test_a_brief_without_an_issue_names_no_session(self) -> None:
        worktree = Path(self._tmp.name) / "wt"
        self.git("worktree", "add", "-q", "--detach", str(worktree))
        git_dir = Path(subprocess.run(["git", "-C", str(worktree), "rev-parse", "--absolute-git-dir"], capture_output=True,
                                      text=True, check=True).stdout.strip())
        (git_dir / "af-brief.md").write_text("# Brief: a chore without an issue\n", encoding="utf-8")
        self.assertEqual({i["signals"]["session"] for i in self.build()["issues"]}, {None})

    def test_a_stale_claim_comes_from_the_consistency_warnings(self) -> None:
        doc = {"items": [{"id": "US-06", "kind": "story", "horizon": "Next", "issue": 6, "state": "planned"}],
               "issues": [{"number": 6}],
               "status": {"github": {"consistency": {"warnings": [{"kind": "stale-claim", "subject": "#6"},
                                                                 {"kind": "other", "subject": "#7"}]}}}}
        issue = {"number": 6, "state": "open", "state_reason": None, "assignees": [{"login": "alice"}], "labels": []}
        factory_dashboard.live_states(doc, [issue], [], [], {}, True)
        self.assertTrue(doc["issues"][0]["signals"]["stale_claim"])
        self.assertEqual((doc["items"][0]["state"], doc["issues"][0]["state"]), ("in-progress", "in-progress"))


if __name__ == "__main__":
    unittest.main()
