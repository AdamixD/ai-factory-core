"""CI check `Roadmap` (spec 041 US2, spec 106 US1, spec 184; FR-31, ADR-0025, ADR-0040, ADR-0044).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_roadmap.py"
HEADER = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"
REGISTER = """\
# Requirements register

| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |
|---|---|---|---|---|---|---|
| FR-01 | Raw materials | Must | P1 | WHEN … | SRC-01@v1 §2 | accepted |
| FR-02 | Formulas | Must | P1 | WHEN … | SRC-01@v1 §3 | accepted |
| FR-03 | Costs | Could | P4 | WHEN … | SRC-01@v1 §4 | deprecated (→ FR-04) |
| FR-04 | Allergens | Should | P4 | WHEN … | SRC-02@v1 | proposed |
"""
NOW = [
    "| E1 | Prototype v1 on mocks | – | – | in-progress | #2 | – |",
    "| US-01 | Walking skeleton | FR-01 | – | done | #3 | – |",
    "| US-02 | Edit formula phases | FR-02 | US-01 | ready | – | – |",
]
NEXT = ["| E2 | Acceptance of prototype v1 | FR-01, FR-02 | US-02 | planned | – | – |"]
LATER = ["| E5 | Backend: allergens | FR-04 | E2 | deferred | – | after contract 0.x |"]


class RoadmapCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write(".factory/factory.yaml", "schema: 1\nproduct: demo\nkind: product\nstacks: [react]\n")
        self.capabilities("ui")
        self.write("docs/requirements/requirements.md", REGISTER)
        self.stages = "P0a, P0b, P1, P2, P3, P4, P5"
        self.current = "P1"
        self.now, self.next, self.later = list(NOW), list(NEXT), list(LATER)
        self.done: list[str] | None = None

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, content: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def capabilities(self, *provides: str) -> None:
        """`.factory/capabilities.json` as factory sync writes it (core ADR-0047)."""
        self.write(".factory/capabilities.json", json.dumps({"schema": 1, "provides": list(provides), "stacks": {}}) + "\n")

    def roadmap(self) -> None:
        text = (
            "# Roadmap – demo\n\n## Stage\n"
            f"- Current: {self.current}\n- Stages: {self.stages}\n"
            "- Gate: P2 – the product owner accepts prototype v1\n- Done when: every Now item is done\n\n"
        )
        sections = [("Now", self.now), ("Next", self.next), ("Later", self.later)]
        if self.done is not None:
            sections.append(("Done", self.done))
        for name, rows in sections:
            text += f"## {name}\n{HEADER}" + "".join(row + "\n" for row in rows) + "\n"
        self.write("docs/roadmap.md", text)

    def core(self) -> None:
        """Core's profile and stages (ADR-0044): KM2 … KM5 instead of P0a … P5."""
        self.write(".factory/factory.yaml", "schema: 1\nproduct: ai-factory-core\nkind: core\nstacks: []\n")
        self.stages = "KM2, KM3, KM3b, KM4, KM5"
        self.current = "KM2"

    def run_check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)

    def assertFails(self, *fragments: str) -> None:
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        for fragment in fragments:
            self.assertIn(fragment, result.stdout)


