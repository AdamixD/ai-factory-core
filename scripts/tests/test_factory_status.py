"""Repository state command `factory status` (spec 065 FR-001..006, SC-001, SC-002; FR-60, ADR-0033).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import atexit
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "factory_status.py"
REPO = Path(__file__).resolve().parents[2]  # core's checkout: the managed dashboard workflow (spec 547)
# A scratch home for every run of the script: the setup step `vscode` reads the VS Code user settings under the
# home, and no test may read the real user's (spec 466 FR-013, research R8).
HOME = Path(tempfile.mkdtemp(prefix="factory-status-home-"))
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
ENV = {**{key: value for key, value in os.environ.items() if key not in ("XDG_CONFIG_HOME", "APPDATA")},
       "HOME": str(HOME), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
       "GIT_ALLOW_PROTOCOL": "file"}  # the sync's fetch of https://example.invalid fails at once, without the network
sys.path.insert(0, str(Path(__file__).resolve().parent))
from status_module import load_status  # noqa: E402  (the settings paths per OS, spec 466)

TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
FINDINGS = "| ID | Severity | Axis | Location | Cites | Finding | Status |\n|---|---|---|---|---|---|---|\n"

DEFERRED_LIST = 'gh issue list --search "Deferred review findings of in:title" --state open'
PROFILE = """# profile
schema: 1
product: demo
kind: {kind}
stacks: {stacks}          # stack packages
"""

REGISTER = """# Requirements register

## Functional requirements

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
{rows}
## Non-functional requirements

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
"""

SOURCES = """# Source materials

| ID | Version | Title | File | Lang | SHA-256 | Status | Supersedes | Received |
|---|---|---|---|---|---|---|---|---|
{rows}"""

ROADMAP = """# Roadmap – demo

## Stage
- Current: {current}
- Stages: P0a, P0b, P1, P2, P3, P4, P5
- Gate: P2 – the product owner accepts prototype v1 (af-prototype)
- Done when: every Now item is done

## Now
{table}{now}
## Next
{table}{next}
## Later
{table}"""

CORE_ROADMAP = """# Roadmap – ai-factory-core

## Stage
- Current: KM2
- Stages: KM2, KM3, KM3b, KM4, KM5
- Gate: KM3 – annotated tag v0.1.0 on main
- Done when: every Now item is done

## Now
{table}| E2 | Core v0.1.0 | – | – | {epic} | #182 | – |
{now}
## Next
{table}| E3 | Core v0.2.0 | FR-02 | E2 | planned | #183 | – |
| T-03 | Guardrails README | – | – | planned | #189 | vault: F1.21 |

