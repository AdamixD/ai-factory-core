"""The execution record's own rules: `scripts/ci/record_rules.py` (spec 525, ADR-0107, FR-64).

US-19's record (`specs/237-delivery-metrics/usage.json`, version 1) is the fixture of the invocation evidence:
its Spec Kit steps other than clarify were done by hand (issue #525).

Run: python3 -m unittest discover -s scripts/tests -p 'test_record_rules.py'
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))

import record_rules as rr  # noqa: E402

US19 = json.loads((ROOT / "specs/237-delivery-metrics/usage.json").read_text(encoding="utf-8"))


def tool(name: str, status: str = "measured", steps: dict | None = None) -> dict:
    return {"tool": name, "status": status, "steps": steps}


class Versions(unittest.TestCase):
    def test_us19_is_a_valid_version_1_record(self) -> None:  # SC-005
        self.assertEqual((US19["version"], rr.problems(US19)), (1, []))

    def test_version_2_lists_seven_steps(self) -> None:
        record = copy.deepcopy(US19)
        record["version"] = 2
        self.assertEqual(rr.problems(record), ["steps does not list specify, clarify, plan, tasks, analyze, implement, review in order"])
        record["steps"].append({"step": "review", "at": "2026-12-10T14:05:51Z", "source": "review.md"})
        self.assertEqual(rr.problems(record), [])
        self.assertEqual(rr.VERSION, 2)

    def test_unknown_versions(self) -> None:
        for version in (0, 3, True, "2"):
            self.assertEqual(len(rr.problems({**US19, "version": version})), 1, version)


class Evidence(unittest.TestCase):
    def test_us19_shows_only_clarify_invoked(self) -> None:  # SC-001, US1/8
        self.assertEqual(rr.step_states(US19), {
            "specify": rr.NOT_INVOKED, "clarify": rr.INVOKED, "plan": rr.NOT_INVOKED, "tasks": rr.NOT_INVOKED,
            "analyze": rr.NOT_INVOKED, "implement": rr.NOT_INVOKED})
        self.assertEqual(rr.step_source(US19, "plan"), "timed from commits")
        self.assertEqual(rr.step_source(US19, "analyze"), "not timed")

    def test_the_feature_hook_and_review_are_not_spec_kit_steps(self) -> None:  # US1 Edge Cases
        steps = {"ai-factory-feature": "2026-12-10T13:20:39Z", "review": "2026-12-10T15:00:00Z"}
        states = rr.step_states({"tools": [tool("claude-code", steps=steps)]})
        self.assertEqual(set(states.values()), {rr.NOT_INVOKED})
        self.assertNotIn("review", states)

    def test_every_step_invoked_over_two_tools(self) -> None:  # US1/1
        first = tool("claude-code", steps={s: "2026-12-10T10:00:00Z" for s in ("specify", "clarify", "plan")})
        second = tool("copilot", steps={s: "2026-12-10T11:00:00Z" for s in ("tasks", "analyze", "implement")})
        self.assertEqual(set(rr.step_states({"tools": [first, second]}).values()), {rr.INVOKED})

    def test_a_measured_tool_without_steps_makes_unseen_steps_unverified(self) -> None:  # US1/6, FR-004
        record = {"tools": [tool("claude-code", steps={"plan": "2026-12-10T10:00:00Z"}), tool("copilot")]}
        states = rr.step_states(record)
        self.assertEqual(states["plan"], rr.INVOKED)
        self.assertEqual(states["specify"], rr.UNVERIFIED)
        self.assertEqual(rr.blind_tools(record), ["copilot"])

    def test_nothing_measured_is_not_invoked(self) -> None:  # US1/7
        record = {"tools": [tool("claude-code", "unavailable"), tool("copilot", "none")]}
        self.assertEqual(set(rr.step_states(record).values()), {rr.NOT_INVOKED})

    def test_a_tool_without_sessions_on_the_branch_contributes_nothing(self) -> None:  # clarify Q1
        record = {"tools": [tool("claude-code", "none", {"plan": "2026-12-10T10:00:00Z"})]}
        self.assertEqual(rr.step_states(record)["plan"], rr.NOT_INVOKED)


if __name__ == "__main__":
    unittest.main()