class Roadmap(RoadmapCase):
    def test_valid_roadmap_passes(self) -> None:
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[ok] Roadmap", result.stdout)

    def test_absent_roadmap_passes(self) -> None:
        self.assertIn("no roadmap", self.run_check().stdout)
        self.write(".factory/factory.yaml", "schema: 1\nkind: core\n")
        self.assertEqual(self.run_check().returncode, 0)

    def test_core_roadmap_is_checked_with_core_stages(self) -> None:
        self.core()
        self.next[0] = "| E2 | Core v0.2.0 | FR-01, FR-02 | E1 | planned | – | vault: F2.11 |"
        self.next.append("| US-03 | Later story of E2 | FR-02 | US-02 | planned | #9 | vault: F2.9 |")
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[ok] Roadmap", result.stdout)

    def test_core_with_product_stages_fails(self) -> None:
        self.core()
        self.stages, self.current = "P0a, P0b, P1, P2, P3, P4, P5", "P1"
        self.assertFails("Stages must be KM2, KM3, KM3b, KM4, KM5 for kind: core", "Current 'P1' is not one of")

    def test_core_summary_roadmap_fails(self) -> None:
        self.core()
        self.write("docs/roadmap.md", "# Roadmap – ai-factory-core\n\nA summary in another format.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("missing section '## Stage'", result.stdout)

    def test_unknown_capabilities_take_the_full_list(self) -> None:
        # a product before its first sync with core ADR-0047: the stage list of a UI
        for content in (None, "{}\n", "not json\n", '{"provides": "ui"}\n'):
            with self.subTest(content=content):
                path = self.root / ".factory/capabilities.json"
                if content is None:
                    path.unlink(missing_ok=True)
                else:
                    self.write(".factory/capabilities.json", content)
                self.roadmap()
                result = self.run_check()
                self.assertEqual(result.returncode, 0, result.stdout)
        self.stages = "KM2, KM3, KM3b, KM4, KM5"
        self.assertFails("Stages must be P0a, P0b, P1, P2, P3, P4, P5 for provides: unknown (no valid .factory/capabilities.json; run factory sync)")

    def test_ui_with_api_keeps_the_prototype(self) -> None:
        self.capabilities("ui", "api")
        self.roadmap()
        self.assertEqual(self.run_check().returncode, 0)

    def test_decide_at_takes_the_stages_of_the_repository(self) -> None:
        self.next[0] = "| E3 | Gate in core | FR-02 | – | needs-clarification | – | which gate? decide-at: KM3 |"
        self.next.append("| E2 | Acceptance | FR-01 | – | planned | – | – |")
        self.assertFails("needs-clarification needs 'decide-at: <stage>' (P0a, P0b, P1")
        self.core()
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.next[0] = self.next[0].replace("KM3", "P3")
        self.assertFails("needs-clarification needs 'decide-at: <stage>' (KM2, KM3")

    def test_ready_with_unfinished_dependency(self) -> None:
        self.now[1] = self.now[1].replace("| done |", "| in-progress |")
        self.assertFails("docs/roadmap.md:", "US-02 is ready but US-01 is in-progress, not done")

    def test_unknown_after_and_cycle(self) -> None:
        self.next[0] = self.next[0].replace("| US-02 |", "| US-09 |")
        self.assertFails("After names unknown ID 'US-09'")
        self.next[0] = self.next[0].replace("| US-09 |", "| E5 |")
        self.assertFails("After links form a cycle")

    def test_needs_clarification_needs_decide_at(self) -> None:
        self.next[0] = "| E3 | Versioning model | FR-02 | – | needs-clarification | – | linear or variants? |"
        self.later[0] = self.later[0].replace("| E2 |", "| – |")
        self.assertFails("needs-clarification needs 'decide-at: <stage>'")
        self.next[0] = self.next[0].replace("variants? |", "variants? decide-at: P3 |")
        self.next.append("| E2 | Acceptance | FR-01 | – | planned | – | – |")
        self.roadmap()
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)

    def test_deferred_and_dropped_need_notes(self) -> None:
        self.later[0] = self.later[0].replace("after contract 0.x", "–")
        self.later.append("| E6 | Costs | – | – | dropped | – | – |")
        self.assertFails("deferred needs the return condition", "dropped needs the reason")

    def test_unknown_and_deprecated_fr(self) -> None:
        self.later.append("| E6 | Costs | FR-03, FR-09 | – | dropped | – | CR-003 |")
        self.assertFails("FR-03 is deprecated (→ FR-04)", "FR-09 is not in docs/requirements/requirements.md")

    def test_uncovered_fr(self) -> None:
        self.later.clear()
        self.assertFails("FR-04 is in no roadmap item")

    def test_one_parser_reads_fr_and_nfr_rows(self) -> None:
        # core #338: the router's pending decisions, CI Roadmap and CI Document IDs read the Status
        # column through one parser; `NFR-2` (one digit) is no row for any of them
        self.write("docs/requirements/requirements.md", REGISTER.replace(
            "| FR-02 |", "|FR-02|", 1) + "\n| ID | Requirement | MoSCoW | Phase | Acceptance criterion (EARS) | Source | Status |\n"
            "|---|---|---|---|---|---|---|\n| NFR-01 | Fast | Must | P1 | WHEN … | SRC-01@v1 | proposed |\n"
            "| NFR-2 | Not an ID | Must | P1 | WHEN … | SRC-01@v1 | proposed |\n")
        spec = importlib.util.spec_from_file_location("check_roadmap_under_test", CHECK)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module  # dataclasses look their module up while the class is built
        self.addCleanup(sys.modules.pop, spec.name, None)
        spec.loader.exec_module(module)
        rows = module.requirement_rows(self.root)
        self.assertEqual(list(rows), ["FR-01", "FR-02", "FR-03", "FR-04", "NFR-01"])
        self.assertEqual((rows["FR-03"], rows["NFR-01"]), ("deprecated (→ FR-04)", "proposed"))
        self.assertEqual(list(module.register(self.root)), ["FR-01", "FR-02", "FR-03", "FR-04"])
        # the rows are those of CI Document IDs (check_doc_ids.register_rows), the one parser
        self.assertEqual(rows, {ident: status for _, ident, status in module.doc_ids.register_rows(self.root)})
        self.roadmap()  # an NFR row needs no roadmap item: CI Roadmap covers FR rows only
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)

    def test_stage_list_follows_the_profile(self) -> None:
        self.write(".factory/factory.yaml", "schema: 1\nkind: product\nstacks: [fastapi]\n")
        self.capabilities("api")
        self.assertFails("Stages must be P0a, P0b, P3, P4, P5 for provides: [api]", "Current 'P1' is not one of")
        self.stages, self.current = "P0a, P0b, P3, P4, P5", "P3"
        self.roadmap()
        self.assertEqual(self.run_check().returncode, 0)

    def test_malformed_rows_and_sections(self) -> None:
        self.now.append("| T-1 | Bad | FR1 | – | started | 12 | – |")
        self.assertFails("ID 'T-1' must be E<n>, US-<nn> or T-<nn>", "FR 'FR1' must be FR-NN", "state 'started'", "Issue '12'")
        self.now.pop()
        self.now += ["| B-01 | A bug row | – | – | planned | – | – |", "| US-1 | Short ID | – | – | planned | – | – |"]
        self.assertFails("ID 'B-01' must be E<n>, US-<nn> or T-<nn>", "ID 'US-1' must be E<n>, US-<nn> or T-<nn>")
        del self.now[-2:]
        self.now.append("| US-01 | Twice | FR-01 | – | done | – | – |")
        self.assertFails("ID US-01 repeats")
        self.write("docs/roadmap.md", "# Roadmap\n\n## Stage\n- Current: P1\n")
        result = self.run_check()
        self.assertIn("missing section '## Now'", result.stdout)
        self.assertIn("Stage has no '- Stages: …' item", result.stdout)

    def test_task_ids_pass(self) -> None:
        self.now.append("| T-01 | Accept prototype v1 with the product owner | – | US-02 | planned | – | – |")
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_now_needs_exactly_one_epic(self) -> None:
        epic = self.now.pop(0)
        self.assertFails("Now holds user stories or tasks, so it needs exactly one epic row", "found none")
        self.now[:0] = [epic, "| E7 | Another epic | – | – | planned | – | – |"]
        self.assertFails("found E1, E7")

    def test_epic_alone_or_empty_now_passes(self) -> None:
        self.next[0] = self.next[0].replace("| US-02 |", "| – |")
        for now in (["| E1 | Prototype v1 on mocks | FR-01, FR-02 | – | ready | – | – |"], []):
            self.now = now
            self.roadmap()
            result = self.run_check()
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_epic_state_follows_its_items(self) -> None:
        self.now[0] = self.now[0].replace("| in-progress |", "| done |")
        self.assertFails("epic E1 is done but US-02 is ready")
        self.now[0] = self.now[0].replace("| done |", "| planned |")
        self.assertFails("epic E1 is planned but US-01 is done; make it in-progress")
        self.now[0] = self.now[0].replace("| planned |", "| in-progress |")
        self.now[2] = self.now[2].replace("| ready |", "| done |")
        self.assertFails("epic E1 is in-progress but every item is done; make it done")
        self.now.append("| T-02 | Spike on exports | – | – | dropped | – | not needed, CR-004 |")
        self.now[0] = self.now[0].replace("| in-progress |", "| done |")
        self.roadmap()
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)

    def test_withdrawn_epic_keeps_its_done_items(self) -> None:  # core spec 418, ADR-0082
        notes = "Withdrawn by @maintainer: the customer cancelled"
        self.now[0] = self.now[0].replace("| in-progress | #2 | – |", f"| dropped | #2 | {notes} |")
        self.assertFails("epic E1 is dropped but US-02 is ready; drop it too or finish it (ADR-0082)")
        self.now[2] = self.now[2].replace("| ready | – | – |", f"| dropped | – | {notes} |")
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_finished_epic_moves_to_done(self) -> None:
        epic, us1, us2 = self.now
        self.done = [epic.replace("| in-progress |", "| done |"), us1, us2.replace("| ready |", "| done |").replace("| – | – |", "| #4 | – |")]
        self.now = ["| E2 | Acceptance of prototype v1 | FR-01, FR-02 | E1 | in-progress | #5 | – |",
                    "| T-01 | Accept prototype v1 with the product owner | – | US-02 | ready | #6 | – |"]
        self.next = []
        self.later[0] = self.later[0].replace("| E2 |", "| E1 |")
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.done.append("| US-07 | Left over | FR-01 | – | planned | – | – |")
        self.assertFails("Done holds only done or dropped items; US-07 is planned")


