"""Tests of scripts/ci/check_base_is_current.py (CI `Base is current`, GR-GIT-005, core ADR-0066)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
import check_base_is_current as cbc  # noqa: E402

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


class BaseIsCurrentTest(unittest.TestCase):
    """main after a release (its merge commit), develop ahead, a hotfix on main and a work branch."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.old)
        patcher = mock.patch.dict(os.environ, ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", "a", "seed")
        self.git("switch", "-q", "-c", "develop")
        self.commit("b.txt", "b", "first")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "--no-edit", "develop")
        self.released = self.sha("main")
        self.git("switch", "-q", "develop")
        self.commit("c.txt", "c", "second")
        self.git("switch", "-q", "-c", "fix/1-x", "develop~1")
        self.git("switch", "-q", "-c", "hotfixed", "main")
        self.commit("a.txt", "fix", "hotfix")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name: str, text: str, message: str) -> None:
        Path(name).write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message)

    def sha(self, ref: str) -> str:
        return self.git("rev-parse", ref)

    def run_check(self, base_ref: str, head_ref: str, base: str, head: str) -> tuple[int, str]:
        out = StringIO()
        with redirect_stdout(out):
            code = cbc.main(["--base-ref", base_ref, "--head-ref", head_ref, "--base", base, "--head", head, "--pr", "7"])
        return code, out.getvalue()

    def test_head_contains_base(self) -> None:
        code, out = self.run_check("develop", "fix/1-x", self.sha("fix/1-x"), self.sha("develop"))
        self.assertEqual(code, 0, out)

    def test_work_branch_behind_fails(self) -> None:
        code, out = self.run_check("develop", "fix/1-x", self.sha("develop"), self.sha("fix/1-x"))
        self.assertEqual(code, 1)
        self.assertIn("scripts/merge-pr.sh 7", out)

    def test_release_with_main_ahead_by_its_merge_commit_passes(self) -> None:
        code, out = self.run_check("main", "develop", self.released, self.sha("develop"))
        self.assertEqual(code, 0, out)
        self.assertIn("ADR-0066", out)

    def test_release_with_content_main_lacks_on_develop_fails(self) -> None:
        code, out = self.run_check("main", "develop", self.sha("hotfixed"), self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("never 'Update branch'", out)

    def test_exception_is_only_for_develop_into_main(self) -> None:
        code, out = self.run_check("main", "feat/2-y", self.released, self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("behind main", out)

    def test_git_error_is_exit_2(self) -> None:
        code, _ = self.run_check("main", "develop", "0" * 40, self.sha("develop"))
        self.assertEqual(code, 2)



class ReleaseBranchTest(unittest.TestCase):
    """#635: main holds a hotfix whose twin develop changed again, so merging main into develop conflicts although
    develop holds all of main; the release goes through a release branch (develop plus a merge of main)."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.old)
        patcher = mock.patch.dict(os.environ, ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", "a", "chore: #1 seed", "2026-01-01T00:00:00Z")
        self.git("switch", "-q", "-c", "develop")
        self.commit("b.txt", "b", "feat: #2 first (#3)", "2026-01-02T00:00:00Z")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "chore(release): #4 v1.0.0 (#5)", "develop")
        self.release = self.sha("main")
        self.git("switch", "-q", "develop")
        # ADR-0065: the hotfix's pull request into develop first (the twin), then the hotfix into main
        self.commit("fix.txt", "fixed\n", "fix: #6 stop the crash (#7)", "2026-01-03T00:00:00Z")
        self.git("switch", "-q", "main")
        self.commit("fix.txt", "fixed\n", "fix: #6 stop the crash (#8)", "2026-01-04T00:00:00Z")
        self.git("switch", "-q", "develop")
        self.commit("fix.txt", "fixed\nand checked\n", "feat: #9 check the fix (#10)", "2026-01-05T00:00:00Z")

    def git(self, *args: str, env: dict[str, str] | None = None) -> str:
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True,
                              env={**os.environ, **(env or {})}).stdout.strip()

    def commit(self, name: str, text: str, message: str, date: str) -> None:
        Path(name).write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message, env={"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})

    def sha(self, ref: str) -> str:
        return self.git("rev-parse", ref)

    def branch(self, develop: str = "develop", main: str = "main", tree: str | None = None) -> str:
        """The release branch as release.py release-branch writes it: develop's tree, parents develop and main."""
        return self.git("commit-tree", f"{tree or develop}^{{tree}}", "-p", develop, "-p", main, "-m",
                        "chore: #11 merge main into the release v1.1.0")

    def run_check(self, head_ref: str, head: str, base: str | None = None,
                  develop: str | None = "develop") -> tuple[int, str]:
        out = StringIO()
        args = ["--base-ref", "main", "--head-ref", head_ref, "--base", base or self.sha("main"), "--head", head,
                "--pr", "12"]
        if develop is not None:
            args += ["--develop", develop]
        with redirect_stdout(out):
            code = cbc.main(args)
        return code, out.getvalue()

    def test_the_proof_holds_with_equal_patches(self) -> None:
        proof = cbc.provenance(self.sha("develop"), self.sha("main"))
        self.assertTrue(proof.ok, proof.reason)
        self.assertEqual(len(proof.lines), 1)
        self.assertIn("'fix: #6 stop the crash (#8)' ↔ develop", proof.lines[0])
        self.assertIn("the same patch", proof.lines[0])

    def test_release_from_develop_is_refused_and_names_the_release_branch(self) -> None:
        code, out = self.run_check("develop", self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("scripts/release.py release-branch --issue <R> --version <X.Y.Z>", out)
        self.assertIn("never 'Update branch'", out)

    def test_the_release_branch_passes(self) -> None:
        code, out = self.run_check("chore/11-release-v1.1.0", self.branch())
        self.assertEqual(code, 0, out)
        self.assertIn("main adds nothing develop lacks", out)

    def test_the_release_branch_needs_develop_tree(self) -> None:
        other = self.branch(tree="main")
        code, out = self.run_check("chore/11-release-v1.1.0", other)
        self.assertEqual(code, 1)
        self.assertIn("is not the tree of develop", out)

    def test_a_stale_release_branch_is_refused(self) -> None:
        head = self.branch()
        self.commit("c.txt", "c", "feat: #13 later (#14)", "2026-01-06T00:00:00Z")
        code, out = self.run_check("chore/11-release-v1.1.0", head)
        self.assertEqual(code, 1)
        self.assertIn("develop moved", out)
        self.git("switch", "-q", "main")
        self.commit("d.txt", "d", "fix: #15 another crash (#16)", "2026-01-07T00:00:00Z")
        code, out = self.run_check("chore/11-release-v1.1.0", head)
        self.assertEqual(code, 1)
        self.assertIn("main moved", out)

    def test_without_twin_there_is_no_proof(self) -> None:
        self.git("switch", "-q", "main")
        self.commit("e.txt", "main only", "fix: #17 a crash develop never saw (#18)", "2026-01-08T00:00:00Z")
        self.git("switch", "-q", "develop")
        self.commit("e.txt", "develop's own", "feat: #19 another e (#20)", "2026-01-09T00:00:00Z")
        proof = cbc.provenance(self.sha("develop"), self.sha("main"))
        self.assertFalse(proof.ok)
        self.assertIn("has no twin 'fix: #17 …' on develop", proof.reason)
        code, out = self.run_check("develop", self.sha("develop"))
        self.assertEqual(code, 1)
        self.assertIn("Bring them to develop through a pull request", out)
        code, out = self.run_check("chore/11-release-v1.1.0", self.branch())
        self.assertEqual(code, 1)
        self.assertIn("may hold changes develop lacks", out)

    def test_a_twin_committed_after_the_hotfix_is_no_twin(self) -> None:
        self.git("switch", "-q", "main")
        self.commit("g.txt", "g", "fix: #21 late (#22)", "2026-01-10T00:00:00Z")
        self.git("switch", "-q", "develop")
        self.commit("g.txt", "g", "fix: #21 late (#23)", "2026-01-11T00:00:00Z")
        self.assertFalse(cbc.provenance(self.sha("develop"), self.sha("main")).ok)

    def test_a_commit_on_main_that_is_not_a_hotfix_is_no_proof(self) -> None:
        self.git("switch", "-q", "main")
        self.commit("h.txt", "h", "docs: #24 a note on main", "2026-01-12T00:00:00Z")
        proof = cbc.provenance(self.sha("develop"), self.sha("main"))
        self.assertFalse(proof.ok)
        self.assertIn("not the squash of a hotfix pull request", proof.reason)

    def test_main_without_a_merge_commit_is_no_proof(self) -> None:
        self.git("switch", "-q", "-c", "linear", "develop")
        self.assertFalse(cbc.provenance(self.sha("develop"), self.sha("linear~1")).ok)

    def test_breaking_twins_and_differing_patches_hold(self) -> None:
        self.commit("k.txt", "k\n", "fix!: #25 drop the flag (#26)", "2026-01-13T00:00:00Z")
        self.git("switch", "-q", "main")
        self.commit("k.txt", "k\nresolved on main\n", "fix!: #25 drop the flag (#27)", "2026-01-14T00:00:00Z")
        self.git("switch", "-q", "develop")
        proof = cbc.provenance(self.sha("develop"), self.sha("main"))
        self.assertTrue(proof.ok, proof.reason)
        self.assertIn("patches differ", proof.lines[1])

    def test_ci_finds_develop_itself(self) -> None:
        self.git("update-ref", "refs/remotes/origin/develop", self.sha("develop"))
        code, out = self.run_check("chore/11-release-v1.1.0", self.branch(), develop=None)
        self.assertEqual(code, 0, out)
        code, _ = self.run_check("chore/11-release-v1.1.0", self.branch(tree="main"), develop=None)
        self.assertEqual(code, 1)

    def test_unresolvable_develop_is_exit_2(self) -> None:
        code, _ = self.run_check("chore/11-release-v1.1.0", self.branch(), develop="origin/nowhere")
        self.assertEqual(code, 2)

    def test_after_the_branch_release_the_next_release_is_the_usual_case(self) -> None:
        head = self.branch()
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "chore(release): #11 v1.1.0 (#12)", head)
        self.git("switch", "-q", "develop")
        self.commit("m.txt", "m", "feat: #28 next (#29)", "2026-01-15T00:00:00Z")
        code, out = self.run_check("develop", self.sha("develop"))
        self.assertEqual(code, 0, out)
        self.assertIn("ADR-0066", out)

    def test_other_heads_into_main_are_unchanged(self) -> None:
        code, out = self.run_check("chore/11-release-x", self.branch())
        self.assertEqual(code, 0, out)  # contains main: an ordinary head, not a release branch
        self.assertIn("Head contains main", out)


if __name__ == "__main__":
    unittest.main()
