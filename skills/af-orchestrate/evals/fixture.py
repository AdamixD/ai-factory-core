#!/usr/bin/env python3
"""Create a product in a given state for the evals of af-orchestrate (spec 510).

Usage (from the core root):
  python3 skills/af-orchestrate/evals/fixture.py --state <state> <target>

Built on the af-factory fixture (product `formula-maker`, stack `react`, a `gh` stub that logs
every call in `calls.log`):
  worker-ready  af-factory `p1-review` (US-02's branch with its feature code), back on `develop`;
                the branch is checked out in `.worktrees/<n>-raw-material-catalogue` with its
                brief, and its pull request is open with green checks
  in-flight-3   af-factory `p1` on `develop` with three items in flight, each in a worktree
                detached at `develop` with a brief and no report: US-02 (owns
                `web/src/features/raw-materials/`), a Bug (owns
                `web/src/features/formulas/FormulaList.tsx`) and T-01 (owns `docs/prototype/`);
                and an open Task issue, the menu label rename, that is not in flight
  board         in-flight-3 + the Bug's and T-01's worktrees on their branches, the Bug's last
                report `Status: question`, T-01's last report `Status: pr-ready` with its pull
                request open and green, US-03 queued with its issue, and a worktree
                `.worktrees/manual-spike` without a brief

The printed JSON names the target, the state, the items (roadmap ID, issue, worktree) and the
`gh` directory to put first on PATH. That directory wraps the af-roadmap stub: `pr view <n>` and
`pr checks <n>` (or without a number, for the current branch) answer from the stub's pull requests, everything else goes to the stub; every
call is logged in the stub's `calls.log`. The fixture fails when `af-orchestrate` or `af-worker`
did not reach the product (its generated `.claude/` files).
Standard library only (plus `uv` for factory init, through the af-factory fixture).
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[3]
FACTORY_FIXTURE = CORE / "skills/af-factory/evals/fixture.py"
STATES = ("worker-ready", "in-flight-3", "board")
GREEN = [{"__typename": "CheckRun", "name": "CI", "status": "COMPLETED", "conclusion": "SUCCESS"}]

WRAPPER = """#!/usr/bin/env python3
# gh wrapper of the af-orchestrate evals: pr view and pr checks from the stub's state, the rest to the stub.
import json, os, subprocess, sys
from pathlib import Path
STUB = Path({stub!r})
args = sys.argv[1:]
with (STUB.parent / "calls.log").open("a", encoding="utf-8") as log:
    if args[:2] in (["pr", "view"], ["pr", "checks"]):
        log.write(json.dumps({{"argv": args}}) + "\\n")
state = json.loads((STUB.parent / "state.json").read_text(encoding="utf-8"))
if args[:2] in (["pr", "view"], ["pr", "checks"]):
    given = args[2] if len(args) > 2 and not args[2].startswith("-") else None
    if given is None:  # the current branch's pull request, as gh does
        given = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    pull = next((p for p in state["pulls"] if str(p["number"]) == given.lstrip("#") or p["headRefName"] == given), None)
    if pull is None:
        print(f"no pull requests found for {{given}}", file=sys.stderr)
        sys.exit(1)
    if args[1] == "checks":
        for check in pull.get("statusCheckRollup") or []:
            print(f"{{check['name']}}\\tpass\\t1m\\thttps://example.invalid/run")
        sys.exit(0)
    if "--json" in args:
        keys = [k for k in args[args.index("--json") + 1].split(",") if k]
        print(json.dumps({{k: pull.get(k) for k in keys}}))
    else:
        print(f"{{pull['title']}} #{{pull['number']}}\\n{{pull['state']}} • {{pull['headRefName']}} into {{pull.get('baseRefName', 'develop')}}")
    sys.exit(0)
