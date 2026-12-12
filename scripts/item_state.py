#!/usr/bin/env python3
"""The one state rule of a roadmap item and an issue (core ADR-0117, spec 622).

The tracker bot (`scripts/tracker_sync.py`, Jira's states) and the dashboard collector
(`scripts/factory_dashboard.py`, Plan's columns) both decide an item's state here, so Jira and Plan
cannot drift. The rule, in order (ADR-0081, ADR-0094, ADR-0109, FR-65):

1. the row's Done rules: a `dropped` row is Won't Do; a Task or Epic row `done` is done (with code,
   by its merged pull request, or without);
2. a closed issue is done, with the resolution of its `state_reason`;
3. an open issue with an open pull request (a draft too) is in review; with a work branch or a
   claim (an assignee; never on an intake issue) it is in progress;
4. otherwise the default applies: the row's state, To Do for a Bug. A `done` row whose issue is
   still open is in progress.

An Epic is done when every item of it is done (`epic_rollup`).

The result is a neutral `Phase`; the bot maps it to Jira's state names, the collector to board words
(`board`). Standard library only: the bot runs without the repository's other scripts.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Iterable

# Mirrors of core's checks, kept equal by scripts/tests/test_tracker_sync_projection.py: the item
# IDs and the closing keywords of scripts/ci/check_roadmap.py, the branch types of
# scripts/ci/process_rules.py (GR-GIT-003).
ITEM_ID = re.compile(r"E[1-9]\d*|US-\d{2,}|T-\d{2,}")
CLOSING = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#([1-9]\d*)\b", re.IGNORECASE)
BRANCH_TYPES = ("feat", "fix", "chore", "docs", "refactor", "spike", "hotfix", "sync")
WORK_BRANCH = re.compile(rf"^(?:{'|'.join(BRANCH_TYPES)})/([1-9]\d*)-")
INTAKE = "intake"  # the label of an intake issue, whose assignee is the intake claim (ADR-0080)

DONE = "done"
READY_FOR_DEPLOYMENT = "ready-for-deployment"
IN_REVIEW = "in-review"
IN_PROGRESS = "in-progress"
RESOLUTION = {"completed": "Done", "not_planned": "Won't Do", "duplicate": "Duplicate"}  # GitHub state_reason (ADR-0081)
DROPPED = ("Won't Do", "Duplicate")  # the resolutions a board shows as dropped


@dataclass(frozen=True)
class Phase:
    """The rule's result: `name` is done, ready-for-deployment, in-review, in-progress or None (the
    default applies); a done phase has its `resolution` and the `reason`, a Done with code its `version`."""
    name: str | None = None
    resolution: str | None = None
    reason: str | None = None
    version: str | None = None


DEFAULT = Phase()


def label_names(issue: dict) -> set[str]:
    return {str(label.get("name") if isinstance(label, dict) else label) for label in issue.get("labels") or []}


def assignees(issue: dict) -> tuple[str, ...] | None:
    """The assignee logins of an issue in the order GitHub returns them (spec 624 FR-005); None for an intake issue,
    whose assignee is the intake claim (ADR-0080)."""
    if INTAKE in label_names(issue):
        return None
    return tuple(str(a["login"]) for a in issue.get("assignees") or [] if isinstance(a, dict) and a.get("login"))


def claimed(issue: dict) -> bool:
    """An issue someone has claimed: at least one assignee (any login counts; ADR-0109, FR-65). An intake issue's
    assignee is the intake claim (ADR-0080), never a claim of work."""
    return bool(issue.get("assignees")) and INTAKE not in label_names(issue)


def linked(pull: dict) -> set[int]:
    """The issues a pull request belongs to: its head branch `<type>/<N>-…` and its closing keywords."""
    numbers = {int(n) for n in CLOSING.findall(pull.get("body") or "")}
    head = WORK_BRANCH.match(((pull.get("head") or {}).get("ref")) or "")
    if head:
        numbers.add(int(head.group(1)))
    return numbers


class Facts:
    """What the rule reads, indexed: the issues (GitHub's REST shape: `number`, `state`, `state_reason`,
    `assignees`, `labels`), the pull requests (`state`, `head.ref`, `body`, `merged_at`, `merge_commit_sha`,
    `base.ref`), the branch names, whether a release tag exists, and the history's answers for a merge commit."""

    def __init__(self, issues: Iterable[dict], pulls: Iterable[dict], branches: Iterable[str], released: bool,
                 on_main: Callable[[str], bool], first_tag: Callable[[str], str | None]):
        self.by_number = {i["number"]: i for i in issues if isinstance(i.get("number"), int) and "pull_request" not in i}
        self.pulls_of: dict[int, list[dict]] = {}
        for pull in pulls:
            for number in linked(pull):
                self.pulls_of.setdefault(number, []).append(pull)
        self.with_branch = {int(m.group(1)) for b in branches if (m := WORK_BRANCH.match(b))}
        self.released = released
        self.on_main = on_main
        self.first_tag = first_tag

    @classmethod
    def of(cls, issues: Iterable[dict], pulls: Iterable[dict], branches: Iterable[str], released: bool = False,
           on_main: Callable[[str], bool] | None = None,
           first_tag: Callable[[str], str | None] | None = None) -> "Facts":
        """Facts without a history (the dashboard): no release, so a merged pull request is plain Done."""
        return cls(issues, pulls, branches, released, on_main or (lambda _sha: False), first_tag or (lambda _sha: None))

    def issue(self, number: int) -> Phase:
        """Steps 2 and 3 for issue N, which the facts hold; DEFAULT when no rule applies."""
        issue = self.by_number[number]
        mine = self.pulls_of.get(number, [])
        if issue.get("state") != "closed":
            if any(p.get("state") == "open" for p in mine):  # a draft too
                return Phase(IN_REVIEW)
            if number in self.with_branch or claimed(issue):  # a branch or a claim wins over the row (ADR-0109)
                return Phase(IN_PROGRESS)
            return DEFAULT
        reason = issue.get("state_reason") or "completed"
        if reason in ("not_planned", "duplicate"):
            return Phase(DONE, RESOLUTION[reason], f"GitHub state_reason {reason}")
        return self.shipped(number, "GitHub state_reason completed") or Phase(DONE, "Done", "GitHub state_reason completed")

    def shipped(self, number: int, why: str) -> Phase | None:
        """Done with code (ADR-0081): by the last merged pull request of issue N into develop or main; None
        when it has none (Done without code)."""
        merged = [p for p in self.pulls_of.get(number, []) if p.get("merged_at") and p.get("merge_commit_sha")
                  and (p.get("base") or {}).get("ref") in ("develop", "main")]
        if not merged:
            return None
        if not self.released:
            return Phase(DONE, "Done", why)
        last = max(merged, key=lambda p: p["merged_at"])
        if self.on_main(last["merge_commit_sha"]):
            return Phase(DONE, "Done", why, self.first_tag(last["merge_commit_sha"]))
        return Phase(READY_FOR_DEPLOYMENT)

    def row(self, row_id: str, row_state: str, number: int | None) -> Phase:
        """Steps 1–4 for a roadmap row with its issue N (None without one); DEFAULT: the row's state applies."""
        known = number is not None and number in self.by_number
        if row_state == "dropped":
            return Phase(DONE, "Won't Do", "roadmap row dropped")
        if row_id.startswith(("T-", "E")) and row_state == "done":
            # a Task with a merged pull request waits for main, otherwise Done without code; the row stands in for
            # the closed issue (ADR-0094; the release Task's issue closes only after the tag, ADR-0076)
            code = self.shipped(number, "roadmap row done") if row_id.startswith("T-") and known else None
            return code or Phase(DONE, "Done", "roadmap row done")
        if known:
            phase = self.issue(number)
            return Phase(IN_PROGRESS) if phase.name is None and row_state == "done" else phase
        if row_state == "done":
            return Phase(DONE, "Done", "roadmap row done")
        return DEFAULT


def epic_rollup(epic: Phase, items: list[Phase], row_state: str) -> Phase:
    """Step 5: an Epic is done when every item of it is done (ADR-0081); an epic row `done` with an item ready
    for deployment is ready for deployment (ADR-0094)."""
    if epic.name != DONE and items and all(i.name == DONE for i in items):
        return Phase(DONE, "Done", "every item of the Epic done", epic.version)
    if row_state == "done" and any(i.name == READY_FOR_DEPLOYMENT for i in items):
        return Phase(READY_FOR_DEPLOYMENT)
    return epic


def board(phase: Phase, default: str) -> str:
    """The board word of a phase (data-model.md of spec 622): the roadmap row's vocabulary plus `in-review`;
    `default` (the row's state, `ready` for an issue of its own) when no rule applies."""
    if phase.name == DONE:
        return "dropped" if phase.resolution in DROPPED else "done"
    if phase.name == READY_FOR_DEPLOYMENT:
        return "done"
    return phase.name or default
