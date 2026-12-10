"""tracker-sync mirrors the issue body into the Jira ticket description (spec 523; ADR-0102).

The converter (GitHub Markdown -> the Atlassian document format) is tested on its own and every document it makes is
checked by a structural validator of the node set the bot may send (spec 523 research R8). The projection tests run
the bot in-process against the fake Jira (which normalises stored descriptions as Jira does) and the fake GitHub.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import test_tracker_sync_projection as projection  # noqa: E402
import tracker_sync  # noqa: E402

_spec = importlib.util.spec_from_file_location("check_consistency_of_523", ROOT / "scripts/ci/check_consistency.py")
consistency = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = consistency  # dataclasses look their module up while the class is built
_spec.loader.exec_module(consistency)

REPO = projection.REPO
SERVER = "https://github.com"

BLOCKS = {"paragraph", "heading", "bulletList", "orderedList", "taskList", "codeBlock", "blockquote", "rule", "table"}
INLINE = {"text", "hardBreak"}
CHILDREN = {
    "doc": BLOCKS,
    "blockquote": {"paragraph", "bulletList", "orderedList", "codeBlock"},
    "bulletList": {"listItem"},
    "orderedList": {"listItem"},
    "listItem": {"paragraph", "bulletList", "orderedList", "codeBlock"},
    "taskList": {"taskItem", "taskList"},
    "taskItem": INLINE,
    "paragraph": INLINE,
    "heading": INLINE,
    "codeBlock": {"text"},
    "table": {"tableRow"},
    "tableRow": {"tableHeader", "tableCell"},
    "tableHeader": {"paragraph"},
    "tableCell": {"paragraph"},
    "rule": set(),
    "hardBreak": set(),
}
MARKS = {"strong", "em", "strike", "code", "link"}


def adf_errors(document: object) -> list[str]:
    """What makes a document one Jira would refuse (the subset of ADF the bot sends)."""
    errors: list[str] = []
    ids: list[str] = []

    def walk(node: object, parent: str, path: str) -> None:
        if not isinstance(node, dict) or "type" not in node:
            errors.append(f"{path}: not a node")
            return
        kind = node["type"]
        if kind not in CHILDREN and kind != "text":
            errors.append(f"{path}: unknown node {kind}")
            return
        if kind not in CHILDREN.get(parent, set()):
            errors.append(f"{path}: {kind} inside {parent}")
        if kind == "text":
            if not isinstance(node.get("text"), str) or not node["text"]:
                errors.append(f"{path}: empty text")
            marks = [m.get("type") for m in node.get("marks") or []]
            if set(marks) - MARKS or len(marks) != len(set(marks)):
                errors.append(f"{path}: marks {marks}")
            if "code" in marks and set(marks) - {"code", "link"}:
                errors.append(f"{path}: code with {marks}")
            if parent == "codeBlock" and marks:
                errors.append(f"{path}: marks in a code block")
            for mark in node.get("marks") or []:
                if mark.get("type") == "link" and not str((mark.get("attrs") or {}).get("href", "")).startswith(
                        ("http://", "https://", "mailto:")):
                    errors.append(f"{path}: link {mark}")
            return
        if kind == "heading" and (node.get("attrs") or {}).get("level") not in range(1, 7):
            errors.append(f"{path}: heading level")
        if kind in ("taskList", "taskItem"):
            ids.append(str((node.get("attrs") or {}).get("localId") or ""))
        if kind == "taskItem" and (node.get("attrs") or {}).get("state") not in ("TODO", "DONE"):
            errors.append(f"{path}: task state")
        content = node.get("content")
        if kind in ("rule", "hardBreak"):
            if content:
                errors.append(f"{path}: {kind} with content")
            return
        if not isinstance(content, list):
            errors.append(f"{path}: no content list")
            return
        if kind in ("bulletList", "orderedList", "taskList", "table", "tableRow", "tableHeader", "tableCell",
                    "listItem", "blockquote") and not content:
            errors.append(f"{path}: empty {kind}")
        if kind == "listItem" and content and content[0].get("type") not in ("paragraph", "codeBlock"):
            errors.append(f"{path}: listItem starts with {content[0].get('type')}")
        if kind == "taskList" and content and content[0].get("type") != "taskItem":
            errors.append(f"{path}: taskList starts with {content[0].get('type')}")
        for index, child in enumerate(content):
            walk(child, kind, f"{path}/{kind}[{index}]")

    if not isinstance(document, dict) or document.get("type") != "doc" or document.get("version") != 1:
        return ["not a doc of version 1"]
    for index, child in enumerate(document.get("content") or []):
        walk(child, "doc", f"doc[{index}]")
    if "" in ids or len(ids) != len(set(ids)):
        errors.append(f"localIds missing or repeated: {ids}")
    return errors


def doc(text: str) -> dict:
    return {"type": "doc", "version": 1, "content": tracker_sync.markdown_adf(text, REPO, SERVER)}


def plain(document: object) -> str:
    return tracker_sync._plain(document)


def texts(document: object, mark: str) -> list[str]:
    found: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if node.get("type") == "text" and mark in [m.get("type") for m in node.get("marks") or []]:
                found.append(node["text"])
            for child in node.get("content") or []:
                walk(child)

    walk(document)
    return found


def hrefs(document: object) -> list[str]:
    found: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for m in node.get("marks") or []:
                if m.get("type") == "link":
                    found.append(m["attrs"]["href"])
            for child in node.get("content") or []:
                walk(child)

    walk(document)
    return found


def types(document: object) -> list[str]:
    """The node types below the document, in document order."""
    found: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if node.get("type") != "doc":
                found.append(str(node.get("type")))
            for child in node.get("content") or []:
                walk(child)

    walk(document)
    return found


class Converter(unittest.TestCase):
    """Spec 523 FR-002: GitHub Markdown to the Atlassian document format."""

    def converted(self, text: str) -> dict:
        document = doc(text)
        self.assertEqual(adf_errors(document), [], json.dumps(document, indent=1))
        return document

    def test_issue_form_sections(self) -> None:
        document = self.converted("### Summary\n\nThe ticket says what the work is.\n\n### Scope\n\n- one\n- two")
        self.assertEqual(document["content"][0], {"type": "heading", "attrs": {"level": 3},
                                                  "content": [{"type": "text", "text": "Summary"}]})
        self.assertEqual(types(document).count("listItem"), 2)
        self.assertIn("The ticket says what the work is.", plain(document))

    def test_headings_setext_and_rules(self) -> None:
        document = self.converted("Title\n=====\n\nSub\n---\n\ntext\n\n***\n\n# One #\n###### Six")
        levels = [n["attrs"]["level"] for n in document["content"] if n["type"] == "heading"]
        self.assertEqual(levels, [1, 2, 1, 6])
        self.assertIn("rule", types(document))
        self.assertNotIn("#", plain(document))

    def test_newlines_are_line_breaks(self) -> None:
        document = self.converted("first line\nsecond line")
        self.assertEqual(types(document), ["paragraph", "text", "hardBreak", "text"])

    def test_emphasis_strike_and_nesting(self) -> None:
        document = self.converted("**bold** and __bold__, *em* and _em_, ~~gone~~, ***both***, snake_case_name")
        self.assertEqual(texts(document, "strong"), ["bold", "bold", "both"])
        self.assertEqual(texts(document, "em"), ["em", "em", "both"])
        self.assertEqual(texts(document, "strike"), ["gone"])
        self.assertIn("snake_case_name", plain(document))

    def test_unclosed_delimiters_stay_text(self) -> None:
        document = self.converted("2 * 3 = 6 and a lone ** and _ and ~")
        self.assertEqual(plain(document), "2 * 3 = 6 and a lone ** and _ and ~")

    def test_code_spans_keep_only_link_marks(self) -> None:
        document = self.converted("Run `factory sync` and **see `x` here**; ``a ` b``")
        self.assertEqual(texts(document, "code"), ["factory sync", "x", "a ` b"])

    def test_fenced_code_with_language(self) -> None:
        document = self.converted("```python\nprint('#1 **no**')\n```\n\n~~~\nplain\n~~~")
        blocks = [n for n in document["content"] if n["type"] == "codeBlock"]
        self.assertEqual(blocks[0]["attrs"], {"language": "python"})
        self.assertEqual(blocks[0]["content"], [{"type": "text", "text": "print('#1 **no**')"}])
        self.assertNotIn("attrs", blocks[1])
        self.assertEqual(hrefs(document), [])

    def test_empty_and_unclosed_fences(self) -> None:
        self.converted("```\n```")
        document = self.converted("```sh\nno end")
        self.assertIn("no end", plain(document))

    def test_nested_lists_and_ordered_start(self) -> None:
        document = self.converted("3. three\n4. four\n   - inner\n     1. deep\n\n* star\n+ plus")
        self.assertEqual(document["content"][0]["type"], "orderedList")
        self.assertEqual(document["content"][0]["attrs"], {"order": 3})
        self.assertEqual(types(document).count("orderedList"), 2)
        self.assertIn("deep", plain(document))

    def test_list_item_paragraphs_and_lazy_lines(self) -> None:
        document = self.converted("- first\n  continued\nlazy\n\n  second paragraph\n- next")
        items = document["content"][0]["content"]
        self.assertEqual(len(items), 2)
        self.assertEqual([n["type"] for n in items[0]["content"]], ["paragraph", "paragraph"])

    def test_task_lists(self) -> None:
        document = self.converted("- [ ] open item\n- [x] done item\n  - [X] nested done\n- plain item")
        task_list = document["content"][0]
        self.assertEqual(task_list["type"], "taskList")
        states = [n["attrs"]["state"] for n in task_list["content"] if n["type"] == "taskItem"]
        self.assertEqual(states, ["TODO", "DONE"])
        self.assertEqual(task_list["content"][2]["type"], "taskList")
        self.assertEqual(document["content"][1]["type"], "bulletList")

    def test_quotes(self) -> None:
        document = self.converted("> quoted **text**\n> ## heading inside\nlazy line\n\nafter")
        self.assertEqual(document["content"][0]["type"], "blockquote")
        self.assertIn("heading inside", plain(document["content"][0]))
        self.assertEqual(document["content"][1]["type"], "paragraph")

    def test_tables(self) -> None:
        document = self.converted("| ID | Item |\n|---|:---:|\n| US-50 | Mirror `x` \\| y |\n| T-81 |\n\nafter")
        table = document["content"][0]
        self.assertEqual(table["type"], "table")
        self.assertEqual([c["type"] for c in table["content"][0]["content"]], ["tableHeader", "tableHeader"])
        self.assertEqual(len(table["content"]), 3)
        self.assertEqual([len(r["content"]) for r in table["content"]], [2, 2, 2])
        self.assertIn("Mirror x | y", plain(table))

    def test_links_images_and_autolinks(self) -> None:
        document = self.converted("[spec](https://example.com/a_(b)) ![shot](https://example.com/i.png) "
                                  "<https://example.com/auto> see https://example.com/bare. and "
                                  "[local](docs/x.md) [bad](javascript:alert(1))")
        self.assertEqual(hrefs(document), ["https://example.com/a_(b)", "https://example.com/i.png",
                                           "https://example.com/auto", "https://example.com/bare"])
        self.assertIn("local (docs/x.md)", plain(document))
        self.assertIn("bad (javascript:alert(1))", plain(document))

    def test_issue_references(self) -> None:
        document = self.converted("Closes #523, see other/repo#12 and #0; `#9`, a#1, &#35;1")
        self.assertEqual(hrefs(document), [f"{SERVER}/{REPO}/issues/523", f"{SERVER}/other/repo/issues/12"])
        self.assertIn("#523", texts(document, "link"))

    def test_html_comments_and_breaks(self) -> None:
        document = self.converted("<!-- hidden -->\nshown <!-- inline --> text<br>next\n<!--\nmulti\n-->\n"
                                  "```\n<!-- kept in code -->\n```")
        self.assertNotIn("hidden", plain(document))
        self.assertNotIn("multi", plain(document))
        self.assertIn("shown  text", plain(document))
        self.assertIn("<!-- kept in code -->", plain(document))
        self.assertIn("hardBreak", types(document))

    def test_other_html_stays_text(self) -> None:
        document = self.converted("<details><summary>More</summary>\n\nbody\n\n</details>")
        self.assertIn("<details><summary>More</summary>", plain(document))

    def test_escapes(self) -> None:
        document = self.converted(r"\*not em\* and \#5 and \\")
        self.assertEqual(plain(document), "*not em* and #5 and \\")
        self.assertEqual(hrefs(document), [])

    def test_empty_body(self) -> None:
        self.assertEqual(tracker_sync.markdown_adf("", REPO, SERVER), [])
        self.assertEqual(tracker_sync.markdown_adf("  \n\n", REPO, SERVER), [])

    def test_blocks_a_list_item_cannot_hold_are_flattened(self) -> None:
        document = self.converted("- # heading item\n  > quote\n  | a | b |\n  |---|---|\n  | 1 | 2 |\n  ---\n"
                                  "- [ ] task\n  - plain under task\n  ```\n  code under task\n  ```")
        self.assertIn("heading item", plain(document))
        self.assertIn("code under task", plain(document))

    def test_never_fails(self) -> None:
        nasty = ["[", "](", "**", "``", "| a |\n|", "- ", "1.", "> ", "[x](", "<", "<!--", "*" * 50,
                 "[" * 300 + "x" + "]" * 300, ">" * 300 + " deep", "  " * 200 + "- deep", "\x00\x01",
                 "- " * 300 + "x"]
        for text in nasty:
            with self.subTest(text=text[:20]):
                document = doc(text)
                self.assertEqual(adf_errors(document), [], json.dumps(document)[:500])

    def test_linear_on_pathological_bodies(self) -> None:
        """A body of the limit's size that defeats the delimiter and bracket searches converts in well under a
        second each (spec 523: the bot converts every body in every run)."""
        for text in ("*a " * 10000, "[a](" * 7500, "[" * 30000, "**" + "a* " * 9000, "a_b_ " * 6000):
            with self.subTest(text=text[:8]):
                start = time.monotonic()
                tracker_sync.markdown_adf(text[:30000], REPO, SERVER)
                self.assertLess(time.monotonic() - start, 10.0)  # quadratic took 27 to 34 s, linear under 0.2 s

    def test_a_converter_error_falls_back_to_plain_text_and_says_so(self) -> None:
        reasons: list[str] = []
        with mock.patch.object(tracker_sync._Markdown, "document", side_effect=KeyError("type")):
            blocks = tracker_sync.markdown_adf("a **b**\nc", REPO, SERVER, reasons.append)
        self.assertEqual(adf_errors({"type": "doc", "version": 1, "content": blocks}), [])
        self.assertEqual(plain({"type": "doc", "content": blocks}), "a **b**c")
        self.assertEqual(reasons, ["KeyError: 'type'"])

    def test_crlf(self) -> None:
        document = self.converted("a\r\nb\r\n\r\n- c")
        self.assertEqual(types(document)[:4], ["paragraph", "text", "hardBreak", "text"])


US01 = "### Summary\n\nLayout and **navigation** for #3.\n\n### Scope\n\n- [ ] the menu\n- [x] the frame"


class Described(projection.Projected):
    """The projection's fixture, with bodies on its issues."""

    def setUp(self) -> None:
        super().setUp()
        self.github.issue(1, "Walking skeleton", kind="Epic", body="The first slice.")
        self.github.issue(2, "Layout and navigation", body=US01)
        self.github.issue(7, "Totals are wrong", kind="Bug", body="Steps:\n1. open\n2. sum")

    @staticmethod
    def row(us02: str) -> list[str]:
        return [projection.ROWS[0], projection.ROWS[1], us02, projection.ROWS[3]]

    def description(self, item: str) -> dict:
        found = self.ticket(item)["description"]
        self.assertEqual(adf_errors(found), [], json.dumps(found)[:500])
        return found

    def comments(self, item: str) -> list:
        return self.ticket(item)["comments"]

    def entries(self) -> dict:
        """The register's ticket entries over all its parts, by Ref (the dicts the fake stores)."""
        tickets: dict = {}
        account = self.jira.project["account"]["accountId"]
        for (owner, key), value in self.jira.user_properties.items():
            if owner == account and key.startswith("ai-factory.demo.app"):
                tickets.update(value.get("tickets") or {})
        return tickets

    def entry(self, item: str) -> dict:
        return self.entries()[f"{REPO}#{item[1:]}" if item.startswith("#") else f"{REPO}/{item}"]

    def old_sentence(self, item: str) -> None:
        """The description the bot wrote before spec 523, without the fingerprints."""
        key = self.ticket(item)["key"]
        self.jira.issues[key]["description"] = tracker_sync._adf(
            "Mirrored by tracker-sync from ", (f"{REPO}/{item}", "https://example.com"),
            f" (roadmap row {item}). The repository decides this ticket's state, summary and label (ADR-0078, ADR-0081): "
            "change the work there; comments here are welcome.")
        for entry in self.entries().values():
            entry.pop("d", None)
            entry.pop("j", None)


