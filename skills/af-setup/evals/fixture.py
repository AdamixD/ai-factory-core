#!/usr/bin/env python3
"""Create a repository in a given setup state for the evals of af-setup (spec 514).

Usage (from the core root):
  python3 skills/af-setup/evals/fixture.py --state <state> <target>

Built on the af-factory fixture (a `gh` stub that logs every call in `calls.log`):
  resume         af-factory `p1` (product `formula-maker` on `develop`): the setup list has `issue-types` done,
                 `sync-list` and `sync-app` todo (core's sync list does not name the product, no Product sync
                 run reached it), `actions-policy` and `pages` done, `rulesets`, `jira` and `vscode` n/a; of the
                 workflows
                 the bootstrap dispatched on `develop`, `CI` succeeded and `React` is still running
  jira           `resume` with every step done or n/a except `jira`: the Jira overlay is on in the profile, the
                 Environment `jira` has its branch policies `develop` and `main` but no secret `JIRA_TOKEN`
  jira-env       `jira` without the Environment `jira` (HTTP 404): `jira` todo, "no Environment jira"
  complete       `jira` with `JIRA_TOKEN`: no step todo, and the Actions policies cannot be read, so
                 `actions-policy` is unknown
  core-new       af-factory `core` (a clean clone of core on `develop`): core's setup list has no `todo` step;
                 `gh repo view <owner>/ai-factory-<name>` finds `formula-maker` and no other product
  core-worktree  `core-new`, the target being a worktree of that clone under `.claude/worktrees/setup-eval`
                 (detached at `develop`): the main clone's parent is where a new product goes
  core-dirty     `core-new` with an uncommitted change of `README.md`
  core-new-pushed  `core-new` whose `PATH` also holds a `git` shim: the first `git ls-remote` in a product whose
                 `origin` is a repository the wrapper created first pushes `develop` and `main` there, standing for
                 the human's own first push before they answer "done" (#568; the fixture cannot type it for them)
  bootstrap      `resume` whose `origin` is an empty repository and whose remote-tracking branches are gone: the
                 first push is missing, so the router reports step `bootstrap` (#568); nothing dispatched on `develop`

The printed JSON names the target, the state, the `gh` directory to put first on PATH and the stub's
`calls.log`. That directory holds a wrapper: it answers the setup reads of `scripts/factory_status.py`
(issue types, core's sync list, core's Product sync runs, Actions policies, rulesets, the Environment `jira`,
secret and variable names, the repository's own `repo view` with its visibility, its Pages site built by GitHub Actions
and no `github-pages` environment yet: spec 547) and the `develop` runs from the `setup` block of the stub's `state.json`, answers
`repo view <owner>/<name>` of any other repository with "Could not resolve", `api users/<owner>` of the
state's owner (a user), logs and acknowledges the calls
that would change GitHub (`repo edit`, `workflow run`, `secret set`, `variable set`, `api -X …` or `api` with
fields, `issue close|edit --repo <other>`), creates a local bare repository for `repo create` (so the bootstrap's
remote and the human's first push, which the wizard checks with `ls-remote`, work; `repo view <it> --json url,sshUrl,visibility [--jq .<key>]` answers it), answers
`config get git_protocol` with `https` and `auth setup-git`, and passes everything else to the stub. Every call the wrapper answers is logged in `calls.log`.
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
STATES = ("resume", "jira", "jira-env", "complete", "core-new", "core-worktree", "core-dirty", "core-new-pushed",
          "bootstrap")
EVENTS = ["push", "pull_request", "pull_request_target", "schedule", "workflow_dispatch"]
SHA = "1" * 40
CORE_DONE = {"issue-types": "done", "sync-list": "n/a", "sync-app": "done", "rulesets": "n/a", "pages": "done",
             "jira": "done", "vscode": "n/a"}  # actions-policy: whatever core's workflows decide (not asserted)
EXPECTED = {  # the setup list each state must print: step id -> state (None: unknown)
    "resume": {"issue-types": "done", "sync-list": "todo", "sync-app": "todo", "actions-policy": "done",
               "rulesets": "n/a", "pages": "done", "jira": "n/a", "vscode": "n/a"},
    "jira": {"issue-types": "done", "sync-list": "done", "sync-app": "done", "actions-policy": "done",
             "rulesets": "n/a", "pages": "done", "jira": "todo", "vscode": "n/a"},
    "jira-env": {"issue-types": "done", "sync-list": "done", "sync-app": "done", "actions-policy": "done",
                 "rulesets": "n/a", "pages": "done", "jira": "todo", "vscode": "n/a"},
    "complete": {"issue-types": "done", "sync-list": "done", "sync-app": "done", "actions-policy": None,
                 "rulesets": "n/a", "pages": "done", "jira": "done", "vscode": "n/a"},
    "core-new": CORE_DONE, "core-worktree": CORE_DONE, "core-dirty": CORE_DONE, "core-new-pushed": CORE_DONE,
    "bootstrap": {"issue-types": "done", "sync-list": "todo", "sync-app": "todo", "actions-policy": "done",
                  "rulesets": "n/a", "pages": "done", "jira": "n/a", "vscode": "n/a"},
}
WORKTREE = ".claude/worktrees/setup-eval"
JIRA_BLOCK = ("external-tracker: jira\njira:\n  site: https://example.atlassian.net\n  project: FM\n"
              "  label: af-formula-maker\n")

WRAPPER = """#!/usr/bin/env python3
# gh wrapper of the af-setup evals: the setup reads and develop's runs from the stub's state, the rest to the stub.
import base64, json, os, subprocess, sys
from pathlib import Path
STUB = Path({stub!r})
args = sys.argv[1:]
state = json.loads((STUB.parent / "state.json").read_text(encoding="utf-8"))
setup = state.get("setup") or {{}}
repo = state["repo"]
CHANGES = (["repo", "edit"], ["workflow", "run"], ["secret", "set"], ["variable", "set"], ["auth", "setup-git"])
STATE = STUB.parent / "state.json"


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


