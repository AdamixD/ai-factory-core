"""The one state rule (spec 622, ADR-0117): the tracker bot and the dashboard collector agree.

Over the shared cases of dashboard/src/test/item-state.cases.json (the browser's port reads them too,
src/domain/state.test.ts), the bot's Jira state and the collector's board word of every roadmap row and
Bug are the expected ones, and they land in the same board column (FR-010, SC-001)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import factory_dashboard  # noqa: E402
import item_state  # noqa: E402
import tracker_sync  # noqa: E402

CASES = json.loads((REPO / "dashboard" / "src" / "test" / "item-state.cases.json").read_text(encoding="utf-8"))["cases"]
REPOSITORY = "acme/demo"
# Jira's state as a Plan column (spec 622 Clarifications); a board word's column (dashboard.ts boardColumn)
JIRA_COLUMN = {"Approved Backlog": "planned", "To Do": "ready", "In Progress": "in-progress", "In Review": "in-review",
               "Ready for Deployment": "done", "Done": "done"}
WORD_COLUMN = {"deferred": "planned", "needs-clarification": "planned", "dropped": "done"}


class FakeGit:
    """The history a case gives: its branches, its release tags and the merge commits on main."""

    def __init__(self, case: dict):
        self.case = case

    def branches(self) -> list[str]:
        return list(self.case["branches"])

    def tags(self) -> list[str]:
        return list(self.case["tags"])

    def on_main(self, sha: str) -> bool:
        return sha in self.case["on_main"]

    def first_tag(self, sha: str) -> str | None:
        return self.case["tags"][0] if sha in self.case["on_main"] and self.case["tags"] else None


def rows_of(case: dict) -> list[tracker_sync.Row]:
    """The case's rows as the bot reads them: an item's epic is the nearest E row above it in its section."""
    out, epic, section = [], None, None
    for row in case["rows"]:
        if row["section"] != section:
            epic, section = None, row["section"]
        out.append(tracker_sync.Row(row["id"], f"Item {row['id']}", row["state"], row["issue"], row["section"],
                                    None if row["id"].startswith("E") else epic))
        if row["id"].startswith("E"):
            epic = row["id"]
    return out


def bot(case: dict) -> dict[str, str]:
    desired = tracker_sync.compute(REPOSITORY, rows_of(case), case["issues"], case["pulls"], FakeGit(case))
    return {ref.removeprefix(f"{REPOSITORY}/").removeprefix(REPOSITORY): item.state for ref, item in desired.items()
            if item.kind != tracker_sync.INTAKE_KIND}


def collector(case: dict) -> dict[str, str]:
    kinds = {"E": "epic", "US": "story", "T": "task"}
    doc = {"items": [{"id": r["id"], "kind": kinds[r["id"].split("-")[0] if "-" in r["id"] else "E"],
                      "horizon": r["section"], "issue": r["issue"], "state": r["state"]} for r in case["rows"]],
           "issues": [{"number": i["number"]} for i in case["issues"]], "status": {"github": {}}}
    open_pulls = [p for p in case["pulls"] if p["state"] == "open"]  # the collector reads the open pull requests only
    factory_dashboard.live_states(doc, case["issues"], open_pulls, case["branches"], {}, True)
    found = {item["id"]: item["state"] for item in doc["items"]}
    bugs = {i["number"] for i in case["issues"] if (i.get("type") or {}).get("name") == "Bug"}
    found.update({f"#{i['number']}": i["state"] for i in doc["issues"] if i["number"] in bugs})
    return found


class SharedCases(unittest.TestCase):
    def test_the_bot_gives_the_expected_jira_states(self) -> None:
        for case in CASES:
            with self.subTest(case["name"]):
                states = bot(case)
                self.assertEqual({ref: states.get(ref) for ref in case["expected"]},
                                 {ref: want["jira"] for ref, want in case["expected"].items()})

    def test_the_collector_gives_the_expected_board_words(self) -> None:
        for case in CASES:
            with self.subTest(case["name"]):
                states = collector(case)
                self.assertEqual({ref: states.get(ref) for ref in case["expected"]},
                                 {ref: want["board"] for ref, want in case["expected"].items()})

    def test_jira_and_plan_put_every_row_and_bug_in_the_same_column(self) -> None:
        for case in CASES:
            with self.subTest(case["name"]):
                jira, plan = bot(case), collector(case)
                for ref, state in jira.items():
                    word = plan.get(ref)
                    if word is None:  # an intake Bug: an intake ticket, no card
                        continue
                    self.assertEqual(JIRA_COLUMN[state], WORD_COLUMN.get(word, word), ref)

    def test_every_rule_step_is_covered(self) -> None:
        words = {want["board"] for case in CASES for want in case["expected"].values()}
        jira = {want["jira"] for case in CASES for want in case["expected"].values()}
        self.assertEqual(jira, set(JIRA_COLUMN))
        self.assertLessEqual({"planned", "ready", "in-progress", "in-review", "done", "dropped", "deferred",
                              "needs-clarification"}, words)


class Rule(unittest.TestCase):
    def test_the_bot_reexports_the_rule_and_its_mirrors(self) -> None:
        for name in ("ITEM_ID", "CLOSING", "BRANCH_TYPES", "WORK_BRANCH", "claimed"):
            self.assertIs(getattr(tracker_sync, name), getattr(item_state, name), name)
        self.assertEqual(tracker_sync.INTAKE, item_state.INTAKE)
        self.assertEqual(tracker_sync.RESOLUTION, item_state.RESOLUTION)

    def test_board_words(self) -> None:
        Phase = item_state.Phase
        self.assertEqual(item_state.board(Phase("done", "Won't Do"), "ready"), "dropped")
        self.assertEqual(item_state.board(Phase("done", "Duplicate"), "ready"), "dropped")
        self.assertEqual(item_state.board(Phase("done", "Done"), "ready"), "done")
        self.assertEqual(item_state.board(Phase("ready-for-deployment"), "ready"), "done")
        self.assertEqual(item_state.board(Phase("in-review"), "ready"), "in-review")
        self.assertEqual(item_state.board(item_state.DEFAULT, "deferred"), "deferred")

    def test_an_epic_rollup_keeps_a_done_epic(self) -> None:
        done = item_state.Phase("done", "Done", "roadmap row done")
        self.assertIs(item_state.epic_rollup(done, [item_state.DEFAULT], "done"), done)
        self.assertEqual(item_state.epic_rollup(item_state.DEFAULT, [], "planned"), item_state.DEFAULT)


if __name__ == "__main__":
    unittest.main()