class Mirror(Described):
    """Spec 523 User Story 1, FR-001, FR-003 to FR-005, FR-009, FR-012."""

    def test_a_new_ticket_is_created_with_its_body_and_the_footer(self) -> None:
        self.ok()
        found = self.description("US-01")
        self.assertEqual(found["content"][0]["type"], "heading")
        self.assertIn("Layout and navigation for #3.", plain(found))
        self.assertEqual(found["content"][-2], {"type": "rule"})
        footer = plain(found["content"][-1])
        self.assertTrue(footer.startswith(f"Mirrored by tracker-sync from {REPO}/US-01 (roadmap row US-01). "
                                          "The repository owns this description"), footer)
        self.assertIn("ADR-0102", footer)
        self.assertIn(f"{SERVER}/{REPO}/issues/2", hrefs(found["content"][-1]))
        self.assertIn(f"{SERVER}/{REPO}/issues/3", hrefs(found))
        entry = self.entry("US-01")
        self.assertEqual(len(entry["d"]), 8)
        self.assertEqual(entry["j"], tracker_sync._doc_print(found))

    def test_a_row_without_an_issue_gets_its_item_and_notes(self) -> None:
        self.repo.set_roadmap(self.row("| US-02 | Raw material list | FR-01 | US-01 | planned | – | from the trial; see #2 |"))
        self.ok()
        text = plain(self.description("US-02"))
        self.assertIn("Item: Raw material list", text)
        self.assertIn("Notes: from the trial; see #2", text)

    def test_notes_of_a_dash_are_left_out(self) -> None:
        self.ok()
        self.assertNotIn("Notes", plain(self.description("US-02")))

    def test_a_bug_issue_gets_its_body(self) -> None:
        self.ok()
        found = self.description("#7")
        self.assertIn("orderedList", types(found))

    def test_no_write_without_a_change(self) -> None:
        self.ok("full")
        before = self.writes()
        self.ok("full")
        self.ok()
        self.assertEqual(self.writes(), before)

    def test_a_body_edit_is_mirrored_by_the_next_project_run(self) -> None:
        self.ok()
        self.github.issue(2, "Layout and navigation", body="### Summary\n\nA new scope.")
        report = self.ok()
        self.assertIn("A new scope.", plain(self.description("US-01")))
        self.assertEqual(self.comments("US-01"), [])
        self.assertTrue(any("description" in action and self.ticket("US-01")["key"] in action
                            for action in report["actions"]), report["actions"])

    def test_a_row_that_gains_an_issue_takes_its_body(self) -> None:
        self.ok()
        self.github.issue(9, "Raw material list", body="Now with an issue.")
        self.repo.set_roadmap(self.row("| US-02 | Raw material list | FR-01 | US-01 | planned | #9 | – |"))
        self.ok()
        self.assertIn("Now with an issue.", plain(self.description("US-02")))

    def test_backfill_replaces_the_old_sentence_without_a_comment(self) -> None:
        self.ok()
        self.old_sentence("US-01")
        self.ok("full")
        self.assertIn("Layout and navigation for #3.", plain(self.description("US-01")))
        self.assertEqual(self.comments("US-01"), [])
        self.assertIn("j", self.entry("US-01"))

    def test_backfill_of_an_empty_description(self) -> None:
        self.ok()
        self.old_sentence("US-01")
        self.jira.issues[self.ticket("US-01")["key"]]["description"] = None
        self.ok("full")
        self.assertEqual(self.comments("US-01"), [])
        self.assertIn("Layout", plain(self.description("US-01")))

    def test_a_description_jira_already_holds_is_recorded_without_a_write(self) -> None:
        self.ok()
        key = self.ticket("US-01")["key"]
        self.old_sentence("US-02")  # drops every entry's fingerprints; US-01 keeps its current description
        self.jira.issues[self.ticket("US-02")["key"]]["description"] = self.description("US-02")
        edits = [r for r in self.jira.writes() if r.get("path", "").endswith(key)]
        self.ok("full")
        self.assertEqual([r for r in self.jira.writes() if r.get("path", "").endswith(key)], edits)
        self.assertEqual(self.comments("US-01"), [])
        self.assertIn("j", self.entry("US-01"))

    def test_jira_normalising_again_is_no_edit(self) -> None:
        self.ok()
        key = self.ticket("US-01")["key"]
        self.jira.issues[key]["description"] = self.jira._normalised(self.description("US-01"))
        self.ok("full")
        self.assertEqual(self.comments("US-01"), [])

    def test_the_dry_run_lists_the_writes(self) -> None:
        self.ok()
        self.github.issue(2, "Layout and navigation", body="Changed.")
        before = self.writes()
        report = self.ok("project", "--dry-run")
        self.assertEqual(self.writes(), before)
        self.assertTrue(any(p["operation"] == "edit_issue" and "description" in json.dumps(p["body"])
                            for p in report["planned"]), report.get("planned"))


