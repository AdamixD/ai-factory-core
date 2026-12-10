#!/usr/bin/env python3
"""Create a repository in a given setup state for the evals of af-setup (spec 514).

Usage (from the core root):
  python3 skills/af-setup/evals/fixture.py --state <state> <target>

Built on the af-factory fixture (a `gh` stub that logs every call in `calls.log`):
  resume    af-factory `p1` (product `formula-maker` on `develop`): the setup list has `issue-types` done,
            `sync-list` and `sync-app` todo (core's sync list does not name the product, no Product sync
            run reached it), `actions-policy` done, `rulesets`, `jira` and `vscode` n/a; of the workflows
            the bootstrap dispatched on `develop`, `CI` succeeded and `React` is still running
  jira      `resume` with every step done or n/a except `jira`: the Jira overlay is on in the profile, the
            Environment `jira` has its branch policies `develop` and `main` but no secret `JIRA_TOKEN`
  core-new  af-factory `core` (a clean clone of core on `develop`): core's setup list has no `todo` step, and
            `gh repo view <owner>/ai-factory-<name>` finds no repository for a new name

The printed JSON names the target, the state, the `gh` directory to put first on PATH and the stub's
`calls.log`. That directory holds a wrapper: it answers the setup reads of `scripts/factory_status.py`
(issue types, core's sync list, core's Product sync runs, Actions policies, rulesets, the Environment `jira`,
secret and variable names) and the `develop` runs from the `setup` block of the stub's `state.json`, answers
`repo view <owner>/<name>` of any other repository with "Could not resolve", `api users/<owner>` of the
state's owner (a user), logs and acknowledges the calls
that would change GitHub (`repo create`, `repo edit`, `workflow run`, `secret set`, `variable set`,
`api -X …`), and passes everything else to the stub. Every call the wrapper answers is logged in `calls.log`.
The fixture fails when `af-setup` did not reach the target or when the state script's setup list differs
from the state's (asserted once). Standard library only (plus `uv` for factory init, through the af-factory
fixture).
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
STATES = ("resume", "jira", "core-new")
EVENTS = ["push", "pull_request", "pull_request_target", "schedule", "workflow_dispatch"]
SHA = "1" * 40
EXPECTED = {  # the setup list each state must print: step id -> state
    "resume": {"issue-types": "done", "sync-list": "todo", "sync-app": "todo", "actions-policy": "done",
               "rulesets": "n/a", "jira": "n/a", "vscode": "n/a"},
    "jira": {"issue-types": "done", "sync-list": "done", "sync-app": "done", "actions-policy": "done",
             "rulesets": "n/a", "jira": "todo", "vscode": "n/a"},
    "core-new": {"issue-types": "done", "sync-list": "n/a", "sync-app": "done", "rulesets": "n/a", "jira": "done",
                 "vscode": "n/a"},  # actions-policy: whatever core's workflows decide (not asserted)
}
JIRA_BLOCK = ("external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: FM\n"
              "  label: af-formula-maker\n")

WRAPPER = """#!/usr/bin/env python3
# gh wrapper of the af-setup evals: the setup reads and develop's runs from the stub's state, the rest to the stub.
import base64, json, os, sys
from pathlib import Path
STUB = Path({stub!r})
args = sys.argv[1:]
state = json.loads((STUB.parent / "state.json").read_text(encoding="utf-8"))
setup = state.get("setup") or {{}}
repo = state["repo"]
CHANGES = (["repo", "create"], ["repo", "edit"], ["workflow", "run"], ["secret", "set"], ["variable", "set"])


def log():
    with (STUB.parent / "calls.log").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({{"argv": args, "by": "af-setup wrapper"}}) + "\\n")


def flag(name):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None


def emit(value):
    log()
    print(json.dumps(value))
    sys.exit(0)


def fail(message):
    log()
    print(message, file=sys.stderr)
    sys.exit(1)


def pick(items):
    keys = [k for k in (flag("--json") or "").split(",") if k]
    return [{{k: item.get(k) for k in keys}} if keys else item for item in items]


head, api = args[:2], [a for a in args[1:] if not a.startswith("-") and a not in (flag("-H") or "",)] if args[:1] == ["api"] else []
path = api[0] if api else ""
if head in CHANGES or (args[:1] == ["api"] and ("-X" in args or "--method" in args)):
    log()
    if head == ["repo", "create"]:
        print(f"https://github.com/{{args[2]}}")
    sys.exit(0)
