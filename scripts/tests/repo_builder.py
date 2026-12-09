"""A temporary git repository for the projection tests of tracker-sync (spec 429).

It has the branches `develop` and `main`, the profile `.factory/factory.yaml` and a roadmap
`docs/roadmap.md` on `develop`, and helpers that stand for the merge train: a squash merge of a
pull request into `develop` or `main` (one commit, its sha returned as the merge commit), a
release (`main` merges `develop`, an annotated `v*` tag), and work branches.

Standard library and the `git` command only.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

GIT = ("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
       "-c", "tag.gpgsign=false", "-c", "init.defaultBranch=main")

HEADER = "| ID | Item | FR | After | State | Issue | Notes |\n|---|---|---|---|---|---|---|\n"


def roadmap(now: list[str], done: list[str] | None = None) -> str:
    """A roadmap in the format of core's af-roadmap; `now` and `done` are table rows."""
    text = ("# Roadmap – demo\n\n## Stage\n- Current: P4\n- Stages: P0a, P0b, P3, P4, P5\n"
            "- Gate: P5 – release\n- Done when: every Now item is done\n\n## Now\n" + HEADER
            + "".join(row + "\n" for row in now) + "\n## Next\n" + HEADER + "\n## Later\n" + HEADER)
    if done is not None:
        text += "\n## Done\n" + HEADER + "".join(row + "\n" for row in done)
    return text


class Repo:
    def __init__(self, root: Path, profile: str, rows: list[str], done: list[str] | None = None) -> None:
        self.root = root
        self.git("init", "-q")
        (root / ".factory").mkdir(parents=True, exist_ok=True)
        (root / ".factory/factory.yaml").write_text(profile, encoding="utf-8")
        (root / "docs").mkdir(exist_ok=True)
        (root / "docs/roadmap.md").write_text(roadmap(rows, done), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: bootstrap")
        self.git("branch", "develop")
        self.git("checkout", "-q", "develop")
        self.counter = 0

    def git(self, *args: str) -> str:
        return subprocess.run([*GIT, *args], cwd=self.root, check=True, capture_output=True, text=True).stdout.strip()

    def set_roadmap(self, rows: list[str], done: list[str] | None = None) -> None:
        """A roadmap change on `develop` (as a merged pull request would make it)."""
        self.git("checkout", "-q", "develop")
        (self.root / "docs/roadmap.md").write_text(roadmap(rows, done), encoding="utf-8")
        self.git("commit", "-q", "-am", "docs: roadmap")

    def merge(self, base: str = "develop") -> str:
        """A squash merge into `base`: one commit; returns its sha (the pull request's merge commit)."""
        self.counter += 1
        self.git("checkout", "-q", base)
        (self.root / f"work-{self.counter}.txt").write_text(str(self.counter), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"feat: work {self.counter}")
        sha = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "develop")
        return sha

    def release(self, tag: str) -> None:
        """`main` merges `develop` and gets the annotated tag."""
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", f"chore(release): {tag}", "develop")
        self.git("tag", "-a", tag, "-m", tag)
        self.git("checkout", "-q", "develop")

    def branch(self, name: str) -> None:
        self.git("branch", name, "develop")
