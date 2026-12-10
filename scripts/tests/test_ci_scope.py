"""CI scope: the skip rules of ADR-0061 and their path lists (spec 202, issues #202, #164).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))
import ci_scope as scope  # noqa: E402

PR = "pull_request"


def core(paths: list[str], event: str = PR, target: str = "develop", ref: str = "") -> tuple[str, str]:
    decision = scope.decide_core(event, target, ref, paths)
    return decision["init"], decision["template"]


def product(paths: list[str], event: str = PR, target: str = "develop", ref: str = "") -> str:
    decision = scope.decide_product(event, target, ref, paths)
    assert decision["web"] == decision["api"], decision
    return decision["web"]


class CoreRules(unittest.TestCase):
    def test_rule_1_documentation_skips_both_smokes(self) -> None:
        for paths in (["docs/roadmap.md"], ["docs/adr/ADR-0061-x.md", "docs/requirements/requirements.md"],
                      ["specs/202-ci-skip-rules/spec.md"], ["README.md"], ["CHANGELOG.md"], ["docs/a.md", "specs/x/plan.md", "README.md"]):
            with self.subTest(paths=paths):
                self.assertEqual(core(paths), ("skip", "skip"))
        self.assertIn("rule 1", scope.decide_core(PR, "develop", "", ["docs/roadmap.md"])["reason"])

    def test_rule_2_skills_policies_speckit_agents_run_init_only(self) -> None:
        for paths in (["skills/af-pr/SKILL.md"], ["policies/security.md"], ["speckit/presets/x/preset.yml"],
                      ["agents/af-reviewer.md"], ["skills/af-pr/SKILL.md", "docs/tech.md"]):
            with self.subTest(paths=paths):
                self.assertEqual(core(paths), ("run", "skip"))

    def test_template_paths_and_unknown_paths_run_the_full_ci(self) -> None:
        for paths in (["stacks/react/template/src/main.tsx"], ["stacks/common/managed/ci.yml"], ["generator/factory/init.py"],
                      ["design/DESIGN.md"], [".github/workflows/ci.yml"], ["scripts/ci/ci_scope.py"],
                      [".claude/settings.json"], ["CLAUDE.md"], ["docs/x.md", "scripts/merge-pr.sh"], ["skills/a/SKILL.md", "design/UX.md"],
                      ["docsx/a.md"], ["README.md.bak"], ["sub/README.md"], ["docs/x.md", "web/CHANGELOG.md"], []):
            with self.subTest(paths=paths):
                self.assertEqual(core(paths), ("run", "run"))

    def test_events(self) -> None:
        docs = ["docs/roadmap.md"]
        self.assertEqual(core(docs, target="main"), ("run", "run"), "a release pull request runs in full")
        self.assertEqual(core([], event="push", ref="refs/heads/develop"), ("skip", "skip"), "rule 4")
        self.assertIn("rule 4", scope.decide_core("push", "", "refs/heads/develop", [])["reason"])
        self.assertEqual(core([], event="push", ref="refs/heads/main"), ("run", "run"))
        for event in ("schedule", "workflow_dispatch", "merge_group"):
            with self.subTest(event=event):
                self.assertEqual(core(docs, event=event), ("run", "run"))


class ProductRule(unittest.TestCase):
    def test_rule_3_documentation_skips_web(self) -> None:
        for paths in (["docs/roadmap.md"], ["docs/acceptance/P2.md", "README.md"], ["specs/3-x/spec.md"],
                      ["docs/domain-model.md"], [".claude/skills/af-x/SKILL.md"]):
            with self.subTest(paths=paths):
                self.assertEqual(product(paths), "skip")

    def test_what_the_application_may_consume_runs_web(self) -> None:
        for paths in (["contracts/openapi.yaml"], ["docs/data-model.md"], ["docs/generated/schema.sql"],
                      ["web/README.md"], ["web/src/main.tsx"], ["api/README.md"], ["api/app/main.py"], [".factory/design/UX.md"], ["docs/x.png", "web/a.ts"],
                      ["docs/roadmap.md", "scripts/ci/check_roadmap.py"], [".github/workflows/react.yml"], []):
            with self.subTest(paths=paths):
                self.assertEqual(product(paths), "run")

    def test_events(self) -> None:
        docs = ["docs/roadmap.md"]
        self.assertEqual(product(docs, target="main"), "run")
        self.assertEqual(product([], event="push", ref="refs/heads/develop"), "skip", "rule 4")
        self.assertEqual(product([], event="push", ref="refs/heads/main"), "run")
        for event in ("workflow_dispatch", "schedule"):
            with self.subTest(event=event):
                self.assertEqual(product(docs, event=event, ref="refs/heads/develop"), "run")


class ChangedPaths(unittest.TestCase):
    """The standalone path reader (spec 352 FR-003, #203 E-3)."""

    def changed(self, name: str) -> list[str]:
        with tempfile.TemporaryDirectory() as temp:
            def git(*args: str) -> None:
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=temp,
                               check=True, capture_output=True)
            git("init", "-q", "-b", "develop")
            git("config", "core.quotepath", "true")
            Path(temp, "a.md").write_text("a\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-q", "-m", "seed")
            git("switch", "-q", "-c", "work")
            Path(temp, name).parent.mkdir(parents=True, exist_ok=True)
            Path(temp, name).write_text("b\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-q", "-m", "change")
            cwd = Path.cwd()
            os.chdir(temp)
            try:
                return scope.changed_paths("develop", "HEAD")
            finally:
                os.chdir(cwd)

    def test_non_ascii_name_as_written(self) -> None:
        self.assertEqual(self.changed("docs/Wymagania – ł.md"), ["docs/Wymagania – ł.md"])

    def test_quoted_name_fails_closed(self) -> None:
        with self.assertRaises(ValueError) as caught:
            self.changed('docs/a"b.md')
        self.assertIn("quoted path", str(caught.exception))