class PersonEdit(Described):
    """Spec 523 User Story 2, FR-006 to FR-009, FR-011."""

    def edit(self, item: str, text: str) -> None:
        self.jira.person_edit(self.ticket(item)["key"], tracker_sync._adf(text))

    def test_an_edit_becomes_a_comment_and_the_description_is_restored(self) -> None:
        self.ok()
        self.edit("US-01", "A person's own words.")
        report = self.ok()
        self.assertIn("Layout and navigation for #3.", plain(self.description("US-01")))
        comments = self.comments("US-01")
        self.assertEqual(len(comments), 1)
        self.assertEqual(adf_errors(comments[0]), [])
        self.assertIn("restored this description", plain(comments[0]))
        self.assertIn("ADR-0102", plain(comments[0]))
        self.assertIn("A person's own words.", plain(comments[0]))
        self.assertTrue(any("restored" in a for a in report["actions"]), report["actions"])

    def test_an_emptied_description_is_restored(self) -> None:
        self.ok()
        self.jira.person_edit(self.ticket("US-01")["key"], None)
        self.ok("full")
        self.assertIn("The description was empty.", plain(self.comments("US-01")[0]))
        self.assertIn("Layout", plain(self.description("US-01")))

    def test_the_third_restore_within_seven_days_is_an_alarm(self) -> None:
        self.ok()
        for _ in range(2):
            self.edit("US-01", "Mine again.")
            self.ok()
            self.later(1)
        self.edit("US-01", "Mine a third time.")
        code, report, _ = self.run_bot()
        self.assertEqual(code, 1)
        self.assertTrue(any("fuse" in a and self.ticket("US-01")["key"] in a and "description" in a
                            for a in report["alarms"]), report["alarms"])
        self.assertEqual(plain(self.description("US-01")), "Mine a third time.")
        self.assertEqual(len(self.comments("US-01")), 2)
        self.later(6)
        self.ok()
        self.assertIn("Layout", plain(self.description("US-01")))
        self.assertEqual(len(self.comments("US-01")), 3)

    def test_a_changed_body_is_written_despite_the_fuse(self) -> None:
        self.ok()
        for _ in range(2):
            self.edit("US-01", "Mine again.")
            self.ok()
        self.edit("US-01", "Mine a third time.")
        self.run_bot()
        self.github.issue(2, "Layout and navigation", body="A new scope.")
        self.ok()
        self.assertIn("A new scope.", plain(self.description("US-01")))
        self.assertIn("Mine a third time.", plain(self.comments("US-01")[-1]))

    def test_the_backfill_keeps_a_persons_text_as_a_comment(self) -> None:
        self.ok()
        self.old_sentence("US-01")
        self.edit("US-01", "Written in Jira before spec 523.")
        self.ok("full")
        comments = self.comments("US-01")
        self.assertEqual(len(comments), 1)
        self.assertIn("now mirrors", plain(comments[0]))
        self.assertIn("Written in Jira before spec 523.", plain(comments[0]))
        self.assertIn("Layout", plain(self.description("US-01")))

    def test_the_backfill_keeps_text_added_to_the_old_sentence(self) -> None:
        self.ok()
        self.old_sentence("US-01")
        key = self.ticket("US-01")["key"]
        document = self.jira.issues[key]["description"]
        document["content"].append({"type": "paragraph", "content": [{"type": "text", "text": "Scope added by hand."}]})
        self.ok("full")
        comments = self.comments("US-01")
        self.assertEqual(len(comments), 1)
        self.assertIn("Scope added by hand.", plain(comments[0]))

    def test_the_backfill_keeps_text_typed_into_the_old_sentence(self) -> None:
        for extra in ({"type": "text", "text": " Scope typed on."}, {"type": "hardBreak"}):
            with self.subTest(extra=extra["type"]):
                self.ok()
                self.old_sentence("US-01")
                key = self.ticket("US-01")["key"]
                self.jira.issues[key]["comments"] = []
                paragraph = self.jira.issues[key]["description"]["content"][0]
                paragraph["content"] += [extra, {"type": "text", "text": "Typed after it."}]
                self.ok("full")
                comments = self.comments("US-01")
                self.assertEqual(len(comments), 1)
                self.assertIn("Typed after it.", plain(comments[0]))

    def test_the_backfill_keeps_text_typed_into_the_parentheses_or_the_ref(self) -> None:
        for before, after in ((" (roadmap row US-01)", " (roadmap row US-01, blocked on the vendor)"),
                              (f"{REPO}/US-01", f"{REPO}/US-01-and-US-02")):
            with self.subTest(after=after):
                self.ok()
                self.old_sentence("US-01")
                key = self.ticket("US-01")["key"]
                self.jira.issues[key]["comments"] = []
                for node in self.jira.issues[key]["description"]["content"][0]["content"]:
                    node["text"] = node["text"].replace(before, after)
                self.ok("full")
                self.assertEqual(len(self.comments("US-01")), 1)
                self.assertIn(after.strip(" ()"), plain(self.comments("US-01")[0]))

    def test_a_description_left_by_a_lost_register_is_kept_as_a_comment(self) -> None:
        # whether a person edited it cannot be told without the fingerprints: kept, never lost (spec 523 FR-009)
        self.ok()
        found = self.description("US-01")
        self.old_sentence("US-01")
        self.jira.issues[self.ticket("US-01")["key"]]["description"] = found
        self.github.issue(2, "Layout and navigation", body="A new scope.")
        self.ok("full")
        self.assertEqual(len(self.comments("US-01")), 1)
        self.assertIn("Layout and navigation for #3.", plain(self.comments("US-01")[0]))
        self.assertIn("A new scope.", plain(self.description("US-01")))

    def test_an_intake_tickets_description_is_never_written(self) -> None:
        key = self.jira.person_ticket("A person's request", ["af-demo"], description=tracker_sync._adf("theirs"),
                                      kind="Story", status="Refining")
        self.ok("full")
        self.assertEqual(plain(self.jira.issues[key]["description"]), "theirs")
        self.assertFalse(any(r.get("path", "").endswith(key) and r.get("operation") == "editIssue"
                             for r in self.jira.writes()))