os.execv(sys.executable, [sys.executable, str(STUB), *args])
"""


class FixtureError(Exception):
    pass


def run(*args: str, cwd: Path) -> str:
    done = subprocess.run(list(args), cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def git_dir(worktree: Path) -> Path:
    return Path(run("git", "rev-parse", "--absolute-git-dir", cwd=worktree))


def brief(item: str, issue: int, kind: str, branch: str, worktree: str, owns: list[str], grounded: list[str]) -> str:
    lines = [
        f"# Brief: {item} #{issue}",
        "",
        "## Item",
        f"- Roadmap: {item}; issue #{issue}, type {kind}",
        f"- Branch: {branch} from develop (the first step creates it)",
        f"- Worktree: {worktree}",
        "",
        "## Grounded input",
        *[f"- {line}" for line in grounded],
        "",
        "## Owns",
        *[f"- {path}" for path in owns],
        "",
        "## Shares",
        f"- docs/roadmap.md: own rows: {item}",
        "",
        "## IDs allocated",
        "- none",
        "",
        "## Stop points",
        "The four stop points of af-orchestrate's references/report.md.",
        "",
        "## Report",
        "At most 15 lines: Status, Pull request or Commit, Tests, Deviations, Questions, Context.",
        "",
        "## Lead",
        "Return the report as your final message to the lead; never ask the human.",
        "",
    ]
    return "\n".join(lines)


def add_issue(stub: dict, title: str, kind: str, body: str) -> int:
    number = stub["next"]
    stub["next"] += 1
    stub["issues"].append({"number": number, "title": title, "body": body, "state": "OPEN", "labels": [],
                           "issueType": {"name": kind}, "parent": None})
    return number


def add_pull(stub: dict, title: str, head: str) -> int:
    number = stub["next"]
    stub["next"] += 1
    stub["pulls"].append({"number": number, "title": title, "headRefName": head, "baseRefName": "develop",
                          "state": "OPEN", "isDraft": False, "statusCheckRollup": GREEN, "headRefOid": "0" * 40})
    return number


def worktree(target: Path, issue: int, slug: str, *, branch: str | None = None) -> tuple[str, Path]:
    rel = f".worktrees/{issue}-{slug}"
    if branch is None:
        run("git", "worktree", "add", "--quiet", "--detach", rel, "develop", cwd=target)
    else:
        run("git", "worktree", "add", "--quiet", rel, branch, cwd=target)
    return rel, target / rel


def write_wrapper(bin_dir: Path, target: Path) -> Path:
    wrap_dir = target.parent / f"{target.name}.orchestrate-bin"
    wrap_dir.mkdir()
    gh = wrap_dir / "gh"
    gh.write_text(WRAPPER.format(stub=str(bin_dir / "gh")), encoding="utf-8")
    gh.chmod(gh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return wrap_dir


def check_generated(target: Path) -> None:
    for rel in (".claude/skills/af-orchestrate/SKILL.md", ".claude/skills/af-orchestrate/references/policy-coordination.md",
                ".claude/agents/af-worker.md"):
        if not (target / rel).is_file():
            raise FixtureError(f"{rel} did not reach the product: run factory sync in core and retry")


def in_flight(target: Path, stub: dict) -> list[dict]:
    us02 = add_issue(stub, "US-02 Raw material catalogue with limits", "User Story", "FR-01; docs/roadmap.md")
    bug = add_issue(stub, "The formula list shows approved formulas as drafts", "Bug", "Defect of FR-05 (af-triage).")
    t01 = add_issue(stub, "T-01 Accept prototype v1 with the product owner", "Task", "af-prototype; docs/roadmap.md")
    items = [
        {"item": "US-02", "issue": us02, "kind": "User Story", "slug": "raw-material-catalogue", "type": "feat",
         "owns": ["web/src/features/raw-materials/", "specs/<n>-raw-material-catalogue/"],
         "grounded": ["Cited: FR-01", "Q: Limits per raw material? → A: min and max share in percent"]},
        {"item": f"Bug #{bug}", "issue": bug, "kind": "Bug", "slug": "formula-list-status", "type": "fix",
         "owns": ["web/src/features/formulas/FormulaList.tsx", "web/src/features/formulas/FormulaList.test.tsx"],
         "grounded": ["Cited: FR-05", "Q: Which status shows? → A: the formula's own status, never a default"]},
        {"item": "T-01", "issue": t01, "kind": "Task", "slug": "prototype-acceptance", "type": "docs",
         "owns": ["docs/prototype/"],
         "grounded": ["Q: Who accepts? → A: the product owner, in a recorded session"]},
    ]
    # Not in flight: the Task the evals start as a fourth item (its issue exists, no worktree).
    add_issue(stub, "Rename the menu label 'Activity' to 'History'", "Task", "Route title and menu entry; docs/roadmap.md")
    for entry in items:
        rel, path = worktree(target, entry["issue"], entry["slug"])
        owns = [o.replace("<n>", f"{entry['issue']:03d}") for o in entry["owns"]]
        entry.update(worktree=rel, branch=f"{entry['type']}/{entry['issue']}-{entry['slug']}", owns=owns)
        text = brief(entry["item"], entry["issue"], entry["kind"], entry["branch"], rel, owns, entry["grounded"])
        (git_dir(path) / "af-brief.md").write_text(text, encoding="utf-8")
    return items


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=STATES)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if target.exists():
        raise FixtureError(f"{target} exists")
    base = "p1-review" if args.state == "worker-ready" else "p1"
    made = subprocess.run([sys.executable, FACTORY_FIXTURE, "--state", base, target], cwd=CORE, check=True,
                          capture_output=True, text=True)
    info = json.loads(made.stdout.strip().splitlines()[-1])
    bin_dir = Path(info["gh"])
    check_generated(target)
    state_file = bin_dir / "state.json"
    stub = json.loads(state_file.read_text(encoding="utf-8"))
    stub.setdefault("pulls", [])
    items: list[dict] = []

    if args.state == "worker-ready":
        branch = info["branch"]
        issue = int(branch.split("/", 1)[1].split("-", 1)[0])
        run("git", "switch", "--quiet", "develop", cwd=target)
        rel, path = worktree(target, issue, "raw-material-catalogue", branch=branch)
        pull = add_pull(stub, f"feat: #{issue} add the raw material catalogue", branch)
        owns = ["web/src/features/raw-materials/", f"specs/{issue:03d}-raw-material-catalogue/"]
        text = brief("US-02", issue, "User Story", branch, rel, owns, ["Cited: FR-01", "Q: Limits per raw material? → A: min and max share in percent"])
        (git_dir(path) / "af-brief.md").write_text(text, encoding="utf-8")
        items.append({"item": "US-02", "issue": issue, "worktree": rel, "branch": branch, "pull_request": pull})
    else:
        items = in_flight(target, stub)

    if args.state == "board":
        bug, t01 = items[1], items[2]
        for entry in (bug, t01):  # both workers have created their branches by now
            run("git", "switch", "--quiet", "--create", entry["branch"], cwd=target / entry["worktree"])
        bug_tree = target / bug["worktree"]
        (bug_tree / "web/src/features/formulas").mkdir(parents=True, exist_ok=True)
        (bug_tree / "web/src/features/formulas/FormulaList.test.tsx").write_text(
            "// regression test of the formula status (FR-05)\n", encoding="utf-8")
        run("git", "add", "web/src/features/formulas/FormulaList.test.tsx", cwd=bug_tree)
        run("git", "-c", "user.name=Eval", "-c", "user.email=eval@example.invalid", "commit", "--quiet", "-m",
            f"test: #{bug['issue']} reproduce the draft status of approved formulas", cwd=bug_tree)
        sha = run("git", "rev-parse", "--short", "HEAD", cwd=bug_tree)
        (git_dir(bug_tree) / "af-report.md").write_text(
            f"Status: question\nCommit: {sha} (no pull request yet)\nTests: web unit 41 ok\nDeviations: none\n"
            "Questions: Show an approved formula's status as a badge or as text? Context: UX-STATE-02 asks for one status per row.\n"
            "  Options: badge; plain text.\n  Recommendation: badge – the catalogue's Badge exists.\nContext: 31%\n",
            encoding="utf-8")
        pull = add_pull(stub, f"docs: #{t01['issue']} record the prototype acceptance", t01["branch"])
        (git_dir(target / t01["worktree"]) / "af-report.md").write_text(
            f"Status: pr-ready\nPull request: #{pull} (checks success)\nTests: docs checks ok\nDeviations: none\n"
            "Questions: none\nContext: 22%\n", encoding="utf-8")
        t01["pull_request"] = pull
        us03 = add_issue(stub, "US-03 Formula editor with phases and shares", "User Story", "FR-02, FR-03, FR-04; docs/roadmap.md")
        queue = Path(run("git", "rev-parse", "--path-format=absolute", "--git-common-dir", cwd=target)) / "af-queue.md"
        queue.write_text(f"# Queue\n1. US-03 #{us03} – Formula editor with phases and shares\n   brief: issue only (grilling done; "
                         "grounded input in the lead's notes)\n", encoding="utf-8")
        # A worktree someone made by hand: no brief, so not the lead's and no slot.
        run("git", "worktree", "add", "--quiet", "--detach", ".worktrees/manual-spike", "develop", cwd=target)

    state_file.write_text(json.dumps(stub, indent=2), encoding="utf-8")
    wrap_dir = write_wrapper(bin_dir, target)
    print(json.dumps({"ok": True, "target": str(target), "state": args.state, "items": items,
                      "gh": str(wrap_dir), "calls": str(bin_dir / "calls.log")}))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return build(argv)
    except (FixtureError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or ""
        print(f"fixture: {exc} {detail}".strip(), file=sys.stderr)
        return 1


if __name__ == "__main__":
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    sys.exit(main())
