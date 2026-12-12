"""accept_records.py: preview, refusals, acceptance, rejection, replacement and --yes (core spec 694; ADR-0121).

A temporary product-like repository (registers, roadmap and core's `scripts/ci/`) with a bare `origin`, and a
fake `gh` on PATH that answers from `state.json` and logs every call. The replays run the planner on the
parents of #678, #682 and #684 in core's own history and compare its edits with what was merged (spec SC-001).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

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
SCRIPT = ROOT / "scripts" / "accept_records.py"
sys.path.insert(0, str(ROOT / "scripts"))
import accept_records as ar  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
DATE = "2026-12-12"

FAKE_GH = r'''#!/usr/bin/env python3
import json, os, sys
state_path = os.environ["FAKE_GH_STATE"]
state = json.load(open(state_path))
args = sys.argv[1:]
with open(state_path + ".log", "a") as log:
    log.write(json.dumps(args) + "\n")
def flag(name):
    return args[args.index(name) + 1] if name in args else None
def save():
    json.dump(state, open(state_path, "w"))
key = " ".join(args[:2])
if key in state.get("fail", []):
    sys.stderr.write("HTTP 502: bad gateway\n"); sys.exit(1)
if key == "repo view":
    print(json.dumps({"nameWithOwner": "o/p"}))
elif key == "api user":
    print(json.dumps({"login": "maint"}))
elif args[0] == "api" and args[1].endswith("/permission"):
    print(json.dumps({"permission": state.get("permission", "write")}))
elif key == "issue view":
    print(json.dumps(state["issues"][args[2]]))
elif key == "pr view":
    print(json.dumps(state["pulls"][args[2]]))
elif key == "issue list":
    search = (flag("--search") or "").replace(" in:title", "")
    print(json.dumps([{"number": int(n), "title": i["title"]} for n, i in state["issues"].items()
                      if i.get("state", "OPEN") == "OPEN" and search in i["title"]]))
elif key == "pr list":
    head = flag("--head")
    print(json.dumps([{"number": int(n), "url": p["url"], "headRefOid": "x"} for n, p in state["pulls"].items()
                      if p.get("headRefName") == head and p.get("state") == "OPEN"]))
elif key == "issue create" and "--type" in args and state.get("no_types"):
    sys.stderr.write("GraphQL: Could not resolve to an IssueType\n"); sys.exit(1)
elif key == "issue create":
    number = str(max(int(n) for n in state["issues"]) + 1)
    state["issues"][number] = {"number": int(number), "title": flag("--title"), "body": flag("--body"), "state": "OPEN",
                               "issueType": {"name": flag("--type")} if flag("--type") else None,
                               "parent": flag("--parent"), "comments": [], "closedByPullRequestsReferences": []}
    save(); print(f"https://github.com/o/p/issues/{number}")
elif key == "issue comment":
    state["issues"][args[2]]["comments"].append({"body": flag("--body")}); save()
elif key == "pr create":
    number = str(max([int(n) for n in state["pulls"]] + [100]) + 1)
    state["pulls"][number] = {"state": "OPEN", "headRefName": flag("--head"), "baseRefName": flag("--base"),
                              "title": flag("--title"), "body": open(flag("--body-file")).read(),
                              "url": f"https://github.com/o/p/pull/{number}"}
    save(); print(state["pulls"][number]["url"])
else:
    sys.stderr.write("unsupported: " + key + "\n"); sys.exit(1)
'''

REQ_HEAD = "| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |\n|---|---|---|---|---|---|---|\n"
REQUIREMENTS = ("# Requirements\n\n## Functional requirements\n\n" + REQ_HEAD
                + "| FR-01 | Drafts | Must | P1 | WHEN a user saves THE SYSTEM SHALL store the draft (title, body) and confirm | grilling 2026-12-01 | implemented |\n"
                + "| FR-02 | Export | Should | P2 | WHEN a user exports THE SYSTEM SHALL write a file | CR-003 | proposed |\n"
                + "| FR-03 | Versions | Must | P1 | WHEN a user edits THE SYSTEM SHALL keep a version | grilling 2026-12-01 | accepted |\n"
                + "| FR-04 | Variants | Must | P1 | WHEN a user edits THE SYSTEM SHALL keep variants A and B | CR-002; replaces FR-03 | proposed |\n"
                + "| FR-05 | Search | Could | P2 | WHEN a user searches THE SYSTEM SHALL list the drafts | grilling 2026-12-02 | proposed |\n"
                + "| FR-06 | Tags | Could | P2 | WHEN a user tags THE SYSTEM SHALL show the tag and the tag colour | grilling 2026-12-02 | implemented |\n"
                + "\n## Non-functional requirements\n\n" + REQ_HEAD
                + "| NFR-01 | Speed | Must | P1 | WHILE saving THE SYSTEM SHALL answer within 1 s | grilling 2026-12-01 | accepted |\n")
CR_HEAD = "| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |\n|---|---|---|---|---|---|---|---|\n"
CHANGES = ("# Change requests\n\n" + CR_HEAD
           + '| CR-001 | Drafts are versions; in FR-01\'s criterion "store the draft (…)" becomes "store the version (title, body)" and "confirm" becomes "confirm it"; FR-01\'s criterion gains: "WHILE offline THE SYSTEM SHALL queue the version" | change | FR-01 | grilling of #5; ADR-0001 | – | #5 | proposed |\n'
           + "| CR-002 | Variants replace versions | change | FR-03 → FR-04 | product owner 2026-12-03 | – | #6 | proposed |\n"
           + "| CR-003 | Export to a file | add | FR-02 | product owner 2026-12-03 | – | #7 | proposed |\n"
           + "| CR-004 | Search is fuzzy | change | FR-05 | product owner 2026-12-03 | – | #6 | proposed |\n"
           + '| CR-005 | Tags are plain | change | FR-06 | product owner 2026-12-03 | – | #11 | proposed |\n'
           + "| CR-006 | Exports are gone | withdraw | FR-02 | product owner 2026-12-04 | – | #7 | proposed |\n")
INDEX = ("# Architecture Decision Records\n\n## Index\n\n| ADR | Title | Status | Refined by |\n|---|---|---|---|\n"
         + "| [ADR-0001](ADR-0001-drafts-are-versions.md) | Drafts are versions | proposed | – |\n"
         + "| [ADR-0002](ADR-0002-one-store.md) | One store | accepted | – |\n"
         + "| [ADR-0003](ADR-0003-two-stores.md) | Two stores | proposed | – |\n")
TABLE = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
ROADMAP = ("# Roadmap – demo\n\n## Stage\n- Current: P1\n- Stages: P0a, P0b, P1, P2, P3, P4, P5\n- Gate: –\n- Done when: –\n\n"
           + "## Now\n" + TABLE
           + "| E1 | Prototype v1 | – | – | in-progress | #2 | – |\n"
           + "| US-01 | Drafts | FR-01 | – | done | #5 | ADR-0001 |\n"
           + "| T-01 | Variants | FR-03, FR-04 | – | planned | #6 | ADR-0003 |\n"
           + "| T-02 | Export | FR-02 | – | planned | #7 | – |\n"
           + "| T-03 | Search and tags | FR-05, FR-06 | – | planned | – | – |\n"
           + "\n## Next\n" + TABLE + "\n## Later\n" + TABLE)


def adr(number: str, title: str, status: str, supersedes: str = "") -> str:
    return (f"---\nstatus: {status}\ndate: 2026-12-01\ndecision-date:{' 2026-12-01' if status != 'proposed' else ''}\n"
            f"deciders: The maintainer\nsupersedes:{' ' + supersedes if supersedes else ''}\nsuperseded-by:\n---\n"
            f"# ADR-{number} {title}\n\nText.\n")


def issue(number: int, title: str, kind: str | None, closed_by: list[int] = (), state: str = "OPEN") -> dict:
    return {"number": number, "title": title, "state": state, "issueType": {"name": kind} if kind else None,
            "comments": [], "closedByPullRequestsReferences": [{"number": n} for n in closed_by]}


class Fixture:
    def __init__(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="accept-records-test-"))
        self.origin, self.repo, self.bin = self.tmp / "origin.git", self.tmp / "repo", self.tmp / "bin"
        self.state = self.tmp / "state.json"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(self.origin)], check=True, env=ENV)
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.repo)], check=True, env=ENV)
        files = {"docs/requirements/requirements.md": REQUIREMENTS, "docs/requirements/changes.md": CHANGES,
                 "docs/adr/README.md": INDEX, "docs/roadmap.md": ROADMAP,
                 "docs/adr/ADR-0001-drafts-are-versions.md": adr("0001", "Drafts are versions", "proposed"),
                 "docs/adr/ADR-0002-one-store.md": adr("0002", "One store", "accepted"),
                 "docs/adr/ADR-0003-two-stores.md": adr("0003", "Two stores", "proposed", "ADR-0002")}
        for path, text in files.items():
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text(text, encoding="utf-8")
        shutil.copytree(ROOT / "scripts" / "ci", self.repo / "scripts" / "ci",
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: #1 seed")
        self.git("remote", "add", "origin", str(self.origin))
        self.git("push", "-q", "origin", "develop")
        self.bin.mkdir()
        (self.bin / "gh").write_text(FAKE_GH, encoding="utf-8")
        (self.bin / "gh").chmod(0o755)
        self.write_state({"permission": "write", "fail": [], "pulls": {
            "8": {"state": "MERGED", "baseRefName": "develop", "mergeCommit": {"oid": "abcdef0123456789"}},
        }, "issues": {str(i["number"]): i for i in [
            issue(2, "E1 Prototype v1", "Epic"), issue(5, "US-01 Drafts", "User Story", [8], "CLOSED"),
            issue(6, "T-01 Variants", "Task"), issue(7, "T-02 Export", "Task"), issue(11, "Tags look odd", "Bug"),
        ]}})

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, text=True,
                              env=ENV).stdout

    def write_state(self, state: dict) -> None:
        self.state.write_text(json.dumps(state), encoding="utf-8")

    def read_state(self) -> dict:
        return json.loads(self.state.read_text(encoding="utf-8"))

    def calls(self) -> list[list[str]]:
        log = Path(str(self.state) + ".log")
        return [json.loads(line) for line in log.read_text().splitlines()] if log.is_file() else []

    def writes(self) -> list[list[str]]:
        return [c for c in self.calls() if c[:2] in (["issue", "create"], ["issue", "comment"], ["pr", "create"])]

    def run(self, *args: str) -> subprocess.CompletedProcess:
        env = {**ENV, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "FAKE_GH_STATE": str(self.state)}
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--date", DATE], cwd=self.repo, capture_output=True,
                              text=True, env=env)

    def at_origin(self, branch: str, path: str) -> str:
        return self.git("show", f"origin/{branch}:{path}")


class AcceptRecords(unittest.TestCase):
    def setUp(self) -> None:
        self.f = Fixture()
        self.addCleanup(shutil.rmtree, self.f.tmp, True)

    def preview(self, *args: str) -> subprocess.CompletedProcess:
        done = self.f.run(*args)
        self.assertEqual(self.f.writes(), [], "the preview made a gh write")
        self.assertEqual(self.f.git("status", "--porcelain"), "", "the preview changed a file")
        return done

    # --- User Story 1

    def test_preview_of_an_acceptance_changes_nothing_and_names_every_edit(self) -> None:
        done = self.preview("ADR-0001", "CR-001", "--words", "Akceptuję oba")
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout
        self.assertIn("ADR-0001 `status: accepted`, `decision-date: 2026-12-12`", out)
        self.assertIn("ADR-0001 index row `accepted`", out)
        self.assertIn("CR-001 `accepted`", out)
        self.assertIn('"store the draft (…)" becomes "store the version (title, body)"', out)
        self.assertIn('Task: "Record the acceptance of ADR-0001 and CR-001", parent #2', out)
        self.assertIn("comment under #5 (US-01, #5)", out)
        self.assertIn("branch: docs/<task>-accept-adr-0001-cr-001", out)
        self.assertIn("title: docs: #<task> accept ADR-0001 and CR-001, amend FR-01", out)
        self.assertIn('in the maintainer\'s own words "Akceptuję oba"', out)
        self.assertIn('FR-01: Source gains "CR-001 (US-01, #5; ADR-0001), accepted 2026-12-12, implemented by #8"', out)
        self.assertIn("FR-01 old: …a user saves THE SYSTEM SHALL store the draft (title, body) and confirm\n", out)
        self.assertIn("FR-01 new: …a user saves THE SYSTEM SHALL store the version (title, body) and confirm it; "
                      "WHILE offline THE SYSTEM SHALL queue the version\n", out)
        self.assertIn('- FR-01: its Source gains "CR-001 (US-01, #5; ADR-0001), accepted 2026-12-12, implemented by #8".', out)
        self.assertIn("FR-01 stays `implemented`.", out)
        self.assertIn("<!-- af-accept-records #<task> -->", out)

    def test_amendments_follow_the_quoted_text_and_extend_the_source(self) -> None:
        plan = self.plan(["ADR-0001", "CR-001"])
        row = next(e.new for e in plan.edits if e.path.endswith("requirements.md"))
        self.assertIn("THE SYSTEM SHALL store the version (title, body) and confirm it; WHILE offline THE SYSTEM SHALL "
                      "queue the version |", row)
        self.assertIn("| grilling 2026-12-01; CR-001 (US-01, #5; ADR-0001), accepted 2026-12-12, implemented by #8 | "
                      "implemented |", row)

    def test_an_explicit_edit_amends_an_fr_whose_request_quotes_nothing(self) -> None:
        plan = self.plan(["CR-005"], edits=[("FR-06", "the tag and the tag colour", "the tag")])
        row = next(e.new for e in plan.edits if e.path.endswith("requirements.md"))
        self.assertIn("SHALL show the tag | grilling 2026-12-02; CR-005 (Bug #11), accepted 2026-12-12 | implemented |", row)

    def test_an_adr_alone_changes_only_the_adr_and_its_row(self) -> None:
        done = self.preview("ADR-0001", "--words", "Akceptuję ADR-0001")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("No FR changes.", done.stdout)
        self.assertNotIn("requirements.md", done.stdout.split("Description:")[0])

    def test_yes_opens_the_task_comments_pushes_and_opens_the_pull_request(self) -> None:
        done = self.f.run("ADR-0001", "CR-001", "--words", "Akceptuję oba", "--question", "Akceptujesz?",
                          "--co-author", "Claude <noreply@example.invalid>", "--footer", "🤖 by an agent", "--yes")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        state = self.f.read_state()
        task = state["issues"]["12"]
        self.assertEqual(task["title"], "Record the acceptance of ADR-0001 and CR-001")
        self.assertEqual((task["issueType"], task["parent"]), ({"name": "Task"}, "2"))
        comment = state["issues"]["5"]["comments"][0]["body"]
        self.assertIn('in the maintainer\'s own words: "Akceptuję oba" (to the question "Akceptujesz?"). Recorded in #12.', comment)
        self.assertIn("<!-- af-accept-records #12 -->", comment)
        branch = "docs/12-accept-adr-0001-cr-001"
        pull = state["pulls"]["101"]
        self.assertEqual((pull["headRefName"], pull["baseRefName"], pull["title"]),
                         (branch, "develop", "docs: #12 accept ADR-0001 and CR-001, amend FR-01"))
        body = pull["body"]
        for line in ("Closes #12", "Spec: lean path", "## What and why", "## IDs", "## Decisions",
                     "- Q: Akceptujesz? → A: Yes, the maintainer, 2026-12-12 (\"Akceptuję oba\").",
                     "## How it was checked", f"Reviewers: {ar.REVIEWERS}", "🤖 by an agent"):
            self.assertIn(line, body)
        head = self.f.git("rev-parse", "--short=8", f"origin/{branch}").strip()
        self.assertIn(f"Review: round 1 at {head}, verdict pass", body)
        self.assertIn("`check_review_record.py` passes", body)
        log = self.f.git("log", "--format=%s%n%b", "-1", f"origin/{branch}")
        self.assertIn("docs: #12 accept ADR-0001 and CR-001, amend FR-01", log)
        self.assertIn("Co-Authored-By: Claude <noreply@example.invalid>", log)
        self.assertIn("status: accepted", self.f.at_origin(branch, "docs/adr/ADR-0001-drafts-are-versions.md"))
        self.assertIn("ADR-0001-drafts-are-versions.md) | Drafts are versions | accepted |",
                      self.f.at_origin(branch, "docs/adr/README.md"))
        self.assertNotIn(branch, self.f.git("worktree", "list"))
        self.assertIn("Next: af-merge 101", done.stdout)
        # a second run reuses the Task, skips the comment and the pull request
        again = self.f.run("ADR-0001", "CR-001", "--words", "Akceptuję oba", "--yes")
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        state = self.f.read_state()
        self.assertEqual(len(state["issues"]), 6)
        self.assertEqual(len(state["issues"]["5"]["comments"]), 1)
        self.assertEqual(sorted(state["pulls"]), ["101", "8"])
        self.assertIn("(already open)", again.stdout)

    # --- User Story 2

    def test_refusals_write_nothing(self) -> None:
        cases = {
            "no words": (["ADR-0001"], "statuses come only from the maintainer"),
            "unknown": (["ADR-0009", "--words", "Tak"], "ADR-0009: no such record"),
            "accepted": (["ADR-0002", "--words", "Tak"], "ADR-0002 is `accepted`, not `proposed`"),
            "twice": (["CR-005", "--words", "Tak", "--edit", "FR-06", "the tag", "x"], "occurs 2 times"),
            "absent": (["CR-005", "--words", "Tak", "--edit", "FR-06", "no such text", "x"], "occurs 0 times"),
            "no operation": (["CR-004", "--words", "Tak"], "FR-05: CR-004 names it but quotes no change"),
            "no item": (["ADR-0003", "--words", "Tak", "--item", "T-99"], "no such roadmap row"),
        }
        for name, (args, message) in cases.items():
            with self.subTest(name):
                done = self.preview(*args)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn(message, done.stderr)

    def test_a_read_only_user_is_refused(self) -> None:
        state = self.f.read_state()
        state["permission"] = "read"
        self.f.write_state(state)
        done = self.preview("ADR-0001", "--words", "Tak")
        self.assertEqual(done.returncode, 1)
        self.assertIn("`read` access", done.stderr)

    def test_gh_that_cannot_be_read_exits_2(self) -> None:
        state = self.f.read_state()
        state["fail"] = ["issue view"]
        self.f.write_state(state)
        done = self.preview("CR-001", "--words", "Tak")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("Cannot read", done.stderr)

    def test_a_failing_check_blocks_before_the_push(self) -> None:
        tests = self.f.repo / "scripts" / "tests"
        tests.mkdir(parents=True)
        (tests / "test_core_citations.py").write_text(textwrap.dedent("""\
            import unittest
            class Fails(unittest.TestCase):
                def test_fails(self):
                    self.fail("a citation")
            """), encoding="utf-8")
        self.f.git("add", "-A")
        self.f.git("commit", "-q", "-m", "test: #1 a failing citation test")
        self.f.git("push", "-q", "origin", "develop")
        done = self.f.run("ADR-0001", "--words", "Tak", "--yes")
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertIn("review blocked: the citation tests;", done.stderr)
        self.assertEqual(self.f.git("ls-remote", "--heads", "origin", "docs/*"), "")
        self.assertNotIn("pr", [c[0] for c in self.f.writes()])

    def test_a_second_run_after_a_blocked_review_commits_and_opens_the_pull_request(self) -> None:
        tests = self.f.repo / "scripts" / "tests"
        tests.mkdir(parents=True)
        (tests / "test_core_citations.py").write_text("import unittest\n\nclass Fails(unittest.TestCase):\n"
                                                      "    def test_fails(self):\n        self.fail('a citation')\n")
        self.f.git("add", "-A")
        self.f.git("commit", "-q", "-m", "test: #1 a failing citation test")
        self.f.git("push", "-q", "origin", "develop")
        blocked = self.f.run("ADR-0001", "CR-001", "--words", "Tak", "--yes")
        self.assertEqual(blocked.returncode, 3, blocked.stdout + blocked.stderr)
        self.assertIn("left: the review, the commit, the push, the pull request", blocked.stderr)
        branch = "docs/12-accept-adr-0001-cr-001"
        listed = self.f.git("worktree", "list", "--porcelain").split("\n")
        kept = Path(listed[listed.index(f"branch refs/heads/{branch}") - 2].split(" ", 1)[1])
        (kept / "notes.txt").write_text("a stray change")
        stray = self.f.run("ADR-0001", "CR-001", "--words", "Tak", "--yes")
        self.assertEqual(stray.returncode, 3, stray.stdout + stray.stderr)
        self.assertIn("has changes outside the planned files: notes.txt", stray.stderr)
        (kept / "notes.txt").unlink()
        self.f.git("rm", "-q", "scripts/tests/test_core_citations.py")  # the lead settles the cause on develop
        self.f.git("commit", "-q", "-m", "test: #1 drop the failing test")
        self.f.git("push", "-q", "origin", "develop")
        again = self.f.run("ADR-0001", "CR-001", "--words", "Tak", "--yes")
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertIn("(kept by an earlier run)", again.stdout)
        commits = self.f.git("log", "--format=%s", f"origin/develop..origin/{branch}").split("\n")
        self.assertEqual([c for c in commits if c], ["docs: #12 accept ADR-0001 and CR-001, amend FR-01"])
        self.assertIn("pull request #101", again.stdout)
        self.assertNotIn("scripts/tests/test_core_citations.py",
                         self.f.git("ls-tree", "-r", "--name-only", f"origin/{branch}"))  # reviewed is pushed
        self.assertFalse(kept.parent.exists())

    def test_the_mechanical_check_finds_a_criterion_that_is_not_the_requests_text(self) -> None:
        plan = self.plan(["CR-001"])
        self.assertEqual(ar.verify_amendments(self.f.repo, plan), ["FR-01: its criterion is not the change request's text"])
        changes = self.f.repo / "docs/requirements/changes.md"
        changes.write_text(changes.read_text().replace('"confirm" becomes', '"agree" becomes'))
        self.assertIn('the text "agree" (CR-001) occurs 0 times', " ".join(ar.verify_amendments(self.f.repo, plan)))
        changes.write_text(changes.read_text().replace('"agree" becomes', '"confirm" becomes'))
        ar.apply_edits(self.f.repo, plan.edits)
        self.assertEqual(ar.verify_amendments(self.f.repo, plan), [])

    # --- User Story 3

    def test_rejection_of_an_adr(self) -> None:
        done = self.preview("ADR-0001", "--reject", "--words", "Odrzucam")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ADR-0001 `status: rejected`", done.stdout)
        self.assertIn('Task: "Record the rejection of ADR-0001"', done.stdout)
        self.assertIn("title: docs: #<task> reject ADR-0001", done.stdout)

    def test_rejection_of_a_change_request_withdraws_the_rows_it_added(self) -> None:
        plan = self.plan(["CR-003"], mode="reject")
        self.assertEqual(plan.statuses, {"CR-003": "rejected", "FR-02": "deprecated"})
        row = next(e.new for e in plan.edits if e.path.endswith("requirements.md"))
        self.assertIn("| CR-003; withdrawn: rejected 2026-12-12 (CR-003) | deprecated |", row)

    def test_a_replacement_with_its_new_row_named(self) -> None:
        plan = self.plan(["CR-002", "FR-04"], evidence=114)
        self.assertEqual(plan.statuses, {"CR-002": "accepted", "FR-03": "deprecated (→ FR-04)", "FR-04": "implemented"})
        rows = [e.new for e in plan.edits if e.path.endswith("requirements.md")]
        self.assertIn("| CR-002; replaces FR-03; accepted by the maintainer 2026-12-12, implemented by #114 | implemented |",
                      rows[1])
        self.assertEqual(plan.stays_proposed, [])

    def test_a_replacement_alone_leaves_the_new_row_proposed(self) -> None:
        done = self.preview("CR-002", "--words", "Tak")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("FR-03 `deprecated (→ FR-04)`", done.stdout)
        self.assertIn("FR-04 stays `proposed`: add FR-04 to the IDs to accept its wording", done.stdout)

    def test_a_withdrawal(self) -> None:
        plan = self.plan(["CR-006"])
        self.assertEqual(plan.statuses, {"CR-006": "accepted", "FR-02": "deprecated"})

    def test_superseding(self) -> None:
        plan = self.plan(["ADR-0003"])
        self.assertEqual(plan.statuses, {"ADR-0003": "accepted", "ADR-0002": "superseded"})
        old = next(e.new for e in plan.edits if e.path.endswith("ADR-0002-one-store.md"))
        self.assertIn("status: superseded\n", old)
        self.assertIn("superseded-by: ADR-0003\n", old)
        self.assertEqual(plan.item().label, "T-01, #6")
        rows = [e.new for e in plan.edits if e.path.endswith("README.md")]
        self.assertEqual(len(rows), 2)
        self.assertIn("| Two stores | accepted |", rows[0])
        self.assertIn("| One store | superseded |", rows[1])

    def test_an_adr_names_its_item_by_its_spec_directory(self) -> None:
        path = self.f.repo / "docs/adr/ADR-0001-drafts-are-versions.md"
        path.write_text(path.read_text().replace("Text.", "See specs/011-plain-tags/ and roadmap US-01."))
        self.assertEqual(self.plan(["ADR-0001"]).item().label, "Bug #11")

    def test_a_named_row_a_request_adds_must_be_proposed(self) -> None:
        path = self.f.repo / "docs/requirements/requirements.md"
        path.write_text(path.read_text().replace("CR-002; replaces FR-03 | proposed |", "CR-002; replaces FR-03 | accepted |"))
        self.assertIn("FR-04 is `accepted`, not `proposed`: its wording cannot be accepted again",
                      " ".join(self.refusals(["CR-002", "FR-04"])))

    def test_an_adr_without_a_derivable_item_is_refused(self) -> None:
        (self.f.repo / "docs/adr/ADR-0004-alone.md").write_text(adr("0004", "Alone", "proposed"))
        index = self.f.repo / "docs/adr/README.md"
        index.write_text(index.read_text() + "| [ADR-0004](ADR-0004-alone.md) | Alone | proposed | – |\n")
        self.assertIn("ADR-0004: its item is unclear (no spec, no roadmap row): pass --item #N or a row ID",
                      self.refusals(["ADR-0004"]))

    def test_a_failed_step_names_what_is_left_and_a_second_run_goes_on(self) -> None:
        state = self.f.read_state()
        state["fail"] = ["pr create"]
        self.f.write_state(state)
        done = self.f.run("ADR-0001", "--words", "Tak", "--yes")
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertIn("left: the pull request; run the same command again to go on", done.stderr)
        branch = "docs/12-accept-adr-0001"
        self.assertIn(branch, self.f.git("worktree", "list", "--porcelain"))
        state = self.f.read_state()
        state["fail"] = []
        self.f.write_state(state)
        again = self.f.run("ADR-0001", "--words", "Tak", "--yes")
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertIn("(kept by an earlier run)", again.stdout)
        self.assertIn("pull request #101", again.stdout)
        self.assertNotIn(branch, self.f.git("worktree", "list", "--porcelain"))
        self.assertEqual(len(self.f.git("log", "--format=%H", f"origin/develop..origin/{branch}").split()), 1)

    def test_json_output(self) -> None:
        done = self.preview("ADR-0001", "CR-001", "--words", "Tak", "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        data = json.loads(done.stdout)
        self.assertEqual((data["mode"], data["refusals"], data["pull_request"]), ("accept", [], None))
        self.assertEqual(data["plan"]["statuses"], {"CR-001": "accepted", "ADR-0001": "accepted"})
        self.assertEqual(data["plan"]["task_title"], "Record the acceptance of ADR-0001 and CR-001")
        refused = json.loads(self.preview("ADR-0002", "--words", "Tak", "--json").stdout)
        self.assertEqual(refused["refusals"], ["ADR-0002 is `accepted`, not `proposed`"])

    def test_a_long_title_names_the_first_ids_and_how_many_more(self) -> None:
        ids = [f"ADR-{n:04d}" for n in range(101, 110)]
        plan = ar.Plan("accept", ids, DATE)
        title = ar.title_of(plan, 1234)
        self.assertLessEqual(len(title), ar.TITLE_LIMIT)
        self.assertRegex(title, r"^docs: #1234 accept ADR-0101, ADR-0102, .* and \d more$")

    def test_an_owner_without_issue_types_gets_a_task_without_one(self) -> None:
        state = self.f.read_state()
        state["no_types"] = True
        self.f.write_state(state)
        done = self.f.run("ADR-0001", "--words", "Tak", "--yes")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        task = self.f.read_state()["issues"]["12"]
        self.assertEqual((task["title"], task["issueType"], task["parent"]), ("Record the acceptance of ADR-0001", None, None))

    def test_a_product_without_a_roadmap(self) -> None:
        (self.f.repo / "docs/roadmap.md").unlink()
        plan = self.plan(["CR-005"], edits=[("FR-06", "the tag and the tag colour", "the tag")])
        self.assertEqual((plan.item().label, plan.task_parent), ("Bug #11", None))

    # --- helpers

    def refusals(self, ids: list[str], **kw) -> list[str]:
        return self.plan(ids, expect_refusals=True, **kw)

    def plan(self, ids: list[str], mode: str = "accept", expect_refusals: bool = False, **kw):
        class FakeGitHub:
            def __init__(self, state: dict) -> None:
                self.state = state

            def issue(self, n: int) -> dict:
                return self.state["issues"][str(n)]

            def merged_pull(self, n: int):
                refs = self.issue(n).get("closedByPullRequestsReferences") or []
                return (8, "abcdef01") if refs else None

            def open_issue(self, title: str):
                return None

        request = ar.Request(ids=ids, words="Tak", mode=mode, date=DATE, **kw)
        plan, refusals = ar.plan_request(self.f.repo, FakeGitHub(self.f.read_state()), request, rev=None)
        if expect_refusals:
            return refusals
        self.assertEqual(refusals, [])
        return plan


class Amendments(unittest.TestCase):
    def test_operations_by_requirement(self) -> None:
        change = ('In FR-33\'s criterion "the roadmap items with their states" becomes "the items"; in FR-54\'s '
                  'criterion "read the open pull requests (…)" gains "and the open issues"; FR-65\'s criterion gains: "WHILE x"')
        found = ar.amendments_of("CR-031", change)
        self.assertEqual([(a.kind, a.anchor, a.text) for a in found["FR-33"]],
                         [("becomes", "the roadmap items with their states", "the items")])
        self.assertEqual([(a.kind, a.anchor) for a in found["FR-54"]], [("gains-after", "read the open pull requests (…)")])
        self.assertEqual([(a.kind, a.text) for a in found["FR-65"]], [("gains-end", "WHILE x")])

    def test_the_ellipsis_matches_the_shortest_text(self) -> None:
        amendment = ar.Amendment("FR-54", "gains-after", "read the open pull requests (…)", "and the issues", "CR-031")
        self.assertEqual(ar.apply_amendment("SHALL read the open pull requests (title, author) from the API (x)", amendment),
                         "SHALL read the open pull requests (title, author) and the issues from the API (x)")

    def test_set_cell_keeps_the_rest_of_the_line(self) -> None:
        line = "| FR-01 | a \\| b | Must |  proposed  |"
        self.assertEqual(ar.set_cell(line, 3, "accepted"), "| FR-01 | a \\| b | Must |  accepted  |")


class Replays(unittest.TestCase):
    """The planner on the parents of #678, #682 and #684 gives their merged registers byte for byte (SC-001)."""

    CASES = (
        ("eac7a3fd", ["ADR-0118", "CR-032"], {673: "Bug"}, {673: (674, "6f580caf")},
         "docs: #677 accept ADR-0118 and CR-032, amend FR-65"),
        ("455e3393", ["ADR-0117", "CR-031"], {622: "User Story"}, {622: (680, "28672ac4")},
         "docs: #681 accept ADR-0117 and CR-031, amend FR-33 and FR-54"),
        ("e73962cd", ["ADR-0116"], {621: "Task"}, {621: (676, "caa1fb02")}, "docs: #683 accept ADR-0116"),
    )

    def test_replays(self) -> None:
        for merge, ids, kinds, pulls, title in self.CASES:
            with self.subTest(merge):
                known = subprocess.run(["git", "cat-file", "-e", f"{merge}~1"], cwd=ROOT, capture_output=True)
                if known.returncode != 0:
                    self.skipTest(f"{merge} is not in this clone's history")

                class FakeGitHub:
                    def issue(self, n: int) -> dict:
                        return {"issueType": {"name": kinds[n]}}

                    def merged_pull(self, n: int):
                        return pulls.get(n)

                    def open_issue(self, title: str):
                        return None

                request = ar.Request(ids=ids, words="Tak", date=DATE)
                plan, refusals = ar.plan_request(ROOT, FakeGitHub(), request, rev=f"{merge}~1")
                self.assertEqual(refusals, [])
                task = int(title.split("#")[1].split()[0])
                self.assertEqual(ar.title_of(plan, task), title)
                before = ar.Source(ROOT, f"{merge}~1")
                files: dict[str, str] = {}
                for edit in plan.edits:
                    text = files.get(edit.path, before.read(edit.path))
                    if edit.line == 0:
                        text = edit.new
                    else:
                        lines = text.split("\n")
                        self.assertEqual(lines[edit.line - 1], edit.old)
                        lines[edit.line - 1] = edit.new
                        text = "\n".join(lines)
                    files[edit.path] = text
                for path, text in files.items():
                    merged = subprocess.run(["git", "show", f"{merge}:{path}"], cwd=ROOT, capture_output=True,
                                            check=True).stdout.decode("utf-8")
                    self.assertEqual(text, merged, path)


if __name__ == "__main__":
    unittest.main()