class ReadyContext(RoadmapCase):
    """Rule 11: a ready item without an issue cites its context in the repository (ADR-0044)."""

    MESSAGE = ("US-03 is ready without an issue and cites no context in the repository "
               "(an FR, an existing ADR, or a path under docs/ or specs/); a vault trace or URL is not context")

    def ready(self, item: str = "Story", notes: str = "–", issue: str = "–", state: str = "ready") -> None:
        self.now.append(f"| US-03 | {item} | – | US-01 | {state} | {issue} | {notes} |")

    def assertPasses(self) -> None:
        self.roadmap()
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_vault_trace_or_url_is_not_context(self) -> None:
        for notes in ("vault: F2.3", "https://example.com/docs/adr/ADR-0044.md"):
            with self.subTest(notes=notes):
                self.now = list(NOW)
                self.ready(notes=notes)
                self.assertFails(self.MESSAGE, "docs/roadmap.md:")

    def test_existing_adr_is_context(self) -> None:
        self.ready(item="Apply ADR-0044")
        self.assertFails(self.MESSAGE)
        self.write("docs/adr/ADR-0044-roadmap.md", "# ADR-0044\n")
        self.assertPasses()

    def test_core_adr_counts_only_in_core(self) -> None:
        self.write("docs/adr/ADR-0044-roadmap.md", "# ADR-0044\n")
        self.ready(notes="per core ADR-0044")
        self.assertFails(self.MESSAGE)
        self.core()
        self.assertPasses()
        self.now[-1] = self.now[-1].replace("per core ADR-0044", "ADR-0044")
        self.assertPasses()

    def test_repository_path_is_context(self) -> None:
        self.ready(notes="see `docs/design/flow.md#steps`.")
        self.assertFails(self.MESSAGE)
        self.write("docs/design/flow.md", "# Flow\n")
        self.assertPasses()
        self.now[-1] = self.now[-1].replace("`docs/design/flow.md#steps`.", "(specs/042-export/)")
        self.assertFails(self.MESSAGE)
        (self.root / "specs/042-export").mkdir(parents=True)
        self.assertPasses()

    def test_bare_directory_or_parent_path_is_not_context(self) -> None:
        self.write("docs/design/flow.md", "# Flow\n")
        for notes in ("see `docs/`", "see `docs/../docs/design/flow.md`"):
            with self.subTest(notes=notes):
                self.now = list(NOW)
                self.ready(notes=notes)
                self.assertFails(self.MESSAGE)
        self.now = list(NOW)
        self.ready(notes="see `docs/design/flow.md`")
        self.assertPasses()

    def test_issue_or_other_state_is_not_checked(self) -> None:
        self.ready(issue="#7")
        self.assertPasses()
        self.now[-1] = self.now[-1].replace("| ready | #7 |", "| planned | – |")
        self.assertPasses()