class PathLists(unittest.TestCase):
    """The lists cannot drift from what the generator reads (ADR-0061 consequences)."""

    def test_lists_do_not_overlap(self) -> None:
        lists = {"DOCS": scope.DOCS, "INIT_ONLY": scope.INIT_ONLY, "TEMPLATE": scope.TEMPLATE}
        names = list(lists)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                with self.subTest(lists=(a, b)):
                    for pa in lists[a]:
                        for pb in lists[b]:
                            self.assertFalse(scope.matches(pa.rstrip("*"), pb) or scope.matches(pb.rstrip("*"), pa),
                                             f"{a} {pa} overlaps {b} {pb}")

    def test_listed_directories_exist(self) -> None:
        for pattern in scope.DOCS + scope.INIT_ONLY + scope.TEMPLATE:
            with self.subTest(pattern=pattern):
                if pattern == "CHANGELOG.md":  # written by the first release prep (ADR-0060, US-12)
                    continue
                self.assertTrue((ROOT / pattern.removesuffix("/**")).exists(), pattern)

    def generator_roots(self) -> set[str]:
        roots = set()
        for source in (ROOT / "generator" / "factory").glob("*.py"):
            for value in re.findall(r'=\s*Path\("([^"]+)"\)', source.read_text(encoding="utf-8")):
                roots.add(value.split("/")[0])
        return roots

    def test_the_generator_never_reads_a_skipped_documentation_path(self) -> None:
        roots = self.generator_roots()
        self.assertIn("stacks", roots, "the generator's input constants were not found")
        for root in sorted(roots):
            with self.subTest(root=root):
                self.assertFalse(scope.in_list(f"{root}/x", scope.DOCS), f"the generator reads {root}/, listed in DOCS")

    def test_rule_2_names_generator_inputs_that_init_smoke_covers(self) -> None:
        roots = self.generator_roots()
        for pattern in scope.INIT_ONLY:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern.removesuffix("/**"), roots, f"{pattern} is not read by the generator")

    def test_managed_sources_are_never_skipped(self) -> None:
        sources = [m for stack in sorted((ROOT / "stacks").glob("*/stack.yaml"))
                   for m in re.findall(r"\{from: ([^,}]+),", stack.read_text(encoding="utf-8"))]
        self.assertIn("scripts/ci/ci_scope.py", sources, "products need their copy of the lists (rule 3)")
        for source in sources:
            with self.subTest(source=source):
                self.assertEqual(core([source]), ("run", "run"), f"{source} feeds products; Template smoke must run")


