"""Review summary comment (spec 091 US4, ADR-0041).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_check_review_record import TABLE, Repo, round_text, row  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "ci" / "review_summary.py"

GH_STUB = """#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
state = Path(__file__).with_name("comments.json")
log = Path(__file__).with_name("calls.log")
comments = json.loads(state.read_text())
args = sys.argv[1:]
with log.open("a") as f:
    f.write(json.dumps(args) + "\\n")
if "--paginate" in args:
    expr = args[args.index("--jq") + 1]
    login = re.search(r'\.user\.login == "([^"]+)"', expr)
    for c in comments:
        if c["body"].startswith("<!-- af-review -->") and (login is None or c["user"] == login.group(1)):
            print(c["id"])
    sys.exit(0)
method = args[args.index("--method") + 1]
body = json.loads(sys.stdin.read())["body"]
if method == "PATCH":
    cid = int(args[args.index("--method") + 2].rsplit("/", 1)[1])
    next(c for c in comments if c["id"] == cid)["body"] = body
else:
    comments.append({"id": 100 + len(comments), "user": "github-actions[bot]", "body": body})
state.write_text(json.dumps(comments))
"""


class ReviewSummary(Repo):
    def summary(self, gate: str = "success", body: str | None = None, *extra: str) -> str:
        env = {k: v for k, v in os.environ.items() if k != "PR_BODY"}
        if body is not None:
            env["PR_BODY"] = body
        result = subprocess.run([sys.executable, str(SCRIPT), "--base", "develop", "--gate", gate, "--repo", "o/r",
                                 *extra],
                                cwd=self.root, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def full(self) -> str:
        self.write("specs/002-x/spec.md", "spec\n")
        self.write("scripts/x.py", "print(1)\n")
        sha1 = self.commit("feat: #2 x")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.write("specs/002-x/review.md", "# Review record: 002-x\n\n"
                   + round_text(1, sha1, TABLE + row("R1-1", "P1", f"fixed in {sha2}"))
                   + round_text(2, sha2, TABLE + row("R2-1", "P2", "deferred: #12") + row("R2-2", "P3", "open")))
        self.commit("chore: #2 record review round 2")
        return sha2

    def test_full_path_comment(self) -> None:
        sha2 = self.full()
        text = self.summary()
        self.assertTrue(text.startswith("<!-- af-review -->\n### AI review (advisory)\n"))
        self.assertIn("CI `Review record`: **gate passed**", text)
        self.assertIn(f"round 2 at `{sha2}` · verdict **pass with remarks**", text)
        self.assertIn("| spec | subagent | claude-opus-5-5 | pass with remarks | P2 1, P3 1 |", text)
        self.assertIn("| standards | subagent | claude-opus-5-5 | pass | no findings |", text)
        self.assertIn("deferred: #12", text)
        self.assertIn("- Round 1 at", text)
        self.assertIn("https://github.com/o/r/blob/", text)

    def test_deterministic_and_never_approved(self) -> None:
        self.full()
        first, second = self.summary(), self.summary()
        self.assertEqual(first, second)
        self.assertNotIn("approved", first.lower())
        self.assertIn("**gate failed**", self.summary(gate="failure"))

    def test_earlier_overrides_and_a_malformed_row(self) -> None:
        self.write("specs/002-x/spec.md", "spec\n")
        self.write("scripts/x.py", "print(1)\n")
        sha1 = self.commit("feat: #2 x")
        self.write("scripts/x.py", "print(2)\n")
        sha2 = self.commit("fix: #2 x")
        self.write("specs/002-x/review.md", "# Review record: 002-x\n\n"
                   + round_text(1, sha1, TABLE + row("R1-1", "P1", "overridden: świadomie") + row("R1-2", "P2", "deferred: #12"))
                   + round_text(2, sha2, TABLE + "| R2-1 | P9 | standards | x | – | broken | open |\n" + row("R2-2", "P3", "open"),
                                verdict="pass with remarks", axes="standards, spec"))
        self.commit("chore: #2 record review round 2")
        text = self.summary()
        self.assertIn("#### Overridden, deferred or moved to a bug in earlier rounds", text)
        self.assertNotIn("Moved to bugs", text)
        self.assertIn("overridden: świadomie", text)
        self.assertIn("deferred: #12", text)
        self.assertIn("| spec | subagent | claude-opus-5-5 | pass with remarks | P3 1 |", text)
        self.assertIn("| standards | subagent | claude-opus-5-5 | pass | no findings |", text)

    def test_narrow_scope_and_bugs(self) -> None:
        shas = []
        self.write("specs/002-x/spec.md", "spec\n")
        for n in range(1, 5):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        text = (round_text(1, shas[0], TABLE + row("R1-1", "P1", "bug: #31: naprawimy osobno"))
                + round_text(2, shas[1]) + round_text(3, shas[2])
                + round_text(4, shas[3], TABLE + row("R4-1", "P2", "deferred: #12"),
                             extra="Escalated: zgoda na rundy 4–5\n\nScope: narrow\n\n"))
        self.write("specs/002-x/review.md", "# Review record: 002-x\n\n" + text)
        self.commit("chore: #2 record review round 4")
        out = self.summary()
        self.assertIn(f"round 4 at `{shas[3]}` · scope **narrow** · verdict **pass with remarks**", out)
        self.assertIn("#### Overridden, deferred or moved to a bug in earlier rounds", out)
        self.assertIn("bug: #31: naprawimy osobno", out)
        self.assertIn("Moved to bugs: #31 (R1-1)", out)

    def test_technical_round_shows_its_kind(self) -> None:
        shas = []
        self.write("specs/002-x/spec.md", "spec\n")
        for n in range(1, 3):
            self.write("scripts/x.py", f"print({n})\n")
            shas.append(self.commit(f"fix: #2 round {n}"))
        text = round_text(1, shas[0]) + round_text(2, shas[1], extra="Kind: technical – ci: the lint fix\n\nScope: narrow\n\n")
        self.write("specs/002-x/review.md", "# Review record: 002-x\n\n" + text)
        self.commit("chore: #2 record review round 2")
        out = self.summary()
        self.assertIn(f"round 2 at `{shas[1]}` · technical (ci) · scope **narrow** · verdict **pass**", out)
        self.assertIn(f"- Round 1 at `{shas[0]}`: pass", out)

    def test_post_creates_then_edits_its_own_comment(self) -> None:
        self.full()
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        bin_dir = Path(holder.name)
        (bin_dir / "gh").write_text(GH_STUB)
        (bin_dir / "gh").chmod(0o755)
        foreign = {"id": 1, "user": "mallory", "body": "<!-- af-review -->\nfake"}
        (bin_dir / "comments.json").write_text(json.dumps([foreign]))
        env = {**{k: v for k, v in os.environ.items() if k != "PR_BODY"}, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
        command = [sys.executable, str(SCRIPT), "--base", "develop", "--gate", "success", "--repo", "o/r", "--post", "--pr", "5"]
        for _ in range(2):
            result = subprocess.run(command, cwd=self.root, capture_output=True, text=True, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
        comments = json.loads((bin_dir / "comments.json").read_text())
        self.assertEqual(comments[0], foreign)
        ours = [c for c in comments if c["user"] == "github-actions[bot]"]
        self.assertEqual(len(ours), 1)
        self.assertTrue(ours[0]["body"].startswith("<!-- af-review -->\n### AI review (advisory)"))
        calls = [json.loads(line) for line in (bin_dir / "calls.log").read_text().splitlines()]
        self.assertEqual([c[c.index("--method") + 1] for c in calls if "--method" in c], ["POST", "PATCH"])

    def test_lean_path(self) -> None:
        self.write("docs/a.md", "b\n")
        sha = self.commit("docs: #2 x")
        text = self.summary(body=f"Review: round 1 at {sha}, verdict pass\n")
        self.assertIn(f"lean path, ADR-0019) · round 1 at `{sha}` · verdict **pass**", text)
        self.assertIn("has no review line yet", self.summary(body="Closes #2\n"))
        narrow = self.summary(body=f"Escalated: tak\n\nScope: narrow\n\nReview: round 4 at {sha}, verdict pass\n")
        self.assertIn(f"round 4 at `{sha}` · scope **narrow** · verdict **pass**", narrow)
        self.assertNotIn("Moved to bugs", narrow)
        blocked = self.summary(body=TABLE + row("R1-1", "P1", "bug: #31: osobno") + f"\nReview: round 1 at {sha}, verdict blocked\n")
        self.assertIn("Moved to bugs: #31 (R1-1)", blocked)
        self.assertNotIn("approved", text.lower())

    def test_exempt_sync_pull_request(self) -> None:
        """ADR-0064: an exempt sync pull request has no review round; another sync/ head is rendered as usual."""
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0", "develop")
        self.write(".factory/manifest.json", json.dumps({"schema": 1, "core": {"tag": "v0.2.0", "commit": "0" * 40},
                                                         "files": {"scripts/ci/check_commits.py": "a" * 64}}) + "\n")
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {
            "repository": "o/ai-factory-core", "tag": "v0.2.0", "commit": "0" * 40}}) + "\n")
        self.write("scripts/ci/check_commits.py", "v2\n")
        self.commit("chore: #57 sync ai-factory-core v0.2.0")
        text = self.summary("success", None, "--head-branch", "sync/57-core-v0.2.0")
        self.assertEqual(text, "<!-- af-review -->\n### AI review (advisory)\n\n"
                               "Sync pull request from core: review not required (ADR-0064).\n\n"
                               "_The AI review is advisory (ADR-0010, ADR-0041): it judges what CI cannot check; "
                               "the maintainer decides the merge._\n")
        other = self.summary("success", None, "--head-branch", "sync/57-x")
        self.assertIn("no review line yet", other)

    def test_sync_pull_request_without_a_helper_is_rendered_as_usual(self) -> None:
        """R2-5: copies without the merge base's helper exempt nothing."""
        self.git("switch", "-q", "-c", "sync/57-core-v0.2.0", "develop")
        self.write(".factory/manifest.json", json.dumps({"schema": 1, "core": {"tag": "v0.2.0", "commit": "0" * 40},
                                                         "files": {"scripts/ci/check_commits.py": "a" * 64}}) + "\n")
        self.write(".factory/factory.lock", json.dumps({"schema": 1, "core": {
            "repository": "o/ai-factory-core", "tag": "v0.2.0", "commit": "0" * 40}}) + "\n")
        self.write("scripts/ci/check_commits.py", "v2\n")
        self.commit("chore: #57 sync ai-factory-core v0.2.0")
        with tempfile.TemporaryDirectory() as temp:
            for name in ("review_summary.py", "check_review_record.py", "process_rules.py"):  # as product CI copies them
                (Path(temp) / name).write_text((SCRIPT.parent / name).read_text(encoding="utf-8"), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k != "PR_BODY"}
            result = subprocess.run([sys.executable, str(Path(temp) / "review_summary.py"), "--base", "develop",
                                     "--gate", "failure", "--repo", "o/r", "--head-branch", "sync/57-core-v0.2.0"],
                                    cwd=self.root, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Sync pull request from core", result.stdout)
        self.assertIn("no review line yet", result.stdout)

    def test_release_pull_request_into_main(self) -> None:
        """Bug #217 (FR-30): a pull request into main has no review round of its own."""
        self.full()
        self.write("specs/003-y/spec.md", "spec\n")
        self.write("specs/003-y/review.md", "# Review record: 003-y\n")
        self.commit("feat: #3 y")
        text = self.summary("success", None, "--target-branch", "main")
        self.assertEqual(text, "<!-- af-review -->\n### AI review (advisory)\n\n"
                               "Release pull request into main: no review round; each change was reviewed in its own "
                               "pull request into develop.\n\n"
                               "_The AI review is advisory (ADR-0010, ADR-0041): it judges what CI cannot check; "
                               "the maintainer decides the merge._\n")
        develop = self.summary("success", None, "--target-branch", "develop")
        self.assertIn("CI `Review record`: **gate passed**", develop)
        self.assertIn("specs/002-x/review.md", develop)
        self.assertIn("specs/003-y/review.md", develop)
        self.assertEqual(develop, self.summary("success"))

    RELEASE_TEXT = ("<!-- af-review -->\n### AI review (advisory)\n\n"
                    "Release pull request into main: no review round; each change was reviewed in its own "
                    "pull request into develop.\n\n"
                    "_The AI review is advisory (ADR-0010, ADR-0041): it judges what CI cannot check; "
                    "the maintainer decides the merge._\n")

    def test_hotfix_pull_request_into_main(self) -> None:
        """spec 203 US5, #231 R2-2, ADR-0065: a hotfix into main says hotfix, with no gate line."""
        self.full()
        text = self.summary("failure", None, "--target-branch", "main", "--head-branch", "hotfix/9-crash")
        self.assertEqual(text, "<!-- af-review -->\n### AI review (advisory)\n\n"
                               "Hotfix pull request into main: no review round; the change was reviewed in its pull "
                               "request into develop.\n\n"
                               "_The AI review is advisory (ADR-0010, ADR-0041): it judges what CI cannot check; "
                               "the maintainer decides the merge._\n")
        self.assertNotIn("gate", text)

    def test_release_from_develop_keeps_its_text(self) -> None:
        self.full()
        self.assertEqual(self.summary("success", None, "--target-branch", "main", "--head-branch", "develop"),
                         self.RELEASE_TEXT)


if __name__ == "__main__":
    unittest.main()