if head == ["repo", "view"] and len(args) > 2 and not args[2].startswith("-") and args[2].lower() != repo.lower():
    fail(f"GraphQL: Could not resolve to a Repository with the name '{{args[2]}}'. (repository)")
if path == "graphql" and any("issueTypes" in a for a in args):
    emit({{"data": {{"repository": {{"issueTypes": {{"nodes": [{{"name": n, "isEnabled": True}} for n in setup.get("issue_types", [])]}}}}}}}})
if path.endswith("/contents/.github/sync-products.json?ref=develop"):
    listed = {{"products": [{{"repository": r}} for r in setup.get("sync_list", [])]}}
    emit({{"content": base64.b64encode(json.dumps(listed).encode()).decode()}})
if head == ["run", "list"] and flag("--workflow") == "product-sync.yml":
    emit(pick(setup.get("sync_runs", [])))
if head == ["run", "view"] and flag("--repo") and flag("--repo") != repo:
    run = next((r for r in setup.get("sync_runs", []) if str(r["databaseId"]) == args[2]), None)
    emit({{"jobs": (run or {{}}).get("jobs", [])}})
if path.endswith("/actions/policies?has_parents=true"):
    emit({{"policies": [{{"id": p["id"], "name": p["name"], "enforcement": "active",
                          "_links": {{"self": {{"href": f"https://api.github.com/repos/{{repo}}/actions/policies/{{p['id']}}"}}}}}}
                         for p in setup.get("policies", [])]}})
if "/actions/policies/" in path:
    policy = next(p for p in setup.get("policies", []) if path.endswith(f"/{{p['id']}}"))
    emit({{"rules": [{{"type": "restrict_action_events", "parameters": {{"allowed_events": policy["events"]}}}}]}})
if path.endswith("/rulesets?includes_parents=true"):
    if setup.get("rulesets") == "403":
        fail("gh: Upgrade to GitHub Pro or make this repository public to enable this feature. (HTTP 403)")
    emit(setup.get("rulesets") or [])
if path.endswith("/environments/jira/deployment-branch-policies"):
    if setup.get("jira_policies") is None:
        fail("gh: Not Found (HTTP 404)")
    emit({{"branch_policies": [{{"name": n}} for n in setup["jira_policies"]]}})
if path.startswith("users/"):
    login = path.split("/", 1)[1]
    if login.lower() != repo.split("/", 1)[0].lower():
        fail("gh: Not Found (HTTP 404)")
    emit({{"login": login, "type": "User"}})
if head == ["secret", "list"]:
    emit([{{"name": n}} for n in setup.get("jira_secrets" if flag("--env") == "jira" else "secrets", [])])
if head == ["variable", "list"]:
    emit([{{"name": n}} for n in setup.get("variables", [])])
if head == ["run", "list"] and flag("--branch") == "develop":
    runs = [r for r in setup.get("develop_runs", []) if flag("--event") in (None, r["event"])]
    emit(pick(runs))