# Core's .github/workflows/review.yml is a managed copy of this file (managed-copies:, ADR-0098, spec 554);
# factory sync --check keeps the two equal, so the managed source stands for both.
REVIEWS = (ROOT / "stacks/common/managed/review.yml",)
WORKFLOWS = {
    "core ci": (ROOT / ".github/workflows/ci.yml", {"init-smoke": "init", "template-smoke": "template",
                                                               "template-smoke-api": "template"}),
    "product react": (ROOT / "stacks/react/managed/ci.yml", {"web": "web"}),
    "product fastapi": (ROOT / "stacks/fastapi/managed/fastapi.yml", {"lint": "api", "types": "api", "test": "api", "db": "api", "image": "api"}),
}


def job_block(text: str, job: str) -> str:
    match = re.search(rf"^  {re.escape(job)}:\n(.*?)(?=^  [a-z-]+:\n|\Z)", text, re.M | re.S)
    assert match, job
    return match.group(1)


class Workflows(unittest.TestCase):
    def test_no_path_filter_under_on(self) -> None:
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            with self.subTest(workflow=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?m)^\s+paths(-ignore)?:")
        for path in (ROOT / "stacks").glob("*/managed/*.yml"):
            with self.subTest(workflow=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?m)^\s+paths(-ignore)?:")

    def test_every_step_of_a_skippable_job_follows_the_scope(self) -> None:
        for name, (path, jobs) in WORKFLOWS.items():
            text = path.read_text(encoding="utf-8")
            self.assertIn("python3 \"$script\" \"$@\" | tee -a \"$GITHUB_OUTPUT\"", text, name)
            for job, key in jobs.items():
                block = job_block(text, job)
                with self.subTest(workflow=name, job=job):
                    self.assertIn("    needs: scope\n", block)
                    self.assertIn(f"if: needs.scope.outputs.{key} == 'skip'", block)
                    self.assertIn("::notice title=", block)
                    steps = re.split(r"(?m)^      - ", block.split("    steps:\n", 1)[1])[1:]
                    for step in steps:
                        conditions = re.findall(r"(?m)^        if: (.*)$", step)
                        self.assertEqual(len(conditions), 1, f"step without one condition: {step.splitlines()[0]}")
                        self.assertTrue(f"needs.scope.outputs.{key}" in conditions[0] or "failure()" in conditions[0],
                                        f"{step.splitlines()[0]}: {conditions[0]}")
                    if "container:" in block:
                        self.assertRegex(block, rf"image: \$\{{\{{ needs\.scope\.outputs\.{key} != 'skip' && 'mcr\.")

    def test_the_nightly_full_run_and_review_rule_6(self) -> None:
        for path in (ROOT / ".github/workflows/ci.yml", ROOT / "stacks/react/managed/ci.yml"):
            with self.subTest(workflow=path.relative_to(ROOT).as_posix()):
                self.assertRegex(path.read_text(encoding="utf-8"), r"(?m)^  schedule:\n    - cron: ")
        for path in REVIEWS:
            review = path.read_text(encoding="utf-8")
            with self.subTest(workflow=path.relative_to(ROOT).as_posix()):
                self.assertIn("review --action \"$ACTION\"", review)
                self.assertIn("if: steps.scope.outputs.skip != 'true'", review)
                self.assertIn("needs.review-record.outputs.skip != 'true'", review)
                self.assertIn("checks: read", review)


