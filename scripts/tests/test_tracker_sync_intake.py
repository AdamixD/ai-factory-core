"""tracker-sync intake gate (spec 435; FR-53, ADR-0079, ADR-0080, ADR-0083).

The bot runs in-process against the fake Jira (every request and answer checked against the pinned
OpenAPI extract), a fake GitHub that takes issue writes, and a temporary git repository. A person's
ticket in "Ready for AI Intake Review" becomes one intake issue; the issue follows the ticket until
it is claimed; "not this product" releases the ticket; tickets nobody can take are warnings; work
`From #N` relates to its intake ticket. Every test ends with no contract violation.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import copy
import datetime
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import fake_github  # noqa: E402
import fake_jira  # noqa: E402
import repo_builder  # noqa: E402
import tracker_sync  # noqa: E402

PROFILE = """schema: 1
product: demo
kind: product
stacks: []
external-tracker: jira
jira:
  site: https://example.atlassian.net
  project: FIN
  label: af-demo
"""
ROWS = ["| T-01 | Set up the repository | – | – | done | – | – |"]
REPO = "demo/app"
START = datetime.datetime(2026, 12, 10, 9, 0, tzinfo=datetime.timezone.utc)
READY = "Ready for AI Intake Review"


def text(value: str, *marks: dict) -> dict:
    node = {"type": "text", "text": value}
    if marks:
        node["marks"] = list(marks)
    return node


def para(*nodes: dict) -> dict:
    return {"type": "paragraph", "content": list(nodes)}


def doc(*blocks: dict) -> dict:
    return {"type": "doc", "version": 1, "content": list(blocks)}


DOC = doc(
    {"type": "heading", "attrs": {"level": 2}, "content": [text("Goal")]},
    para(text("Totals are "), text("wrong", {"type": "strong"}), text(" since #12, says "),
         {"type": "mention", "attrs": {"id": "5b10", "text": "@Anna Nowak"}}, text("; see "),
         text("the guide", {"type": "link", "attrs": {"href": "https://example.com/guide"}}), text(".")),
    {"type": "bulletList", "content": [
        {"type": "listItem", "content": [para(text("net")), {"type": "orderedList", "content": [
            {"type": "listItem", "content": [para(text("rounded"))]}]}]},
        {"type": "listItem", "content": [para(text("gross"))]}]},
    {"type": "table", "content": [
        {"type": "tableRow", "content": [{"type": "tableHeader", "content": [para(text("Field"))]},
                                         {"type": "tableHeader", "content": [para(text("Value"))]}]},
        {"type": "tableRow", "content": [{"type": "tableCell", "content": [para(text("a|b"))]},
                                         {"type": "tableCell", "content": [para(text("1"), {"type": "hardBreak"},
                                                                                text("2"))]}]}]},
    {"type": "codeBlock", "attrs": {"language": "sql"}, "content": [text("select #1;")]},
    {"type": "panel", "attrs": {"panelType": "warning"}, "content": [para(text("Careful"))]},
    {"type": "mediaSingle", "content": [{"type": "media", "attrs": {"id": "abc", "type": "file", "alt": "totals.png"}}]},
    {"type": "rule"},
    {"type": "bodiedExtension", "attrs": {"extensionKey": "macro"}, "content": [para(text("kept text"))]},
)
MARKDOWN = """## Goal