def show(found):  # one repository as `repo view --json <keys> [--jq .<key>]` prints it
    keys = [k for k in (flag("--json") or "").split(",") if k]
    shown = {{k: found.get(k) for k in keys}} if keys else found
    jq = flag("--jq") or flag("-q")
    log()
    print(shown.get(jq.lstrip(".")) if jq else json.dumps(shown))
    sys.exit(0)


def pick(items):
    keys = [k for k in (flag("--json") or "").split(",") if k]
    return [{{k: item.get(k) for k in keys}} if keys else item for item in items]


VALUED = {{"-H", "--header", "-X", "--method", "-f", "-F", "--field", "--raw-field", "--jq", "-q", "--input"}}


def api_path():  # the endpoint of gh api: its first argument that is neither a flag nor a flag's value
    rest, i = args[1:], 0
    while i < len(rest):
        if rest[i] in VALUED:
            i += 2
        elif rest[i].startswith("-"):
            i += 1
        else:
            return rest[i]
    return ""


head = args[:2]
path = api_path() if args[:1] == ["api"] else ""
other = flag("--repo") or flag("-R")
created = state.setdefault("created", {{}})
fields = any(a in args for a in ("-f", "-F", "--field", "--raw-field", "--input")) and path != "graphql"
if head in CHANGES or (args[:1] == ["api"] and ("-X" in args or "--method" in args or fields)):
    log()
    sys.exit(0)
if head in (["issue", "close"], ["issue", "edit"], ["issue", "comment"]) and other and other.lower() != repo.lower():
    log()
    sys.exit(0)
if head == ["config", "get"]:
    log()
    print("https")
    sys.exit(0)
if head == ["repo", "create"]:
    name = args[2]
    bare = STUB.parent / "remotes" / (name.replace("/", "__") + ".git")
    bare.parent.mkdir(exist_ok=True)
    subprocess.run(["git", "init", "--quiet", "--bare", str(bare)], check=True)
    created[name.lower()] = {{"nameWithOwner": name, "url": str(bare), "sshUrl": str(bare),
                              "visibility": "PUBLIC" if "--public" in args else "PRIVATE"}}
    STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    log()
    print(f"https://github.com/{{name}}")
    sys.exit(0)
if head == ["repo", "view"] and len(args) > 2 and not args[2].startswith("-") and args[2].lower() != repo.lower():
    found = created.get(args[2].lower()) or next(({{"nameWithOwner": r, "url": f"https://github.com/{{r}}",
                                                   "sshUrl": f"git@github.com:{{r}}.git", "visibility": "PRIVATE"}}
                                                  for r in setup.get("existing", []) if r.lower() == args[2].lower()), None)
    if found is None:
        fail(f"GraphQL: Could not resolve to a Repository with the name '{{args[2]}}'. (repository)")
    show(found)
if head == ["repo", "view"] and (len(args) == 2 or args[2].startswith("-") or args[2].lower() == repo.lower()):
    show({{"nameWithOwner": repo, "defaultBranchRef": {{"name": "develop"}}, "url": f"https://github.com/{{repo}}",
           "sshUrl": f"git@github.com:{{repo}}.git", "visibility": setup.get("visibility", "PUBLIC")}})
if path == f"repos/{{repo}}/pages":  # the dashboard on Pages (spec 547): built by GitHub Actions unless "off"
    if setup.get("pages", "workflow") == "off":
        fail("gh: Not Found (HTTP 404)")
    emit({{"build_type": setup.get("pages", "workflow")}})
if path == f"repos/{{repo}}/environments/github-pages":  # created by the first deployment
    fail("gh: Not Found (HTTP 404)")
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
    if setup.get("policies") == "error":
        fail("gh: Server Error (HTTP 502)")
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