def scope_step(workflow: Path) -> str:
    """The `run: |` script of the step with `id: scope`, dedented."""
    lines = workflow.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "id: scope")
    run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    indent = len(lines[run + 1]) - len(lines[run + 1].lstrip())
    body = []
    for line in lines[run + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) < indent:
            break
        body.append(line[indent:])
    return "\n".join(body) + "\n"


class BaseCopyDecides(unittest.TestCase):
    """A pull request cannot widen its own skip: the scope steps run the base's ci_scope.py."""

    WIDENED = "print('init=skip'); print('template=skip'); print('web=skip'); print('skip=true'); print('fingerprint=x')\n"

    def repo(self, tmp: Path) -> None:
        def git(*args: str) -> None:
            subprocess.run(["git", "-C", str(tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                           check=True, capture_output=True)
        (tmp / "scripts/ci").mkdir(parents=True)
        (tmp / "scripts/ci/ci_scope.py").write_text((ROOT / "scripts/ci/ci_scope.py").read_text(encoding="utf-8"))
        git("init", "--quiet", "-b", "develop")
        git("add", "-A")
        git("commit", "--quiet", "-m", "base")
        git("update-ref", "refs/remotes/origin/develop", "HEAD")
        git("switch", "--quiet", "-c", "feat/1-x")
        (tmp / "scripts/ci/ci_scope.py").write_text(self.WIDENED)
        (tmp / "web").mkdir()
        (tmp / "web/app.ts").write_text("x\n")
        git("add", "-A")
        git("commit", "--quiet", "-m", "widen")

    def run_step(self, workflow: Path, env: dict[str, str]) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo, temp, bin_dir = tmp_path / "repo", tmp_path / "runner", tmp_path / "bin"
            for directory in (repo, temp, bin_dir):
                directory.mkdir()
            self.repo(repo)
            (bin_dir / "gh").write_text("#!/bin/sh\nexit 1\n")  # no GitHub: rule 6 must check again
            (bin_dir / "gh").chmod(0o755)
            (bin_dir / "python3").symlink_to(sys.executable)
            output = tmp_path / "output"
            done = subprocess.run(["bash", "-e", "-c", scope_step(workflow)], cwd=repo, capture_output=True, text=True,
                                  env={"PATH": f"{bin_dir}:/usr/bin:/bin", "RUNNER_TEMP": str(temp), "GITHUB_OUTPUT": str(output),
                                       "GITHUB_REPOSITORY": "o/r", "HEAD_SHA": "abc", "PR_BODY": "", **env})
            self.assertEqual(done.returncode, 0, done.stderr)
            return output.read_text(encoding="utf-8")

    def test_core_and_product_scope_run_the_merge_base_copy(self) -> None:
        env = {"EVENT": PR, "BASE_REF": "develop", "GITHUB_REF": "refs/pull/1/merge"}
        core_out = self.run_step(ROOT / ".github/workflows/ci.yml", env)
        self.assertIn("init=run\ntemplate=run\n", core_out)
        self.assertIn("web=run\n", self.run_step(ROOT / "stacks/react/managed/ci.yml", env))

    def test_review_scope_runs_the_base_branch_copy(self) -> None:
        for path in REVIEWS:
            with self.subTest(workflow=path.relative_to(ROOT).as_posix()):
                out = self.run_step(path, {"ACTION": "edited", "BASE_REF": "develop"})
                self.assertIn("skip=false\n", out)


class ReviewRule(unittest.TestCase):
    BODY = "Summary\n\nReview: round 2 at abc1234, verdict pass\n"

    def api(self, runs: list[dict], notes: dict[int, list[dict]]):
        def call(path: str):
            if "/commits/" in path:
                return {"check_runs": runs}
            return notes[int(path.split("/check-runs/")[1].split("/")[0])]
        return call

    def run_(self, conclusion: str = "success", completed: str = "2026-12-06T10:00:00Z", rid: int = 7) -> dict:
        return {"id": rid, "name": "Review record", "status": "completed", "conclusion": conclusion, "completed_at": completed}

    def note(self, body: str) -> list[dict]:
        return [{"title": "Review fingerprint", "message": scope.fingerprint(body)}]

    def test_fingerprint_reads_only_the_review_lines(self) -> None:
        self.assertEqual(scope.fingerprint(self.BODY), scope.fingerprint("Other words\r\nReview: round 2 at abc1234, verdict pass\n"))
        for changed in ("Review: round 3 at abc1234, verdict pass", "Review: round 2 at abc1234, verdict pass\nScope: narrow",
                        "Review: round 2 at abc1234, verdict pass\nEscalated: yes", "Review: round 2 at abc1234, verdict pass\n| R1 | P1 |"):
            with self.subTest(changed=changed):
                self.assertNotEqual(scope.fingerprint(self.BODY), scope.fingerprint(changed))

    def test_skips_only_an_edit_after_a_passed_run_with_the_same_lines(self) -> None:
        same = self.api([self.run_()], {7: self.note(self.BODY)})
        self.assertEqual(scope.decide_review("edited", "Edited text\n" + self.BODY, "o/r", "sha", same)["skip"], "true")
        for action in ("opened", "synchronize", "reopened"):
            with self.subTest(action=action):
                self.assertEqual(scope.decide_review(action, self.BODY, "o/r", "sha", same)["skip"], "false")

    def test_checks_again_when_unsure(self) -> None:
        other = "Review: round 1 at abc1234, verdict pass\n"
        cases = {
            "no runs": self.api([], {}),
            "only cancelled or skipped": self.api([self.run_("cancelled"), self.run_("skipped", rid=8)], {7: self.note(self.BODY), 8: self.note(self.BODY)}),
            "in progress only": self.api([{"id": 9, "name": "Review record", "status": "in_progress", "conclusion": None}], {}),
            "last failed": self.api([self.run_("success", "2026-12-06T09:00:00Z", 7), self.run_("failure", "2026-12-06T10:00:00Z", 8)],
                                    {7: self.note(self.BODY), 8: self.note(self.BODY)}),
            "other lines": self.api([self.run_()], {7: self.note(other)}),
            "no notice": self.api([self.run_()], {7: []}),
        }
        for name, api in cases.items():
            with self.subTest(case=name):
                self.assertEqual(scope.decide_review("edited", self.BODY, "o/r", "sha", api)["skip"], "false")

    def test_an_api_error_checks_again(self) -> None:
        def broken(path: str):
            raise subprocess.CalledProcessError(1, ["gh", "api", path])

        def missing(path: str):
            raise FileNotFoundError("gh")
        for api in (broken, missing):
            with self.subTest(api=api.__name__):
                self.assertEqual(scope.decide_review("edited", self.BODY, "o/r", "sha", api)["skip"], "false")


class Cli(unittest.TestCase):
    def test_pull_request_paths_from_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args: str) -> None:
                subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                               check=True, capture_output=True)
            def run(*args: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run([sys.executable, str(ROOT / "scripts/ci/ci_scope.py"), *args], cwd=tmp,
                                      capture_output=True, text=True)
            git("init", "--quiet", "-b", "develop")
            (Path(tmp) / "README.md").write_text("x\n")
            git("add", "-A")
            git("commit", "--quiet", "-m", "init")
            git("switch", "--quiet", "-c", "docs/1-x")
            (Path(tmp) / "docs").mkdir()
            (Path(tmp) / "docs" / "a.md").write_text("a\n")
            git("add", "-A")
            git("commit", "--quiet", "-m", "docs")
            done = run("paths", "--profile", "core", "--event", PR, "--target", "develop", "--base", "develop")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("init=skip\ntemplate=skip\n", done.stdout)
            done = run("paths", "--profile", "product", "--event", PR, "--target", "develop", "--base", "develop")
            self.assertIn("web=skip\n", done.stdout)
            self.assertEqual(run("paths", "--profile", "core", "--event", PR).returncode, 2)
            self.assertEqual(run("paths", "--profile", "core", "--event", PR, "--base", "nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