## Later
{table}"""
CORE_NOW = ("| US-01 | Core roadmap | FR-01 | – | done | #184 | vault: F1.21 |\n"
            "| T-01 | Release v0.1.0 | – | US-01 | ready | #191 | vault: F1.13 |\n")

NOW_P1 = ("| US-01 | Walking skeleton | FR-01 | – | done | #3 | – |\n"
          "| US-02 | Edit formulas | FR-02 | US-01 | ready | #4 | – |\n")
NEXT_P1 = "| E2 | P2 acceptance of prototype v1 | FR-01, FR-02 | US-02 | planned | – | – |\n"


def fr_row(fr: str, status: str) -> str:
    return f"| {fr} | Requirement {fr} | Must | F1 | WHEN x THE SYSTEM SHALL y | SRC-01@v1 | {status} |"


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        self.bin = Path(self._tmp.name) / "bin"
        self.bin.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.git("remote", "add", "origin", "https://example.invalid/demo.git")  # bootstrapped: commit() moves origin/develop

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str = "change") -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        if self.git("branch", "--show-current") == "develop":  # a bootstrapped product: develop reached origin (#568)
            self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        return self.git("rev-parse", "--short", "HEAD")

    def run_status(self, *extra: str, offline: bool = True, path: str | None = None) -> subprocess.CompletedProcess[str]:
        env = {**ENV, "PATH": path if path is not None else os.environ["PATH"]}
        args = [sys.executable, str(SCRIPT), "--json", "--root", str(self.root), *extra]
        if offline:
            args.append("--offline")
        return subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True)

    def state(self, *extra: str, **kwargs) -> dict:
        result = self.run_status(*extra, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def runs(self, state: dict) -> list[str]:
        return [entry["run"] for entry in state["next"]]

    def gates(self, state: dict) -> dict[str, str]:
        return {gate["id"]: gate["blocks"] for gate in state["gates"]}

    # repository shapes

    def product(self, provides: tuple[str, ...] = ("ui",), stacks: str = "[react]", described: bool = True) -> None:
        self.write(".factory/factory.yaml", PROFILE.format(kind="product", stacks=stacks))
        self.capabilities(*provides)
        if described:  # the one-page why of product-level grilling (core ADR-0022, #321)
            self.write("docs/product.md", "# Demo\n\n## Problem\n\nA demo.\n")

    def capabilities(self, *provides: str) -> None:
        """`.factory/capabilities.json` as factory sync writes it (core ADR-0047)."""
        self.write(".factory/capabilities.json", json.dumps({"schema": 1, "provides": list(provides), "stacks": {}}) + "\n")

    def core(self, roadmap: bool = True, now: str = CORE_NOW, epic: str = "in-progress") -> None:
        """Core with its roadmap at KM2 (core ADR-0044); `roadmap=False` for a core without one."""
        self.write(".factory/factory.yaml", PROFILE.format(kind="core", stacks="[]"))
        # US-01, the first requirement's item, is done: rule 13 wants it implemented
        self.register(("FR-01", "implemented"), ("FR-02", "accepted"))
        if roadmap:
            self.write("docs/roadmap.md", CORE_ROADMAP.format(table=TABLE, now=now, epic=epic))

    def sources(self, count: int) -> None:
        rows = "".join(f"| SRC-0{i} | v1 | Doc {i} | SRC-0{i}-doc/v1/original.pdf | pl | {'a' * 64} | current | – | 2026-11-30 |\n"
                       for i in range(1, count + 1))
        self.write("docs/sources/README.md", SOURCES.format(rows=rows))

    def register(self, *rows: tuple[str, str]) -> None:
        self.write("docs/requirements/requirements.md", REGISTER.format(rows="".join(fr_row(fr, status) + "\n" for fr, status in rows)))

    def roadmap(self, current: str = "P1", now: str = NOW_P1, next_: str = NEXT_P1, epic: bool = True) -> None:
        if epic and now:  # the current epic heads Now, its state following its items (core ADR-0040)
            states = [line.split("|")[5].strip() for line in now.splitlines() if line.strip()]
            state = ("done" if all(s == "done" for s in states)
                     else "in-progress" if any(s in ("in-progress", "done") for s in states) else "ready")
            now = f"| E1 | Prototype v1 on mocks | – | – | {state} | #2 | – |\n" + now
        self.write("docs/roadmap.md", ROADMAP.format(current=current, table=TABLE, now=now, next=next_))

    def p1(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap()
        self.commit("seed")

    def feature_branch(self, name: str = "feat/4-edit-formulas") -> None:
        self.git("switch", "-q", "-c", name)

    def spec(self, *files: str, tasks: str = "- [ ] T001 a\n- [ ] T002 b\n", directory: str = "specs/004-edit-formulas") -> None:
        texts = {"tasks.md": tasks, "spec.md": "# spec.md\n\n## Sources\n\nNone – test fixture\n"}
        for name in files:
            self.write(f"{directory}/{name}", texts.get(name, f"# {name}\n"))

    def gh_stub(self, pr: dict | None = None, prs: int = 0, issues: int = 0, fail: str | None = None,
                head_error: str | None = None, raw: str | None = None, bugs: int = 0, deferred: int = 0,
                view: dict | None = None, untyped: bool = False, view_error: str | None = None,
                merged: list[dict] | None = None, open_develop: list[dict] | None = None,
                base_error: str | None = None, consistency: dict | None = None,
                views: dict | None = None, commented: list[dict] | None = None,
                unreadable: tuple[int, ...] = (), tracker_runs: list[dict] | None = None,
                tracker_report: dict | None = None, open_prs: list[dict] | None = None,
                all_prs: list[dict] | None = None, all_error: str | None = None,
                develop_runs: list[dict] | None = None, develop_error: str | None = None,
                setup: dict | None = None) -> str:
        """A `gh` on PATH that answers the calls of the script; returns PATH.

        Of `issues`, the first `bugs` are Bugs and the next `deferred` are Tasks titled
        "Deferred review findings of #…" (core ADR-0054); the rest are Tasks with other titles.
        `consistency` answers the consistency check's calls (`issues`: rows of [number, state, reason, type,
        is pull request, title, body length, intake, assignees], `delete`: the repository setting, `events`:
        the [login, created_at] `assigned` events of every issue; no branches, no pull requests); without it
        they fail (unknown).
        `views` answers `issue view <n>` of other issues (an intake issue, core ADR-0082) and `commented`
        the search for withdrawal records in comments; `issue view` of an `unreadable` number fails.
        `tracker_runs` answers `run list` of tracker-sync (without it: no workflow) and `tracker_report` is the
        artifact `run download` writes (without it: none, spec 449). `open_prs` replaces the `prs` open pull
        requests with full entries; `all_prs` answers `pr list --state all` (without it: the open ones) and
        `all_error` fails that call; `develop_runs` answers `run list --branch develop` without a workflow (without
        it: no run) and `develop_error` fails it. `setup` answers the setup list's calls (spec 513) by key – `repo`,
        `issue-types`, `sync-list`, `variables`, `secrets`, `sync-runs`, `jobs-<run id>`, `policies`,
        `policy-<id>`, `rulesets`, `ruleset-<id>`, `jira-env`, `jira-secrets`, `pages`, `pages-env`,
        `pages-policies` (spec 547) – each a JSON value, or
        `{"error": "<message>"}` for a failed call; a key it lacks fails like an unknown call (exit 2). Every
        setup call is logged to `setup-calls.log` beside the stub."""
        listed = [{"number": n, "issueType": {"name": "Bug" if n <= bugs else "Task"},
                   "title": (f"Deferred review findings of #{100 + n}" if bugs < n <= bugs + deferred
                             else f"Deferred work on issue {n}")}
                  for n in range(1, issues + 1)]
        data = {"pr": pr, "prs": open_prs if open_prs is not None else [{"number": n} for n in range(1, prs + 1)],
                "all_prs": all_prs, "all_error": all_error, "develop_runs": develop_runs or [],
                "develop_error": develop_error,
                "issues": listed, "fail": fail, "head_error": head_error, "raw": raw, "view": view,
                "untyped": untyped, "view_error": view_error, "merged": merged or [],
                "open_develop": open_develop or [], "base_error": base_error, "consistency": consistency,
                "views": {str(k): v for k, v in (views or {}).items()}, "commented": commented or [],
                "unreadable": [str(n) for n in unreadable], "tracker_runs": tracker_runs,
                "tracker_report": tracker_report, "setup": setup,
                "log": str(self.bin / "setup-calls.log")}
        (self.bin / "data.json").write_text(json.dumps(data), encoding="utf-8")
        stub = self.bin / "gh"
        stub.write_text(
            f"#!{sys.executable}\n"
            "import json, sys\n"
            f"data = json.load(open({str(self.bin / 'data.json')!r}))\n"
            "args = sys.argv[1:]\n"
            "if data['fail']:\n"
            "    print(data['fail'], file=sys.stderr); sys.exit(1)\n"
            "def setup_key(args):\n"
            "    path = next((a for a in args if a.startswith('repos/')), '')\n"
            "    if args[:2] == ['repo', 'view']: return 'repo'\n"
            "    if args[:2] == ['api', 'graphql'] and any('issueTypes' in a for a in args): return 'issue-types'\n"
            "    if '/contents/.github/sync-products.json' in path: return 'sync-list'\n"
            "    if args[:2] == ['variable', 'list']: return 'variables'\n"
            "    if args[:2] == ['secret', 'list']: return 'jira-secrets' if '--env' in args else 'secrets'\n"
            "    if args[:2] == ['run', 'list'] and 'product-sync.yml' in args: return 'sync-runs'\n"
            "    if args[:2] == ['run', 'view']: return 'jobs-' + args[2]\n"
            "    if '/actions/policies/' in path: return 'policy-' + path.rsplit('/', 1)[1]\n"
            "    if '/actions/policies' in path: return 'policies'\n"
            "    if '/rulesets/' in path: return 'ruleset-' + path.rsplit('/', 1)[1]\n"
            "    if '/rulesets' in path: return 'rulesets'\n"
            "    if path.endswith('/environments/jira/deployment-branch-policies'): return 'jira-env'\n"
            "    if path.endswith('/environments/github-pages/deployment-branch-policies'): return 'pages-policies'\n"
            "    if path.endswith('/environments/github-pages'): return 'pages-env'\n"
            "    if path.endswith('/pages'): return 'pages'\n"
            "    return None\n"
            "key = setup_key(args)\n"
            "if key:\n"
            "    open(data['log'], 'a').write(key + '\\n')\n"
            "    answer = (data.get('setup') or {}).get(key)\n"
            "    if answer is None: sys.exit(2)\n"
            "    if isinstance(answer, dict) and set(answer) == {'error'}:\n"
            "        print(answer['error'], file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps(answer)); sys.exit(0)\n"
            "if args[:2] == ['pr', 'list'] and '--head' in args:\n"
            "    if data.get('head_error'):\n"
            "        print(data['head_error'], file=sys.stderr); sys.exit(1)\n"
            "    if data.get('raw') is not None:\n"
            "        print(data['raw']); sys.exit(0)\n"
            "    wanted = args[args.index('--state') + 1] if '--state' in args else 'open'\n"
            "    pr = data['pr']\n"
            "    match = pr is not None and (wanted == 'all' or pr['state'].lower() == wanted)\n"
            "    print(json.dumps([pr] if match else []))\n"
            "elif args[:2] == ['pr', 'list'] and '--base' in args:\n"
            "    if data.get('base_error'):\n"
            "        print(data['base_error'], file=sys.stderr); sys.exit(1)\n"
            "    wanted = args[args.index('--state') + 1]\n"
            "    print(json.dumps(data['merged'] if wanted == 'merged' else data['open_develop']))\n"
            "elif args[:2] == ['pr', 'list'] and '--state' in args and args[args.index('--state') + 1] == 'all':\n"
            "    if data.get('all_error'):\n"
            "        print(data['all_error'], file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps(data['all_prs'] if data.get('all_prs') is not None else data['prs']))\n"
            "elif args[:2] == ['pr', 'list']:\n"
            "    print(json.dumps(data['prs']))\n"
            "elif args[:2] == ['issue', 'list'] and any('in:comments' in a for a in args):\n"
            "    print(json.dumps(data['commented']))\n"
            "elif args[:2] == ['issue', 'view'] and args[2] in data['unreadable']:\n"
            "    print('HTTP 502: Bad Gateway', file=sys.stderr); sys.exit(1)\n"
            "elif args[:2] == ['issue', 'view'] and args[2] in data['views']:\n"
            "    print(json.dumps(data['views'][args[2]]))\n"
            "elif args[:2] == ['issue', 'list']:\n"
            "    fields = args[args.index('--json') + 1].split(',') if '--json' in args else ['number']\n"
            "    if data.get('untyped') and 'issueType' in fields:\n"
            "        print('Unknown JSON field: \"issueType\"', file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps([{k: i.get(k) for k in fields} for i in data['issues']]))\n"
            "elif args[:2] == ['issue', 'view'] and data.get('view_error'):\n"
            "    print(data['view_error'], file=sys.stderr); sys.exit(1)\n"
            "elif args[:2] == ['issue', 'view'] and data.get('view') is not None:\n"
            "    print(json.dumps(data['view']))\n"
            "elif args[:2] == ['api', '--paginate'] and data.get('consistency') is not None and '/events' in args[2]:\n"
            "    for event in data['consistency'].get('events', []):\n"
            "        print(json.dumps(event))\n"
            "elif args[:2] == ['api', '--paginate'] and data.get('consistency') is not None and ('/branches' in args[2] or '/pulls' in args[2]):\n"
            "    pass\n"
            "elif args[:2] == ['api', '--paginate'] and data.get('consistency') is not None:\n"
            "    for issue in data['consistency']['issues']:\n"
            "        print(json.dumps(issue))\n"
            "elif args[:2] == ['run', 'list'] and '--workflow' not in args:\n"
            "    if data.get('develop_error'):\n"
            "        print(data['develop_error'], file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps(data['develop_runs']))\n"
            "elif args[:2] == ['run', 'list']:\n"
            "    if data['tracker_runs'] is None:\n"
            "        print('HTTP 404: workflow tracker-sync.yml not found on the default branch', file=sys.stderr); sys.exit(1)\n"
            "    print(json.dumps(data['tracker_runs']))\n"
            "elif args[:2] == ['run', 'download']:\n"
            "    if data['tracker_report'] is None:\n"
            "        print('no valid artifacts found to download', file=sys.stderr); sys.exit(1)\n"
            "    import pathlib\n"
            "    d = pathlib.Path(args[args.index('--dir') + 1])\n"
            "    (d / 'tracker-sync-report.json').write_text(json.dumps(data['tracker_report']))\n"
            "elif args[:2] == ['api', 'repos/{owner}/{repo}'] and data.get('consistency') is not None:\n"
            "    print(data['consistency'].get('delete', 'true'))\n"
            "else:\n"
            "    sys.exit(2)\n",
            encoding="utf-8")
        stub.chmod(0o755)
        return f"{self.bin}{os.pathsep}{os.environ['PATH']}"


class ProductWithoutFeature(Base):
    def test_no_roadmap_and_no_sources_names_intake(self) -> None:
        self.product()
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["schema"], 3)
        self.assertEqual(state["profile"], {"kind": "product", "product": "demo", "stacks": ["react"], "provides": ["ui"],
                                            "core_commit": None, "setup_not_applicable": {}})
        self.assertIsNone(state["stage"]["current"])
        self.assertIn("no docs/roadmap.md", state["stage"]["reason"])
        self.assertEqual(state["step"], "no-feature")
        self.assertEqual(self.runs(state), ["af-intake"])

    def test_no_requirement_names_product_grilling(self) -> None:
        self.product(described=False)
        self.sources(2)
        self.register()
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["sources"]["registered"], 2)
        self.assertEqual(state["requirements"], {"accepted": 0, "proposed": 0})
        self.assertEqual(self.runs(state), ["af-grilling", "af-requirements"])
        self.assertIn("docs/product.md", state["next"][0]["why"])

    def test_only_proposed_rows_name_their_acceptance_not_grilling_again(self) -> None:
        # C-6 (#203): grilling is done, the rows wait for the maintainer; no loop back to grilling
        self.product()
        self.sources(2)
        self.register(("FR-01", "proposed"), ("FR-02", "proposed"))
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["requirements"], {"accepted": 0, "proposed": 2})
        self.assertEqual(state["decisions"], {"adrs": [], "requirements": ["FR-01", "FR-02"]})
        self.assertEqual(self.runs(state), ["af-requirements"])
        self.assertIn("accept or change FR-01, FR-02", state["next"][0]["why"])

    def test_proposed_decisions_are_named_beside_the_next_work_without_a_gate(self) -> None:
        # core ADR-0069: visibility, never a gate
        self.p1()
        self.write("docs/adr/ADR-0002-b.md", "---\nstatus: proposed\ndate: 2026-12-08\n---\n# B\n")
        self.write("docs/adr/ADR-0001-a.md", "---\nstatus: accepted\ndate: 2026-12-08\n---\n# A\n")
        self.write("docs/requirements/requirements.md",
                   (self.root / "docs/requirements/requirements.md").read_text(encoding="utf-8")
                   + "| NFR-01 | Fast | Must | F1 | WHEN x THE SYSTEM SHALL y | SRC-01@v1 | proposed |\n")
        self.commit("decisions")
        state = self.state()
        self.assertEqual(state["decisions"], {"adrs": ["ADR-0002"], "requirements": ["NFR-01"]})
        self.assertEqual(self.runs(state), ["af-grilling", "af-adr", "af-requirements"])
        self.assertIn("ADR-0002 proposed", state["next"][1]["why"])
        self.assertIn("NFR-01 proposed", state["next"][2]["why"])
        self.assertEqual(state["gates"], [])

    def test_missing_product_description_is_named_beside_the_next_work(self) -> None:
        self.p1()
        (self.root / "docs/product.md").unlink()
        self.commit("no product description")
        state = self.state()
        self.assertEqual(self.runs(state), ["af-grilling", "af-grilling"])
        self.assertIn("write docs/product.md", state["next"][1]["why"])
        self.assertEqual(state["gates"], [])

    def core_lock(self, commit: str) -> None:
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {"repository": "o/core", "tag": "v0.2.0",
                                                                                "commit": commit}}) + "\n")

    def test_a_core_lock_from_a_dirty_core_is_named_beside_the_next_work(self) -> None:  # spec 352 FR-007, #203 E-4
        self.p1()
        self.core_lock("a" * 40 + "-dirty")
        self.commit("synced from a dirty core")
        state = self.state()
        self.assertEqual(state["profile"]["core_commit"], "a" * 40 + "-dirty")
        self.assertEqual(self.runs(state), ["af-grilling", "factory sync --pr"])
        self.assertIn("dirty core working tree", state["next"][1]["why"])
        self.assertEqual(state["gates"], [])

    def test_a_clean_or_unreadable_core_lock_is_not_named(self) -> None:
        self.p1()
        self.core_lock("a" * 40)
        self.commit("synced")
        state = self.state()
        self.assertEqual(state["profile"]["core_commit"], "a" * 40)
        self.assertEqual(self.runs(state), ["af-grilling"])
        self.write(".factory/factory.lock", "{not json\n")
        self.commit("broken lock")
        self.assertIsNone(self.state()["profile"]["core_commit"])

    def test_core_profile_has_no_core_commit(self) -> None:  # spec 352 FR-007: only a product has a core lock
        self.core()
        self.commit("seed")
        self.assertNotIn("core_commit", self.state()["profile"])

    def test_core_is_not_asked_for_a_product_description(self) -> None:
        self.core()
        self.commit("seed")
        self.assertNotIn("docs/product.md", json.dumps(self.state()["next"]))

    def test_p0b_with_accepted_requirements_names_roadmap(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"))
        self.commit("seed")
        self.assertEqual(self.runs(self.state()), ["af-roadmap"])

    def test_p1_names_feature_grilling_for_the_first_ready_item(self) -> None:
        self.p1()
        state = self.state()
        self.assertEqual(state["stage"]["current"], "P1")
        self.assertEqual(state["roadmap"]["ready"], [{"id": "US-02", "issue": 4}])
        self.assertEqual(state["roadmap"]["errors"], [])
        self.assertEqual(self.runs(state), ["af-grilling"])
        self.assertIn("US-02", state["next"][0]["why"])
        self.assertEqual(state["gates"], [])

    def test_epic_is_reported_and_never_ready(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap(now="| E1 | Prototype v1 on mocks | FR-01, FR-02 | – | ready | #2 | – |\n", epic=False,
                     next_="| E2 | P2 acceptance | FR-01, FR-02 | E1 | planned | – | – |\n")
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["roadmap"]["errors"], [])
        self.assertEqual(state["roadmap"]["ready"], [])
        self.assertEqual(state["roadmap"]["epic"], {"id": "E1", "issue": 2, "state": "ready"})
        self.assertEqual(self.runs(state), ["af-roadmap"])

    def test_acceptance_task_at_p2_names_af_prototype(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap(current="P2", epic=False, next_="",
                     now=("| E2 | Acceptance of prototype v1 | FR-01, FR-02 | – | ready | #5 | – |\n"
                          "| T-01 | Accept prototype v1 with the product owner | – | – | ready | #6 | – |\n"))
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["roadmap"]["ready"], [{"id": "T-01", "issue": 6}])
        self.assertEqual(self.runs(state), ["af-prototype"])

    def test_open_bugs_are_named_beside_the_next_work(self) -> None:
        self.p1()
        state = self.state(offline=False, path=self.gh_stub(issues=4, bugs=2))
        self.assertEqual(state["github"]["open_bugs"], 2)
        self.assertEqual(self.runs(state), ["af-grilling", 'gh issue list --search "type:Bug" --state open'])
        self.assertIn("2 open bug(s)", state["next"][1]["why"])
        self.assertEqual(state["github"]["open_deferred"], 0)
        self.assertEqual(self.gates(state), {})

    def jira(self) -> None:
        """The Jira overlay on (core FR-49): the bot's report reaches the router (spec 449)."""
        self.write(".factory/factory.yaml", PROFILE.format(kind="product", stacks="[react]")
                   + "external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: FIN\n  label: af-demo\n")

    TRACKER_RUN = {"databaseId": 7, "conclusion": "failure", "event": "schedule", "headBranch": "develop",
                   "updatedAt": "2026-12-10T08:17:00Z", "url": "https://github.com/demo/app/actions/runs/7"}

    def test_tracker_alarms_come_first_and_warnings_after_the_reopened_alarm(self) -> None:  # spec 449 FR-004, FR-005
        self.p1()
        self.jira()
        report = {"mode": "full", "alarms": ["FIN-3: the fuse stopped its corrections"], "warnings": ["FIN-9: no label"]}
        state = self.state(offline=False, path=self.gh_stub(issues=4, bugs=2, tracker_runs=[self.TRACKER_RUN],
                                                            tracker_report=report))
        tracker = state["github"]["tracker"]
        self.assertEqual((tracker["alarms"], tracker["warnings"], tracker["run"]["number"], tracker["reason"]),
                         (report["alarms"], report["warnings"], 7, None))
        self.assertEqual(self.runs(state)[:3], ["af-factory", "af-grilling", "af-factory"])
        self.assertIn("alarm: tracker-sync reports 1 alarm(s)", state["next"][0]["why"])
        self.assertIn("FIN-3: the fuse", state["next"][0]["why"])
        self.assertIn("warns about 1 thing(s)", state["next"][2]["why"])
        self.assertEqual(state["next"][3]["run"], 'gh issue list --search "type:Bug" --state open')

    def test_tracker_unknown_is_never_none(self) -> None:  # spec 449 FR-004
        self.p1()
        self.jira()
        state = self.state(offline=False, path=self.gh_stub(tracker_runs=[self.TRACKER_RUN]))
        tracker = state["github"]["tracker"]
        self.assertEqual((tracker["alarms"], tracker["warnings"]), (None, None))
        self.assertIn("no report", tracker["reason"])
        self.assertIn("alarms are unknown", state["next"][0]["why"])
        self.feature_branch()  # on a work branch too, before the step (FR-005)
        state = self.state(offline=False, path=self.gh_stub(tracker_runs=[self.TRACKER_RUN]))
        self.assertIn("alarms are unknown", state["next"][0]["why"])
        self.git("checkout", "-q", "develop")
        no_bot_run = ("no finished tracker-sync run of the bot (issues, schedule or workflow_dispatch, not cancelled) "
                      "among the latest 20")  # core ADR-0110
        for runs, reason in ((None, "no tracker-sync workflow"), ([], no_bot_run)):
            with self.subTest(reason=reason):  # the bot has not run: no entry
                state = self.state(offline=False, path=self.gh_stub(tracker_runs=runs))
                self.assertEqual(state["github"]["tracker"]["reason"], reason)
                self.assertEqual(self.runs(state), ["af-grilling"])

    def test_tracker_is_null_without_the_overlay_or_offline(self) -> None:
        self.p1()
        self.assertIsNone(self.state(offline=False, path=self.gh_stub(tracker_runs=[self.TRACKER_RUN]))["github"]["tracker"])
        self.jira()
        self.assertIsNone(self.state()["github"]["tracker"])

    def test_open_deferred_findings_are_named_and_gate_the_stage(self) -> None:
        # core ADR-0054: counted by the title prefix, named after the bugs, due at the stage move
        self.p1()
        state = self.state(offline=False, path=self.gh_stub(issues=5, bugs=1, deferred=2))
        self.assertEqual(state["github"]["open_deferred"], 2)
        self.assertEqual(self.runs(state), ["af-grilling", 'gh issue list --search "type:Bug" --state open',
                                            DEFERRED_LIST])
        self.assertIn("2 open deferred-findings issue(s)", state["next"][2]["why"])
        self.assertIn("next stage move", state["next"][2]["why"])
        self.assertEqual(self.gates(state), {"deferred-findings": "stage"})
        self.assertIn("2 open deferred-findings issue(s)", state["gates"][0]["reason"])

    def test_deferred_findings_are_unknown_after_a_later_gh_error(self) -> None:
        # the issue list was read, then gh answered garbage: no count, no entry, no gate (FR-001)
        self.p1()
        self.feature_branch()
        state = self.state(offline=False, path=self.gh_stub(issues=2, deferred=1, raw="{"))
        self.assertFalse(state["github"]["available"])
        self.assertIsNone(state["github"]["open_deferred"])
        self.assertNotIn("deferred-findings", self.gates(state))

    def test_deferred_findings_without_issue_types_are_still_counted(self) -> None:
        self.p1()
        state = self.state(offline=False, path=self.gh_stub(issues=3, deferred=1, untyped=True))
        self.assertIsNone(state["github"]["open_bugs"])
        self.assertEqual(state["github"]["open_deferred"], 1)
        self.assertEqual(self.gates(state), {"deferred-findings": "stage"})

    def test_no_ready_item_names_roadmap(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap(now="| US-01 | Walking skeleton | FR-01, FR-02 | – | done | #3 | – |\n", next_="")
        self.commit("seed")
        self.assertEqual(self.runs(self.state()), ["af-roadmap"])

    def test_due_clarification_is_a_gate_and_names_product_grilling(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap(next_="| E2 | Variants | FR-02 | – | needs-clarification | – | versions or variants? decide-at: P1 |\n",
                     now="| US-01 | Walking skeleton | FR-01 | – | ready | #3 | – |\n")
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["roadmap"]["due"], [{"decide_at": "P1", "id": "E2"}])
        self.assertEqual(self.gates(state), {"clarification-due": "specify"})
        self.assertEqual(self.runs(state)[0], "af-grilling")

    def test_later_decision_is_not_due(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"), ("FR-02", "accepted"))
        self.roadmap(next_="| E2 | Variants | FR-02 | – | needs-clarification | – | decide-at: P3 |\n",
                     now="| US-01 | Walking skeleton | FR-01 | – | ready | #3 | – |\n")
        self.commit("seed")
        self.assertEqual(self.state()["roadmap"]["due"], [])

    def test_invalid_roadmap_is_a_gate_not_a_failure(self) -> None:
        self.product()
        self.sources(1)
        self.register(("FR-01", "accepted"))
        self.write("docs/roadmap.md", "# Roadmap\n\n## Stage\n- Current: P9\n")
        self.commit("seed")
        state = self.state()
        self.assertTrue(state["roadmap"]["errors"])
        self.assertIn("roadmap-invalid", self.gates(state))

    def test_incoming_files_are_a_gate_and_name_intake_first(self) -> None:
        self.p1()
        self.write("docs/sources/incoming/offer.pdf", "x")
        state = self.state()
        self.assertEqual(state["sources"]["incoming"], ["docs/sources/incoming/offer.pdf"])
        self.assertEqual(self.gates(state), {"incoming-sources": "new-work"})
        self.assertEqual(self.runs(state)[0], "af-intake")
        self.assertEqual(state["branch"]["uncommitted"], 1)


class ProfileProvides(Base):
    """What the stacks provide is read as CI Roadmap reads it (spec 193, core ADR-0047): from
    `.factory/capabilities.json`, unknown (the full stage list) when it is missing or invalid."""

    def check_unknown(self, content: str | None) -> None:
        self.p1()
        path = self.root / ".factory/capabilities.json"
        if content is None:
            path.unlink()
        else:
            self.write(".factory/capabilities.json", content)
        self.commit("capabilities")
        state = self.state()
        self.assertIsNone(state["profile"]["provides"])
        self.assertEqual((state["stage"]["current"], state["stage"]["reason"]), ("P1", None))
        self.assertEqual(state["roadmap"]["errors"], [])

    def test_missing_file_keeps_the_full_list(self) -> None:
        self.check_unknown(None)

    def test_invalid_file_keeps_the_full_list(self) -> None:
        self.check_unknown('{"provides": "ui"}\n')

    def test_without_ui_the_prototype_stages_go(self) -> None:
        self.p1()
        self.product(provides=("api",), stacks="[fastapi]")
        self.commit("profile")
        state = self.state()
        self.assertEqual(state["profile"]["provides"], ["api"])
        self.assertEqual(state["stage"]["reason"], "Current 'P1' is not a stage of provides: [api]")


class CoreIssueGates(Base):
    """In core both issue gates run: the type, and the parent of a Now item (core ADR-0044)."""

    def setUp(self) -> None:
        super().setUp()
        self.core()
        self.commit("seed")

    def test_type_gate_runs_in_core(self) -> None:
        self.git("switch", "-q", "-c", "fix/66-doc-ids")
        self.commit("fix work")
        view = {"number": 66, "issueType": {"name": "User Story"}, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertIn("issue-type-mismatch", self.gates(state))

    def test_parent_gate_runs_in_core(self) -> None:
        self.git("switch", "-q", "-c", "chore/191-release")
        self.commit("release work")
        view = {"number": 191, "issueType": {"name": "Task"}, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertEqual(self.gates(state), {"issue-parent-mismatch": "pr"})
        self.assertIn("current epic E2 is #182", state["gates"][0]["reason"])
        view["parent"] = 182
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertEqual(self.gates(state), {})


class FeatureSteps(Base):
    def setUp(self) -> None:
        super().setUp()
        self.p1()
        self.feature_branch()

    def assertStep(self, step: str, runs: list[str]) -> dict:
        state = self.state()
        self.assertEqual(state["step"], step, state)
        self.assertEqual(self.runs(state), runs)
        return state

    def test_branch_facts(self) -> None:
        state = self.state()
        self.assertEqual({k: state["branch"][k] for k in ("name", "type", "issue", "base", "target")},
                         {"name": "feat/4-edit-formulas", "type": "feat", "issue": 4, "base": "develop", "target": "develop"})

    def test_specify(self) -> None:
        state = self.assertStep("specify", ["af-grilling", "speckit-specify"])
        self.assertIsNone(state["feature"])

    def test_clarify_plan(self) -> None:
        self.spec("spec.md")
        state = self.assertStep("clarify-plan", ["speckit-clarify", "speckit-plan"])
        self.assertEqual(state["feature"]["directory"], "specs/004-edit-formulas")
        self.assertEqual(state["feature"]["artefacts"], {"plan": False, "review": False, "spec": True, "tasks": False})

    def test_tasks(self) -> None:
        self.spec("spec.md", "plan.md")
        self.assertStep("tasks", ["speckit-tasks"])

    def test_analyze_implement(self) -> None:
        self.spec("spec.md", "plan.md", "tasks.md")
        state = self.assertStep("analyze-implement", ["speckit-analyze", "speckit-implement"])
        self.assertEqual(state["feature"]["tasks"], {"done": 0, "total": 2})

    def test_implement(self) -> None:
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n- [ ] T002 b\n")
        self.assertStep("implement", ["speckit-implement"])

    def test_review_missing(self) -> None:
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n- [X] T002 b\n")
        self.commit("feat: #4 x")
        state = self.assertStep("review", ["af-code-review"])
        self.assertEqual(self.gates(state), {"review-missing": "pr"})

    def review(self, findings: str = "No findings.\n") -> str:
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n")
        sha = self.commit("feat: #4 x")
        self.write("specs/004-edit-formulas/review.md",
                   f"# Review record\n\n## Round 1 – 2026-12-01 – `{sha}`\n\nAxes: spec, standards\n\n{findings}\nVerdict: x\n")
        self.commit("chore: #4 record review round 1")
        return sha

    def test_review_blocking(self) -> None:
        self.review(FINDINGS + "| R1-1 | P1 | spec | a.py:1 | FR-02 | x | open |\n| R1-2 | P3 | spec | a.py:2 | – | y | open |\n")
        state = self.assertStep("review", ["af-code-review"])
        self.assertEqual(state["feature"]["review"], {"blocking": ["R1-1"], "covers_head": True, "round": 1})
        self.assertEqual(self.gates(state), {"review-blocking": "pr"})

    def test_commit_after_review_needs_a_new_round(self) -> None:
        self.review()
        self.write("src/a.py", "x = 1\n")
        self.commit("feat: #4 more")
        state = self.assertStep("review", ["af-code-review"])
        self.assertFalse(state["feature"]["review"]["covers_head"])

    def test_execution_record_after_review_keeps_the_round(self) -> None:  # ADR-0096, spec 238 US1/4
        self.review()
        self.write("specs/004-edit-formulas/usage.json", "{}\n")
        self.commit("chore: #4 record the execution record")
        self.assertTrue(self.state()["feature"]["review"]["covers_head"])
        self.write("specs/004-edit-formulas/usage.json", "{\"x\": 1}\n")
        self.write("src/a.py", "x = 1\n")
        self.commit("chore: #4 record the execution record")
        self.assertFalse(self.state()["feature"]["review"]["covers_head"])

    def test_merge_with_an_edit_after_review_needs_a_new_round(self) -> None:
        self.review()
        self.git("switch", "-q", "develop")
        self.write("docs/b.md", "from develop\n")
        self.commit("docs: #5 other")
        self.git("switch", "-q", "feat/4-edit-formulas")
        self.git("merge", "-q", "--no-edit", "develop")
        self.assertTrue(self.state()["feature"]["review"]["covers_head"])  # a clean merge keeps the round (ADR-0071)
        self.git("switch", "-q", "develop")
        self.write("docs/c.md", "more\n")
        self.commit("docs: #5 more")
        self.git("switch", "-q", "feat/4-edit-formulas")
        self.git("merge", "-q", "--no-commit", "develop")
        self.write("src/a.py", "edited in the merge\n")
        self.git("add", "-A")
        self.git("commit", "-q", "--no-edit")
        self.assertFalse(self.state()["feature"]["review"]["covers_head"])

    def test_pr_offline(self) -> None:
        self.review()
        state = self.assertStep("pr", ["af-pr"])
        self.assertEqual(state["github"], {"available": False, "consistency": None, "consistency_reason": None, "develop": None, "issue": None,
                                       "open_bugs": None,
                                           "open_deferred": None, "open_issues": None,
                                           "open_pull_requests": None, "pull_request": None, "reason": "offline",
                                           "reopened": None, "tracker": None, "withdrawn": None})

    def test_pr_without_pull_request(self) -> None:
        self.review()
        state = self.state(offline=False, path=self.gh_stub(pr=None, prs=2, issues=5))
        self.assertEqual(state["step"], "pr")
        self.assertEqual(state["github"]["available"], True)
        self.assertEqual(state["github"]["open_pull_requests"], 2)
        self.assertEqual(state["github"]["open_issues"], 5)
        self.assertEqual(state["github"]["open_bugs"], 0)
        self.assertIsNone(state["github"]["issue"])

    def test_issue_type_mismatch_is_a_gate(self) -> None:
        self.review()
        view = {"number": 4, "issueType": {"name": "Bug"}, "parent": {"number": 2}}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertEqual(state["github"]["issue"], {"number": 4, "parent": 2, "type": "Bug"})
        self.assertEqual(self.gates(state), {"issue-type-mismatch": "pr"})
        self.assertIn("feat/ branch takes User Story or Task", state["gates"][0]["reason"])

    def test_issue_parent_mismatch_is_a_gate(self) -> None:
        self.review()
        view = {"number": 4, "issueType": {"name": "User Story"}, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertEqual(self.gates(state), {"issue-parent-mismatch": "pr"})
        self.assertIn("current epic E1 is #2", state["gates"][0]["reason"])
        view["parent"] = {"number": 2}
        self.assertEqual(self.gates(self.state(offline=False, path=self.gh_stub(view=view))), {})

    def test_gh_without_issue_types_counts_issues_only(self) -> None:
        self.review()
        view = {"number": 4, "issueType": {"name": "Bug"}, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(issues=3, bugs=1, untyped=True, view=view))
        self.assertTrue(state["github"]["available"])
        self.assertEqual(state["github"]["open_issues"], 3)
        self.assertIsNone(state["github"]["open_bugs"])
        self.assertIsNone(state["github"]["issue"])
        self.assertEqual(self.gates(state), {})

    # withdrawn work (core spec 418, FR-51, ADR-0082)

    RECORD = "Withdrawn by @maintainer (on behalf of the product owner): cancelled\n\n<!-- af-withdrawn -->\n"

    def withdrawn_view(self, **fields) -> dict:
        return {"number": 4, "issueType": {"name": "User Story"}, "parent": {"number": 2}, "state": "OPEN",
                "stateReason": None, "body": "", "comments": [], **fields}

    def test_issue_closed_as_not_planned_is_withdrawn(self) -> None:  # AC US1/1
        self.review()
        state = self.state(offline=False, path=self.gh_stub(view=self.withdrawn_view(state="CLOSED", stateReason="NOT_PLANNED")))
        self.assertEqual(self.gates(state), {"withdrawn": "pr", "withdrawn-merge": "merge"})
        self.assertEqual(state["github"]["withdrawn"], {"issue": 4, "signal": "not-planned",
                                                        "detail": "#4 is closed as not planned", "more": 0})
        self.assertIn("the work on issue #4 is withdrawn: #4 is closed as not planned", state["gates"][0]["reason"])

    def test_row_dropped_on_develop_not_on_the_branch(self) -> None:  # AC US1/2
        self.git("switch", "-q", "develop")
        self.roadmap(now=NOW_P1.replace("| ready | #4 | – |", "| dropped | #4 | Withdrawn by @m: x |"))
        self.commit("drop US-02")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "feat/4-edit-formulas")
        self.review()
        state = self.state(offline=False, path=self.gh_stub(view=self.withdrawn_view()))
        self.assertIn("withdrawn", self.gates(state))
        self.assertEqual(state["github"]["withdrawn"]["signal"], "dropped")
        self.assertIn("the roadmap row US-02 of #4 is dropped on develop", state["github"]["withdrawn"]["detail"])

    def test_reopened_issue_with_a_record_stays_withdrawn_and_alarms(self) -> None:  # AC US1/3
        self.review()
        view = self.withdrawn_view(stateReason="REOPENED", comments=[{"body": self.RECORD}])
        commented = [{"number": 4, "title": "US-02 Edit formulas", "comments": [{"body": self.RECORD}]},
                     {"number": 7, "title": "Quoted", "comments": [{"body": "> Withdrawn by @x: no marker"}]}]
        state = self.state(offline=False, path=self.gh_stub(view=view, commented=commented))
        self.assertEqual(self.gates(state), {"withdrawn": "pr", "withdrawn-merge": "merge"})
        self.assertEqual(state["github"]["withdrawn"]["signal"], "record")
        self.assertIn("Withdrawn by @maintainer (on behalf of the product owner): cancelled", state["gates"][0]["reason"])
        self.assertEqual(state["github"]["reopened"], [{"number": 4, "title": "US-02 Edit formulas"}])
        self.assertEqual(state["step"], "withdrawn")
        self.assertEqual(self.runs(state), ["af-factory"])
        self.assertIn("the work on issue #4 is withdrawn", state["next"][0]["why"])
        self.git("switch", "-q", "develop")  # on develop the alarm stands beside the next work
        state = self.state(offline=False, path=self.gh_stub(commented=commented))
        alarm = next(entry for entry in state["next"] if "reopened" in entry["why"])
        self.assertEqual(alarm["run"], "af-factory")
        self.assertIn("withdrawn issue(s) #4 reopened", alarm["why"])

    def test_withdrawn_intake_issue(self) -> None:  # AC US1/4
        self.review()
        intake = {"number": 1, "state": "CLOSED", "stateReason": "COMPLETED", "body": "", "comments": [{"body": self.RECORD}]}
        state = self.state(offline=False, path=self.gh_stub(view=self.withdrawn_view(body="From #1\n\nSteps"), views={1: intake}))
        self.assertEqual(state["github"]["withdrawn"]["signal"], "intake-record")
        self.assertIn("its intake issue: #1 carries the withdrawal record", state["gates"][0]["reason"])

    def test_unreadable_intake_issue_is_named_not_read_as_withdrawn(self) -> None:
        self.review()
        state = self.state(offline=False, path=self.gh_stub(view=self.withdrawn_view(body="From #1\n\nSteps"), unreadable=(1,)))
        self.assertIsNone(state["github"]["withdrawn"])
        self.assertEqual(self.gates(state), {})
        self.assertTrue(state["github"]["available"])
        self.assertEqual(state["github"]["reason"], "intake issue of #4 unreadable, its withdrawal is unknown: "
                                                    "gh issue view 1: HTTP 502: Bad Gateway")
        closed = self.withdrawn_view(body="From #1", state="CLOSED", stateReason="NOT_PLANNED")
        state = self.state(offline=False, path=self.gh_stub(view=closed, unreadable=(1,)))
        self.assertEqual(state["github"]["withdrawn"]["signal"], "not-planned")  # its own signals still count
        self.assertIn("withdrawn", self.gates(state))

    def test_a_sync_branch_is_not_checked(self) -> None:  # review R1-5: the merge train skips sync/ heads too
        self.git("switch", "-q", "-c", "sync/9-core-v0.4.0")
        self.commit("chore: #9 sync core")
        closed = self.withdrawn_view(number=9, state="CLOSED", stateReason="NOT_PLANNED", issueType={"name": "Task"})
        state = self.state(offline=False, path=self.gh_stub(view=closed))
        self.assertIsNone(state["github"]["withdrawn"])
        self.assertNotIn("withdrawn", self.gates(state))

    def test_no_signal_and_offline_raise_nothing(self) -> None:  # AC US1/6, edge case offline
        self.review()
        state = self.state(offline=False, path=self.gh_stub(view=self.withdrawn_view()))
        self.assertIsNone(state["github"]["withdrawn"])
        self.assertEqual(state["github"]["reopened"], [])
        self.assertEqual(self.gates(state), {})
        self.assertEqual(self.gates(self.state()), {})

    def test_failed_issue_view_is_named(self) -> None:
        self.review()
        state = self.state(offline=False, path=self.gh_stub(view_error="HTTP 502: Bad Gateway"))
        self.assertTrue(state["github"]["available"])
        self.assertIsNone(state["github"]["issue"])
        self.assertEqual(state["github"]["reason"], "gh issue view 4: HTTP 502: Bad Gateway")
        self.assertEqual(self.gates(state), {})

    def test_fix_branch_takes_a_bug(self) -> None:
        self.git("switch", "-q", "-c", "fix/9-share-decimals")
        self.commit("fix work")
        view = {"number": 9, "issueType": {"name": "User Story"}, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertIn("issue-type-mismatch", self.gates(state))
        self.assertIn("fix/ branch takes Bug", next(g for g in state["gates"] if g["id"] == "issue-type-mismatch")["reason"])
        view["issueType"] = {"name": "Bug"}
        self.assertNotIn("issue-type-mismatch", self.gates(self.state(offline=False, path=self.gh_stub(view=view))))

    def test_issue_without_type_passes(self) -> None:
        self.review()
        view = {"number": 4, "issueType": None, "parent": None}
        state = self.state(offline=False, path=self.gh_stub(view=view))
        self.assertEqual(state["github"]["issue"]["type"], None)
        self.assertEqual(self.gates(state), {})

    def pr(self, state: str, *conclusions: tuple[str, str]) -> dict:
        self.review()
        rollup = [{"status": status, "conclusion": conclusion} for status, conclusion in conclusions]
        return self.state(offline=False, path=self.gh_stub(pr={"number": 70, "state": state, "statusCheckRollup": rollup,
                                                             "baseRefName": "develop"}))

    def test_ci_failing(self) -> None:
        state = self.pr("OPEN", ("COMPLETED", "SUCCESS"), ("COMPLETED", "FAILURE"))
        self.assertEqual(state["step"], "ci")
        self.assertEqual(state["github"]["pull_request"], {"base": "develop", "checks": "failure", "number": 70, "state": "open"})
        self.assertEqual(self.gates(state), {"checks-failing": "merge"})

    def test_ci_pending(self) -> None:
        state = self.pr("OPEN", ("COMPLETED", "SUCCESS"), ("IN_PROGRESS", ""))
        self.assertEqual(state["step"], "ci")
        self.assertEqual(state["github"]["pull_request"]["checks"], "pending")

    def test_merge(self) -> None:
        state = self.pr("OPEN", ("COMPLETED", "SUCCESS"), ("COMPLETED", "SKIPPED"))
        self.assertEqual(state["step"], "merge")
        self.assertEqual(self.runs(state), ["af-merge"])

    def test_done(self) -> None:
        state = self.pr("MERGED", ("COMPLETED", "SUCCESS"))
        self.assertEqual(state["step"], "done")
        self.assertEqual(self.runs(state), ["af-factory"])

    def test_product_feature_without_a_roadmap_is_a_gate(self) -> None:
        self.git("switch", "-q", "develop")
        self.git("rm", "-q", "docs/roadmap.md")
        self.commit("no roadmap yet")
        self.feature_branch("feat/9-early")
        state = self.state()
        self.assertEqual(self.gates(state), {"not-in-roadmap": "specify"})
        self.assertIn("no docs/roadmap.md", state["gates"][0]["reason"])

    def test_a_row_only_on_the_branch_does_not_open_the_gate(self) -> None:  # spec 593 US4, core ADR-0109
        self.git("switch", "-q", "develop")
        self.feature_branch("feat/9-reports")
        row = "| US-03 | Reports | FR-02 | US-01 | ready | #9 | – |\n"
        self.roadmap(now=NOW_P1 + row)
        self.commit("the row travels with the work")
        state = self.state()
        self.assertEqual(self.gates(state), {"not-in-roadmap": "specify"})
        self.assertIn("issue #9 is in no roadmap item on develop", state["gates"][0]["reason"])
        self.git("switch", "-q", "develop")
        self.roadmap(now=NOW_P1 + row)
        self.commit("the row lands on develop first")  # moves origin/develop too
        self.git("switch", "-q", "feat/9-reports")
        self.assertNotIn("not-in-roadmap", self.gates(self.state()))
        self.roadmap()  # the branch drops its copy of the row: develop's roadmap still names the issue
        self.commit("branch without the row")
        self.assertNotIn("not-in-roadmap", self.gates(self.state()))

    def test_the_gate_reads_origin_develop_before_local_develop(self) -> None:  # spec 593 FR-011
        self.git("switch", "-q", "develop")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")  # origin/develop: no row for #9
        self.roadmap(now=NOW_P1 + "| US-03 | Reports | FR-02 | US-01 | ready | #9 | – |\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "local develop only")  # not pushed: origin/develop stays behind
        self.feature_branch("feat/9-reports")
        self.assertEqual(self.gates(self.state()), {"not-in-roadmap": "specify"})

    def test_no_roadmap_on_develop_is_a_gate_even_with_one_on_the_branch(self) -> None:  # spec 593 US4/3
        self.git("switch", "-q", "develop")
        self.git("rm", "-q", "docs/roadmap.md")
        self.commit("no roadmap yet")
        self.feature_branch("feat/4-formulas-again")
        self.roadmap()
        self.commit("the roadmap only on the branch")
        state = self.state()
        self.assertEqual(self.gates(state), {"not-in-roadmap": "specify"})
        self.assertIn("there is no docs/roadmap.md on develop", state["gates"][0]["reason"])

    def test_feature_outside_roadmap_is_a_gate(self) -> None:
        self.git("switch", "-q", "develop")
        self.feature_branch("feat/9-unplanned")
        state = self.state()
        self.assertEqual(self.gates(state), {"not-in-roadmap": "specify"})

    def test_spec_directory_named_after_another_issue_is_the_feature(self) -> None:
        # CI does not compare the name with the issue, so neither does the router (F1.19 B-1)
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n", directory="specs/011-edit-formulas")
        sha = self.commit("feat: #4 x")
        self.write("specs/011-edit-formulas/review.md", f"# R\n\n## Round 1 – 2026-12-01 – `{sha}`\n\nNo findings.\n\nVerdict: pass\n")
        self.commit("chore: #4 record review round 1")
        state = self.assertStep("pr", ["af-pr"])
        self.assertEqual(state["feature"]["directory"], "specs/011-edit-formulas")
        self.assertEqual(state["gates"], [])

    def test_spec_without_sources_is_a_gate(self) -> None:
        self.spec("plan.md", "tasks.md", tasks="- [x] T001 a\n")
        self.write("specs/004-edit-formulas/spec.md", "# spec\n")
        sha = self.commit("feat: #4 x")
        self.write("specs/004-edit-formulas/review.md", f"# R\n\n## Round 1 – 2026-12-01 – `{sha}`\n\nNo findings.\n\nVerdict: pass\n")
        self.commit("chore: #4 record review round 1")
        state = self.state()
        self.assertEqual(self.gates(state), {"spec-artefacts": "pr"})
        self.assertIn("no '## Sources' section", state["gates"][0]["reason"])

    def test_two_new_spec_directories_are_a_gate(self) -> None:
        self.spec("spec.md", "plan.md", "tasks.md")
        self.spec("spec.md", "plan.md", "tasks.md", directory="specs/005-other")
        state = self.state()
        self.assertEqual(state["feature"]["directory"], "specs/004-edit-formulas")
        self.assertIn("more than one new spec directory", state["gates"][0]["reason"])

    def test_missing_artefacts_are_reported_before_the_pull_request(self) -> None:
        self.spec("spec.md")
        state = self.assertStep("clarify-plan", ["speckit-clarify", "speckit-plan"])
        self.assertEqual(self.gates(state), {"spec-artefacts": "pr"})
        self.assertIn("missing plan.md (and 1 more)", state["gates"][0]["reason"])

    def test_old_spec_directory_is_not_the_feature(self) -> None:
        self.git("switch", "-q", "develop")
        self.write("specs/004-old/spec.md", "old\n")
        self.commit("old feature")
        self.git("switch", "-q", "-C", "feat/4-edit-formulas")
        self.assertStep("specify", ["af-grilling", "speckit-specify"])

    def test_closed_pull_request_means_a_new_one(self) -> None:
        state = self.pr("CLOSED", ("COMPLETED", "SUCCESS"))
        self.assertEqual((state["step"], self.runs(state)), ("pr", ["af-pr"]))

    def test_status_context_state(self) -> None:
        self.review()
        path = self.gh_stub(pr={"number": 70, "state": "OPEN", "statusCheckRollup": [{"state": "ERROR"}]})
        state = self.state(offline=False, path=path)
        self.assertEqual(state["github"]["pull_request"]["checks"], "failure")

    def test_pr_list_error_makes_github_unavailable(self) -> None:
        state = self.state(offline=False, path=self.gh_stub(head_error="HTTP 502: Bad Gateway", prs=1, issues=1))
        self.assertEqual(state["github"], {"available": False, "consistency": None, "consistency_reason": None, "develop": None, "issue": None,
                                       "open_bugs": None,
                                           "open_deferred": None, "open_issues": None,
                                           "open_pull_requests": None, "pull_request": None,
                                           "reason": "HTTP 502: Bad Gateway",
                                           "reopened": None, "tracker": None, "withdrawn": None})
        self.assertEqual(state["step"], "specify")

    def test_no_checks_yet(self) -> None:
        state = self.pr("OPEN")
        self.assertEqual((state["step"], state["github"]["pull_request"]["checks"]), ("ci", "none"))
        self.assertIn("no check has reported yet", state["next"][0]["why"])

    def test_null_state_makes_github_unavailable(self) -> None:
        self.review()
        state = self.state(offline=False, path=self.gh_stub(raw='[{"number": 70, "state": null, "statusCheckRollup": []}]'))
        self.assertFalse(state["github"]["available"])

    def test_invalid_json_makes_github_unavailable(self) -> None:
        state = self.state(offline=False, path=self.gh_stub(raw="not json"))
        self.assertFalse(state["github"]["available"])
        self.assertIn("unexpected gh output", state["github"]["reason"])


class OtherBranches(Base):
    def p0_docs_branch(self, status: str) -> dict:
        """A product at P0 (no roadmap) on the docs/ branch that records its requirement rows."""
        self.product()
        self.sources(1)
        self.commit("seed")
        self.feature_branch("docs/5-product-requirements")
        self.register(("FR-01", status))
        self.commit("docs: #5 record the requirements")
        return self.state()

    def test_p0_docs_branch_with_proposed_rows_names_their_acceptance_before_the_pull_request(self) -> None:
        state = self.p0_docs_branch("proposed")  # C-6 (#203)
        self.assertEqual((state["branch"]["path"], state["step"]), ("lean", "lean"))
        self.assertEqual(self.runs(state), ["af-requirements", "af-pr"])
        self.assertIn("FR-01", state["next"][0]["why"])

    def test_p0_docs_branch_with_accepted_rows_names_the_roadmap_before_the_pull_request(self) -> None:
        state = self.p0_docs_branch("accepted")
        self.assertEqual(self.runs(state), ["af-roadmap", "af-pr"])

    def test_docs_branch_with_a_roadmap_names_only_the_pull_request(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        self.write("docs/tech.md", "x\n")
        self.commit("docs: #5 x")
        self.assertEqual(self.runs(self.state()), ["af-pr"])

    def test_chore_branch_with_only_docs_changes_is_lean(self) -> None:
        self.p1()
        self.feature_branch("chore/8-wording")
        self.write("docs/tech.md", "x\n")
        self.commit("docs: #8 wording")
        state = self.state()
        self.assertEqual((state["branch"]["path"], state["step"]), ("lean", "lean"))
        self.assertIsNone(state["feature"])

    def test_non_ascii_docs_file_keeps_the_lean_path(self) -> None:  # spec 352 US1, #203 E-3
        self.p1()
        self.git("config", "core.quotepath", "true")
        self.feature_branch("docs/5-sources")
        self.write("docs/sources/Wymagania – wersja ł.md", "x\n")
        self.commit("docs: #5 x")
        state = self.state()
        self.assertEqual((state["branch"]["path"], state["step"]), ("lean", "lean"))
        self.assertEqual(state["branch"]["changed"], 1)

    def test_docs_branch_changing_scripts_takes_the_full_path(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        self.write("scripts/x.py", "print(1)\n")
        self.commit("docs: #5 x")
        state = self.state()
        self.assertEqual((state["branch"]["path"], state["branch"]["changed"]), ("full", 1))
        self.assertEqual(state["step"], "specify")
        self.assertEqual(self.gates(state), {"not-lean": "pr"})

    def test_docs_branch_on_the_full_path_has_no_not_lean_gate(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        self.write("scripts/x.py", "print(1)\n")
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n", directory="specs/005-fix-links")
        sha = self.commit("docs: #5 x")
        self.write("specs/005-fix-links/review.md", f"# R\n\n## Round 1 – 2026-12-01 – `{sha}`\n\nNo findings.\n\nVerdict: pass\n")
        self.commit("chore: #5 record review round 1")
        state = self.state()
        self.assertEqual((state["branch"]["path"], state["step"], state["gates"]), ("full", "pr", []))

    def test_editing_an_old_spec_directory_is_not_lean(self) -> None:
        self.p1()
        self.write("specs/001-old/spec.md", "old\n")
        self.commit("old feature")
        self.feature_branch("docs/5-fix-links")
        self.write("specs/001-old/spec.md", "changed\n")
        self.commit("docs: #5 edit an old spec")
        state = self.state()
        self.assertEqual(state["branch"]["path"], "full")
        self.assertEqual(self.gates(state), {"spec-artefacts": "pr"})
        self.assertIn("immutable", state["gates"][0]["reason"])

    def test_file_directly_under_specs_is_not_lean(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        self.write("specs/notes.md", "x\n")
        self.commit("docs: #5 a stray file")
        state = self.state()
        self.assertEqual(state["branch"]["path"], "full")
        self.assertEqual(self.gates(state), {"spec-artefacts": "pr"})

    def test_missing_base_is_a_gate(self) -> None:
        self.p1()
        self.git("branch", "-m", "develop", "trunk")
        self.git("update-ref", "-d", "refs/remotes/origin/develop")  # neither origin/develop nor develop
        self.git("switch", "-q", "-c", "docs/5-fix-links")
        self.write("scripts/x.py", "print(1)\n")
        self.commit("docs: #5 x")
        state = self.state()  # a product without origin/develop is in bootstrap first (#568); the gate still holds
        self.assertEqual((state["branch"]["path"], state["step"]), (None, "bootstrap"))
        self.assertEqual(self.gates(state), {"base-missing": "pr"})

    def test_no_merge_base_is_a_gate(self) -> None:
        self.p1()
        self.git("switch", "-q", "--orphan", "docs/5-unrelated")  # empties the tree: a new profile
        self.product()
        self.write("docs/tech.md", "x\n")
        self.commit("docs: #5 unrelated history")
        state = self.state()
        self.assertEqual((state["branch"]["changed"], state["branch"]["path"], state["step"]), (None, None, "no-base"))
        self.assertEqual(self.gates(state), {"base-missing": "pr"})
        self.assertIn("no merge base", state["gates"][0]["reason"])
        self.assertEqual(self.runs(state), ["git fetch --unshallow origin develop"])

    def test_hidden_files_in_incoming_are_not_sources(self) -> None:
        self.p1()
        self.write("docs/sources/incoming/.DS_Store", "x")
        state = self.state()
        self.assertEqual(state["sources"]["incoming"], [])
        self.assertEqual(state["gates"], [])

    def test_uncommitted_files_do_not_change_the_path(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        self.write("docs/tech.md", "x\n")
        self.commit("docs: #5 wording")
        self.write("scratch.py", "print(1)\n")
        state = self.state()
        self.assertEqual((state["branch"]["path"], state["branch"]["uncommitted"], state["step"]), ("lean", 1, "lean"))
        self.assertEqual(state["gates"], [])

    def test_hotfix_without_main_reports_no_base(self) -> None:
        self.p1()
        self.feature_branch("hotfix/7-crash")  # no main: the base is unknown
        self.write("specs/007-crash/spec.md", "s\n")
        self.commit("fix: #7 x")
        state = self.state()
        self.assertEqual((state["branch"]["changed"], state["branch"]["path"], state["feature"]), (None, None, None))
        self.assertEqual((state["step"], self.runs(state)), ("no-base", ["git fetch origin main"]))
        self.assertEqual(self.gates(state), {"base-missing": "pr"})

    def test_unborn_head_is_bootstrap(self) -> None:
        self.product()
        state = self.state()
        self.assertEqual((state["branch"]["name"], state["branch"]["head"]), ("develop", None))
        self.assertEqual((state["step"], self.runs(state)), ("bootstrap", ["docs/runbooks/bootstrap.md"]))
        self.assertIn("no commit yet", state["next"][0]["why"])

    def test_product_without_origin_is_bootstrap(self) -> None:
        self.p1()
        self.git("remote", "remove", "origin")
        state = self.state()
        self.assertEqual((state["step"], self.runs(state)), ("bootstrap", ["docs/runbooks/bootstrap.md"]))
        self.assertIn("no remote origin", state["next"][0]["why"])

    def test_product_without_origin_develop_is_bootstrap(self) -> None:
        """#568: the first push is the human's; until origin/develop exists the router leads back to it."""
        self.p1()
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        state = self.state()
        self.assertEqual((state["step"], self.runs(state)), ("bootstrap", ["docs/runbooks/bootstrap.md"]))
        self.assertTrue(state["next"][0]["why"].startswith("no origin/develop: "), state["next"][0]["why"])
        self.assertIn("runbook step 5", state["next"][0]["why"])

    def test_product_with_origin_develop_but_no_origin_main_is_not_bootstrap(self) -> None:
        """#568: main is af-setup's check at step 5, not the router's (a single-branch clone has no origin/main)."""
        self.p1()
        self.assertFalse(self.git("for-each-ref", "refs/remotes/origin/main"))
        self.assertNotEqual(self.state()["step"], "bootstrap")

    def test_core_without_origin_develop_is_never_bootstrap(self) -> None:
        self.core()
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        self.assertEqual(self.state()["step"], "no-feature")

    def test_core_is_never_bootstrap(self) -> None:
        self.core()
        self.git("remote", "remove", "origin")
        self.assertEqual(self.state()["step"], "no-feature")

    def test_lean_docs_branch(self) -> None:
        self.p1()
        self.feature_branch("docs/5-fix-links")
        state = self.state()
        self.assertEqual((state["step"], self.runs(state)), ("lean", ["af-pr"]))
        self.assertEqual(state["gates"], [])

    def test_spike_branch(self) -> None:
        self.p1()
        self.feature_branch("spike/6-try-x")
        state = self.state()
        self.assertEqual((state["step"], self.runs(state)), ("spike", ["af-adr", "af-requirements"]))

    def test_sync_branch(self) -> None:
        """spec 199 plan B.5: the branch of a sync pull request from core (ADR-0064)."""
        self.p1()
        self.feature_branch("sync/57-core-v0.2.0")
        state = self.state()
        self.assertEqual({k: state["branch"][k] for k in ("type", "issue", "base")}, {"type": "sync", "issue": 57, "base": "develop"})
        self.assertEqual((state["step"], self.runs(state)), ("sync", ["af-merge"]))

    def test_versioned_chore_branch_is_a_work_branch(self) -> None:
        """spec 203 US1: a slug with a version keeps its dots, as in the commit check."""
        self.p1()
        self.feature_branch("chore/204-release-v0.2.0")
        state = self.state()
        self.assertEqual({k: state["branch"][k] for k in ("type", "issue", "base")}, {"type": "chore", "issue": 204, "base": "develop"})
        self.assertNotEqual(state["step"], "no-feature")

    def test_sync_branch_of_another_form_is_a_sync_branch(self) -> None:
        """spec 203 Edge Cases: `sync/12-x` is a valid sync branch name (GR-GIT-003), never exempt."""
        self.p1()
        self.feature_branch("sync/12-x")
        state = self.state()
        self.assertEqual({k: state["branch"][k] for k in ("type", "issue")}, {"type": "sync", "issue": 12})

    def test_hotfix_base_is_main(self) -> None:
        self.p1()
        self.git("branch", "main")
        self.feature_branch("hotfix/7-crash")
        state = self.state()
        self.assertEqual(state["branch"]["base"], "main")
        self.assertEqual(state["step"], "specify")
        self.assertNotIn("not-in-roadmap", self.gates(state))

    def test_detached_head(self) -> None:
        self.p1()
        self.git("checkout", "-q", "--detach")
        state = self.state()
        self.assertIsNone(state["branch"]["name"])
        self.assertEqual(state["step"], "no-feature")
        self.assertEqual(self.runs(state), ["speckit-specify"])

    def test_branch_outside_the_pattern(self) -> None:
        self.p1()
        self.feature_branch("experiment")
        state = self.state()
        self.assertEqual((state["step"], state["branch"]["type"]), ("no-feature", None))

    def test_core_on_develop(self) -> None:
        self.core()
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["profile"]["kind"], "core")
        self.assertEqual(state["stage"], {"current": "KM2", "done_when": "every Now item is done",
                                          "gate": "KM3 – annotated tag v0.1.0 on main", "reason": None})
        self.assertEqual(state["roadmap"]["epic"], {"id": "E2", "issue": 182, "state": "in-progress"})
        self.assertEqual(state["roadmap"]["ready"], [{"id": "T-01", "issue": 191}])
        self.assertEqual(state["roadmap"]["errors"], [])
        self.assertIsNone(state["sources"])
        self.assertEqual(self.runs(state), ["af-grilling"])
        self.assertIn("T-01 (issue #191)", state["next"][0]["why"])

    def test_core_due_clarification_is_a_gate_and_names_epic_grilling(self) -> None:
        self.core()
        path = self.root / "docs/roadmap.md"
        path.write_text(path.read_text(encoding="utf-8").replace(
            "| E3 | Core v0.2.0 | FR-02 | E2 | planned | #183 | – |",
            "| E3 | Core v0.2.0 | FR-02 | E2 | needs-clarification | #183 | which gate? decide-at: KM2 |"), encoding="utf-8")
        self.commit("seed")
        state = self.state()
        self.assertEqual(state["roadmap"]["errors"], [])
        self.assertEqual(state["roadmap"]["due"], [{"decide_at": "KM2", "id": "E3"}])
        self.assertEqual(self.gates(state), {"clarification-due": "specify"})
        self.assertEqual(self.runs(state), ["af-grilling", "af-roadmap"])
        self.assertIn("epic level: settle E3, due at stage KM2", state["next"][0]["why"])
        path.write_text(path.read_text(encoding="utf-8").replace("decide-at: KM2", "decide-at: KM3"), encoding="utf-8")
        self.commit("later")
        self.assertEqual(self.state()["roadmap"]["due"], [])

    def test_core_without_a_ready_item_refreshes_the_plan(self) -> None:
        self.core(now="| US-01 | Core roadmap | FR-01 | – | in-progress | #184 | – |\n")
        self.commit("seed")
        self.assertEqual(self.runs(self.state()), ["af-roadmap"])

    def test_core_without_a_roadmap_or_with_errors(self) -> None:
        self.core(roadmap=False)
        self.commit("seed")
        state = self.state()
        self.assertEqual((state["stage"]["reason"], self.runs(state)), ("no docs/roadmap.md", ["af-roadmap"]))
        self.core(epic="ready")  # the epic must be in-progress once an item is done
        self.commit("bad roadmap")
        state = self.state()
        self.assertEqual(self.runs(state), ["af-roadmap"])
        self.assertEqual(self.gates(state), {"roadmap-invalid": "new-work"})

    def test_core_gates_the_stage_on_deferred_findings(self) -> None:
        # the gate holds at core's stage moves as at a product's (core ADR-0059)
        self.core()
        self.commit("seed")
        state = self.state(offline=False, path=self.gh_stub(issues=2, deferred=1))
        self.assertEqual(self.runs(state), ["af-grilling", DEFERRED_LIST])
        self.assertIn("due at the next stage move", state["next"][1]["why"])
        self.assertEqual(self.gates(state), {"deferred-findings": "stage"})
        self.assertIn("1 open deferred-findings issue(s)", state["gates"][0]["reason"])

    def test_core_has_no_deferred_gate_with_zero_or_unknown_findings(self) -> None:
        self.core()
        self.commit("seed")
        state = self.state(offline=False, path=self.gh_stub(issues=2))
        self.assertEqual(state["github"]["open_deferred"], 0)
        self.assertNotIn("deferred-findings", self.gates(state))
        state = self.state(offline=False, path=self.gh_stub(issues=2, deferred=1, fail="HTTP 502"))
        self.assertIsNone(state["github"]["open_deferred"])
        self.assertNotIn("deferred-findings", self.gates(state))

    def test_consistency_drift_gates_the_stage(self) -> None:
        """FR-47, ADR-0076 (spec 373 US3): drift against GitHub is a gate on the stage move."""
        self.core()
        self.commit("seed")
        issues = [[184, "closed", "completed", "User Story", False, "Core roadmap"],
                  [191, "closed", "completed", "Task", False, "Release v0.1.0"],
                  [295, "open", "", "Task", False, "Authorship"]]
        state = self.state(offline=False, path=self.gh_stub(issues=1, consistency={"issues": issues}))
        drift = state["github"]["consistency"]["drift"]
        self.assertEqual([(d["kind"], d["subject"]) for d in drift], [("row-behind", "T-01"), ("no-row", "#295")])
        self.assertEqual(self.gates(state), {"consistency": "stage"})
        reason = state["gates"][0]["reason"]
        self.assertIn("2 drift(s)", reason)
        self.assertIn("row-behind T-01: #191 is closed but the row is ready; fix: set T-01 done with af-roadmap", reason)
        self.assertIn("(and 1 more)", reason)

    def test_a_stale_claim_warns_and_never_gates(self) -> None:  # spec 593 US5, core ADR-0109
        self.core()
        self.commit("seed")
        issues = [[184, "closed", "completed", "User Story", False, "Core roadmap"],
                  [191, "open", "", "Task", False, "Release v0.1.0", 10, False, ["alice"]]]
        state = self.state(offline=False, path=self.gh_stub(issues=1, consistency={
            "issues": issues, "events": [["alice", "2020-01-06T09:00:00Z"]]}))
        consistency = state["github"]["consistency"]
        self.assertEqual((consistency["drift"], [(w["kind"], w["subject"]) for w in consistency["warnings"]]),
                         ([], [("stale-claim", "#191")]))
        self.assertNotIn("consistency", self.gates(state))

    def test_no_drift_no_gate_and_unknown_never_blocks(self) -> None:
        self.core()
        self.commit("seed")
        issues = [[184, "closed", "completed", "User Story", False, "Core roadmap"],
                  [191, "open", "", "Task", False, "Release v0.1.0"]]
        state = self.state(offline=False, path=self.gh_stub(issues=1, consistency={"issues": issues}))
        self.assertEqual(state["github"]["consistency"], {"drift": [], "skipped": [], "warnings": []})
        self.assertNotIn("consistency", self.gates(state))
        state = self.state(offline=False, path=self.gh_stub(issues=1))  # the stub fails the check's calls
        self.assertIsNone(state["github"]["consistency"])
        self.assertTrue(state["github"]["consistency_reason"])
        self.assertTrue(state["github"]["available"])
        self.assertNotIn("consistency", self.gates(state))
        self.assertIsNone(self.state()["github"]["consistency"])  # offline

    def test_core_feature_needs_a_roadmap_item(self) -> None:
        self.core()
        self.commit("seed")
        self.git("switch", "-q", "-c", "feat/12-router")
        self.assertEqual(self.gates(self.state()), {"not-in-roadmap": "specify"})
        self.git("switch", "-q", "-c", "feat/189-policies-readme")
        self.assertEqual(self.state()["gates"], [])


class Hotfix(Base):
    """spec 203 US3 scenarios 6–8, FR-007; plan D4; ADR-0065: two branches, develop first."""

    def setUp(self) -> None:
        super().setUp()
        self.p1()
        self.git("branch", "main")
        self.write("docs/later.md", "develop moved on\n")
        self.commit("docs: #3 develop only")
        self.git("switch", "-q", "-c", "hotfix/9-crash", "main")

    def reviewed(self) -> str:
        self.spec("spec.md", "plan.md", "tasks.md", tasks="- [x] T001 a\n", directory="specs/009-crash")
        self.write("src/a.py", "x = 9\n")
        sha = self.commit("fix: #9 stop the crash")
        self.write("specs/009-crash/review.md",
                   f"# Review record\n\n## Round 1 – 2026-12-07 – `{sha}`\n\nAxes: spec, standards\n\nNo findings.\n\nVerdict: pass\n")
        self.commit("chore: #9 record review round 1")
        return sha

    def test_target_of_each_type(self) -> None:
        for name, target in (("feat/4-x", "develop"), ("fix/5-x", "develop"), ("chore/6-x", "develop"),
                             ("docs/7-x", "develop"), ("refactor/8-x", "develop"), ("spike/10-x", None),
                             ("sync/57-core-v0.2.0", "develop"), ("hotfix/11-x", "develop")):
            with self.subTest(name=name):
                self.git("switch", "-q", "-c", name, "develop")
                self.assertEqual(self.state()["branch"]["target"], target)
        self.git("switch", "-q", "develop")
        self.assertIsNone(self.state()["branch"]["target"])

    def test_reviewed_hotfix_offline_goes_to_develop_first(self) -> None:
        self.reviewed()
        state = self.state()
        self.assertEqual((state["branch"]["base"], state["branch"]["target"]), ("main", "develop"))
        self.assertEqual(state["step"], "hotfix-develop")
        self.assertEqual(self.runs(state), ["git switch -c fix/9-crash && git merge origin/develop", "af-pr"])
        self.assertIn("never takes develop", state["next"][0]["why"])

    def test_reviewed_hotfix_without_a_merged_develop_pull_request(self) -> None:
        self.reviewed()
        merged = [{"number": 40, "headRefName": "fix/10-crash"}, {"number": 41, "headRefName": "hotfix/9"}]
        state = self.state(offline=False, path=self.gh_stub(merged=merged))
        self.assertEqual((state["branch"]["target"], state["step"]), ("develop", "hotfix-develop"))

    def test_reviewed_hotfix_after_the_develop_merge_goes_to_main(self) -> None:
        self.reviewed()
        state = self.state(offline=False, path=self.gh_stub(merged=[{"number": 41, "headRefName": "fix/9-crash"}]))
        self.assertEqual((state["branch"]["target"], state["step"]), ("main", "hotfix-main"))
        self.assertEqual(self.runs(state), ["af-pr", "af-merge"])
        self.assertIn("--hotfix", state["next"][1]["why"])

    def test_open_develop_pull_request_is_named(self) -> None:
        """R1-2: fix/<N>-<slug> already has an open pull request into develop: merge it, do not create the branch."""
        self.reviewed()
        state = self.state(offline=False, path=self.gh_stub(open_develop=[{"number": 40, "headRefName": "fix/10-x"},
                                                                         {"number": 41, "headRefName": "fix/9-crash"}]))
        self.assertEqual((state["branch"]["target"], state["step"], self.runs(state)), ("develop", "hotfix-develop", ["af-merge"]))
        self.assertIn("#41 (fix/9-crash)", state["next"][0]["why"])

    def test_gh_failure_is_named_in_the_step(self) -> None:
        """R1-8: GitHub cannot say whether the develop pull request is merged: the step says why."""
        self.reviewed()
        state = self.state(offline=False, path=self.gh_stub(base_error="gh: Server Error (HTTP 502)"))
        self.assertEqual((state["branch"]["target"], state["step"]), ("develop", "hotfix-develop"))
        self.assertIn("HTTP 502", state["next"][0]["why"])

    def test_open_pull_request_into_main_is_merged_with_hotfix(self) -> None:
        self.reviewed()
        pr = {"number": 50, "state": "OPEN", "baseRefName": "main",
              "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "SUCCESS"}]}
        state = self.state(offline=False, path=self.gh_stub(pr=pr, merged=[{"number": 41, "headRefName": "fix/9-crash"}]))
        self.assertEqual((state["step"], self.runs(state)), ("merge", ["af-merge"]))
        self.assertEqual(state["github"]["pull_request"]["base"], "main")
        self.assertIn("--hotfix", state["next"][0]["why"])

    def test_done_after_the_merge_into_main(self) -> None:
        self.reviewed()
        pr = {"number": 50, "state": "MERGED", "baseRefName": "main", "statusCheckRollup": []}
        state = self.state(offline=False, path=self.gh_stub(pr=pr, merged=[{"number": 41, "headRefName": "fix/9-crash"}]))
        self.assertEqual(state["step"], "done")

    def test_fix_branch_with_a_merge_of_develop_is_covered(self) -> None:
        self.reviewed()
        self.git("switch", "-q", "-c", "fix/9-crash")
        self.git("merge", "-q", "--no-edit", "develop")
        state = self.state()
        self.assertEqual((state["branch"]["type"], state["branch"]["target"]), ("fix", "develop"))
        self.assertEqual(state["feature"]["directory"], "specs/009-crash")
        self.assertTrue(state["feature"]["review"]["covers_head"])
        self.assertEqual(state["step"], "pr")


class CommandBehaviour(Base):
    def test_deterministic(self) -> None:
        self.p1()
        self.feature_branch()
        self.spec("spec.md")
        first = self.run_status()
        second = self.run_status()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)

    def test_missing_gh_is_not_an_error(self) -> None:
        self.p1()
        only_git = Path(self._tmp.name) / "only-git"
        only_git.mkdir()
        (only_git / "git").symlink_to(shutil.which("git"))
        state = self.state(offline=False, path=str(only_git))
        self.assertEqual(state["github"]["available"], False)
        self.assertIn("gh", state["github"]["reason"])

    def test_failing_gh_is_reported(self) -> None:
        self.p1()
        state = self.state(offline=False, path=self.gh_stub(fail="To get started with GitHub CLI, please run:  gh auth login"))
        self.assertEqual(state["github"]["available"], False)
        self.assertIn("gh auth login", state["github"]["reason"])

    def test_gh_timeout_makes_github_unavailable(self) -> None:
        import importlib.util
        from unittest import mock
        saved = (list(sys.path), sys.dont_write_bytecode)
        self.addCleanup(lambda: (setattr(sys, "path", saved[0]), setattr(sys, "dont_write_bytecode", saved[1])))
        spec = importlib.util.spec_from_file_location("factory_status_under_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        timeout = subprocess.TimeoutExpired(["gh"], module.GH_TIMEOUT)
        with mock.patch.object(module.subprocess, "run", side_effect=timeout):
            github = module.read_github({"name": "feat/4-x"}, offline=False)
        self.assertEqual(github["available"], False)
        self.assertEqual(github["reason"], f"gh did not answer within {module.GH_TIMEOUT} s")

    def test_text_output(self) -> None:
        self.p1()
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "--offline"],
                                env=ENV, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Stage: P1", result.stdout)
        self.assertIn("Next: af-grilling", result.stdout)

    def test_not_a_repository(self) -> None:
        empty = Path(self._tmp.name) / "empty"
        empty.mkdir()
        result = subprocess.run([sys.executable, str(SCRIPT), "--json", "--offline", "--root", str(empty)],
                                env=ENV, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_no_profile(self) -> None:
        self.commit("seed")
        self.assertEqual(self.run_status().returncode, 2)

    def test_never_writes(self) -> None:
        self.p1()
        before = self.git("status", "--porcelain", "--ignored")
        self.state()
        self.assertEqual(self.git("status", "--porcelain", "--ignored"), before)


def load_module():
    """factory_status.py as a module, for the readers the command line does not reach (the dashboard's)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("factory_status_module", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Sync(Base):
    """Fetch and fast-forward of a clean develop from the command line (spec 509 US2; core FR-60, ADR-0099)."""

    def setUp(self) -> None:
        super().setUp()
        self.origin = Path(self._tmp.name) / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(self.origin)], env=ENV, check=True)
        self.git("remote", "set-url", "origin", str(self.origin))
        self.p1()
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")
        self.other = Path(self._tmp.name) / "other"
        subprocess.run(["git", "clone", "-q", "-b", "develop", str(self.origin), str(self.other)], env=ENV, check=True)

    def push_from_other(self, count: int = 1) -> str:
        for number in range(count):
            (self.other / f"remote-{number}.md").write_text(f"remote {number}\n", encoding="utf-8")
            for args in (("add", "-A"), ("commit", "-q", "-m", f"docs: #1 remote {number}")):
                subprocess.run(["git", *args], cwd=self.other, env=ENV, check=True)
        subprocess.run(["git", "push", "-q", "origin", "develop"], cwd=self.other, env=ENV, check=True)
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.other, env=ENV, check=True,
                              capture_output=True, text=True).stdout.strip()

    def online(self) -> dict:
        return self.state(offline=False, path=self.gh_stub())

    def test_a_clean_develop_behind_origin_is_fast_forwarded(self) -> None:
        tip = self.push_from_other(2)
        state = self.online()
        self.assertEqual(self.git("rev-parse", "develop"), tip)
        self.assertEqual(state["sync"]["fetch"], {"reason": None, "result": "done"})
        self.assertEqual(state["sync"]["fast_forward"]["result"], "done")
        self.assertIn("2 commit(s)", state["sync"]["fast_forward"]["reason"])
        self.assertEqual(state["sync"]["develop"], {"ahead": 0, "behind": 0})
        self.assertEqual(state["branch"]["head"], tip[:len(state["branch"]["head"])])
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_a_dirty_develop_is_fetched_and_not_moved(self) -> None:
        before = self.git("rev-parse", "develop")
        self.push_from_other()
        self.write("notes.txt", "mine\n")
        state = self.online()
        self.assertEqual(self.git("rev-parse", "develop"), before)
        self.assertEqual(state["sync"]["fetch"]["result"], "done")
        self.assertEqual(state["sync"]["fast_forward"]["result"], "skipped")
        self.assertIn("1 uncommitted change(s)", state["sync"]["fast_forward"]["reason"])
        self.assertEqual(state["sync"]["develop"], {"ahead": 0, "behind": 1})
        self.assertEqual((self.root / "notes.txt").read_text(encoding="utf-8"), "mine\n")

    def test_a_work_branch_is_never_moved(self) -> None:
        self.feature_branch()
        before = (self.git("rev-parse", "develop"), self.git("rev-parse", "HEAD"))
        self.push_from_other()
        state = self.online()
        self.assertEqual((self.git("rev-parse", "develop"), self.git("rev-parse", "HEAD")), before)
        self.assertEqual(state["sync"]["fast_forward"]["result"], "skipped")
        self.assertIn("feat/4-edit-formulas", state["sync"]["fast_forward"]["reason"])
        self.assertEqual(self.git("branch", "--show-current"), "feat/4-edit-formulas")

    def test_a_detached_head_is_never_moved(self) -> None:
        self.git("switch", "-q", "--detach", "HEAD")
        self.push_from_other()
        state = self.online()
        self.assertEqual(state["sync"]["fast_forward"], {"reason": "HEAD is detached", "result": "skipped"})

    def test_offline_neither_fetches_nor_moves(self) -> None:
        before = (self.git("rev-parse", "develop"), self.git("rev-parse", "origin/develop"))
        self.push_from_other()
        state = self.state()
        self.assertEqual((self.git("rev-parse", "develop"), self.git("rev-parse", "origin/develop")), before)
        self.assertEqual(state["sync"]["fetch"], {"reason": "offline", "result": "skipped"})
        self.assertEqual(state["sync"]["fast_forward"], {"reason": "offline", "result": "skipped"})

    def test_an_unreachable_remote_is_data(self) -> None:
        self.git("remote", "set-url", "origin", str(Path(self._tmp.name) / "missing.git"))
        result = self.run_status(offline=False, path=self.gh_stub())
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads(result.stdout)
        self.assertEqual(state["sync"]["fetch"]["result"], "failed")
        self.assertTrue(state["sync"]["fetch"]["reason"])
        self.assertEqual(state["sync"]["fast_forward"], {"reason": "the fetch did not run", "result": "skipped"})

    def test_no_origin_develop(self) -> None:
        subprocess.run(["git", "branch", "-m", "develop", "trunk"], cwd=self.origin, env=ENV, check=True)
        before = self.git("rev-parse", "develop")
        state = self.online()
        self.assertEqual(self.git("rev-parse", "develop"), before)
        self.assertEqual(state["sync"]["fetch"]["result"], "done")
        self.assertEqual(state["sync"]["fast_forward"], {"reason": "no origin/develop", "result": "skipped"})
        self.assertIsNone(state["sync"]["develop"])

    def test_no_remote_origin(self) -> None:
        self.git("remote", "remove", "origin")
        state = self.online()
        self.assertEqual(state["sync"]["fetch"], {"reason": "no remote origin", "result": "skipped"})

    def test_a_diverged_develop_is_not_merged(self) -> None:
        self.push_from_other()
        self.write("local.md", "local\n")
        local = self.commit("docs: #1 local")
        state = self.online()
        self.assertEqual(self.git("rev-parse", "--short", "develop"), local)
        self.assertEqual(state["sync"]["fast_forward"]["result"], "failed")
        self.assertIn("diverged (1 ahead, 1 behind)", state["sync"]["fast_forward"]["reason"])
        self.assertEqual(self.git("log", "--merges", "--oneline"), "")

    def test_a_develop_ahead_of_origin_is_up_to_date(self) -> None:
        self.write("local.md", "local\n")
        local = self.commit("docs: #1 local")
        state = self.online()
        self.assertEqual(self.git("rev-parse", "--short", "develop"), local)
        self.assertEqual(state["sync"]["fast_forward"]["result"], "up-to-date")
        self.assertEqual(state["sync"]["develop"], {"ahead": 1, "behind": 0})

    def test_the_fetch_prunes_deleted_branches(self) -> None:
        subprocess.run(["git", "push", "-q", "origin", "develop:feat/9-gone"], cwd=self.other, env=ENV, check=True)
        self.git("fetch", "-q", "origin")
        subprocess.run(["git", "push", "-q", "origin", "--delete", "feat/9-gone"], cwd=self.other, env=ENV, check=True)
        self.online()
        self.assertEqual(self.git("branch", "-r", "--list", "origin/feat/9-gone"), "")

    def test_the_dashboard_reader_never_syncs(self) -> None:
        before = (self.git("rev-parse", "develop"), self.git("rev-parse", "origin/develop"))
        self.push_from_other()
        module = load_module()
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.root)
        state = module.collect(False, github=lambda branch, offline: module.read_github(branch, True))
        self.assertEqual((self.git("rev-parse", "develop"), self.git("rev-parse", "origin/develop")), before)
        self.assertEqual(state["sync"]["fetch"], {"reason": "not run by this reader", "result": "skipped"})
        self.assertEqual(module.collect(True)["sync"]["fetch"], {"reason": "offline", "result": "skipped"})


class WorkInProgress(Base):
    """The work-in-progress section (spec 509 US3; core FR-60, ADR-0099): nothing is deleted."""

    def setUp(self) -> None:
        super().setUp()
        self.p1()

    def worktree(self, branch: str) -> Path:
        path = Path(self._tmp.name) / branch.replace("/", "-")
        self.git("worktree", "add", "-q", "-b", branch, str(path))
        return path

    def entry(self, entries: list[dict], key: str, value: str) -> dict:
        return next(item for item in entries if item[key] == value)

    def test_worktrees_and_their_changes(self) -> None:
        path = self.worktree("feat/5-other")
        (path / "draft.md").write_text("draft\n", encoding="utf-8")
        work = self.state()["work"]
        self.assertEqual(len(work["worktrees"]), 2)
        here = next(tree for tree in work["worktrees"] if tree["current"])
        other = next(tree for tree in work["worktrees"] if not tree["current"])
        self.assertEqual(here["path"], ".")
        self.assertEqual((other["branch"], other["uncommitted"], other["locked"], other["prunable"]),
                         ("feat/5-other", 1, False, False))
        self.assertEqual(other["path"], "../feat-5-other")
        branch = self.entry(work["branches"], "name", "feat/5-other")
        self.assertEqual(branch["worktree"], "../feat-5-other")
        self.assertNotIn("develop", [entry["name"] for entry in work["branches"]])

    def test_a_missing_worktree_directory_is_prunable(self) -> None:
        path = self.worktree("feat/5-other")
        shutil.rmtree(path)
        other = next(tree for tree in self.state()["work"]["worktrees"] if not tree["current"])
        self.assertTrue(other["prunable"])
        self.assertIsNone(other["uncommitted"])

    def test_ahead_and_behind_origin_develop(self) -> None:
        self.git("branch", "feat/6-behind")
        for number in range(2):
            self.write(f"later-{number}.md", "later\n")
            self.commit(f"docs: #1 later {number}")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        self.git("switch", "-q", "feat/6-behind")
        self.write("mine.md", "mine\n")
        self.commit("feat: #6 mine")
        self.git("switch", "-q", "develop")
        branch = self.entry(self.state()["work"]["branches"], "name", "feat/6-behind")
        self.assertEqual((branch["base"], branch["ahead"], branch["behind"], branch["gone"]), ("origin/develop", 1, 2, False))

    def test_a_branch_without_a_base(self) -> None:
        self.git("branch", "feat/7-x")
        self.git("branch", "-m", "develop", "trunk")
        self.git("update-ref", "-d", "refs/remotes/origin/develop")
        branch = self.entry(self.state()["work"]["branches"], "name", "feat/7-x")
        self.assertEqual((branch["base"], branch["ahead"], branch["behind"]), (None, None, None))

    def test_open_pull_requests_with_checks(self) -> None:
        self.git("branch", "feat/6-x")
        self.write("later.md", "later\n")
        self.commit("docs: #1 later")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")
        failing = [{"status": "COMPLETED", "conclusion": "FAILURE"}]
        open_prs = [{"number": 7, "title": "feat: #6 x", "headRefName": "feat/6-x", "baseRefName": "develop",
                     "isDraft": True, "statusCheckRollup": failing},
                    {"number": 8, "title": "fix: #9 y", "headRefName": "fix/9-y", "baseRefName": "develop",
                     "isDraft": False, "statusCheckRollup": []}]
        work = self.state(offline=False, path=self.gh_stub(open_prs=open_prs))["work"]
        self.assertEqual(work["pull_requests"], [
            {"base": "develop", "behind": None, "checks": "none", "draft": False, "head": "fix/9-y", "number": 8,
             "title": "fix: #9 y"},
            {"base": "develop", "behind": 1, "checks": "failure", "draft": True, "head": "feat/6-x", "number": 7,
             "title": "feat: #6 x"}])
        self.assertEqual(self.entry(work["branches"], "name", "feat/6-x")["pull_request"], 7)
        self.assertIsNone(work["reason"])

    def test_the_clean_up_list_deletes_nothing(self) -> None:
        path = self.worktree("feat/8-done")
        sha = self.git("rev-parse", "feat/8-done")
        self.git("branch", "feat/9-open")
        recent = [{"number": 11, "state": "MERGED", "headRefName": "feat/8-done", "headRefOid": sha},
                  {"number": 12, "state": "OPEN", "headRefName": "feat/9-open", "headRefOid": sha}]
        work = self.state(offline=False, path=self.gh_stub(all_prs=recent))["work"]
        self.assertEqual(len(work["cleanup"]), 1)
        entry = work["cleanup"][0]
        self.assertEqual((entry["branch"], entry["pull_request"], entry["state"]), ("feat/8-done", 11, "merged"))
        self.assertEqual(entry["worktree"], "../feat-8-done")
        self.assertTrue(path.is_dir())
        self.assertIn("feat/8-done", self.git("branch", "--list", "feat/8-done"))

    def test_offline_the_github_parts_are_unknown(self) -> None:
        work = self.state()["work"]
        self.assertIsNone(work["pull_requests"])
        self.assertIsNone(work["cleanup"])
        self.assertEqual(work["reason"], "GitHub was not read: offline")

    def test_unreadable_local_branches_are_unknown_and_keep_the_pull_requests(self) -> None:
        from unittest import mock
        module = load_module()
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.root)
        open_prs = [{"number": 7, "title": "feat: #6 x", "headRefName": "feat/6-x", "baseRefName": "develop",
                     "isDraft": False, "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"}]}]
        github = module.GitHubFacts({"available": True, "reason": None})
        github.pulls = {"open": open_prs, "reason": None, "recent": []}
        broken = module.cleanup_rules.Unavailable("git for-each-ref failed: exit 128")
        with mock.patch.object(module.cleanup_rules, "local_branches", side_effect=broken):
            work = module.read_work(github)
        self.assertIsNone(work["branches"])
        self.assertIsNone(work["cleanup"])
        self.assertEqual([(pull["number"], pull["checks"], pull["behind"]) for pull in work["pull_requests"]],
                         [(7, "failure", None)])
        self.assertEqual(work["reason"], "the local branches could not be read: git for-each-ref failed: exit 128")
        with mock.patch.object(module.cleanup_rules, "local_branches", side_effect=broken):
            out = module.brief(module.collect(True))
        self.assertIn("Work not read: the local branches could not be read: git for-each-ref failed: exit 128; "
                      "GitHub was not read: offline", out)
        self.assertNotIn("Work: ", out)

    def test_an_unreadable_recent_list_is_unknown(self) -> None:
        work = self.state(offline=False, path=self.gh_stub(all_error="HTTP 502"))["work"]
        self.assertEqual(work["pull_requests"], [])
        self.assertIsNone(work["cleanup"])
        self.assertIn("HTTP 502", work["reason"])


class Brief(Base):
    """`--brief`: the analysis facts for the greeting (spec 509 US4; core ADR-0099)."""

    def brief(self, *extra: str, offline: bool = True, path: str | None = None) -> str:
        env = {**ENV, "PATH": path if path is not None else os.environ["PATH"]}
        args = [sys.executable, str(SCRIPT), "--brief", "--root", str(self.root), *extra] + (["--offline"] if offline else [])
        result = subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_no_stage_and_no_epic_without_their_gates(self) -> None:
        self.p1()
        out = self.brief()
        self.assertTrue(out.startswith("Sync: skipped (offline)\n"), out)
        self.assertNotIn("Stage:", out)
        self.assertNotIn("Epic:", out)
        self.assertIn("Next: af-grilling", out)
        self.assertIn("Work not read: GitHub was not read: offline", out)

    def test_the_stage_with_a_gate_that_blocks_it(self) -> None:
        self.core()
        self.commit("seed")
        out = self.brief(offline=False, path=self.gh_stub(issues=2, deferred=1))
        self.assertIn("Gate deferred-findings (blocks stage)", out)
        self.assertIn("Stage: KM2 (a closed gate blocks the stage move)", out)
        self.assertIn("Deferred findings: 1 open issue(s)", out)
        self.assertNotIn("Epic:", out)

    def test_the_epic_with_an_epic_gate(self) -> None:
        self.p1()
        self.feature_branch("feat/99-unplanned")
        out = self.brief()
        self.assertIn("Gate not-in-roadmap (blocks specify)", out)
        self.assertIn("Epic: E1 (#2)", out)
        self.assertNotIn("Stage:", out)

    def test_work_and_pull_requests(self) -> None:
        self.p1()
        self.git("branch", "feat/6-x")
        open_prs = [{"number": 7, "title": "feat: #6 x", "headRefName": "feat/6-x", "baseRefName": "develop",
                     "isDraft": False, "statusCheckRollup": []}]
        out = self.brief(offline=False, path=self.gh_stub(open_prs=open_prs, issues=2, bugs=1))
        self.assertIn("Work: feat/6-x – ahead 0, behind 0 of origin/develop; pull request #7", out)
        self.assertIn("Pull request: #7 feat: #6 x (feat/6-x, checks none)", out)
        self.assertIn("Bugs: 1 open", out)
        self.assertIn("Sync: the fetch failed", out)

    def test_alarms_come_right_after_the_sync_and_leave_next(self) -> None:
        self.p1()
        self.write(".factory/factory.yaml", PROFILE.format(kind="product", stacks="[react]")
                   + "external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: FIN\n  label: af-demo\n")
        self.commit("chore: #1 jira")
        report = {"mode": "full", "alarms": ["FIN-3: the fuse stopped its corrections"], "warnings": []}
        red = [{"headSha": "abcdef1234567890", "status": "completed", "conclusion": "failure", "workflowName": "ci"},
               {"headSha": "abcdef1234567890", "status": "completed", "conclusion": "success", "workflowName": "dashboard"},
               {"headSha": "0123456789abcdef", "status": "completed", "conclusion": "success", "workflowName": "ci"}]
        path = self.gh_stub(tracker_runs=[ProductWithoutFeature.TRACKER_RUN], tracker_report=report, develop_runs=red)
        lines = self.brief(offline=False, path=path).splitlines()
        self.assertTrue(lines[0].startswith("Sync: "), lines)
        self.assertTrue(lines[1].startswith("Alarm: alarm: tracker-sync reports 1 alarm(s)"), lines)
        self.assertEqual(lines[2], "Alarm: alarm: the checks of develop at abcdef12 fail (ci); fix develop before new "
                                   "work (core ADR-0099)")
        self.assertFalse([line for line in lines if line.startswith("Next:") and "alarm" in line], lines)
        state = self.state(offline=False, path=path)
        self.assertEqual(state["github"]["develop"], {"checks": "failure", "failed": ["ci"], "reason": None, "sha": "abcdef12"})
        self.assertEqual([entry["run"] for entry in state["next"][:2]], ["af-factory", "af-factory"])
        self.assertIn("checks of develop", state["next"][1]["why"])

    def test_develop_checks(self) -> None:
        self.p1()
        pending = [{"headSha": "abc", "status": "in_progress", "conclusion": "", "workflowName": "ci"},
                   {"headSha": "abc", "status": "completed", "conclusion": "success", "workflowName": "dashboard"}]
        green = [{"headSha": "abc", "status": "completed", "conclusion": "success", "workflowName": "ci"}]
        for runs, checks in ((pending, "pending"), (green, "success"), ([], "none")):
            with self.subTest(checks=checks):
                develop = self.state(offline=False, path=self.gh_stub(develop_runs=runs))["github"]["develop"]
                self.assertEqual((develop["checks"], develop["failed"]), (checks, []))
        out = self.brief(offline=False, path=self.gh_stub(develop_error="HTTP 502"))
        self.assertIn("Develop checks: unknown (gh run list: HTTP 502)", out)
        self.assertNotIn("Alarm:", out)
        self.assertIsNone(self.state()["github"]["develop"])

    def test_clean_up_and_worktree_lines(self) -> None:
        self.p1()
        done = Path(self._tmp.name) / "done"
        self.git("worktree", "add", "-q", "-b", "feat/8-done", str(done))
        loose = Path(self._tmp.name) / "loose"
        self.git("worktree", "add", "-q", "--detach", str(loose))
        gone = Path(self._tmp.name) / "gone"
        self.git("worktree", "add", "-q", "-b", "feat/9-gone", str(gone))
        shutil.rmtree(gone)
        recent = [{"number": 11, "state": "MERGED", "headRefName": "feat/8-done",
                   "headRefOid": self.git("rev-parse", "feat/8-done")}]
        out = self.brief(offline=False, path=self.gh_stub(all_prs=recent))
        self.assertIn("Clean up: feat/8-done (#11 merged; worktree ../done; python3 scripts/clean_merged.py)", out)
        self.assertRegex(out, r"Work: worktree \.\./loose – detached at [0-9a-f]{8}")
        self.assertIn("Work: worktree ../gone – its directory is gone (git worktree prune)", out)

    def test_the_default_text_has_a_sync_line(self) -> None:
        self.p1()
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "--offline"],
                                env=ENV, capture_output=True, text=True)
        self.assertIn("Sync: skipped (offline)", result.stdout)

    def test_a_root_that_cannot_be_entered(self) -> None:
        """Spec 464 R2-1: a missing --root is a message and exit 2, not a traceback."""
        missing = Path(self._tmp.name) / "missing"
        for extra in (("--json",), ("--brief",), ()):
            with self.subTest(extra=extra):
                result = subprocess.run([sys.executable, str(SCRIPT), *extra, "--offline", "--root", str(missing)],
                                        env=ENV, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertTrue(result.stderr.startswith(f"factory status: cannot enter {missing}: "), result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_brief_and_json_exclude_each_other(self) -> None:
        self.p1()
        self.assertEqual(self.run_status("--brief").returncode, 2)



TYPES = ("Task", "Bug", "User Story", "Epic")
PRODUCT_REPO = "o/ai-factory-demo"
CORE_REPO = "o/ai-factory-core"
POLICY_HREF = f"https://api.github.com/repos/{PRODUCT_REPO}/actions/policies/5"


def issue_types(*names: str) -> dict:
    return {"data": {"repository": {"issueTypes": {"nodes": [{"name": n, "isEnabled": True} for n in names]}}}}


def sync_list(*repositories: str) -> dict:
    body = json.dumps({"schema": 1, "products": [{"repository": r} for r in repositories]}).encode()
    return {"content": base64.b64encode(body).decode(), "encoding": "base64"}


# The rulesets scripts/setup_rulesets.py writes cover develop and main (spec 467).
COVERING = {"conditions": {"ref_name": {"include": ["refs/heads/develop", "refs/heads/main"], "exclude": []}}}
# A Pages site built by GitHub Actions whose environment names develop and main, as core's (spec 547).
PAGES = {"pages": {"build_type": "workflow", "source": {"branch": "develop", "path": "/"}},
         "pages-env": {"name": "github-pages",
                       "deployment_branch_policy": {"custom_branch_policies": True, "protected_branches": False}},
         "pages-policies": {"total_count": 2, "branch_policies": [{"name": "develop", "type": "branch"},
                                                                  {"name": "main", "type": "branch"}]}}
NOT_FOUND = {"error": "gh: Not Found (HTTP 404)"}


def product_answers(**override) -> dict:
    """GitHub's setup answers for a product that is set up (spec 513 US1 scenario 1)."""
    answers = {
        "repo": {"nameWithOwner": PRODUCT_REPO, "defaultBranchRef": {"name": "develop"}, "visibility": "PUBLIC"},
        "issue-types": issue_types(*TYPES),
        "sync-list": sync_list("o/ai-factory-other", PRODUCT_REPO),
        "sync-runs": [{"databaseId": 8, "status": "in_progress", "conclusion": ""},
                      {"databaseId": 9, "status": "completed", "conclusion": "success"}],
        "jobs-9": {"jobs": [{"name": "Preflight", "conclusion": "success"},
                            {"name": f"Sync {PRODUCT_REPO}", "conclusion": "success"}]},
        "policies": {"policies": [{"id": 5, "name": "allowed-events", "enforcement": "active",
                                   "_links": {"self": {"href": POLICY_HREF}}}]},
        "policy-5": {"rules": [{"type": "restrict_action_events",
                                "parameters": {"allowed_events": ["push", "pull_request", "pull_request_target"]}}]},
        "rulesets": [{"id": 1, "enforcement": "active", "target": "branch"}],
        "ruleset-1": COVERING,
        **PAGES,
    }
    answers.update(override)
    return {k: v for k, v in answers.items() if v is not None}


def core_answers(**override) -> dict:
    answers = {
        "repo": {"nameWithOwner": CORE_REPO, "defaultBranchRef": {"name": "develop"}, "visibility": "PUBLIC"},
        "issue-types": issue_types(*TYPES),
        "variables": [{"name": "SYNC_APP_CLIENT_ID"}],
        "secrets": [{"name": "SYNC_APP_PRIVATE_KEY"}, {"name": "OTHER"}],
        "rulesets": [{"id": 1, "enforcement": "active", "target": "branch"}],
        "ruleset-1": COVERING,
        "jira-env": {"total_count": 2, "branch_policies": [{"name": "develop"}, {"name": "main"}]},
        "jira-secrets": [{"name": "JIRA_TOKEN"}],
        **PAGES,
    }
    answers.update(override)
    return {k: v for k, v in answers.items() if v is not None}


class SetupList(Base):
    """The setup list and its gate (spec 513, core FR-60, ADR-0101)."""

    CORE_SYNC = "on:\n  pull_request_target:\n    types: [opened]\n  workflow_dispatch:\n"

    def setUp(self) -> None:
        super().setUp()
        self.log = self.bin / "setup-calls.log"

    def set_up_product(self, extra_profile: str = "") -> None:
        self.p1()
        self.write(".factory/factory.yaml", PROFILE.format(kind="product", stacks="[react]") + extra_profile)
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {"repository": CORE_REPO, "tag": "v0.4.0",
                                                                             "commit": "a" * 40}}))
        self.write(".github/workflows/core-sync.yml", "# Core sync\n" + self.CORE_SYNC)
        self.commit("product setup")

    def set_up_core(self, extra_profile: str = "") -> None:
        self.core()
        self.write(".factory/factory.yaml", PROFILE.format(kind="core", stacks="[]") + extra_profile)
        self.write(".github/workflows/ci.yml", "# no pull_request_target here\non:\n  push:\n")
        self.commit("core")

    def setup(self, state: dict) -> dict[str, tuple]:
        return {entry["id"]: (entry["state"], entry["reason"]) for entry in state["setup"]}

    def online(self, answers: dict, **stub) -> dict:
        return self.state(offline=False, path=self.gh_stub(setup=answers, **stub))

    def calls(self) -> list[str]:
        return self.log.read_text().split() if self.log.is_file() else []

    # US1: the list

    def test_a_set_up_product_has_every_step_done_or_not_applicable(self) -> None:
        self.set_up_product()
        state = self.online(product_answers())
        self.assertEqual(state["schema"], 3)
        self.assertEqual([entry["id"] for entry in state["setup"]],
                         ["issue-types", "sync-list", "sync-app", "actions-policy", "rulesets", "pages", "jira",
                          "vscode"])
        found = self.setup(state)
        for step_id in ("issue-types", "sync-list", "sync-app", "actions-policy", "rulesets"):
            self.assertEqual(found[step_id], ("done", None), step_id)
        self.assertEqual(found["jira"], ("n/a", "the Jira overlay is off (external-tracker: none)"))
        self.assertEqual(found["pages"], ("n/a", "no dashboard workflow (.github/workflows/dashboard.yml): product "
                                                 "sync brings it"))
        self.assertEqual(found["vscode"], ("n/a", "no VS Code user settings on this machine"))
        entry = state["setup"][1]
        self.assertEqual(set(entry), {"actor", "check", "id", "reason", "runbook", "state"})
        self.assertEqual((entry["actor"], entry["runbook"]), ("agent", "docs/runbooks/sync-app.md#4-add-a-product"))
        self.assertEqual({e["actor"] for e in state["setup"] if e["id"] not in ("sync-list", "pages")}, {"human"})
        self.assertNotIn("setup-incomplete", self.gates(state))
        self.assertEqual(state["profile"]["setup_not_applicable"], {})

    def test_core_reads_the_app_settings_and_skips_the_sync_list(self) -> None:
        self.set_up_core("external-tracker: jira\n")
        state = self.online(core_answers())
        found = self.setup(state)
        self.assertEqual(found["sync-list"], ("n/a", "core is not in its own sync list"))
        self.assertEqual(found["sync-app"], ("done", None))
        self.assertEqual(found["actions-policy"], ("n/a", "no workflow runs on pull_request_target"))
        self.assertEqual(found["jira"], ("done", None))
        app = next(entry for entry in state["setup"] if entry["id"] == "sync-app")
        self.assertEqual(app["runbook"], "docs/runbooks/sync-app.md#3-core-settings")
        self.assertNotIn("setup-incomplete", self.gates(state))

    def test_core_without_the_app_key_is_todo(self) -> None:
        self.set_up_core()
        found = self.setup(self.online(core_answers(secrets=[], variables=[{"name": "SYNC_APP_CLIENT_ID"}])))
        self.assertEqual(found["sync-app"], ("todo", "missing secret SYNC_APP_PRIVATE_KEY"))
        found = self.setup(self.online(core_answers(secrets={"error": "HTTP 403: Resource not accessible"})))
        self.assertEqual(found["sync-app"], (None, "gh secret list: HTTP 403: Resource not accessible"))

    def test_issue_types_missing_one_is_todo_and_an_error_unknown(self) -> None:
        self.set_up_product()
        found = self.setup(self.online(product_answers(**{"issue-types": issue_types("Task", "Bug", "User Story")})))
        self.assertEqual(found["issue-types"], ("todo", "the owner lacks the issue type(s) Epic (core ADR-0043)"))
        found = self.setup(self.online(product_answers(**{"issue-types": {"error": "HTTP 502"}})))
        self.assertEqual(found["issue-types"], (None, "gh api graphql: HTTP 502"))
        found = self.setup(self.online(product_answers(**{"issue-types": {"data": {"repository": {"issueTypes": None}}}})))
        self.assertEqual(found["issue-types"][0], "todo")
        found = self.setup(self.online(product_answers(**{"issue-types": {"data": {"search": {"nodes": []}}}})))
        self.assertEqual(found["issue-types"], (None, "gh api graphql: the answer holds no issue types of the "
                                                         "repository"))

    def test_sync_list_not_listed_is_todo(self) -> None:
        self.set_up_product()
        found = self.setup(self.online(product_answers(**{"sync-list": sync_list("o/ai-factory-other")})))
        self.assertEqual(found["sync-list"], ("todo", f"{CORE_REPO}'s .github/sync-products.json on develop does "
                                                      f"not list {PRODUCT_REPO}"))
        found = self.setup(self.online(product_answers(**{"sync-list": {"error": "HTTP 404: Not Found"}})))
        self.assertIsNone(found["sync-list"][0])

    def test_without_a_core_lock_the_sync_steps_are_unknown(self) -> None:
        self.set_up_product()
        (self.root / ".factory/factory.lock").unlink()
        found = self.setup(self.online(product_answers()))
        for step_id in ("sync-list", "sync-app"):
            self.assertEqual(found[step_id][0], None)
            self.assertIn("no core.repository in .factory/factory.lock", found[step_id][1])

    def test_sync_app_reads_the_newest_run_with_the_product_job(self) -> None:
        self.set_up_product()
        failed = {"jobs": [{"name": f"Sync {PRODUCT_REPO}", "conclusion": "failure"}]}
        found = self.setup(self.online(product_answers(**{"jobs-9": failed})))
        self.assertEqual(found["sync-app"], ("todo", f"the job Sync {PRODUCT_REPO} of {CORE_REPO}'s Product sync "
                                                     "run 9 ended failure"))
        other = {"jobs": [{"name": "Sync o/ai-factory-other", "conclusion": "success"}]}
        found = self.setup(self.online(product_answers(**{"jobs-9": other})))
        self.assertEqual(found["sync-app"][0], "todo")
        self.assertIn("dispatch a dry run", found["sync-app"][1])
        found = self.setup(self.online(product_answers(**{"sync-runs": {"error": "HTTP 502"}})))
        self.assertIsNone(found["sync-app"][0])

    def test_actions_policy(self) -> None:
        self.set_up_product()
        blocked = {"rules": [{"type": "restrict_action_events", "parameters": {"allowed_events": ["push"]}}]}
        found = self.setup(self.online(product_answers(**{"policy-5": blocked})))
        self.assertEqual(found["actions-policy"], ("todo", "the Actions policy allowed-events does not allow "
                                                           "pull_request_target"))
        found = self.setup(self.online(product_answers(policies={"total_count": 0, "policies": []})))
        self.assertEqual(found["actions-policy"][0], "todo")
        found = self.setup(self.online(product_answers(policies={"error": "HTTP 500"})))
        self.assertIsNone(found["actions-policy"][0])
        (self.root / ".github/workflows/core-sync.yml").write_text("on:\n  push:\n# pull_request_target:\n")
        found = self.setup(self.online(product_answers(policies={"total_count": 0, "policies": []})))
        self.assertEqual(found["actions-policy"], ("n/a", "no workflow runs on pull_request_target"))

    def test_every_form_of_the_trigger_makes_the_policy_step_apply(self) -> None:
        self.set_up_product()
        empty = product_answers(policies={"total_count": 0, "policies": []})
        for text in ("on: pull_request_target\n", "on: [push, pull_request_target]\n",
                     "on:\n  - push\n  - pull_request_target\n", "'on':\n  pull_request_target:\n"):
            (self.root / ".github/workflows/core-sync.yml").write_text(text)
            self.assertEqual(self.setup(self.online(empty))["actions-policy"][0], "todo", text)
        for text in ("on: pull_request\n", "on: [push]  # not pull_request_target\n",
                     "jobs:\n  x:\n    name: pull_request_target_check\n"):
            (self.root / ".github/workflows/core-sync.yml").write_text(text)
            self.assertEqual(self.setup(self.online(empty))["actions-policy"][0], "n/a", text)

    def test_rulesets(self) -> None:
        self.set_up_product()
        covering = [{"id": 1, "enforcement": "active", "target": "branch"}]
        detail = {"conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH", "refs/heads/main"], "exclude": []}}}
        found = self.setup(self.online(product_answers(rulesets=covering, **{"ruleset-1": detail})))
        self.assertEqual(found["rulesets"], ("done", None))
        partial = {"conditions": {"ref_name": {"include": ["~ALL"], "exclude": ["refs/heads/develop"]}}}
        found = self.setup(self.online(product_answers(rulesets=covering, **{"ruleset-1": partial})))
        self.assertEqual(found["rulesets"], ("todo", "no active ruleset covers develop"))
        found = self.setup(self.online(product_answers(rulesets={"error": "HTTP 403: Upgrade to GitHub Pro"})))
        self.assertEqual(found["rulesets"], ("n/a", "the plan offers no rulesets: the convention applies (core ADR-0089)"))
        found = self.setup(self.online(product_answers(rulesets={"error": "HTTP 502"})))
        self.assertIsNone(found["rulesets"][0])

    def test_rulesets_none_found_is_todo_since_t67(self) -> None:
        # spec 467 (T-67): rulesets left PENDING; none found closes the gate and links the runbook's section
        self.set_up_product()
        state = self.online(product_answers(rulesets=[], **{"ruleset-1": None}))
        self.assertEqual(self.setup(state)["rulesets"], ("todo", "no active ruleset covers main and develop"))
        entry = next(entry for entry in state["setup"] if entry["id"] == "rulesets")
        self.assertEqual(entry["runbook"], "docs/runbooks/merge-train.md#rulesets")
        runbook = SCRIPT.parents[1] / "docs/runbooks/merge-train.md"
        self.assertEqual(runbook.read_text(encoding="utf-8").count("\n## Rulesets\n"), 1)
        self.assertIn("setup-incomplete", self.gates(state))
        disabled = [{"id": 1, "enforcement": "disabled", "target": "branch"}]
        self.assertEqual(self.setup(self.online(product_answers(rulesets=disabled)))["rulesets"][0], "todo")

    # The dashboard on Pages (spec 547 US3; core ADR-0062)

    def with_dashboard_workflow(self) -> None:
        """The managed workflow itself: it names pull_request_target only in a comment (no Actions policy step)."""
        self.write(".github/workflows/dashboard.yml",
                   (REPO / "stacks/common/managed/dashboard.yml").read_text(encoding="utf-8"))

    def pages_calls(self) -> list[str]:
        return [call for call in self.calls() if call.startswith("pages")]

    def test_pages_is_done_when_actions_build_it_and_develop_may_deploy(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        state = self.online(product_answers())
        found = self.setup(state)
        self.assertEqual(found["pages"], ("done", None))
        self.assertEqual(found["actions-policy"], ("done", None))  # core-sync.yml still decides that step
        entry = next(entry for entry in state["setup"] if entry["id"] == "pages")
        self.assertEqual((entry["actor"], entry["runbook"]), ("agent", "docs/runbooks/product-sync.md#the-dashboard-on-pages"))
        self.assertEqual(self.pages_calls(), ["pages", "pages-env", "pages-policies"])
        self.assertNotIn("setup-incomplete", self.gates(state))

    def test_pages_done_without_reading_policies_when_the_environment_names_none(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        for environment in (NOT_FOUND, {"name": "github-pages", "deployment_branch_policy": None},
                            {"name": "github-pages",
                             "deployment_branch_policy": {"custom_branch_policies": False, "protected_branches": True}}):
            with self.subTest(environment=environment):
                if self.log.is_file():
                    self.log.unlink()
                found = self.setup(self.online(product_answers(**{"pages-env": environment, "pages-policies": None})))
                self.assertEqual(found["pages"], ("done", None))
                self.assertEqual(self.pages_calls(), ["pages", "pages-env"])

    def test_pages_matches_a_branch_pattern(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        policies = {"branch_policies": [{"name": "dev*", "type": "branch"}]}
        self.assertEqual(self.setup(self.online(product_answers(**{"pages-policies": policies})))["pages"], ("done", None))

    def test_pages_todo(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        cases = (
            ({"pages": NOT_FOUND}, "Pages is off"),
            ({"pages": {"build_type": "legacy", "source": {"branch": "main", "path": "/"}}},
             "Pages builds from a branch, not GitHub Actions"),
            ({"pages-policies": {"branch_policies": [{"name": "main", "type": "branch"}, {"name": "develop", "type": "tag"}]}},
             "the environment github-pages does not let develop deploy"),
            ({"pages-policies": {"total_count": 0, "branch_policies": []}},
             "the environment github-pages does not let develop deploy"),
        )
        for override, reason in cases:
            with self.subTest(reason=reason):
                state = self.online(product_answers(**override))
                self.assertEqual(self.setup(state)["pages"], ("todo", reason))
                gate = next(g for g in state["gates"] if g["id"] == "setup-incomplete")
                self.assertIn(f"first: pages (agent): {reason}; see docs/runbooks/product-sync.md#the-dashboard-on-pages",
                              gate["reason"])

    def test_pages_is_not_applicable_for_a_private_or_internal_repository(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        for visibility, kind in (("PRIVATE", "a private"), ("INTERNAL", "an internal")):
            with self.subTest(visibility=visibility):
                if self.log.is_file():
                    self.log.unlink()
                repo = {"nameWithOwner": PRODUCT_REPO, "defaultBranchRef": {"name": "develop"}, "visibility": visibility}
                found = self.setup(self.online(product_answers(repo=repo, pages=NOT_FOUND)))
                self.assertEqual(found["pages"], ("n/a", f"{kind} repository never publishes to Pages (core ADR-0062)"))
                self.assertEqual(self.pages_calls(), [])

    def test_pages_unknown(self) -> None:
        self.set_up_product()
        self.with_dashboard_workflow()
        repo = {"nameWithOwner": PRODUCT_REPO, "defaultBranchRef": {"name": "develop"}}
        self.assertEqual(self.setup(self.online(product_answers(repo=repo)))["pages"],
                         (None, "gh repo view gave no visibility of this repository"))
        found = self.setup(self.online(product_answers(pages={"error": "HTTP 502: Bad Gateway"})))
        self.assertEqual(found["pages"], (None, "gh api repos/o/ai-factory-demo/pages: HTTP 502: Bad Gateway"))
        found = self.setup(self.online(product_answers(**{"pages-env": {"error": "HTTP 403: Resource not accessible"}})))
        self.assertIsNone(found["pages"][0])
        found = self.setup(self.online(product_answers(**{"pages-policies": {"error": "HTTP 500"}})))
        self.assertIsNone(found["pages"][0])
        found = self.setup(self.online(product_answers(pages=[])))  # another answer: unknown, not "from a branch"
        self.assertEqual(found["pages"], (None, "gh api repos/o/ai-factory-demo/pages: the answer is not a Pages site"))
        found = self.setup(self.online(product_answers(**{"pages-env": "github-pages"})))
        self.assertIsNone(found["pages"][0])
        self.assertEqual(self.setup(self.state())["pages"], (None, "GitHub was not read: offline"))

    def test_pages_marked_and_without_the_workflow_asks_nothing(self) -> None:
        self.set_up_product("setup-not-applicable:\n  pages: the product publishes elsewhere\n")
        self.with_dashboard_workflow()
        found = self.setup(self.online(product_answers(pages=NOT_FOUND)))
        self.assertEqual(found["pages"], ("n/a", "marked n/a: the product publishes elsewhere"))
        self.assertEqual(self.pages_calls(), [])

    def test_core_reads_pages_as_products_do(self) -> None:
        self.set_up_core()
        self.write(".github/workflows/dashboard.yml", "name: dashboard\non:\n  push:\n")
        self.assertEqual(self.setup(self.online(core_answers()))["pages"], ("done", None))
        self.assertEqual(self.setup(self.online(core_answers(pages=NOT_FOUND)))["pages"], ("todo", "Pages is off"))

    def test_jira(self) -> None:
        self.set_up_core("external-tracker: jira\n")
        found = self.setup(self.online(core_answers(**{"jira-env": {"error": "HTTP 404: Not Found"}})))
        self.assertEqual(found["jira"], ("todo", "no Environment jira"))
        found = self.setup(self.online(core_answers(**{"jira-secrets": []})))
        self.assertEqual(found["jira"], ("todo", "the Environment jira lacks secret JIRA_TOKEN"))
        one = {"branch_policies": [{"name": "develop"}]}
        found = self.setup(self.online(core_answers(**{"jira-env": one})))
        self.assertEqual(found["jira"], ("todo", "the Environment jira lacks branch policy main"))
        found = self.setup(self.online(core_answers(**{"jira-env": {"error": "HTTP 502"}})))
        self.assertIsNone(found["jira"][0])

    def test_vscode_follows_the_agents(self) -> None:
        self.set_up_product("agents: [claude]\n")
        found = self.setup(self.state())
        self.assertEqual(found["vscode"], ("n/a", "the profile's agents do not include copilot"))
        self.write(".factory/factory.yaml", PROFILE.format(kind="product", stacks="[react]") + "agents: [claude, copilot]\n")
        self.assertEqual(self.setup(self.state())["vscode"], ("n/a", "no VS Code user settings on this machine"))

    # spec 466 (T-66): the VS Code step from this machine's user settings – done, n/a or unknown, never todo

    BLOCK = '{"chat.tools.terminal.autoApprove": {"/^git status\\\\b/": true, "/^git diff\\\\b/": true}}'

    def vscode_settings(self, text: str | None, edition: str = "Code") -> None:
        """Write (or, with None, remove) an edition's user settings under the scratch home of every run."""
        paths = dict(load_status().vscode_settings_paths(sys.platform, ENV))
        path = paths[edition]
        if text is None:
            path.unlink(missing_ok=True)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.addCleanup(path.unlink, missing_ok=True)

    def vscode(self) -> tuple:
        state = self.state()
        self.assertNotIn("setup-incomplete", self.gates(state))
        entry = next(entry for entry in state["setup"] if entry["id"] == "vscode")
        self.assertEqual((entry["actor"], entry["runbook"]), ("human", "docs/runbooks/vscode-copilot.md#2-the-allowlist"))
        return entry["state"], entry["reason"]

    def test_vscode_done_with_the_runbook_block(self) -> None:
        self.set_up_product()
        self.vscode_settings(self.BLOCK)
        self.assertEqual(self.vscode(), ("done", None))
        self.vscode_settings('{"chat.tools.terminal.autoApprove": {"/^git status\\\\b/": {"approve": true}}}')
        self.assertEqual(self.vscode(), ("done", None))
        commented = ('// my settings\n{\n  "editor.rulers": [80, 120,], /* margins */\n'
                     '  "http.proxy": "http://proxy//x", // a URL with //\n'
                     '  "chat.tools.terminal.autoApprove": {\n    "/^git status\\\\b/": true, // AI Factory\n  },\n'
                     '  "chat.defaultConfiguration": {"mode": "interactive", "approvals": "manual"},\n}\n')
        self.vscode_settings("\ufeff" + commented)  # a byte order mark, as some editors write
        self.assertEqual(self.vscode(), ("done", None))

    def test_vscode_unknown_with_its_cause_never_todo(self) -> None:
        self.set_up_product()
        where = "the Code user settings"
        cases = {
            '{"editor.fontSize": 14}': f"{where} lack the runbook's allowlist entry /^git status\\b/",
            '{"chat.tools.terminal.autoApprove": {"/^git status\\\\b/": false}}':
                f"{where} lack the runbook's allowlist entry /^git status\\b/",
            '{"chat.tools.terminal.autoApprove": {"git status": true}}':
                f"{where} lack the runbook's allowlist entry /^git status\\b/",
            '{"chat.tools.terminal.autoApprove": ["/^git status\\\\b/"]}':
                f"{where} lack the runbook's allowlist entry /^git status\\b/",
            self.BLOCK[:-1] + ', "chat.tools.global.autoApprove": true}':
                f"{where} turn chat.tools.global.autoApprove on (approvals off everywhere)",
            self.BLOCK[:-1] + ', "chat.defaultConfiguration": {"approvals": "allowAll"}}':
                f"{where} make Allow all the default approvals",
            self.BLOCK[:-1] + ', "chat.tools.terminal.enableAutoApprove": false}':
                f"{where} turn the terminal allowlist off (chat.tools.terminal.enableAutoApprove)",
            '{"chat.tools.terminal.autoApprove": {': f"{where} are not valid JSON with comments",
            '["chat.tools.terminal.autoApprove"]': f"{where} are not valid JSON with comments",
            "": f"{where} are not valid JSON with comments",
        }
        for text, reason in cases.items():
            with self.subTest(text=text):
                self.vscode_settings(text)
                self.assertEqual(self.vscode(), (None, reason))

    def test_vscode_either_edition_completes_it(self) -> None:
        self.set_up_product()
        self.vscode_settings(self.BLOCK, "Code - Insiders")
        self.assertEqual(self.vscode(), ("done", None))
        self.vscode_settings("{not json", "Code")
        self.assertEqual(self.vscode(), ("done", None))  # Stable broken, Insiders done
        self.vscode_settings('{"a": 1}', "Code - Insiders")
        self.assertEqual(self.vscode(), (None, "the Code user settings are not valid JSON with comments"))
        self.vscode_settings(None, "Code")
        self.assertEqual(self.vscode(),
                         (None, "the Code - Insiders user settings lack the runbook's allowlist entry /^git status\\b/"))

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "permissions do not stop reading here")
    def test_vscode_unreadable_settings_are_unknown(self) -> None:
        self.set_up_product()
        self.vscode_settings(self.BLOCK)
        path = dict(load_status().vscode_settings_paths(sys.platform, ENV))["Code"]
        path.chmod(0)
        self.addCleanup(path.chmod, 0o600)
        self.assertEqual(self.vscode(), (None, "the Code user settings cannot be read: PermissionError"))

    def test_vscode_marking_wins(self) -> None:
        self.set_up_product("setup-not-applicable:\n  vscode: we work in Claude Code only\n")
        self.vscode_settings('{"chat.tools.global.autoApprove": true}')
        self.assertEqual(self.vscode(), ("n/a", "marked n/a: we work in Claude Code only"))

    def test_vscode_settings_paths_per_platform(self) -> None:
        paths = load_status().vscode_settings_paths
        mac = Path("/u/Library/Application Support")
        self.assertEqual(paths("darwin", {"HOME": "/u"}), [("Code", mac / "Code/User/settings.json"),
                                                           ("Code - Insiders", mac / "Code - Insiders/User/settings.json")])
        self.assertEqual(paths("linux", {"HOME": "/u"})[0], ("Code", Path("/u/.config/Code/User/settings.json")))
        self.assertEqual(paths("linux", {"HOME": "/u", "XDG_CONFIG_HOME": "/cfg"})[1],
                         ("Code - Insiders", Path("/cfg/Code - Insiders/User/settings.json")))
        self.assertEqual(paths("win32", {"APPDATA": "/AppData/Roaming", "HOME": "/u"})[0],
                         ("Code", Path("/AppData/Roaming/Code/User/settings.json")))
        self.assertEqual(paths("win32", {"HOME": "/u"}), [])
        self.assertEqual(paths("darwin", {}), [])
        self.assertEqual(paths("linux", {}), [])

    def test_offline_github_steps_are_unknown_and_the_gate_open(self) -> None:
        self.set_up_product()
        state = self.state()
        found = self.setup(state)
        for step_id in ("issue-types", "sync-list", "sync-app", "actions-policy", "rulesets"):
            self.assertEqual(found[step_id], (None, "GitHub was not read: offline"), step_id)
        self.assertEqual(found["jira"][0], "n/a")
        self.assertNotIn("setup-incomplete", self.gates(state))

    def test_a_failed_repository_read_makes_every_github_step_unknown(self) -> None:
        self.set_up_product()
        found = self.setup(self.online(product_answers(repo={"error": "HTTP 502"})))
        self.assertEqual(found["issue-types"], (None, "this repository could not be read: gh repo view: HTTP 502"))

    def test_the_number_of_calls_is_bounded(self) -> None:
        # spec 513 SC-003: at most 13, plus one per active Actions policy and active branch ruleset
        self.set_up_product()
        self.online(product_answers())  # one active policy, one covering ruleset
        self.assertLessEqual(len(self.calls()), 13 + 1, self.calls())
        self.log.unlink()
        self.set_up_core()
        self.online(core_answers())  # no workflow on pull_request_target: no policy is read
        self.assertLessEqual(len(self.calls()), 13, self.calls())
        self.assertNotIn("jira-env", self.calls())  # the overlay is off: nothing is read for it

    def test_the_bound_counts_one_call_per_policy_and_ruleset(self) -> None:
        self.set_up_product("external-tracker: jira\n")
        rulesets = [{"id": 1, "enforcement": "active", "target": "branch"},
                    {"id": 2, "enforcement": "active", "target": "branch"}]
        main = {"conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}}}
        develop = {"conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}}
        jira = {"jira-env": {"branch_policies": [{"name": "develop"}, {"name": "main"}]},
                "jira-secrets": [{"name": "JIRA_TOKEN"}], "ruleset-1": main, "ruleset-2": develop}
        found = self.setup(self.online(product_answers(rulesets=rulesets, **jira)))
        self.assertEqual((found["rulesets"], found["jira"]), (("done", None), ("done", None)))
        # exactly: repo view, issue types, sync list, the Product sync run list and the job list of its one
        # completed run (of at most SYNC_VIEWS), the policy list and its one policy, the ruleset list and its two
        # rulesets, the Environment's branch policies and its secrets – within SC-003's 13 + 1 + 2
        expected = ["repo", "issue-types", "sync-list", "sync-runs", "jobs-9", "policies", "policy-5", "rulesets",
                    "ruleset-1", "ruleset-2", "jira-env", "jira-secrets"]
        self.assertEqual(sorted(self.calls()), sorted(expected))
        self.assertLessEqual(len(self.calls()), 13 + 1 + 2)

    def test_a_cached_github_reader_carries_the_setup(self) -> None:
        self.set_up_product()
        module = load_module()
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.root)

        def cached(branch: dict, offline: bool) -> dict:
            github = module.GitHubFacts({key: None for key in ("consistency", "consistency_reason", "issue", "develop",
                                                                "open_bugs", "open_deferred", "open_issues",
                                                                "open_pull_requests", "pull_request", "reopened",
                                                                "tracker", "withdrawn")})
            github.update({"available": True, "reason": None})
            github.setup = {"issue-types": ("todo", "the owner lacks the issue type(s) Epic (core ADR-0043)")}
            return github

        state = module.collect(True, github=cached)
        found = {entry["id"]: entry["state"] for entry in state["setup"]}
        self.assertEqual(found["issue-types"], "todo")
        self.assertIn("setup-incomplete", self.gates(state))

    # US2: the gate

    def test_one_todo_step_closes_the_gate(self) -> None:
        self.set_up_product()
        state = self.online(product_answers(**{"issue-types": issue_types("Task", "Bug")}))
        gate = next(g for g in state["gates"] if g["id"] == "setup-incomplete")
        self.assertEqual(gate["blocks"], "new-work")
        self.assertEqual(gate["reason"], "1 setup step(s) todo; first: issue-types (human): the owner lacks the issue "
                                         "type(s) User Story, Epic (core ADR-0043); see docs/runbooks/issue-types.md"
                                         "#1-check (af-setup resumes there, core ADR-0101)")

    # US3: next

    def test_next_names_the_runbook_without_the_wizard_and_af_setup_with_it(self) -> None:
        self.set_up_product()
        answers = product_answers(**{"sync-list": sync_list()})
        first = self.online(answers)["next"][0]
        self.assertEqual(first["run"], "docs/runbooks/sync-app.md#4-add-a-product")
        self.assertIn("sync-list (agent)", first["why"])
        self.assertIn("in core's repository", first["why"])
        for skill in ("skills/af-setup/SKILL.md", ".claude/skills/af-setup/SKILL.md", ".github/skills/af-setup/SKILL.md"):
            self.write(skill, "---\nname: af-setup\n---\n")
            first = self.online(answers)["next"][0]
            self.assertEqual(first["run"], "af-setup", skill)
            self.assertIn("first: sync-list (agent)", first["why"])
            (self.root / skill).unlink()

    def test_the_setup_entry_follows_the_alarms_and_stays_off_work_branches(self) -> None:
        self.set_up_product()
        answers = product_answers(**{"sync-list": sync_list()})
        red = [{"headSha": "f" * 40, "status": "completed", "conclusion": "failure", "workflowName": "CI"}]
        runs = self.runs(self.online(answers, develop_runs=red))
        self.assertEqual(runs[:2], ["af-factory", "docs/runbooks/sync-app.md#4-add-a-product"])
        self.feature_branch()
        state = self.online(answers)
        self.assertIn("setup-incomplete", self.gates(state))
        self.assertNotIn("docs/runbooks/sync-app.md#4-add-a-product", self.runs(state))

    def test_bootstrap_keeps_its_runbook_and_reports_the_list(self) -> None:
        self.product()  # no commit yet: step bootstrap
        state = self.state()
        self.assertEqual(state["step"], "bootstrap")
        self.assertEqual(self.runs(state), ["docs/runbooks/bootstrap.md"])
        self.assertEqual(len(state["setup"]), 8)

    # US4: the marking

    def test_a_marked_step_is_not_applicable_whatever_github_says(self) -> None:
        marking = ("setup-not-applicable:   # steps that do not apply\n"
                   "  issue-types: \"the owner is an organisation # without types\"\n"
                   "  rulesets: private repository on GitHub Free   # plan\n"
                   "  bogus: not a step\n"
                   "other-key: x\n")
        self.set_up_product(marking)
        state = self.online(product_answers(**{"issue-types": issue_types("Task")}))
        found = self.setup(state)
        self.assertEqual(found["issue-types"], ("n/a", "marked n/a: the owner is an organisation # without types"))
        self.assertEqual(found["rulesets"], ("n/a", "marked n/a: private repository on GitHub Free"))
        self.assertNotIn("setup-incomplete", self.gates(state))
        self.assertEqual(state["profile"]["setup_not_applicable"],
                         {"issue-types": "the owner is an organisation # without types",
                          "rulesets": "private repository on GitHub Free", "bogus": "not a step"})
        self.assertEqual(self.setup(self.state())["rulesets"][0], "n/a")  # offline too
        self.assertNotIn("issue-types", self.calls())

    # US5: brief

    def brief(self, *, offline: bool = True, path: str | None = None) -> str:
        env = {**ENV, "PATH": path if path is not None else os.environ["PATH"]}
        args = [sys.executable, str(SCRIPT), "--brief", "--root", str(self.root)] + (["--offline"] if offline else [])
        result = subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_the_brief_names_the_open_steps_after_the_decisions(self) -> None:
        self.set_up_product()
        self.write("docs/adr/ADR-0001-x.md", "---\nstatus: proposed\n---\n# ADR-0001 x\n")
        self.commit("adr")
        answers = product_answers(**{"issue-types": issue_types(), "sync-list": sync_list()})
        lines = self.brief(offline=False, path=self.gh_stub(setup=answers)).splitlines()
        setup = [line for line in lines if line.startswith("Setup:")]
        self.assertEqual(setup, ["Setup: 2 step(s) todo – first: issue-types (human): the owner lacks the issue "
                                 "type(s) Task, Bug, User Story, Epic (core ADR-0043) (docs/runbooks/issue-types.md#1-check)"])
        at = lines.index(setup[0])
        self.assertTrue(lines[at - 1].startswith("Decisions:"), lines)
        self.assertTrue(lines[at + 1].startswith("Gate "), lines)

    def test_the_brief_is_silent_when_set_up_or_offline_and_says_unknown_online(self) -> None:
        self.set_up_product()
        self.assertNotIn("Setup:", self.brief(offline=False, path=self.gh_stub(setup=product_answers())))
        self.assertNotIn("Setup:", self.brief())
        out = self.brief(offline=False, path=self.gh_stub(setup=product_answers(rulesets={"error": "HTTP 502"})))
        self.assertIn("Setup: unknown (rulesets: gh api repos/o/ai-factory-demo/rulesets?includes_parents=true: HTTP 502)", out)

    def test_the_brief_names_marked_ids_that_are_no_step(self) -> None:
        self.set_up_product("setup-not-applicable:\n  bogus: x\n")
        self.assertIn("Setup: setup-not-applicable names unknown step(s) bogus (known: ", self.brief())


class HookFormat(Base):
    """`--format claude|copilot`: the start hooks' output (spec 464 US2, FR-004, FR-005; core ADR-0090)."""

    HEADER = "AI Factory state at the session start"

    def hook(self, *extra: str, stdin: str | None = "", root: Path | None = None,
             path: str | None = None) -> dict:
        env = {**ENV, "PATH": path if path is not None else os.environ["PATH"]}
        args = [sys.executable, str(SCRIPT), "--root", str(root or self.root), *extra]
        result = subprocess.run(args, cwd=self.root, env=env, input=stdin, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("\n"), 1, result.stdout)  # one JSON object on one line
        return json.loads(result.stdout)

    def context(self, form: str, out: dict) -> str:
        if form == "claude":
            self.assertEqual(list(out), ["hookSpecificOutput"])
            self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")
            return out["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(list(out), ["additionalContext"])
        return out["additionalContext"]

    def brief_text(self) -> str:
        result = subprocess.run([sys.executable, str(SCRIPT), "--brief", "--offline", "--root", str(self.root)],
                                cwd=self.root, env=ENV, capture_output=True, text=True)
        return result.stdout

    def test_both_tools_wrap_the_brief_under_a_header(self) -> None:
        self.p1()
        for form in ("claude", "copilot"):
            for extra in (("--brief", "--format", form), (f"--format={form}",)):
                with self.subTest(form=form, extra=extra):
                    text = self.context(form, self.hook(*extra, "--offline"))
                    header, _, rest = text.partition("\n")
                    self.assertTrue(header.startswith(self.HEADER), header)
                    self.assertEqual(rest, self.brief_text())
                    self.assertTrue(rest.startswith("Sync: skipped (offline)"), rest)

    def test_errors_give_valid_output_and_exit_0(self) -> None:
        outside = Path(self._tmp.name) / "outside"
        outside.mkdir()
        cases = {
            "not a repository": (("--format", "claude", "--offline"), outside),
            "no profile": (("--format", "copilot", "--offline"), self.root),
            "--json": (("--format", "claude", "--json", "--offline"), self.root),
            "a missing root": (("--format", "copilot", "--offline"), Path(self._tmp.name) / "missing"),
            "an unknown option": (("--format", "claude", "--bogus"), self.root),
        }
        for name, (extra, root) in cases.items():
            with self.subTest(name):
                form = extra[1]
                text = self.context(form, self.hook(*extra, root=root))
                self.assertTrue(text.startswith(self.HEADER), text)
                self.assertIn("\nState not read: ", text)

    def test_an_unknown_tool_gets_the_empty_object(self) -> None:
        self.p1()
        self.assertEqual(self.hook("--format", "codex", "--offline"), {})
        self.assertEqual(self.hook("--offline", "--format"), {})

    def test_a_resumed_copilot_session_gets_nothing(self) -> None:
        self.p1()
        self.assertEqual(self.hook("--format", "copilot", "--offline", stdin='{"source": "resume"}'), {})
        for stdin in ('{"source": "startup"}', '{"source": "new"}', "", "not json", "[1]"):
            with self.subTest(stdin=stdin):
                text = self.context("copilot", self.hook("--format", "copilot", "--offline", stdin=stdin))
                self.assertIn("Sync: skipped (offline)", text)

    def test_offline_never_calls_github(self) -> None:
        self.p1()
        path = self.gh_stub(fail="must not be called")
        text = self.context("claude", self.hook("--format", "claude", "--offline", path=path))
        self.assertIn("GitHub was not read: offline", text)
        self.assertNotIn("must not be called", text)


if __name__ == "__main__":
    unittest.main()