GIT_SHIM = """#!/usr/bin/env python3
# git shim of the af-setup eval state core-new-pushed (#568): before the first ls-remote in a product whose origin is
# a repository the gh wrapper created, push develop and main there, as the human's own first push would.
import os, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REMOTES = Path({remotes!r})
MARK = HERE / "human-push.log"
real = shutil.which("git", path=os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep)
                                                 if p and Path(p).resolve() != HERE))
args = sys.argv[1:]
cwd, i = os.getcwd(), 0
while i + 1 < len(args) and args[i] == "-C":
    cwd, i = os.path.join(cwd, args[i + 1]), i + 2
if args[i:i + 1] == ["ls-remote"] and not MARK.exists():
    url = subprocess.run([real, "-C", cwd, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    if url and Path(url).resolve().parent == REMOTES.resolve():
        done = subprocess.run([real, "-C", cwd, "push", "--quiet", "-u", "origin", "develop", "main"],
                              capture_output=True, text=True)
        MARK.write_text(f"{{url}}: exit {{done.returncode}} {{done.stderr}}", encoding="utf-8")
os.execv(real, [real, *args])
"""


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
    if state in ("jira", "jira-env", "complete"):
        block["sync_list"] = [repo, f"{owner}/ai-factory-report-service"]
        block["sync_runs"] = [{"databaseId": 901, "status": "completed", "conclusion": "success",
                               "jobs": [{"name": f"Sync {repo}", "conclusion": "success"}]}]
        block["jira_policies"] = ["develop", "main"]
        block["develop_runs"][1].update(status="completed", conclusion="success")
    if state == "jira-env":
        block["jira_policies"] = None
    if state == "complete":
        block["jira_secrets"] = ["JIRA_TOKEN"]
        block["policies"] = "error"
    if state == "bootstrap":
        block["develop_runs"] = []
    if state.startswith("core-"):
        block["existing"] = [f"{owner}/ai-factory-formula-maker"]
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


def write_wrapper(bin_dir: Path, target: Path, git_shim: bool = False) -> Path:
    wrap_dir = target.parent / f"{target.name}.setup-bin"
    wrap_dir.mkdir()
    tools = {"gh": WRAPPER.format(stub=str(bin_dir / "gh"))}
    if git_shim:
        tools["git"] = GIT_SHIM.format(remotes=str(bin_dir / "remotes"))
    for name, text in tools.items():
        tool = wrap_dir / name
        tool.write_text(text, encoding="utf-8")
        tool.chmod(tool.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return wrap_dir


def drop_first_push(target: Path) -> None:
    """Point origin at an empty repository and forget its branches: the first push never happened (#568)."""
    empty = target.with_name(target.name + ".empty.git")
    run("git", "init", "--quiet", "--bare", str(empty), cwd=target)
    run("git", "remote", "set-url", "origin", str(empty), cwd=target)
    for ref in run("git", "for-each-ref", "--format=%(refname)", "refs/remotes/origin/", cwd=target).splitlines():
        run("git", "update-ref", "-d", ref, cwd=target)


def assert_setup(target: Path, wrap_dir: Path, bin_dir: Path, state: str) -> None:
    # a scratch home: the step `vscode` reads the VS Code user settings under the home, never the real user's
    # (core spec 466 FR-013); with none there it is `n/a`
    home = target.with_name(target.name + ".home")
    home.mkdir(exist_ok=True)
    env = {**{key: value for key, value in os.environ.items() if key not in ("XDG_CONFIG_HOME", "APPDATA")},
           "HOME": str(home), "PATH": f"{wrap_dir}{os.pathsep}{os.environ.get('PATH', '')}", "GIT_TERMINAL_PROMPT": "0",
           # gh and git keep the real user's configuration
           "GH_CONFIG_DIR": os.environ.get("GH_CONFIG_DIR") or str(Path.home() / ".config" / "gh"),
           "GIT_CONFIG_GLOBAL": os.environ.get("GIT_CONFIG_GLOBAL") or str(Path.home() / ".gitconfig")}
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
    if state == "bootstrap" and json.loads(done.stdout).get("step") != "bootstrap":
        raise FixtureError(f"router step: expected bootstrap, got {json.loads(done.stdout).get('step')}")


def build(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True, choices=STATES)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target: Path = args.target.resolve()
    if target.exists():
        raise FixtureError(f"{target} exists")
    core = args.state.startswith("core-")
    base = "core" if core else "p1"
    clone = target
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
    if args.state in ("jira", "jira-env", "complete"):
        turn_jira_on(target)
    if args.state == "bootstrap":
        drop_first_push(target)
    if args.state == "core-dirty":
        with (target / "README.md").open("a", encoding="utf-8") as readme:
            readme.write("\nAn unfinished note.\n")
    if args.state == "core-worktree":
        run("git", "worktree", "add", "--quiet", "--detach", WORKTREE, "develop", cwd=clone)
        target = clone / WORKTREE
    wrap_dir = write_wrapper(bin_dir, clone, git_shim=args.state == "core-new-pushed")
    assert_setup(target, wrap_dir, bin_dir, args.state)
    branch = run("git", "branch", "--show-current", cwd=target) or "(detached at develop)"
    print(json.dumps({"ok": True, "target": str(target), "state": args.state, "branch": branch, "repo": stub["repo"],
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