class PullRequestRules(RoadmapCase):
    """Rules 12 and 13 (spec 373 US1, core ADR-0076): a finished item leaves no stale row or status."""

    def run_pr(self, branch: str | None, body: str | None) -> subprocess.CompletedProcess[str]:
        self.roadmap()
        args = [sys.executable, str(CHECK), str(self.root)] + (["--head-branch", branch] if branch else [])
        env = {key: value for key, value in os.environ.items() if key != "PR_BODY"}
        if body is not None:
            env["PR_BODY"] = body
        return subprocess.run(args, capture_output=True, text=True, env=env)

    def test_closing_pull_request_needs_the_done_row(self) -> None:
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | in-progress | #12 | – |"
        result = self.run_pr("feat/12-edit-phases", "Closes #12\n\nSpec: …")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("US-02 is in-progress, but the pull request closes #12: set it done", result.stdout)

    def test_fixes_and_resolves_close_too(self) -> None:
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | in-progress | #12 | – |"
        for body in ("fixes #12", "This RESOLVES #12.", "Resolved: #12"):
            with self.subTest(body=body):
                self.assertEqual(self.run_pr("feat/12-edit-phases", body).returncode, 1)

    def test_refs_is_partial_work(self) -> None:
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | in-progress | #12 | – |"
        result = self.run_pr("chore/12-release-v0.2.0", "Refs #12")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_done_row_passes(self) -> None:
        self.now[0] = "| E1 | Prototype v1 on mocks | – | – | done | #2 | – |"
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | done | #12 | – |"
        self.next[0] = "| E2 | Acceptance of prototype v1 | FR-01, FR-02 | US-02 | planned | – | – |"
        result = self.run_pr("feat/12-edit-phases", "Closes #12")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_another_items_issue_closed_by_a_keyword_fails(self) -> None:
        """#381 closed #246 (US-24, planned) with "fix #246's type" in its description (core ADR-0076)."""
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | ready | #246 | – |"
        result = self.run_pr("docs/375-move-stage", "Closes #375\n\nCreate the epic and fix #246's type.")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("US-02 is ready, but the description closes its issue #246: set it done, or reword", result.stdout)
        self.assertEqual(self.run_pr("docs/375-move-stage", "Closes #375\n\nCorrect the type of #246.").returncode, 0)

    def test_issue_without_a_row_or_no_work_branch_is_not_checked(self) -> None:
        self.assertEqual(self.run_pr("fix/40-crash", "Closes #40").returncode, 0)  # a Bug has no row
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | in-progress | #12 | – |"
        self.assertEqual(self.run_pr("develop", "Closes #12").returncode, 0)  # a release pull request
        self.assertEqual(self.run_pr(None, None).returncode, 0)  # a push: no description
        self.assertEqual(self.run_pr("feat/13-other", "Refs #12").returncode, 0)  # another item's issue, not closed

    def test_only_closing_checks_rule_12_alone(self) -> None:
        """The review workflow re-runs rule 12 on an edited description (FR-47, ADR-0076)."""
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | in-progress | #12 | – |"
        self.later.clear()  # the fixture's allergens row in no item: an error of the whole check, not of rule 12
        self.roadmap()
        args = [sys.executable, str(CHECK), str(self.root), "--only-closing", "--head-branch", "feat/12-edit-phases"]
        closing = subprocess.run(args, capture_output=True, text=True, env={**os.environ, "PR_BODY": "Closes #12"})
        self.assertEqual(closing.returncode, 1, closing.stdout)
        self.assertIn("US-02 is in-progress, but the pull request closes #12", closing.stdout)
        self.assertNotIn("FR-04", closing.stdout)
        partial = subprocess.run(args, capture_output=True, text=True, env={**os.environ, "PR_BODY": "Refs #12"})
        self.assertEqual(partial.returncode, 0, partial.stdout)

    def test_requirement_of_ended_items_is_implemented(self) -> None:
        self.now[0] = "| E1 | Prototype v1 on mocks | – | – | done | #2 | – |"
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | done | – | – |"
        self.next[0] = "| E2 | Acceptance of prototype v1 | FR-01 | US-02 | dropped | – | CR-004 |"
        self.assertFails("FR-02 is accepted, but every item that cites it has ended (US-02 done)",
                         "FR-01 is accepted, but every item that cites it has ended (US-01 done, E2 dropped)")

    def test_requirement_with_an_open_item_may_stay_accepted(self) -> None:
        self.roadmap()  # the first requirement: US-01 done, E2 planned
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)

    def test_implemented_or_verified_requirement_passes(self) -> None:
        self.write("docs/requirements/requirements.md", REGISTER.replace("| SRC-01@v1 §3 | accepted |",
                                                                         "| SRC-01@v1 §3 | verified |"))
        self.now[0] = "| E1 | Prototype v1 on mocks | – | – | done | #2 | – |"
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | done | – | – |"
        self.next[0] = "| E2 | Acceptance of prototype v1 | FR-01 | US-02 | planned | – | – |"
        self.roadmap()
        self.assertEqual(self.run_check().returncode, 0, self.run_check().stdout)

    def test_proposed_requirement_waits_for_the_maintainer(self) -> None:
        # the fixture register keeps that row proposed
        self.later[0] = "| E5 | Backend: allergens | FR-04 | E2 | done | – | – |"
        self.roadmap()
        self.assertNotIn("FR-04 is", self.run_check().stdout)

    def test_only_dropped_items_leave_the_status(self) -> None:
        self.next[0] = "| E2 | Acceptance of prototype v1 | FR-01 | US-02 | planned | – | – |"
        self.now[2] = "| US-02 | Edit formula phases | FR-02 | US-01 | dropped | – | CR-004 |"
        self.roadmap()
        self.assertNotIn("FR-02 is accepted", self.run_check().stdout)


if __name__ == "__main__":
    unittest.main()
