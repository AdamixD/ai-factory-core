"""The committed price table of the agent cost and Copilot's model ids (spec 590, ADR-0106, FR-37).

Copilot's session records name models with dots (`claude-opus-5.5`, `gpt-6-luna`; spec 495). The table prices only
exact ids, so a dotted Claude id is an entry of its own, a copy of its dashed twin (spec 590 research R1). These
tests read the committed table for presence, equal twins and "known"; exact amounts stay in
test_factory_dashboard.py on the fixture table, so a rate update changes no test.

Run: python3 -m unittest discover -s scripts/tests -p 'test_model_prices.py'
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import factory_dashboard  # noqa: E402
import session_sources as ss  # noqa: E402
from session_sources import repo as repo_module  # noqa: E402
from session_sources.copilot import Copilot  # noqa: E402

FIXTURES = REPO / "scripts" / "tests" / "fixtures" / "session_sources"
CLAUDE_MINOR = re.compile(r"^(claude-[a-z]+-\d+)-(\d+)$")  # a Claude base id with a minor version, no `:fast`
OPUS, LUNA = "claude-opus-5.5", "gpt-6-luna"


def twin(model: str) -> str | None:
    """The dotted twin of a Claude base id with a minor version (`claude-opus-5-5` → `claude-opus-5.5`), else None."""
    found = CLAUDE_MINOR.match(model)
    return f"{found.group(1)}.{found.group(2)}" if found else None


def measured(models: dict) -> dict:
    return {"tool": "copilot", "status": "measured", "attributed": {"models": models}}


class Table(unittest.TestCase):
    PRICES = factory_dashboard.read_prices()
    MODELS = PRICES["models"]

    def test_the_committed_table_is_valid_and_holds_luna(self) -> None:  # FR-002, FR-003
        table = json.loads(factory_dashboard.PRICES.read_text(encoding="utf-8"))
        self.assertEqual(factory_dashboard.price_problems(table), [])
        self.assertEqual((table["schema"], table["version"]), ("af-model-prices", 1))
        self.assertTrue(self.PRICES["available"])
        self.assertEqual(self.MODELS[LUNA]["source"], "https://developers.openai.com/api/docs/pricing")
        self.assertEqual(self.MODELS[LUNA]["long_context"]["above_prompt_tokens"], 272000)

    def test_the_twin_rule(self) -> None:
        self.assertEqual(twin("claude-opus-5-5"), "claude-opus-5.5")
        self.assertEqual(twin("claude-haiku-4-5"), "claude-haiku-4.5")
        for model in ("claude-opus-5-5:fast", "claude-opus-5", "claude-opus-5.5", LUNA):
            self.assertIsNone(twin(model), model)

    def test_every_claude_entry_with_a_minor_version_has_an_equal_dotted_twin(self) -> None:  # US3, FR-005
        pairs = {model: twin(model) for model in self.MODELS if twin(model)}
        self.assertIn("claude-opus-5-5", pairs)
        for dashed, dotted in sorted(pairs.items()):
            with self.subTest(dashed=dashed, dotted=dotted):
                self.assertIn(dotted, self.MODELS, f"{dashed} has no dotted twin {dotted}")
                self.assertEqual(self.MODELS[dotted], self.MODELS[dashed], f"{dotted} differs from {dashed}")

    def test_every_dotted_claude_entry_has_its_dashed_twin(self) -> None:  # US3: no orphan twin
        dotted = {model for model in self.MODELS if model.startswith("claude-") and "." in model}
        self.assertEqual(dotted, {twin(model) for model in self.MODELS if twin(model)})


class CopilotCost(unittest.TestCase):
    """A Copilot record of the verified format (spec 495 fixture) priced from the committed table."""

    PRICES = factory_dashboard.read_prices()

    @classmethod
    def setUpClass(cls) -> None:
        result = ss.measure([Copilot(FIXTURES / "copilot")], repo_module.from_map(FIXTURES / "repo.json"),
                            "feat/9-demo", now=datetime(2026, 12, 4, tzinfo=timezone.utc))
        cls.tool = next(t for t in result["tools"] if t["tool"] == "copilot")

    def test_the_fixture_names_the_dotted_ids(self) -> None:
        self.assertEqual(set(self.tool["attributed"]["models"]), {OPUS, LUNA})

    def test_a_copilot_record_gets_a_known_cost(self) -> None:  # US1/1–3, FR-004, SC-001
        cost = factory_dashboard.tool_cost(self.tool, self.PRICES)
        self.assertIsNone(cost["reason"])
        self.assertGreater(cost["low"], 0)
        self.assertLessEqual(cost["low"], cost["high"])

    def test_a_dotted_id_costs_what_its_dashed_twin_costs(self) -> None:  # US1/1
        slot = self.tool["attributed"]["models"][OPUS]
        dotted = factory_dashboard.tool_cost(measured({OPUS: slot}), self.PRICES)
        dashed = factory_dashboard.tool_cost(measured({"claude-opus-5-5": slot}), self.PRICES)
        self.assertIsNone(dotted["reason"])
        self.assertEqual(dotted, dashed)

    def test_an_unpriced_id_stays_unknown_with_its_reason(self) -> None:  # US2, FR-004, SC-003
        slot = self.tool["attributed"]["models"][LUNA]
        unknown = {"as_of": None, "high": None, "low": None, "reason": "no price for model gpt-6-sol"}
        self.assertEqual(factory_dashboard.tool_cost(measured({"gpt-6-sol": slot}), self.PRICES), unknown)
        mixed = measured({OPUS: self.tool["attributed"]["models"][OPUS], "gpt-6-sol": slot})
        self.assertEqual(factory_dashboard.tool_cost(mixed, self.PRICES), unknown)


if __name__ == "__main__":
    unittest.main()