class Mirrors(unittest.TestCase):
    """Spec 523: the copies of the bot's constants, and where FR-014's limits are named."""

    def test_the_consistency_check_uses_the_bots_limit_and_label(self) -> None:
        self.assertEqual(consistency.BODY_MAX, tracker_sync.BODY_MAX)
        self.assertEqual(consistency.INTAKE_LABEL, tracker_sync.INTAKE)
        self.assertIn(f'== "{tracker_sync.INTAKE}"', consistency.ISSUES_JQ)

    def test_the_issue_forms_name_both_limits(self) -> None:
        for base in (ROOT / ".github/ISSUE_TEMPLATE", ROOT / "stacks/common/template/.github/ISSUE_TEMPLATE"):
            for name in ("task", "user-story", "bug"):
                with self.subTest(form=f"{base.parent.parent.name}/{name}"):
                    head = (base / f"{name}.yml").read_text(encoding="utf-8").split("\nbody:")[0]
                    self.assertIn("at most 80 characters", head)
                    self.assertIn("at most 30,000", head)
                    self.assertIn("ADR-0102", head)

    def test_the_skills_that_write_bodies_keep_within_the_limit(self) -> None:
        for name in ("af-roadmap", "af-triage"):
            with self.subTest(skill=name):
                text = " ".join((ROOT / f"skills/{name}/SKILL.md").read_text(encoding="utf-8").split())
                self.assertIn("30,000 characters", text)
                self.assertIn("paraphrase", text)
                self.assertIn("ADR-0102", text)