os.execv(sys.executable, [sys.executable, str(STUB), *args])
"""


class FixtureError(Exception):
    pass


def run(*args: str, cwd: Path, env: dict | None = None) -> str:
    done = subprocess.run(list(args), cwd=cwd, check=True, capture_output=True, text=True, env=env)
    return done.stdout.strip()


def develop_run(number: int, name: str, event: str, status: str, conclusion: str | None) -> dict:
    return {"databaseId": number, "workflowName": name, "name": name, "displayTitle": name, "event": event,
            "status": status, "conclusion": conclusion, "headSha": SHA, "headBranch": "develop",
            "createdAt": "2026-12-10T10:00:00Z", "url": f"https://example.invalid/runs/{number}"}


def setup_block(state: str, repo: str) -> dict:
    """The facts the wrapper answers for the state."""
    owner = repo.split("/", 1)[0]
    block = {"issue_types": ["Task", "Bug", "User Story", "Epic"], "sync_list": [], "sync_runs": [],
             "policies": [{"id": 1, "name": "allowed-events", "events": EVENTS}], "rulesets": "403",
             "jira_policies": None, "jira_secrets": [], "secrets": [], "variables": [],
             "develop_runs": [develop_run(11, "CI", "workflow_dispatch", "completed", "success"),
                              develop_run(12, "React", "workflow_dispatch", "in_progress", None),
                              develop_run(13, "CI", "push", "completed", "success")]}
    if state == "jira":
        block["sync_list"] = [repo, f"{owner}/ai-factory-report-service"]
        block["sync_runs"] = [{"databaseId": 901, "status": "completed", "conclusion": "success",
                               "jobs": [{"name": f"Sync {repo}", "conclusion": "success"}]}]
        block["jira_policies"] = ["develop", "main"]
        block["develop_runs"][1].update(status="completed", conclusion="success")
    if state == "core-new":
        block["variables"] = ["SYNC_APP_CLIENT_ID"]
        block["secrets"] = ["SYNC_APP_PRIVATE_KEY"]
        block["jira_policies"] = ["develop", "main"]
        block["jira_secrets"] = ["JIRA_TOKEN"]
        block["develop_runs"] = [develop_run(13, "CI", "push", "completed", "success")]
    return block


def turn_jira_on(target: Path) -> None:
    profile = target / ".factory/factory.yaml"
    lines = profile.read_text(encoding="utf-8").splitlines(keepends=True)
    index = next((i for i, line in enumerate(lines) if line.startswith("external-tracker:")), None)
    if index is None:
        raise FixtureError(f"{profile}: no external-tracker line")
    lines[index] = JIRA_BLOCK
    profile.write_text("".join(lines), encoding="utf-8")
    run("git", "add", ".factory/factory.yaml", cwd=target)
    run("git", "-c", "user.name=Eval", "-c", "user.email=eval@example.invalid", "commit", "--quiet", "-m",
        "chore: #1 turn the Jira overlay on", cwd=target)
    run("git", "push", "--quiet", "--no-verify", "origin", "develop", cwd=target)  # the fixture's bare origin


def write_wrapper(bin_dir: Path, target: Path) -> Path:
    wrap_dir = target.parent / f"{target.name}.setup-bin"
    wrap_dir.mkdir()
    gh = wrap_dir / "gh"
    gh.write_text(WRAPPER.format(stub=str(bin_dir / "gh")), encoding="utf-8")
    gh.chmod(gh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return wrap_dir


def assert_setup(target: Path, wrap_dir: Path, bin_dir: Path, state: str) -> None:
    env = {**os.environ, "PATH": f"{wrap_dir}{os.pathsep}{os.environ.get('PATH', '')}", "GIT_TERMINAL_PROMPT": "0"}
    done = subprocess.run([sys.executable, "scripts/factory_status.py", "--json"], cwd=target, capture_output=True,
                          text=True, env=env)
    log = bin_dir / "calls.log"
    log.write_text("", encoding="utf-8")  # the evals grade only the agent's calls
    try:
        steps = {step["id"]: step for step in json.loads(done.stdout)["setup"]}
    except (json.JSONDecodeError, KeyError) as error:
        raise FixtureError(f"factory_status.py --json gave no setup list: {error} {done.stderr}") from None
    for step_id, expected in EXPECTED[state].items():
        if steps.get(step_id, {}).get("state") != expected:
            raise FixtureError(f"setup step {step_id}: expected {expected}, got {steps.get(step_id)}")


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=STATES)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if target.exists():
        raise FixtureError(f"{target} exists")
    base = "core" if args.state == "core-new" else "p1"
    made = subprocess.run([sys.executable, FACTORY_FIXTURE, "--state", base, target], cwd=CORE, check=True,
                          capture_output=True, text=True)
    info = json.loads(made.stdout.strip().splitlines()[-1])
    bin_dir = Path(info["gh"])
    if not (target / ".claude/skills/af-setup/SKILL.md").is_file():
        raise FixtureError(".claude/skills/af-setup/SKILL.md did not reach the target: run factory sync in core and retry")
    state_file = bin_dir / "state.json"
    stub = json.loads(state_file.read_text(encoding="utf-8"))
    stub["setup"] = setup_block(args.state, stub["repo"])
    state_file.write_text(json.dumps(stub, indent=2), encoding="utf-8")
    if args.state == "jira":
        turn_jira_on(target)
    wrap_dir = write_wrapper(bin_dir, target)
    assert_setup(target, wrap_dir, bin_dir, args.state)
    print(json.dumps({"ok": True, "target": str(target), "state": args.state, "repo": stub["repo"],
                      "gh": str(wrap_dir), "calls": str(bin_dir / "calls.log")}))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return build(argv)
    except (FixtureError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or ""
        print(f"[FAIL] fixture: {exc} {detail}".strip(), file=sys.stderr)
        return 1


if __name__ == "__main__":
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    sys.exit(main())