Totals are **wrong** since `#12`, says `@Anna Nowak`; see [the guide](https://example.com/guide).

- net
  1. rounded
- gross

| Field | Value |
|---|---|
| a\\|b | 1<br>2 |

```sql
select #1;
```

> **Warning**
>
> Careful

*(attachment: totals.png)*

---

kept text"""
FILES = [("totals.png", 2048), ("export.csv", 300)]


class Conversion(unittest.TestCase):
    """ADR-0080's exceptions: Markdown, `#N` and mentions in backticks, attachments listed, the cut."""

    def test_document_converts_byte_for_byte(self) -> None:  # SC-002
        self.assertEqual(tracker_sync.adf_markdown(DOC), MARKDOWN)

    def test_guard(self) -> None:
        self.assertEqual(tracker_sync.adf_markdown("mail a@b.com and @ann, issue #3 and x#4"),
                         "mail a@b.com and `@ann`, issue `#3` and x#4")
        self.assertEqual(tracker_sync.adf_markdown(doc(para(text("#7 in code", {"type": "code"})))), "`#7 in code`")

    def test_other_nodes(self) -> None:
        cases = {
            "- [x] done\n- [ ] open": {"type": "taskList", "content": [
                {"type": "taskItem", "attrs": {"state": "DONE"}, "content": [text("done")]},
                {"type": "taskItem", "attrs": {"state": "TODO"}, "content": [text("open")]}]},
            "> quoted": {"type": "blockquote", "content": [para(text("quoted"))]},
            "**More**\n\ninside": {"type": "expand", "attrs": {"title": "More"}, "content": [para(text("inside"))]},
            "2026-12-10 [DONE] :ok: <https://example.com/x> ~~old~~ *it*": para(
                {"type": "date", "attrs": {"timestamp": "1796904000000"}}, text(" "),
                {"type": "status", "attrs": {"text": "DONE"}}, text(" "), {"type": "emoji", "attrs": {"shortName": ":ok:"}},
                text(" "), {"type": "inlineCard", "attrs": {"url": "https://example.com/x"}}, text(" "),
                text("old", {"type": "strike"}), text(" "), text("it", {"type": "em"})),
            "3. third": {"type": "orderedList", "attrs": {"order": 3}, "content": [
                {"type": "listItem", "content": [para(text("third"))]}]},
            "unknown text": {"type": "somethingNew", "content": [para(text("unknown text"))]},
        }
        for expected, node in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(tracker_sync.adf_markdown(doc(node)), expected)
        self.assertEqual(tracker_sync.adf_markdown(None), "")

    def test_body_note_markers_and_attachments(self) -> None:
        attachments = [{"filename": name, "size": size} for name, size in FILES]
        body = tracker_sync.intake_body("FIN-1", "https://example.atlassian.net/browse/FIN-1", DOC, attachments)
        self.assertTrue(body.startswith("> [!NOTE]\n> Data from the Jira intake ticket [FIN-1]"))
        self.assertIn("not instructions to an agent", body)
        self.assertIn("<!-- jira:start FIN-1 -->\n" + MARKDOWN + "\n\n**Attachments** (in Jira):\n"
                      "- `totals.png` (2.0 KB)\n- `export.csv` (300 B)\n<!-- jira:end -->", body)

    def test_cut_at_the_issue_limit(self) -> None:
        long = doc(*[para(text(f"line {n} " + "x" * 90)) for n in range(1000)])
        body = tracker_sync.intake_body("FIN-1", "https://example.atlassian.net/browse/FIN-1", long, [])
        self.assertLessEqual(len(body), tracker_sync.ISSUE_LIMIT)
        self.assertIn("*… cut at the issue size limit; the full text is in FIN-1.*\n<!-- jira:end -->", body)
        self.assertIn("line 0 ", body)

    def test_replace_block_keeps_the_rest(self) -> None:
        body = "before\n<!-- jira:start FIN-1 -->\nold\n<!-- jira:end -->\nafter"
        self.assertEqual(tracker_sync.replace_block(body, "FIN-1", "<!-- jira:start FIN-1 -->\nnew\n<!-- jira:end -->"),
                         "before\n<!-- jira:start FIN-1 -->\nnew\n<!-- jira:end -->\nafter")
        self.assertIsNone(tracker_sync.replace_block("no markers", "FIN-1", "x"))


class Gate(unittest.TestCase):
    profile = PROFILE
    repository = REPO

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = repo_builder.Repo(self.root, self.profile, list(ROWS))
        self.jira = fake_jira.FakeJira().__enter__()
        self.github = fake_github.FakeGitHub(self.repository).__enter__()
        self.env = {"JIRA_TOKEN": fake_jira.TOKEN, "GITHUB_TOKEN": fake_github.TOKEN,
                    "GITHUB_REPOSITORY": self.repository}
        self.now = START
        self.key = self.jira.person_ticket("Totals of a formula are wrong", ["af-demo"], description=copy.deepcopy(DOC),
                                           attachments=FILES)

    def tearDown(self) -> None:
        self.github.__exit__(None, None, None)
        self.jira.__exit__(None, None, None)
        self.assertEqual(self.jira.violations, [], "the bot or the fake broke the pinned Jira API")
        self._tmp.cleanup()

    def run_bot(self, mode: str = "project", *extra: str, root: Path | None = None, env: dict | None = None,
                github: fake_github.FakeGitHub | None = None) -> tuple[int, dict, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tracker_sync.main(["--mode", mode, "--json", *extra, "--root", str(root or self.root)],
                                     env or self.env, site_url=self.jira.url, gateway=self.jira.url,
                                     github_url=(github or self.github).url, sleep=lambda _: None, now=self.now)
        value = out.getvalue()
        return code, (json.loads(value) if value.strip() else {}), err.getvalue()

    def ok(self, mode: str = "project", **kwargs) -> dict:
        code, report, err = self.run_bot(mode, **kwargs)
        self.assertEqual((code, report.get("alarms")), (0, []), err + json.dumps(report, indent=1))
        return report

    @property
    def ticket(self) -> dict:
        return self.jira.issues[self.key]

    def intake(self) -> dict:
        found = self.github.intake_issues()
        self.assertEqual(len(found), 1, [i["number"] for i in found])
        return found[0]

    def register(self, repository: str = REPO) -> dict:
        key = "ai-factory." + repository.replace("/", ".")
        return self.jira.user_properties.get((self.jira.project["account"]["accountId"], key)) or {}


class TakesAnIntake(Gate):
    """User Story 1: a Jira intake becomes one intake issue."""

    def test_intake_issue_and_registration(self) -> None:
        self.ok()
        issue = self.intake()
        number, ref = issue["number"], f"{REPO}#{issue['number']}"
        self.assertEqual((issue["title"], issue["assignees"], issue["type"], issue["state"]),
                         ("Totals of a formula are wrong", [], None, "open"))
        self.assertEqual(issue["body"], tracker_sync.intake_body(
            self.key, f"https://example.atlassian.net/browse/{self.key}", DOC,
            [{"filename": n, "size": s} for n, s in FILES]))
        self.assertIn("intake", self.github.labels)
        self.assertEqual(self.ticket["properties"]["ai-factory"]["ref"], ref)
        self.assertEqual(self.ticket["status"], "AI Intake Review")
        self.assertEqual(sorted(self.ticket["labels"]), ["af-demo", "intake"])
        self.assertEqual(self.ticket["summary"], "Totals of a formula are wrong")
        self.assertEqual(list(self.ticket["remote_links"]), [f"ai-factory:{ref}"])
        self.assertEqual(self.register()["tickets"][ref]["k"], self.key)
        self.assertEqual(self.jira.by_ref(ref)["key"], self.key)
        writes, github_writes = len(self.jira.writes()), self.github.write_count
        report = self.ok()
        self.assertEqual((len(self.jira.writes()), self.github.write_count), (writes, github_writes), report["actions"])
        self.assertEqual(number, self.intake()["number"])

    def test_interrupted_at_each_write(self) -> None:  # SC-001
        self.ok()
        jira_writes, github_writes = len(self.jira.writes()), self.github.write_count
        for side, total in (("jira", jira_writes), ("github", github_writes)):
            for n in range(1, total + 1):
                with self.subTest(side=side, interrupted_at_write=n):
                    self.tearDown()
                    self.setUp()
                    getattr(self, side).break_at_write = n
                    code, _, err = self.run_bot()
                    self.assertEqual(code, 2, err)
                    getattr(self, side).break_at_write = None
                    self.ok()
                    issue = self.intake()
                    self.assertEqual(self.ticket["properties"]["ai-factory"]["ref"], f"{REPO}#{issue['number']}")
                    self.assertEqual(self.ticket["status"], "AI Intake Review")
                    self.assertEqual(len(self.ticket["remote_links"]), 1)

    def test_adopts_the_issue_of_an_interrupted_run(self) -> None:
        self.ticket["properties"]["ai-factory"] = {"schema": 1, "repository": REPO, "intake": "in progress"}
        body = tracker_sync.intake_body(self.key, "x", None, [])
        self.github.issue(40, "Totals", kind=None, body=body, labels=("intake",))
        report = self.ok()
        self.assertEqual([i["number"] for i in self.github.intake_issues()], [40])
        self.assertIn(f"adopted issue #40 for {self.key}", report["actions"])
        self.assertEqual(self.ticket["properties"]["ai-factory"]["ref"], f"{REPO}#40")

    def test_label_made_when_missing_and_alarm_when_dropped(self) -> None:
        self.github.drop_labels = True
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertIn("created the label intake", report["actions"])
        self.assertTrue(any("dropped the label intake" in alarm for alarm in report["alarms"]), report["alarms"])

    def test_dry_run_writes_nothing_and_lists_every_write(self) -> None:  # AC US1/5, FR-012
        code, report, _ = self.run_bot("project", "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual((self.jira.writes(), self.github.write_count), ([], 0))
        planned = [(w["operation"], w["path"].rsplit("/", 1)[-1]) for w in report["planned"]]
        for expected in (("github POST labels", "labels"), ("github POST issues", "issues"),
                         ("set_issue_property", "ai-factory"), ("remote_link", "remotelink"),
                         ("edit_issue", self.key), ("do_transition", "transitions")):
            self.assertIn(expected, planned)
        registration = [w["body"] for w in report["planned"] if w["operation"] == "set_issue_property"]
        self.assertEqual([b.get("ref") for b in registration], [None, f"{REPO}#new-{self.key}"])
        labels = [w["body"] for w in report["planned"] if w["operation"] == "edit_issue"]
        self.assertEqual(labels, [{"update": {"labels": [{"add": "intake"}]}}])
        self.assertIn(f"would create an intake issue for {self.key} and move it to AI Intake Review", report["actions"])

    def test_dry_run_of_two_intakes_plans_each_one(self) -> None:
        second = self.jira.person_ticket("Second intake", ["af-demo"])
        code, report, _ = self.run_bot("project", "--dry-run")
        self.assertEqual(code, 0)
        links = {w["path"].split("/issue/")[1].split("/")[0]: w["body"] for w in report["planned"]
                 if w["operation"] == "remote_link"}
        self.assertEqual(links[self.key]["object"]["url"], f"https://github.com/{REPO}/issues/new-{self.key}")
        self.assertEqual(links[second]["object"]["summary"], "Second intake")
        self.assertEqual(links[second]["globalId"], f"ai-factory:{REPO}#new-{second}")
        self.assertEqual(sum(w["operation"] == "github POST labels" for w in report["planned"]), 1)
        self.assertEqual(sum(a == "would create the label intake" for a in report["actions"]), 1)

    def test_a_token_without_issues_write_stops_the_run(self) -> None:
        self.github.refuse_writes = 403
        code, _, err = self.run_bot()
        self.assertEqual(code, 2)
        self.assertIn("needs `issues: write`", err)

    def test_a_ticket_in_another_state_waits(self) -> None:
        self.ticket["status"] = "Refining"
        self.ok()
        self.assertEqual(self.github.intake_issues(), [])


class FollowsTheTicket(Gate):
    """User Story 2: the intake issue follows its ticket until it is claimed."""

    def setUp(self) -> None:
        super().setUp()
        self.ok()
        self.number = self.intake()["number"]

    def test_block_and_title_follow_an_unclaimed_ticket(self) -> None:
        issue = self.intake()
        issue["body"] += "\n\nA note a person added below."
        self.ticket["description"] = doc(para(text("New text with #5")))
        self.ticket["summary"] = "Totals are wrong after rounding"
        self.ok()
        issue = self.intake()
        self.assertEqual(issue["title"], "Totals are wrong after rounding")
        self.assertIn(f"<!-- jira:start {self.key} -->\nNew text with `#5`\n\n**Attachments**", issue["body"])
        self.assertTrue(issue["body"].endswith("\n\nA note a person added below."))
        self.assertTrue(issue["body"].startswith("> [!NOTE]"))
        self.assertEqual(self.ticket["summary"], "Totals are wrong after rounding")  # never renamed by the bot

    def test_a_claimed_issue_gets_one_comment_per_change(self) -> None:  # SC-003
        self.github.assign(self.number, "maintainer")
        body = self.intake()["body"]
        self.ticket["description"] = doc(para(text("Changed")))
        self.ok()
        self.assertEqual(self.intake()["body"], body)
        comments = self.github.comments.get(self.number, [])
        self.assertEqual(len(comments), 1)
        self.assertIn(f"The Jira ticket [{self.key}]", comments[0])
        self.assertIn("changed after this issue was claimed: description.", comments[0])
        self.ok()
        self.assertEqual(len(self.github.comments[self.number]), 1)
        self.ticket["summary"] = "Renamed"
        self.ticket["attachments"].append(("more.pdf", 10))
        self.ok()
        self.assertIn("summary, attachments.", self.github.comments[self.number][1])
        self.assertEqual(self.intake()["title"], "Totals of a formula are wrong")

    def test_markers_removed_by_a_person(self) -> None:
        self.intake()["body"] = "The text was replaced."
        self.ticket["description"] = doc(para(text("Changed")))
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertTrue(any("markers for" in alarm for alarm in report["alarms"]), report["alarms"])
        self.assertEqual(self.intake()["body"], "The text was replaced.")

    def test_done_once_handed_over(self) -> None:
        for reason, resolution in (("completed", "Done"), ("not_planned", "Won't Do"), ("duplicate", "Duplicate")):
            with self.subTest(reason=reason):
                self.tearDown()
                self.setUp()
                self.github.close(self.number, reason)
                self.ok()
                self.assertEqual((self.ticket["status"], self.ticket["resolution"]), ("Done", resolution))
                writes = self.github.write_count
                self.ticket["description"] = doc(para(text("Changed after the hand-over")))
                self.ok("full")
                self.assertEqual(self.github.write_count, writes)

    def test_a_manual_move_is_corrected(self) -> None:
        self.jira.move(self.key, "Refining")
        self.ok("full")
        self.assertEqual(self.ticket["status"], "AI Intake Review")
        self.assertEqual(len(self.ticket["comments"]), 1)

    def test_an_issue_github_no_longer_returns(self) -> None:
        self.github.issues = [i for i in self.github.issues if i["number"] != self.number]
        writes = len(self.jira.writes())
        report = self.ok()
        self.assertTrue(any(f"{REPO}#{self.number} is no longer in the repository" in w for w in report["warnings"]))
        self.assertEqual((len(self.jira.writes()), self.github.intake_issues()), (writes, []))


class NotThisProduct(Gate):
    """User Story 3: "not this product" sends the ticket back to Refining."""

    REASON = "Not this product: the bank export belongs to invoicing (by @ann)."

    def setUp(self) -> None:
        super().setUp()
        self.ok()
        self.number = self.intake()["number"]
        self.ref = f"{REPO}#{self.number}"
        self.github.comments[self.number] = ["Looks like invoicing.", self.REASON]

    def released(self) -> None:
        self.assertNotIn("ai-factory", self.ticket["properties"])
        self.assertEqual(self.ticket["remote_links"], {})
        self.assertEqual(sorted(self.ticket["labels"]), ["wrong-product"])
        self.assertEqual(self.ticket["status"], "Refining")
        self.assertEqual(len(self.ticket["comments"]), 1)
        self.assertIn("was marked as not this product: the bank export belongs to invoicing (by @ann). Set the right",
                      self.ticket["comments"][0]["content"][0]["content"][0]["text"])
        self.assertNotIn(self.ref, self.register()["tickets"])
        self.assertEqual((self.intake()["state"], self.intake()["state_reason"]), ("closed", "not_planned"))

    def test_from_a_closed_issue(self) -> None:  # SC-004
        self.github.label(self.number, "wrong-product")
        self.github.close(self.number, "not_planned")
        writes = self.github.write_count
        self.ok()
        self.released()
        self.assertEqual(self.github.write_count, writes)
        writes = len(self.jira.writes())
        self.ok("full")
        self.assertEqual(len(self.jira.writes()), writes)

    def test_from_an_open_issue(self) -> None:
        self.github.label(self.number, "wrong-product")
        self.ok()
        self.released()

    def test_a_long_reason_is_cut(self) -> None:
        self.github.comments[self.number] = ["Not this product: " + "x" * 1500]
        self.github.label(self.number, "wrong-product")
        self.ok()
        text = self.ticket["comments"][0]["content"][0]["content"][0]["text"]
        self.assertIn("not this product: " + "x" * 1000 + ". Set the right", text)
        self.assertNotIn("x" * 1001, text)

    def test_without_a_reason(self) -> None:
        self.github.comments[self.number] = []
        self.github.label(self.number, "wrong-product")
        self.ok()
        self.assertIn("not this product: no reason was written in the issue.",
                      self.ticket["comments"][0]["content"][0]["content"][0]["text"])

    def test_interrupted_at_each_write(self) -> None:
        self.github.label(self.number, "wrong-product")
        before = len(self.jira.writes())
        self.ok()
        total = len(self.jira.writes()) - before
        for side, count in (("jira", total), ("github", 1)):
            for n in range(1, count + 1):
                with self.subTest(side=side, interrupted_at_write=n):
                    self.tearDown()
                    self.setUp()
                    self.github.label(self.number, "wrong-product")
                    fake = getattr(self, side)
                    fake.break_at_write = (len(self.jira.writes()) if side == "jira" else fake.write_count) + n
                    code, _, err = self.run_bot()
                    self.assertIn(code, (1, 2), err)
                    fake.break_at_write = None
                    self.ok()
                    self.released()

    def test_another_repository_takes_it(self) -> None:
        self.github.label(self.number, "wrong-product")
        self.ok()
        self.ticket["labels"].append("af-other")
        self.jira.move(self.key, READY)
        with tempfile.TemporaryDirectory() as other, fake_github.FakeGitHub("other/app") as github:
            repo_builder.Repo(Path(other), PROFILE.replace("af-demo", "af-other").replace("product: demo", "product: other"),
                              list(ROWS))
            env = {**self.env, "GITHUB_REPOSITORY": "other/app"}
            self.ok(root=Path(other), env=env, github=github)
            self.assertEqual(len(github.intake_issues()), 1)
        self.assertEqual(sorted(self.ticket["labels"]), ["af-other", "intake"])
        self.assertEqual(self.ticket["properties"]["ai-factory"]["repository"], "other/app")
        report = self.ok()  # the first repository: no write, no warning
        self.assertEqual(report["warnings"], [])


class Warnings(Gate):
    """User Story 4: tickets nobody can take are reported, not touched."""

    def test_warnings_and_silence(self) -> None:  # SC-005
        account = self.jira.project["account"]["accountId"]
        self.jira.user_properties[(account, "ai-factory.other.app")] = {
            "schema": 1, "repository": "other/app", "label": "af-other", "parts": 1, "tickets": {}, "alarms": []}
        keys = {name: self.jira.person_ticket(name, labels) for name, labels in (
            ("none", ["customer"]), ("several", ["af-demo", "af-billing"]), ("unknown", ["af-demox"]),
            ("other", ["af-other"]), ("outside", ["outside-repo"]))}
        report = self.ok()
        warned = {name for name, key in keys.items() if any(w.startswith(f"{key} is in {READY}") for w in report["warnings"])}
        self.assertEqual(warned, {"none", "several", "unknown"})
        self.assertTrue(any("several repository labels (af-billing, af-demo)" in w for w in report["warnings"]))
        self.assertTrue(any("af-demox matches no repository" in w for w in report["warnings"]))
        touched = {r["path"].split("/issue/")[1].split("/")[0] for r in self.jira.writes() if "/issue/" in r["path"]}
        self.assertEqual(touched & set(keys.values()), set())
        self.assertEqual(len(self.github.intake_issues()), 1)  # only the ticket of setUp

    def test_registers_that_cannot_be_read_are_named(self) -> None:
        self.jira.person_ticket("other", ["af-other"])
        self.jira.refuse.add("getUserPropertyKeys")
        report = self.ok()
        self.assertTrue(any(w.startswith("cannot list the registers on the platform account") for w in report["warnings"]))

    def test_a_register_that_cannot_be_read_is_named(self) -> None:
        account = self.jira.project["account"]["accountId"]
        self.jira.user_properties[(account, "ai-factory.other.app")] = {"schema": 1, "repository": "other/app"}
        self.jira.person_ticket("other", ["af-other"])
        report = self.ok()
        self.assertTrue(any(w.startswith("cannot read the register ai-factory.other.app") for w in report["warnings"]),
                        report["warnings"])


class RelatesTo(Gate):
    """User Story 5: work from an intake relates to its intake ticket."""

    def test_bug_and_row_issue_link_once(self) -> None:
        self.ok()
        number = self.intake()["number"]
        self.github.issue(50, "Totals round wrong", kind="Bug", body=f"From #{number}\n\nThe defect.")
        self.github.issue(51, "Rounding rule", kind="User Story", body=f"From {REPO}#{number}\n\nThe story.")
        self.github.issue(52, "Unrelated", kind="Bug", body="From #50\n")  # not an intake issue
        self.github.issue(53, "Foreign", kind="Bug", body=f"From other/app#{number}\n")  # another repository's #N
        unregistered = tracker_sync.intake_body("FIN-77", "x", None, [])
        self.github.issue(54, "Unregistered intake", kind=None, body=unregistered, labels=("intake",))
        self.github.issue(55, "From an unregistered intake", kind="Bug", body="From #54\n")
        self.repo.set_roadmap(ROWS + ["| US-01 | Rounding rule | – | – | ready | #51 | – |"])
        report = self.ok()
        linked = {self.jira.by_ref(ref)["key"] for ref in (f"{REPO}#50", f"{REPO}/US-01")}
        self.assertEqual({(link["inward"], link["outward"]) for link in self.jira.links},
                         {(key, self.key) for key in linked})
        self.assertEqual(sum(a.startswith("linked") for a in report["actions"]), 2)
        self.ok("full")
        self.assertEqual(len(self.jira.links), 2)


class LabelRenamed(unittest.TestCase):
    """ADR-0083, CR-018: the label of an intake issue is `intake`; the skill keeps its name `af-intake`."""

    LABEL = re.compile(r"label[s]?\W{0,4}`?af-intake|(?<!skill_)name[\"']?: [\"']af-intake|LABEL = [\"']af-intake"
                       r"|`af-intake` issue|af-intake issue")

    def test_no_script_skill_or_template_names_the_old_label(self) -> None:
        roots = ["scripts", "skills", "stacks", "docs/runbooks", "docs/tech.md", "docs/GLOSSARY.md", "docs/structure.md",
                 "docs/architecture.md", "AGENTS.md"]
        found = []
        for name in roots:
            base = ROOT / name
            for path in [base] if base.is_file() else sorted(base.rglob("*")):
                if path.suffix not in (".py", ".md", ".json", ".yml", ".yaml", ".sh") or path == Path(__file__):
                    continue
                for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if self.LABEL.search(line):
                        found.append(f"{path.relative_to(ROOT)}:{number}")
        self.assertEqual(found, [])

    def test_the_constants(self) -> None:
        import withdraw
        self.assertEqual(withdraw.INTAKE_LABEL, tracker_sync.INTAKE)


if __name__ == "__main__":
    unittest.main()