class ConverterFailure(Described):
    """Spec 523 FR-002: a body the converter cannot convert is plain text, and the run says so."""

    def test_the_run_warns_and_writes_plain_text(self) -> None:
        with mock.patch.object(tracker_sync._Markdown, "document", side_effect=KeyError("type")):
            report = self.ok()
        self.assertTrue(any(w.startswith(f"{REPO}/US-01: its body could not be converted (KeyError: 'type')")
                            and "af-triage" in w for w in report["warnings"]), report["warnings"])
        self.assertIn("Layout and **navigation** for #3.", plain(self.description("US-01")))


class Limit(Described):
    """Spec 523 User Story 3, FR-010."""

    def test_an_existing_ticket_keeps_its_description(self) -> None:
        self.ok()
        before = self.description("US-01")
        self.github.issue(2, "Layout and navigation", body="x" * 30001)
        code, report, err = self.run_bot("full")
        self.assertEqual((code, report["alarms"]), (0, []), err)
        self.assertEqual(self.description("US-01"), before)
        key = self.ticket("US-01")["key"]
        self.assertTrue(any("30,001" in w and "30,000" in w and key in w and "/issues/2" in w
                            for w in report["warnings"]), report["warnings"])
        report = self.ok()
        self.assertTrue(any(key in w and "30,000" in w for w in report["warnings"]), report["warnings"])

    def test_exactly_the_limit_is_mirrored(self) -> None:
        self.github.issue(2, "Layout and navigation", body="y" * 30000)
        self.ok()
        self.assertIn("y" * 30000, plain(self.description("US-01")))

    def test_a_new_ticket_gets_the_note(self) -> None:
        self.github.issue(2, "Layout and navigation", body="x" * 30001)
        code, report, err = self.run_bot()
        self.assertEqual(code, 0, err)
        found = self.description("US-01")
        self.assertEqual(plain(found["content"][0]), "The issue body is over 30,000 characters; read it on GitHub.")
        self.assertTrue(any("30,001" in w for w in report["warnings"]), report["warnings"])
        self.github.issue(2, "Layout and navigation", body="Short again.")
        self.ok()
        self.assertIn("Short again.", plain(self.description("US-01")))
        self.assertEqual(self.comments("US-01"), [])


if __name__ == "__main__":
    unittest.main()
