"""tracker-sync: the assignee mirror through the people map JIRA_PEOPLE (spec 624; FR-65, ADR-0081, ADR-0109).

The map is an Environment secret; a leftover variable is reported, never read, and each value is a log mask in
GitHub Actions (#673, spec 673).

The bot runs in-process against the fake Jira and the fake GitHub of the projection tests. The e-mails are
placeholders of the reserved domain example.org; none may reach a report, an error or the register.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import fake_jira  # noqa: E402
import tracker_sync  # noqa: E402
from test_tracker_sync_projection import REPO, ROWS, Projected  # noqa: E402

ALICE, BOB, CAROL, FRANK = "acc-alice", "712020:bob-0001", "acc-carol", "acc-frank"
MAP = {"alice": "alice@example.org", "bob": BOB, "carol": "carol@example.org", "dave": "dave@example.org",
       "erin": "erin@example.org"}


class People(Projected):
    """The projection side (spec 624 US1, US2)."""

    rows = ROWS + ["| US-03 | Reports | FR-01 | – | planned | #4 | – |",
                   "| T-04 | From an intake | – | – | ready | #9 | – |"]

    def setUp(self) -> None:
        super().setUp()
        self.github.issue(4, "Reports")
        self.github.issue(9, "From an intake", kind="Task", labels=("intake",))
        self.jira.project["users"] = [
            fake_jira.person(ALICE, "Alice", "alice@example.org"),
            fake_jira.person(BOB, "Bob", "bob@example.org"),
            fake_jira.person(CAROL, "Carol", "carol@example.org", hidden=True),  # Jira hides her e-mail
            fake_jira.person("acc-dave-1", "Dave", "dave@example.org"),
            fake_jira.person("acc-dave-2", "Dave Second", "dave@example.org"),
            fake_jira.person("acc-erin", "Erin", "erin@example.org", assignable=False),
            fake_jira.person(FRANK, "Frank", "frank@example.org"),
        ]
        self.map(MAP)

    def map(self, people: dict | None) -> None:
        self.env.pop("JIRA_PEOPLE", None)
        if people is not None:
            self.env["JIRA_PEOPLE"] = json.dumps(people)

    def assignee(self, item: str) -> str | None:
        return self.ticket(item)["assignee"]

    def calls(self, operation: str) -> int:
        return sum(1 for r in self.jira.requests if r["operation"] == operation)

    def unassign(self, number: int) -> None:
        self.github.get(number)["assignees"].clear()

    def clean(self, report: dict) -> None:
        """No e-mail in the report or the register (FR-009, SC-003)."""
        self.assertNotIn("@", json.dumps(report))
        self.assertNotIn("@", json.dumps(self.register()))

    # --- US1: the ticket shows who works on it ---

    def test_a_mapped_login_assigns_and_unassigning_clears(self) -> None:
        self.github.assign(2, "alice")
        report = self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)
        self.assertIn(f"assigned {self.ticket('US-01')['key']} to alice", report["actions"])
        self.assertIn("people: 5 mapped in JIRA_PEOPLE, 1 resolved from Jira this run", report["facts"])
        self.assertEqual(self.register()["people"]["alice"]["a"], ALICE)
        self.clean(report)
        self.unassign(2)
        report = self.ok()
        self.assertIsNone(self.assignee("US-01"))
        self.assertIn(f"unassigned {self.ticket('US-01')['key']}", report["actions"])

    def test_an_account_id_is_only_checked_to_be_assignable(self) -> None:
        self.github.assign(4, "bob")
        self.ok()
        self.assertEqual(self.assignee("US-03"), BOB)
        self.assertEqual(self.calls("findUsers"), 0)
        self.assertEqual(self.calls("findAssignableUsers"), 1)

    def test_the_first_mapped_login_wins_and_an_unmapped_one_is_named_once(self) -> None:
        self.github.assign(2, "bot-helper")
        self.github.assign(2, "alice")
        self.github.assign(7, "bot-helper")
        report = self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)
        self.assertIsNone(self.assignee("#7"))
        named = [w for w in report["warnings"] if "bot-helper" in w]
        self.assertEqual(len(named), 1, report["warnings"])
        self.assertIn("not in JIRA_PEOPLE", named[0])

    def test_two_mapped_assignees_give_the_first(self) -> None:
        self.github.assign(2, "bob")
        self.github.assign(2, "alice")
        self.ok()
        self.assertEqual(self.assignee("US-01"), BOB)

    def test_a_hidden_e_mail_is_not_found_and_named_by_login(self) -> None:
        self.github.assign(2, "carol")
        report = self.ok()
        self.assertIsNone(self.assignee("US-01"))
        warning = next(w for w in report["warnings"] if w.startswith("carol"))
        self.assertIn("no Jira account found", warning)
        self.clean(report)

    def test_ambiguous_and_not_assignable_people_stay_unassigned(self) -> None:
        self.github.assign(2, "dave")
        self.github.assign(4, "erin")
        report = self.ok()
        self.assertEqual((self.assignee("US-01"), self.assignee("US-03")), (None, None))
        self.assertTrue(any(w.startswith("dave") and "more than one" in w for w in report["warnings"]))
        self.assertTrue(any(w.startswith("erin") and "cannot be assigned" in w for w in report["warnings"]))
        self.clean(report)

    def test_an_unresolved_first_login_gives_way_to_the_next(self) -> None:
        self.github.assign(2, "carol")
        self.github.assign(2, "alice")
        self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)

    def test_a_login_matches_whatever_its_case(self) -> None:
        self.github.assign(2, "Alice")
        self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)

    def test_done_tickets_too_but_never_intake_or_a_row_without_an_issue(self) -> None:
        self.github.assign(3, "alice")  # T-01: done, its issue closed
        self.github.assign(9, "alice")  # the intake claim (ADR-0080)
        self.ok()
        self.assertEqual(self.state("T-01")[0], "Done")
        self.assertEqual(self.assignee("T-01"), ALICE)
        self.assertIsNone(self.assignee("T-04"))
        self.assertIsNone(self.assignee("US-02"))

    def test_an_account_is_resolved_once(self) -> None:
        self.github.assign(2, "alice")
        self.github.assign(4, "alice")
        self.ok()
        self.assertEqual(self.calls("findUsers"), 1)
        before = self.calls("findUsers")
        report = self.ok("full")
        self.assertEqual(self.calls("findUsers"), before)
        self.assertIn("people: 5 mapped in JIRA_PEOPLE, 0 resolved from Jira this run", report["facts"])

    def test_without_the_map_nothing_changes(self) -> None:
        self.map(None)
        self.github.assign(2, "alice")
        report = self.ok()
        self.ok("full")
        self.assertEqual(self.calls("findUsers") + self.calls("findAssignableUsers") + self.calls("assignIssue"), 0)
        self.assertFalse(any("people" in f for f in report["facts"]))
        self.assertNotIn("people", self.register())
        self.assertTrue(all("a" not in entry for entry in self.register()["tickets"].values()))

    def test_a_malformed_map_stops_before_any_jira_call(self) -> None:
        cases = {"not json": "is not a JSON object", "[1]": "is not a JSON object",
                 json.dumps({"alice": "not an id!"}): "the value of alice is neither",
                 json.dumps({"x@example.org": "acc-x"}): "key 1 is not a GitHub login",
                 json.dumps({"alice": ALICE, "Alice": BOB}): "Alice appears twice",
                 '{"alice": "acc-1", "alice": "acc-2"}': "alice appears twice",
                 json.dumps({"alice": {"e": "x"}}): "the value of alice is neither"}
        for raw, message in cases.items():
            with self.subTest(message=message):
                self.env["JIRA_PEOPLE"] = raw
                self.jira.requests.clear()
                code, _, err = self.run_bot()
                self.assertEqual(code, 2)
                self.assertIn(message, err)
                self.assertNotIn("example.org", err)
                self.assertEqual(self.jira.requests, [])

    def test_a_dry_run_lists_the_assignee_it_would_write(self) -> None:
        self.ok()
        self.github.assign(2, "alice")
        code, report, err = self.run_bot("project", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertIn(f"would assign {self.ticket('US-01')['key']} to alice", report["actions"])
        self.assertIsNone(self.assignee("US-01"))
        self.clean(report)

    # --- US2: a person's change in Jira stays ---

    def test_a_manual_change_in_jira_stays_until_github_changes(self) -> None:
        self.github.assign(2, "alice")
        self.ok()
        self.ticket("US-01")["assignee"] = FRANK  # a person reassigns it in Jira
        writes = self.calls("assignIssue")
        self.ok()
        self.ok("full")
        self.assertEqual((self.assignee("US-01"), self.calls("assignIssue")), (FRANK, writes))
        self.unassign(2)
        self.github.assign(2, "bob")
        self.ok()
        self.assertEqual(self.assignee("US-01"), BOB)

    def test_the_first_run_with_the_map_never_clears(self) -> None:
        self.map(None)
        self.ok()
        self.ticket("US-01")["assignee"] = FRANK  # set by hand before the map existed
        self.map(MAP)
        self.ok("full")
        self.assertEqual(self.assignee("US-01"), FRANK)
        self.assertEqual(self.register()["tickets"][f"{REPO}/US-01"]["a"], "")
        self.github.assign(2, "alice")
        self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)

    def test_a_refused_write_is_tried_again_with_a_new_resolution(self) -> None:
        self.ok()
        key = self.ticket("US-01")["key"]
        self.jira.refuse_assign = {key}
        self.github.assign(2, "alice")
        report = self.ok()
        self.assertIsNone(self.assignee("US-01"))
        self.assertTrue(any(f"Jira refused to assign {key} to alice" in w for w in report["warnings"]))
        self.assertNotIn("alice", self.register().get("people", {}))
        self.jira.refuse_assign = set()
        searches = self.calls("findUsers")
        self.ok()
        self.assertEqual(self.assignee("US-01"), ALICE)
        self.assertEqual(self.calls("findUsers"), searches + 1)

    def test_a_changed_map_value_is_resolved_again(self) -> None:
        self.github.assign(2, "alice")
        self.ok()
        self.map({**MAP, "alice": BOB})  # alice's entry now names another account
        self.ok()
        self.assertEqual(self.assignee("US-01"), BOB)

    def test_a_login_removed_from_the_map_clears_its_tickets(self) -> None:
        self.github.assign(2, "alice")
        self.ok()
        self.map({"bob": BOB})
        report = self.ok()
        self.assertIsNone(self.assignee("US-01"))
        self.assertNotIn("alice", self.register().get("people", {}))
        self.assertTrue(any(w.startswith("alice is assigned on GitHub but not in JIRA_PEOPLE") for w in report["warnings"]))

    # --- #673: the map is a secret; a leftover variable is reported, each value masked ---

    def leftover(self, report: dict) -> list[str]:
        return [w for w in report["warnings"] if w.startswith("a variable JIRA_PEOPLE exists")]

    def test_a_leftover_variable_is_warned_in_every_mode_and_never_read(self) -> None:
        self.github.assign(2, "alice")
        self.env["JIRA_PEOPLE_VARIABLE"] = "true"
        for mode in ("project", "full"):
            with self.subTest(mode=mode):
                report = self.ok(mode)
                self.assertEqual(len(self.leftover(report)), 1, report["warnings"])
                self.assertIn("move the map to the secret JIRA_PEOPLE and delete the variable", self.leftover(report)[0])
                self.clean(report)
        self.assertEqual(self.assignee("US-01"), ALICE)  # the secret's map is used as before

    def test_a_leftover_variable_without_the_secret_assigns_nobody(self) -> None:
        self.map(None)
        self.github.assign(2, "alice")
        self.env["JIRA_PEOPLE_VARIABLE"] = "true"
        report = self.ok()
        self.assertEqual(len(self.leftover(report)), 1)
        self.assertIsNone(self.assignee("US-01"))

    def test_no_leftover_warning_without_the_variable(self) -> None:
        for flag in (None, "false", "", "TRUE"):
            for mode in ("project", "full"):
                with self.subTest(flag=flag, mode=mode):
                    self.env.pop("JIRA_PEOPLE_VARIABLE", None)
                    if flag is not None:
                        self.env["JIRA_PEOPLE_VARIABLE"] = flag
                    self.assertEqual(self.leftover(self.ok(mode)), [])

    def test_each_value_is_masked_first_in_github_actions(self) -> None:
        self.github.assign(2, "alice")
        code, report, err = self.run_bot(env={**self.env, "GITHUB_ACTIONS": "true"})
        self.assertEqual(code, 0, err)
        lines = err.splitlines()
        masks = [f"::add-mask::{value}" for value in sorted(MAP.values())]
        self.assertEqual(sorted(lines[:len(MAP)]), masks)  # before any other output
        self.assertFalse(any(v in line for line in lines[len(MAP):] for v in MAP.values()))
        self.clean(report)

    def test_no_mask_outside_github_actions_or_without_a_map(self) -> None:
        code, _, err = self.run_bot()
        self.assertEqual(code, 0, err)
        self.assertNotIn("::add-mask::", err)
        self.map(None)
        code, _, err = self.run_bot(env={**self.env, "GITHUB_ACTIONS": "true"})
        self.assertEqual(code, 0, err)
        self.assertNotIn("::add-mask::", err)


class Bootstrap(Projected):
    """The bootstrap side (spec 624 US3)."""

    def setUp(self) -> None:
        super().setUp()
        self.jira.project["users"] = [fake_jira.person(ALICE, "Alice", "alice@example.org"),
                                      fake_jira.person(CAROL, "Carol", "carol@example.org", hidden=True),
                                      fake_jira.person("acc-dave-1", "Dave", "dave@example.org"),
                                      fake_jira.person("acc-dave-2", "Dave Second", "dave@example.org"),
                                      fake_jira.person("acc-erin", "Erin", "erin@example.org", assignable=False)]

    def bootstrap(self, people: object, **extra: str) -> tuple[int, dict]:
        env = {"JIRA_TOKEN": fake_jira.TOKEN, **extra}
        if people is not None:
            env["JIRA_PEOPLE"] = people if isinstance(people, str) else json.dumps(people)
        code, report, err = self.run_bot("bootstrap", env=env)
        self.assertNotIn("example.org", json.dumps(report) + err)
        return code, report

    @staticmethod
    def check(report: dict, name: str) -> dict:
        return next(c for c in report["checks"] if c["id"] == name)

    def test_a_resolvable_map_passes(self) -> None:
        code, report = self.bootstrap({"alice": "alice@example.org"})
        self.assertEqual(code, 0, report)
        self.assertEqual(self.check(report, "people")["facts"],
                         ["1 people mapped (alice), each one assignable account in FIN"])
        self.assertEqual(self.check(report, "permissions")["facts"], [f"{len(tracker_sync.PERMISSIONS) + 2} project "
                                                                      "permissions held"])  # + assign, browse users

    def test_each_unresolved_person_is_a_gap(self) -> None:
        code, report = self.bootstrap({"alice": "alice@example.org", "carol": "carol@example.org",
                                       "dave": "dave@example.org", "erin": "erin@example.org", "nobody": "acc-none"})
        self.assertEqual(code, 1)
        gaps = self.check(report, "people")["gaps"]
        self.assertEqual([g.split(":")[0] for g in gaps], ["carol", "dave", "erin", "nobody"])
        self.assertIn("more than one Jira account", gaps[1])

    def test_a_malformed_map_is_a_gap(self) -> None:
        code, report = self.bootstrap("{")
        self.assertEqual(code, 1)
        self.assertIn("is not a JSON object", self.check(report, "people")["gaps"][0])

    def test_the_permission_to_assign_is_required_only_with_the_map(self) -> None:
        self.jira.project["permissions"]["ASSIGN_ISSUES"] = False
        code, report = self.bootstrap(None)
        self.assertEqual(code, 0, report)
        self.assertIn("JIRA_PEOPLE is not set (or maps nobody)", self.check(report, "people")["facts"][0])
        code, report = self.bootstrap({"alice": ALICE})
        self.assertEqual(code, 1)
        self.assertEqual(self.check(report, "permissions")["gaps"], ["the account lacks ASSIGN_ISSUES in FIN"])

    def test_browse_users_is_required_only_for_an_e_mail(self) -> None:
        self.jira.project["permissions"]["USER_PICKER"] = False
        code, report = self.bootstrap({"alice": ALICE})  # an accountId needs no user search
        self.assertEqual(code, 0, report)
        code, report = self.bootstrap({"alice": "alice@example.org"})
        self.assertEqual(code, 1)
        self.assertEqual(self.check(report, "permissions")["gaps"], ["the account lacks USER_PICKER in FIN"])
        self.assertIn("Browse users and groups", self.check(report, "people")["gaps"][0])

    def test_the_fact_names_the_mapped_logins_never_a_value(self) -> None:
        """A secret cannot be read back: bootstrap names whom the map holds (#673, spec 673 FR-005)."""
        self.jira.project["users"].append(fake_jira.person("acc-carol-x", "Carol X", "cx@example.org"))
        code, report = self.bootstrap({"Carol": "acc-carol-x", "alice": "alice@example.org"})
        self.assertEqual(code, 0, report)
        self.assertEqual(self.check(report, "people")["facts"],
                         ["2 people mapped (alice, carol), each one assignable account in FIN"])

    def test_a_leftover_variable_is_a_warning_not_a_gap(self) -> None:
        for people in (None, {"alice": "alice@example.org"}):
            with self.subTest(people=people is not None):
                code, report = self.bootstrap(people, JIRA_PEOPLE_VARIABLE="true")
                self.assertEqual(code, 0, report)
                check = self.check(report, "people")
                self.assertEqual(check["gaps"], [])
                self.assertEqual(len(check["warnings"]), 1)
                if people is None:  # the variable is never read: the map is not set (AC US2/1)
                    self.assertIn("JIRA_PEOPLE is not set (or maps nobody)", check["facts"][0])
                self.assertTrue(check["warnings"][0].startswith("a variable JIRA_PEOPLE exists: the bot ignores it"))
        code, report = self.bootstrap(None, JIRA_PEOPLE_VARIABLE="false")
        self.assertEqual(self.check(report, "people")["warnings"], [])

    def test_an_empty_map_is_off(self) -> None:
        self.jira.project["permissions"]["ASSIGN_ISSUES"] = False
        code, report = self.bootstrap({})
        self.assertEqual(code, 0, report)
        self.assertIn("JIRA_PEOPLE is not set (or maps nobody)", self.check(report, "people")["facts"][0])


if __name__ == "__main__":
    unittest.main()
