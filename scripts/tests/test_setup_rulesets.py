"""GitHub rulesets on main and develop (spec 467, core ADR-0089): scripts/setup_rulesets.py.

Recorded GitHub answers only (scripts/tests/fixtures/rulesets/): a fake `gh` runner answers each call and
records it with its body; workflow files are written to a temporary directory. Nothing reaches GitHub.

Run: uv run --no-project --with pyyaml==6.0.4 python -m unittest scripts/tests/test_setup_rulesets.py
(CI job `Generated files`; a plain `python3 -m unittest discover` skips it without PyYAML.)
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "scripts" / "tests" / "fixtures" / "rulesets"
sys.path.insert(0, str(ROOT / "scripts"))

import setup_rulesets as module  # noqa: E402

ERRORS = json.loads((FIXTURES / "errors.json").read_text(encoding="utf-8"))
TWO_JOBS = """\
name: CI
on:
  pull_request:
    branches: [develop, main]
  push:
jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest
    steps: [{run: 'true'}]
  test:
    name: Test
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps: [{run: 'true'}]
"""


def recorded(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class FakeGh:
    """Answers `gh` calls from a table: key -> JSON value, or an error line as `gh api` prints it."""

    def __init__(self, answers: dict, private: bool = False) -> None:
        self.answers = {("repo", "view"): {"nameWithOwner": "acme/widget", "isPrivate": private,
                                           "defaultBranchRef": {"name": "develop"}}, **answers}
        self.calls: list[tuple] = []
        self.views: list[list[str]] = []  # the full argument list of each `gh repo view`

    def __call__(self, args: list[str], stdin: str | None) -> tuple[int, str, str]:
        if args[:2] == ["repo", "view"]:
            key = ("repo", "view")
            self.views.append(list(args))
        else:
            key = (args[args.index("-X") + 1], args[-1] if "--input" not in args else args[args.index("--input") - 1])
        self.calls.append((*key, None if stdin is None else json.loads(stdin)))
        if key not in self.answers:
            if key[0] in ("POST", "PUT"):
                return 0, json.dumps({"id": 999}), ""
            return 1, "", f"gh: no recorded answer for {key} (HTTP 599)"
        answer = self.answers[key]
        if isinstance(answer, dict) and "error" in answer:
            return 1, "", answer["error"]
        return 0, json.dumps(answer), ""

    def writes(self) -> list[tuple]:
        return [call for call in self.calls if call[0] in ("POST", "PUT", "PATCH", "DELETE")]


LIST = "repos/acme/widget/rulesets?includes_parents=true"


def existing(develop=None, main=None) -> dict:
    """Answers for a repository that holds the two rulesets (recorded, optionally changed)."""
    return {("GET", LIST): recorded("list.json"),
            ("GET", "repos/acme/widget/rulesets/101"): develop or recorded("develop.json"),
            ("GET", "repos/acme/widget/rulesets/102"): main or recorded("main.json")}


@unittest.skipUnless(module.yaml, "needs PyYAML (CI job `Generated files` runs it through uv)")
class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / ".github" / "workflows").mkdir(parents=True)
        self.addCleanup(self._tmp.cleanup)

    def workflow(self, name: str, text: str) -> None:
        (self.root / ".github" / "workflows" / name).write_text(textwrap.dedent(text), encoding="utf-8")

    def run_script(self, gh: FakeGh, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = module.main(list(argv), runner=gh, root=self.root)
        return code, out.getvalue(), err.getvalue()

    def derive(self) -> dict[str, list[str]]:
        return module.derive(self.root / ".github" / "workflows")[0]


class Apply(Base):
    """User Story 1: one command protects both branches; a re-run changes nothing."""

    def test_creates_both_rulesets_of_adr_0089(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        gh = FakeGh({("GET", LIST): []})
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        posts = gh.writes()
        self.assertEqual([(method, path) for method, path, _ in posts],
                         [("POST", "repos/acme/widget/rulesets")] * 2)
        develop, main = posts[0][2], posts[1][2]
        checks = [{"context": "Lint", "integration_id": 15368}, {"context": "Test", "integration_id": 15368}]
        review = {"dismiss_stale_reviews_on_push": False, "require_code_owner_review": False,
                  "require_last_push_approval": False, "required_approving_review_count": 0,
                  "required_review_thread_resolution": False}
        self.assertEqual(develop, {
            "name": "ai-factory: develop", "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["refs/heads/develop"], "exclude": []}},
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
                      {"type": "pull_request", "parameters": {**review, "allowed_merge_methods": ["squash"]}},
                      {"type": "required_status_checks", "parameters": {
                          "do_not_enforce_on_create": True, "required_status_checks": checks,
                          "strict_required_status_checks_policy": True}}]})
        self.assertEqual(main["name"], "ai-factory: main")
        self.assertEqual(main["conditions"]["ref_name"]["include"], ["refs/heads/main"])
        rules = {rule["type"]: rule.get("parameters") for rule in main["rules"]}
        self.assertEqual(rules["pull_request"]["allowed_merge_methods"], ["merge", "squash"])
        self.assertFalse(rules["required_status_checks"]["strict_required_status_checks_policy"])
        self.assertNotIn("creation", rules)  # the bootstrap push creates both branches (ADR-0042)
        self.assertIn("ai-factory: develop: create", out)
        self.assertIn("required checks on develop (2): Lint, Test", out)

    def test_a_rerun_on_the_recorded_rulesets_changes_nothing(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        gh = FakeGh(existing())
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        self.assertEqual(gh.writes(), [])
        self.assertIn("ai-factory: develop: unchanged", out)
        self.assertIn("ai-factory: main: unchanged", out)

    def test_a_new_job_updates_the_ruleset_in_place(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        self.workflow("docs.yml", "on: pull_request\njobs:\n  links:\n    runs-on: ubuntu-latest\n    steps: []\n")
        gh = FakeGh(existing())
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        self.assertEqual([(method, path) for method, path, _ in gh.writes()],
                         [("PUT", "repos/acme/widget/rulesets/101"), ("PUT", "repos/acme/widget/rulesets/102")])
        body = gh.writes()[0][2]
        contexts = [entry["context"] for entry in body["rules"][3]["parameters"]["required_status_checks"]]
        self.assertEqual(contexts, ["Lint", "Test", "links"])
        self.assertIn("ai-factory: develop: update (required checks (+links))", out)

    def test_a_hand_edit_is_reverted_and_named(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        edited = recorded("develop.json")
        edited["bypass_actors"] = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]
        edited["rules"][2]["parameters"]["allowed_merge_methods"] = ["merge", "squash", "rebase"]
        edited["rules"].append({"type": "required_linear_history"})
        gh = FakeGh(existing(develop=edited))
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        self.assertEqual([path for _, path, _ in gh.writes()], ["repos/acme/widget/rulesets/101"])
        for named in ("bypass actors removed", "merge methods", "rule required_linear_history removed"):
            self.assertIn(named, out)

    def test_a_dry_run_only_reads(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        for answers in ({("GET", LIST): []}, existing(develop={**recorded("develop.json"), "enforcement": "disabled"})):
            gh = FakeGh(answers)
            code, out, _ = self.run_script(gh, "--dry-run")
            self.assertEqual(code, 0)
            self.assertEqual(gh.writes(), [])
            self.assertTrue({call[0] for call in gh.calls} <= {"repo", "GET"})
            self.assertIn("dry run: nothing was changed", out)

    def test_another_ruleset_is_named_and_left_alone(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        every = {"id": 7, "name": "release tags", "target": "branch", "enforcement": "active",
                 "source_type": "Organization", "source": "acme",
                 "conditions": {"ref_name": {"include": ["~ALL"], "exclude": []}}}
        default = {"id": 8, "name": "default only", "target": "branch", "enforcement": "active",
                   "source_type": "Repository", "source": "acme/widget"}
        answers = existing()
        answers[("GET", LIST)] = [*recorded("list.json"), every, default]
        answers[("GET", "repos/acme/widget/rulesets/8")] = {
            **default, "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}}
        gh = FakeGh(answers)
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        self.assertEqual(gh.writes(), [])
        self.assertIn("note: ruleset release tags (7) also applies to develop and main; left as it is", out)
        self.assertIn("note: ruleset default only (8) also applies to develop; left as it is", out)
        self.assertIn("read from .github/workflows/ of the working tree", out)

    def test_an_exclusion_takes_a_branch_out_of_the_note(self) -> None:
        conditions = {
            "patterns": ({"include": ["refs/heads/*"], "exclude": ["refs/heads/main"]}, "develop"),
            "default excluded": ({"include": ["~ALL"], "exclude": ["~DEFAULT_BRANCH"]}, "main"),
            "all excluded": ({"include": ["refs/heads/develop"], "exclude": ["~ALL"]}, None),
        }
        for name, (refs, left) in conditions.items():
            with self.subTest(name):
                other = {"id": 9, "name": name, "target": "branch", "enforcement": "active",
                         "source_type": "Repository", "conditions": {"ref_name": refs}}
                answers = existing()
                answers[("GET", LIST)] = [*recorded("list.json"), other]
                code, out, _ = self.run_script(FakeGh(answers), "--dry-run")
                self.assertEqual(code, 0)
                note = [line for line in out.splitlines() if line.startswith(f"note: ruleset {name} ")]
                self.assertEqual(note, [f"note: ruleset {name} (9) also applies to {left}; left as it is"] if left else [])

    def test_no_check_for_a_branch_sends_no_status_check_rule(self) -> None:
        self.workflow("ci.yml", "on:\n  pull_request:\n    branches: [develop]\njobs:\n  a:\n    runs-on: x\n")
        gh = FakeGh({("GET", LIST): []})
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        main = gh.writes()[1][2]
        self.assertEqual([rule["type"] for rule in main["rules"]], ["deletion", "non_fast_forward", "pull_request"])
        self.assertIn("required checks on main (0): none", out)

    def test_repo_option_and_default(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        gh = FakeGh(existing())
        self.assertEqual(self.run_script(gh, "--repo", "acme/widget")[0], 0)
        self.assertEqual(gh.views, [["repo", "view", "acme/widget", "--json", "nameWithOwner,isPrivate,defaultBranchRef"]])
        gh = FakeGh(existing())
        self.assertEqual(self.run_script(gh)[0], 0)
        self.assertEqual(gh.views, [["repo", "view", "--json", "nameWithOwner,isPrivate,defaultBranchRef"]])
        self.assertTrue(all(call[1].startswith("repos/acme/widget/") for call in gh.calls[1:]))


class Checks(Base):
    """User Story 2: only checks that report on every pull request into the branch."""

    def test_trigger_forms_and_branch_filters(self) -> None:
        self.workflow("a.yml", "on: pull_request\njobs:\n  plain:\n    runs-on: x\n")
        self.workflow("b.yml", "on: [push, pull_request]\njobs:\n  listed:\n    name: Listed\n    runs-on: x\n")
        self.workflow("c.yml", "on:\n  pull_request:\n    branches: [develop]\njobs:\n  dev:\n    runs-on: x\n")
        self.workflow("d.yaml", "on:\n  pull_request:\n    branches-ignore: ['ma*']\njobs:\n  notmain:\n    runs-on: x\n")
        self.workflow("e.yml", "on:\n  pull_request:\n    branches: ['**', '!main']\njobs:\n  neg:\n    runs-on: x\n")
        self.workflow("f.yml", "on:\n  push:\n  pull_request_target:\n  workflow_dispatch:\njobs:\n  other:\n    runs-on: x\n")
        self.assertEqual(self.derive(), {"develop": ["Listed", "dev", "neg", "notmain", "plain"],
                                         "main": ["Listed", "plain"]})

    def test_types_without_new_heads_are_not_required(self) -> None:
        self.workflow("a.yml", "on:\n  pull_request:\n    types: [closed]\njobs:\n  gone:\n    runs-on: x\n")
        self.workflow("b.yml", "on:\n  pull_request:\n    types: [opened, synchronize, edited]\njobs:\n  ok:\n    runs-on: x\n")
        checks, notes = module.derive(self.root / ".github" / "workflows")
        self.assertEqual(checks["develop"], ["ok"])
        self.assertEqual(len(notes), 1)
        self.assertIn("a.yml", notes[0])

    def test_fixed_matrix_gives_one_check_per_combination(self) -> None:
        self.workflow("a.yml", """\
            on: pull_request
            jobs:
              smoke:
                name: Smoke (api)
                strategy:
                  matrix:
                    stacks: [fastapi, react fastapi]
                    python: ['3.12', 3.13]
                runs-on: x
              dup:
                name: Lint
                runs-on: x
            """)
        self.workflow("b.yml", "on: pull_request\njobs:\n  again:\n    name: Lint\n    runs-on: x\n")
        self.assertEqual(self.derive()["develop"], [
            "Lint", "Smoke (api) (fastapi, 3.12)", "Smoke (api) (fastapi, 3.13)",
            "Smoke (api) (react fastapi, 3.12)", "Smoke (api) (react fastapi, 3.13)"])

    def test_refusals_name_the_workflow_or_job_and_write_nothing(self) -> None:
        cases = {
            "paths.yml": "on:\n  pull_request:\n    paths: ['src/**']\njobs:\n  a:\n    runs-on: x\n",
            "ignore.yml": "on:\n  push:\n    paths-ignore: [docs/**]\n  pull_request:\njobs:\n  a:\n    runs-on: x\n",
            "expr.yml": "on: pull_request\njobs:\n  a:\n    name: Build ${{ matrix.os }}\n    runs-on: x\n",
            "dynamic.yml": "on: pull_request\njobs:\n  a:\n    strategy:\n      matrix: ${{ fromJSON(needs.x.outputs.m) }}\n    runs-on: x\n",
            "include.yml": "on: pull_request\njobs:\n  a:\n    strategy:\n      matrix:\n        os: [x]\n        include: [{os: y}]\n    runs-on: x\n",
            "reuse.yml": "on: pull_request\njobs:\n  a:\n    uses: ./.github/workflows/other.yml\n",
            "broken.yml": "on: pull_request\njobs: [\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                for old in (self.root / ".github" / "workflows").iterdir():
                    old.unlink()
                self.workflow(name, text)
                gh = FakeGh({("GET", LIST): []})
                code, _, err = self.run_script(gh)
                self.assertEqual(code, 2)
                self.assertIn(name, err)
                self.assertEqual(gh.calls, [])  # refused before any call to GitHub

    def test_cores_own_workflows_give_the_checks_of_pull_requests_563_and_451(self) -> None:
        # The check runs of core's pull request #563 into develop and of the hotfix #451 into main
        # (read 2026-12-10): the same 25 names on both, all from app 15368 (github-actions).
        seen = ["Base is current", "CI scope", "Commit messages", "Dashboard app", "Dashboard on Pages",
                "Dashboard snapshot", "Data model", "Document IDs", "Generated files", "Init smoke", "Issue type",
                "OIDC interop (Keycloak)", "Review record", "Review summary", "Roadmap", "Secrets", "Shell scripts",
                "Sources", "Spec Kit drift", "Spec artefacts", "Template smoke", "Template smoke (fastapi) (fastapi)",
                "Template smoke (fastapi) (react fastapi)", "Through a pull request",
                "Upstream skill drift (fastapi)"]
        checks, _ = module.derive(ROOT / ".github" / "workflows")
        for branch in ("develop", "main"):
            missing = sorted(set(checks[branch]) - set(seen))
            self.assertEqual(missing, [], f"{branch}: a derived check never reported on #563 / #451")


class Plan(Base):
    """User Story 3: a plan without rulesets keeps the convention; other refusals are errors."""

    def test_the_plan_refusal_exits_0_without_a_write(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        for answers, private in (({("GET", LIST): {"error": ERRORS["plan"]}}, False),
                                 ({("GET", LIST): {"error": ERRORS["plan"]}}, True),
                                 ({("GET", LIST): {"error": ERRORS["not-found"]}}, True)):
            gh = FakeGh(answers, private=private)
            code, out, _ = self.run_script(gh)
            self.assertEqual(code, 0)
            self.assertEqual(gh.writes(), [])
            self.assertIn("the convention of ADR-0002 applies", out)

    def test_other_refusals_exit_1_with_githubs_answer(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        cases = ({("GET", LIST): {"error": ERRORS["not-found"]}},
                 {("GET", LIST): {"error": ERRORS["down"]}},
                 {("GET", LIST): [], ("POST", "repos/acme/widget/rulesets"): {"error": ERRORS["no-admin"]}})
        for answers in cases:
            gh = FakeGh(answers, private=False)
            code, _, err = self.run_script(gh)
            self.assertEqual(code, 1)
            self.assertIn("(HTTP", err)

    def test_gh_missing_or_silent_is_an_error(self) -> None:
        # the real runner, with subprocess.run failing as it does without gh or when gh hangs
        self.workflow("ci.yml", TWO_JOBS)
        for raised, said in ((FileNotFoundError("gh"), "gh is not installed"),
                             (module.subprocess.TimeoutExpired(["gh"], module.GH_TIMEOUT), "did not answer")):
            with self.subTest(said), mock.patch.object(module.subprocess, "run", side_effect=raised):
                code, _, err = self.run_script(module.run_gh)
            self.assertEqual(code, 1)
            self.assertIn(said, err)


class Disable(Base):
    """User Story 4: the emergency disables a ruleset and a plain run enables it again."""

    def test_disable_one_branch_changes_only_its_enforcement(self) -> None:
        self.workflow("broken.yml", "on: pull_request\njobs: [\n")  # an emergency is not blocked by a workflow
        gh = FakeGh(existing())
        code, out, _ = self.run_script(gh, "--disable", "develop")
        self.assertEqual(code, 0)
        self.assertEqual(gh.writes(), [("PUT", "repos/acme/widget/rulesets/101", {"enforcement": "disabled"})])
        self.assertIn("ai-factory: develop: disable", out)

    def test_disable_both_and_already_disabled(self) -> None:
        gh = FakeGh(existing(main={**recorded("main.json"), "enforcement": "disabled"}))
        code, out, _ = self.run_script(gh, "--disable")
        self.assertEqual(code, 0)
        self.assertEqual([path for _, path, _ in gh.writes()], ["repos/acme/widget/rulesets/101"])
        self.assertIn("ai-factory: main: unchanged (already disabled)", out)

    def test_disable_without_the_ruleset_fails(self) -> None:
        gh = FakeGh({("GET", LIST): []})
        code, _, err = self.run_script(gh, "--disable", "main")
        self.assertEqual(code, 1)
        self.assertIn("no ruleset ai-factory: main", err)
        self.assertEqual(gh.writes(), [])

    def test_a_plain_run_enables_again(self) -> None:
        self.workflow("ci.yml", TWO_JOBS)
        gh = FakeGh(existing(develop={**recorded("develop.json"), "enforcement": "disabled"}))
        code, out, _ = self.run_script(gh)
        self.assertEqual(code, 0)
        self.assertEqual(len(gh.writes()), 1)
        self.assertEqual(gh.writes()[0][2]["enforcement"], "active")
        self.assertIn("enforcement disabled -> active", out)


class Usage(Base):
    def test_unknown_branch_is_a_usage_error(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(module.main(["--disable", "feature"], runner=FakeGh({}), root=self.root), 2)

    def test_without_pyyaml_the_uv_command_is_printed(self) -> None:
        saved = module.yaml
        module.yaml = None
        try:
            gh = FakeGh({})
            code, _, err = self.run_script(gh, "--dry-run")
        finally:
            module.yaml = saved
        self.assertEqual(code, 2)
        self.assertIn("uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --dry-run", err)
        self.assertEqual(gh.calls, [])


if __name__ == "__main__":
    unittest.main()
