#!/usr/bin/env python3
"""Release versioning of core: version, CHANGELOG.md section, annotated tag, GitHub Release.

FR-32, ADR-0060: the version comes from the commits; the `CHANGELOG.md` section, the message
of the annotated tag and the notes of the GitHub Release are the same text.

  release.py prepare --issue N [--version X.Y.Z] [--remote R] [--repo-url URL]
      Computes the next version with git-cliff from the commits `<last tag v* on main>..develop`
      (0.y.z: a feature or a breaking change raises the minor version, anything else the
      patch version), accepts only that version or a higher one below 1.0.0, and commits its
      section of the root CHANGELOG.md as `chore(release): #N vX.Y.Z` on a new branch
      `chore/N-release-vX.Y.Z` from develop. Pushes nothing. The release gate (core ADR-0076) refuses,
      leaving no branch, unless issue N is open and has a row in docs/roadmap.md, the consistency
      check (scripts/ci/check_consistency.py) finds no drift, and – on a minor release – every
      other item of Now's epic is done, dropped or deferred; the same commit sets the release row
      `done`, and on a minor release the epic's row too.
      Leaves out the develop twin of each hotfix released in a patch since the last release merge (the
      last `fix: #M` with its issue, never `fix!:`, committed no later than the hotfix) and names it in
      the output and the commit message (ADR-0085).
  release.py prepare --hotfix --issue N [--remote R] [--repo-url URL]
      A patch release after a hotfix (FR-56, ADR-0085), from a develop checkout: the commits are
      `<last tag v* on main>..main`, each the squash of a merged pull request `hotfix/<M>-<slug> -> main`
      (refused otherwise, or without one); the version is the next patch (no --version); the section
      goes into develop's CHANGELOG.md on `chore/N-release-vX.Y.Z` from develop, as above.
  release.py release-branch --issue N --version X.Y.Z [--remote R]
      When the release pull request develop -> main conflicts although develop holds all of main (a hotfix
      whose twin develop changed again; #635, ADR-0111): checks that develop has the section [X.Y.Z] and the
      release-prep commit, that neither the tag nor the branch exists, that merging main into develop does
      not give develop's tree, and the provenance proof of scripts/ci/check_base_is_current.py; then creates
      the local branch `chore/N-release-vX.Y.Z`: develop's tip plus one merge commit of main's tip with
      develop's tree. Pushes nothing; prints the proof and the next steps.
  release.py pr-body --issue N --version X.Y.Z [--ref REV] [--remote R]
      Prints the release pull request description (.github/PULL_REQUEST_TEMPLATE/release.md
      filled with the version's section, read at REV, default <remote>/develop).
  release.py publish --version X.Y.Z [--asset FILE]... [--yes] [--remote R] [--repo OWNER/NAME]
      After the release pull request merged, on the maintainer's yes: a draft Release on the
      merge commit of main with the section as notes and the assets – first the dashboard archive
      `ai-factory-dashboard-vX.Y.Z.tar.gz`, built with Node 26 in a temporary worktree of that commit
      (US-17, ADR-0062; scripts/dashboard_bundle.py), then each --asset – each asset's digest
      checked against its SHA-256, the annotated tag, its push, the publication of the draft; then
      it closes the release issue and, on a minor release, the issues of the epic rows that are
      `done` (core ADR-0076; a failed close is a warning, the release stands).
  release.py publish --hotfix --version X.Y.Z [--asset FILE]... [--yes] [--remote R] [--repo OWNER/NAME]
      After the patch's release-prep pull request merged into develop: the same steps on the tip of
      main, which must hold only hotfix squash commits since the last tag, each named in the section
      read from develop; it closes the release issue and no epic (ADR-0085).
  release.py notes --version X.Y.Z [--yes] [--remote R] [--repo OWNER/NAME]
      On the maintainer's yes, sets the notes of an existing Release from its section on main
      (v0.1.0); the tag is not touched.

Without --yes, publish and notes ask on a terminal and refuse without one. Exit codes:
0 done, 1 refused (nothing created), 2 failed and cleaned up (nothing left), 3 publication
failed (the tag and the draft stay: docs/runbooks/release.md), 64 usage.
Standard library only; git-cliff runs through uv (pin in docs/tech.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "ci"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_base_is_current as base_check  # noqa: E402  (the provenance proof of a release branch, #635)
import check_consistency as consistency  # noqa: E402  (the drift against GitHub, core ADR-0076)
import check_roadmap as roadmap_rules  # noqa: E402
import dashboard_bundle  # noqa: E402  (the release asset products install, US-17)

GIT_CLIFF = ("uv", "tool", "run", "--from", "git-cliff==2.14.2", "git-cliff")
CHANGELOG = "CHANGELOG.md"
CLIFF_CONFIG = "cliff.toml"
PR_TEMPLATE = ".github/PULL_REQUEST_TEMPLATE/release.md"
RUNBOOK = "docs/runbooks/release.md"
DASHBOARD = "dashboard"  # the dashboard application (ADR-0062), built into the release asset (US-17)
NODE_MAJOR = "v26."  # the `engines` range of dashboard/package.json
ROADMAP = "docs/roadmap.md"
FINISHED = ("done", "dropped", "deferred")
TAG_GLOB = "v[0-9]*.[0-9]*.[0-9]*"
VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
LINK_REF = re.compile(r"^\[[^\]]+\]: \S+")
GITHUB_URL = re.compile(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$")
SCOPE = r"(?:\([a-z0-9][a-z0-9-]*\))?"
# The merge train squashes a hotfix as `<title> (#<pull request>)`, its title `fix[(scope)][!]: #<N> …` (ADR-0065).
HOTFIX_SUBJECT = re.compile(rf"^fix{SCOPE}(!?): #([1-9][0-9]*) \S.* \(#([1-9][0-9]*)\)$")
# A develop commit that may be a released hotfix's twin: `fix[(scope)]: #<N> …`, never a breaking `fix!:` (ADR-0085).
FIX_SUBJECT = re.compile(rf"^fix{SCOPE}: #([1-9][0-9]*) ")
HEADER = """# Changelog

All notable changes to ai-factory-core are documented in this file. Each section is
written by `scripts/release.py prepare` from the Conventional Commits since the last
release (git-cliff, `cliff.toml`) and reviewed in the release-prep pull request
(FR-32, ADR-0060).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html):
before 1.0.0 a feature or a breaking change raises the minor version and anything else
the patch version.
"""

DONE, REFUSED, FAILED, PUBLISH_FAILED, USAGE = 0, 1, 2, 3, 64


class LeftOut(NamedTuple):
    """A develop commit left out of the notes: the twin of a hotfix a patch already released (ADR-0085)."""

    sha: str
    subject: str
    issue: int
    hotfix: str
    tag: str

    def line(self) -> str:
        return f"{self.sha[:7]} '{self.subject}': #{self.issue} was released in {self.tag} as {self.hotfix[:7]}"


class Hotfix(NamedTuple):
    """A hotfix's squash commit on main (ADR-0065): its SHA, issue, pull request and subject."""

    sha: str
    issue: int
    pr: int
    subject: str


class Stop(Exception):
    """Ends the command with an exit code and a message."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


def log(message: str) -> None:
    print(f"release: {message}")


def run(*args: str, check: bool = True, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), check=check, capture_output=True, text=True, cwd=cwd)


def git(*args: str) -> str:
    try:
        return run("git", *args).stdout.strip()
    except subprocess.CalledProcessError as exc:
        raise Stop(REFUSED, f"git {' '.join(args)} failed: {exc.stderr.strip()}") from None


def git_ok(*args: str) -> bool:
    return run("git", *args, check=False).returncode == 0


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return run("gh", *args, check=check)


# --- versions -------------------------------------------------------------------------------

def parse_version(text: str) -> tuple[int, int, int]:
    match = VERSION.match(text.strip())
    if not match:
        raise Stop(USAGE, f"not a version X.Y.Z: {text!r}")
    return int(match[1]), int(match[2]), int(match[3])


def fmt(version: tuple[int, int, int]) -> str:
    return ".".join(map(str, version))


def next_patch(version: tuple[int, int, int]) -> tuple[int, int, int]:
    return version[0], version[1], version[2] + 1


def choose_version(last: tuple[int, int, int], computed: tuple[int, int, int],
                   requested: str | None) -> tuple[int, int, int]:
    """The release version: the computed one, or a higher one the maintainer asks for; never
    lower, and never 1.0.0 or above (ADR-0060: 1.0.0 comes only through an ADR)."""
    if computed <= last:
        computed = next_patch(last)
    version = computed if requested is None else parse_version(requested)
    if version < computed:
        raise Stop(REFUSED, f"v{fmt(version)} is lower than the computed v{fmt(computed)}; "
                            "the maintainer may raise the version, never lower it (ADR-0060)")
    if version[0] >= 1:
        raise Stop(REFUSED, f"v{fmt(version)}: 1.0.0 and above come only through an ADR (ADR-0060)")
    return version


def git_cliff(config: Path, *args: str, cwd: Path | None = None) -> str:
    """git-cliff on the repository of `cwd` (default: the current directory)."""
    try:
        return run(*GIT_CLIFF, "--config", str(config), *args, cwd=cwd).stdout
    except FileNotFoundError:
        raise Stop(REFUSED, "uv is not installed; git-cliff runs through uv (docs/tech.md)") from None
    except subprocess.CalledProcessError as exc:
        raise Stop(REFUSED, f"git-cliff {' '.join(args)} failed: {exc.stderr.strip()}") from None


# --- CHANGELOG.md ---------------------------------------------------------------------------

def heading(version: str) -> re.Pattern:
    return re.compile(rf"^## \[{re.escape(version)}\](?: - .*)?$")


def section(text: str, version: str) -> str | None:
    """The notes of a version: the lines below its `## [X.Y.Z] - date` heading up to the next
    `## ` heading or the link references, stripped. None when the heading is missing."""
    lines = text.splitlines()
    pattern = heading(version)
    start = next((i for i, line in enumerate(lines) if pattern.match(line)), None)
    if start is None:
        return None
    end = start + 1
    while end < len(lines) and not lines[end].startswith("## ") and not LINK_REF.match(lines[end]):
        end += 1
    return "\n".join(lines[start + 1:end]).strip()


def versions_in(text: str) -> list[str]:
    return [m[1] for m in re.finditer(r"^## \[(\d+\.\d+\.\d+)\]", text, re.MULTILINE)]


def insert_section(text: str, rendered: str, link: str) -> str:
    """Put a rendered section above the newest one and its link reference above the others."""
    if not text.strip():
        text = HEADER
    lines = text.rstrip("\n").splitlines()
    block = rendered.strip().splitlines()
    first = next((i for i, line in enumerate(lines) if line.startswith("## [")), None)
    if first is None:
        first = next((i for i, line in enumerate(lines) if LINK_REF.match(line)), len(lines))
        while first > 0 and not lines[first - 1].strip():
            first -= 1
        lines[first:first] = [""] + block + ([""] if first < len(lines) else [])
    else:
        lines[first:first] = block + [""]
    refs = next((i for i, line in enumerate(lines) if LINK_REF.match(line)), None)
    if refs is None:
        lines += ["", link]
    else:
        lines.insert(refs, link)
    return "\n".join(lines) + "\n"


def compare_link(repo_url: str, previous: str, version: str) -> str:
    return f"[{version}]: {repo_url}/compare/v{previous}...v{version}"


# --- repository helpers ---------------------------------------------------------------------

def url_repo(url: str) -> tuple[str, str] | None:
    """(owner, name) of a GitHub URL, or None."""
    match = GITHUB_URL.search(url)
    return (match[1], match[2]) if match else None


def remote_repo(remote: str) -> tuple[str, str] | None:
    return url_repo(git("remote", "get-url", remote))


def merged_into(pr: dict, base: str, head: str, sha: str) -> bool:
    """A pull request read with `gh pr view --json state,baseRefName,headRefName,mergeCommit`: merged from a head
    matching `head` into `base` at the commit `sha`."""
    return (pr.get("state") == "MERGED" and pr.get("baseRefName") == base
            and re.fullmatch(head, pr.get("headRefName") or "") is not None
            and (pr.get("mergeCommit") or {}).get("oid") == sha)


def tag_exists(remote: str, tag: str) -> str | None:
    if git_ok("rev-parse", "-q", "--verify", f"refs/tags/{tag}"):
        return "locally"
    if git("ls-remote", "--tags", remote, f"refs/tags/{tag}"):
        return f"on {remote}"
    return None


def last_tag(remote: str) -> str:
    try:
        return run("git", "describe", "--abbrev=0", "--match", TAG_GLOB, f"{remote}/main").stdout.strip()
    except subprocess.CalledProcessError:
        raise Stop(REFUSED, f"no annotated tag {TAG_GLOB} on {remote}/main; the first release is tagged by hand") from None


def show(rev: str, path: str) -> str | None:
    result = run("git", "show", f"{rev}:{path}", check=False)
    return result.stdout if result.returncode == 0 else None


def repo_of(url: str) -> str:
    owner_name = url_repo(url)
    if owner_name is None:
        raise Stop(USAGE, f"{url} is not a GitHub URL; pass --repo-url https://github.com/<owner>/<name>")
    return "/".join(owner_name)


# --- patch release after a hotfix (FR-56, ADR-0085) ---------------------------------------------

def hotfix_commits(remote: str, tag: str, repo: str) -> list[Hotfix]:
    """The commits `<tag>..<remote>/main`, each the squash of a merged pull request `hotfix/<N>-<slug> -> main`;
    anything else, or no commit, refuses."""
    main = f"{remote}/main"
    lines = git("rev-list", "--reverse", "--first-parent", "--parents", f"{tag}..{main}").splitlines()
    if not lines:
        raise Stop(REFUSED, f"{main} has no commit since {tag}; a patch release follows a hotfix merged with "
                            "merge-pr.sh --hotfix (ADR-0065, ADR-0085)")
    found: list[Hotfix] = []
    for line in lines:
        sha, *parents = line.split()
        subject = git("log", "-1", "--format=%s", sha)
        where = f"{main} holds {sha[:7]} ('{subject}') since {tag}"
        if len(parents) != 1:
            raise Stop(REFUSED, f"{where}, a merge commit; a patch release from main takes only hotfix squash "
                                "commits (ADR-0085)")
        match = HOTFIX_SUBJECT.match(subject)
        if match is None:
            raise Stop(REFUSED, f"{where}, not the squash of a hotfix pull request ('fix: #<N> … (#<pull request>)'); "
                                "a patch release from main takes only hotfixes (ADR-0065, ADR-0085)")
        if match[1]:
            raise Stop(REFUSED, f"{where}, a breaking change; a breaking change is never a patch (ADR-0060, ADR-0085)")
        issue, pr = int(match[2]), int(match[3])
        try:
            view = gh("pr", "view", str(pr), "--repo", repo, "--json", "state,baseRefName,headRefName,mergeCommit",
                      check=False)
        except OSError as error:
            raise Stop(REFUSED, f"gh could not run to read pull request #{pr}: {error.strerror or error}") from None
        if view.returncode != 0:
            raise Stop(REFUSED, f"{where}; gh pr view {pr} failed: {view.stderr.strip()}")
        data = json.loads(view.stdout or "{}")
        head = data.get("headRefName") or "?"
        if not merged_into(data, "main", rf"hotfix/{issue}-[a-z0-9][a-z0-9.-]*", sha):
            raise Stop(REFUSED, f"{where}; pull request #{pr} is not a hotfix/{issue}-<slug> -> main merged at that "
                                f"commit (head {head}, base {data.get('baseRefName') or '?'}, "
                                f"state {data.get('state') or '?'}; ADR-0065)")
        found.append(Hotfix(sha, issue, pr, subject))
    return found


def released_fixes(remote: str, tag: str) -> list[LeftOut]:
    """The develop twins of the hotfixes released in patches since the last release merge (ADR-0085).

    The hotfixes are the squash commits on main's first-parent line from `tag` back to the first merge commit (the
    last usual release); after a usual release there are none. For each, the twin is the last develop commit of
    `<tag>..<remote>/develop` titled `fix[(scope)]: #<N>` with the hotfix's issue and committed no later than the
    hotfix (ADR-0065 merges the pull request into develop first); a later fix of the same issue stays in the notes."""
    hotfixes: list[tuple[int, str, int]] = []  # (issue, sha, commit time)
    for line in git("log", "--first-parent", "--format=%H %ct %P%x09%s", tag).splitlines():
        fields, _, subject = line.partition("\t")
        sha, time, *parents = fields.split()
        if len(parents) != 1:
            break
        match = HOTFIX_SUBJECT.match(subject)
        if match and not match[1]:
            hotfixes.append((int(match[2]), sha, int(time)))
    if not hotfixes:
        return []
    candidates = [line.split(" ", 2) for line in  # (sha, commit time, subject) of develop's commits, newest first
                  git("log", "--no-merges", "--format=%H %ct %s", f"{tag}..{remote}/develop").splitlines()]
    left_out: list[LeftOut] = []
    taken: set[str] = set()
    for issue, hotfix, time in hotfixes:
        twin = next(((sha, subject) for sha, when, subject in candidates
                     if sha not in taken and int(when) <= time
                     and (match := FIX_SUBJECT.match(subject)) and int(match[1]) == issue), None)
        if twin is not None:
            released = git("tag", "--contains", hotfix, "--list", TAG_GLOB, "--sort=v:refname").split()
            left_out.append(LeftOut(twin[0], twin[1], issue, hotfix, released[0] if released else tag))
            taken.add(twin[0])
    return left_out


def confirm(question: str, assume_yes: bool) -> None:
    if assume_yes:
        return
    if not sys.stdin.isatty():
        raise Stop(REFUSED, "no terminal to confirm; re-run with --yes after the maintainer confirmed; nothing created")
    answer = input(f"release: {question} [y/N] ").strip()
    if answer not in ("y", "Y", "yes", "YES"):
        raise Stop(REFUSED, "not confirmed; nothing created")


# --- release gate (core ADR-0076) ---------------------------------------------------------------

def set_states(text: str, ids: set[str], state: str) -> str:
    """The roadmap text with the State cell of the rows `ids` set to `state`."""
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        cells = line.rstrip("\n").split("|")
        if len(cells) == len(roadmap_rules.COLUMNS) + 2 and cells[1].strip() in ids:
            cells[5] = f" {state} "
            lines[index] = "|".join(cells) + ("\n" if line.endswith("\n") else "")
    return "".join(lines)


def release_gate(issue: int, epic_release: bool) -> tuple[list[str], set[str]]:
    """(the causes that refuse the release, the roadmap rows to set done), read from the working tree."""
    problems: list[str] = []
    try:
        view = gh("issue", "view", str(issue), "--json", "state", "--jq", ".state", check=False)
    except OSError as error:  # gh is not installed: refuse like any GitHub failure, leaving no branch
        view = subprocess.CompletedProcess([], 127, "", f"gh could not run: {error.strerror or error}")
    if view.returncode != 0:
        problems.append(f"issue #{issue} cannot be read: {view.stderr.strip() or f'exit {view.returncode}'}")
    elif view.stdout.strip() != "OPEN":
        problems.append(f"issue #{issue} is {view.stdout.strip().lower() or 'unknown'}; the release Task's issue "
                        "stays open until publish closes it")
    items = consistency.roadmap_items(Path("."))
    row = next((item for item in items if item.issue == issue), None)
    rows: set[str] = set()
    if row is None:
        problems.append(f"issue #{issue} has no row in {ROADMAP}; add the release Task with af-roadmap ({RUNBOOK})")
    else:
        rows.add(row.id)
    if epic_release:
        epic = roadmap_rules.current_epic(items)
        if epic is None:
            problems.append(f"a minor release closes the current epic, and Now in {ROADMAP} has none")
        else:
            rows.add(epic.id)
            open_items = [item for item in items if item.horizon == "Now" and not roadmap_rules.is_epic(item)
                          and item.state not in FINISHED and item is not row]
            if open_items:
                names = ", ".join(f"{item.id} ({item.state})" for item in open_items)
                problems.append(f"a minor release closes epic {epic.id}, and its items {names} are not finished: "
                                "finish them, or move them to another epic or horizon with af-roadmap")
    try:
        report = consistency.run(Path("."))
        problems += [f"drift: {drift.line()}" for drift in report.drift]
    except consistency.Unavailable as error:
        problems.append(f"the consistency check could not read GitHub: {error}")
    return problems, rows


# --- prepare --------------------------------------------------------------------------------

def prepare(args: argparse.Namespace) -> int:
    remote = args.remote
    if args.hotfix and args.version is not None:
        raise Stop(REFUSED, "--version: a patch release after a hotfix is always the next patch of main's last tag; "
                            "a higher version is a usual release from develop (ADR-0085)")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise Stop(REFUSED, "the working tree has uncommitted changes; commit or stash them first")
    git("fetch", "--quiet", "--tags", remote, "main", "develop")
    develop = f"{remote}/develop"
    repo_url = args.repo_url
    if not repo_url:
        owner_name = remote_repo(remote)
        if owner_name is None:
            raise Stop(USAGE, f"{remote} is not a GitHub URL; pass --repo-url https://github.com/<owner>/<name>")
        repo_url = f"https://github.com/{owner_name[0]}/{owner_name[1]}"

    tag = last_tag(remote)
    last = parse_version(tag)
    config_text = show(develop, CLIFF_CONFIG)
    if config_text is None:
        raise Stop(REFUSED, f"{CLIFF_CONFIG} is missing on {develop}")
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / CLIFF_CONFIG
        config.write_text(config_text)
        skips: list[str] = []
        left_out: list[LeftOut] = []
        if args.hotfix:
            hotfixes = hotfix_commits(remote, tag, repo_of(repo_url))
            commits = f"{tag}..{remote}/main"
            version = next_patch(last)
            name = fmt(version)
            log(f"last release {tag}; {len(hotfixes)} hotfix(es) on {remote}/main since it: "
                + ", ".join(f"#{h.issue} (#{h.pr})" for h in hotfixes) + f"; preparing the patch v{name}")
        else:
            # The release merge commit lives only on main, so the range starts at the tag itself.
            commits = f"{tag}..{develop}"
            left_out = released_fixes(remote, tag)
            for item in left_out:
                skips += ["--skip-commit", item.sha]
                log(f"left out {item.line()} (ADR-0085)")
            bumped = git_cliff(config, "--bumped-version", *skips, commits).strip()
            computed = parse_version(bumped)
            version = choose_version(last, computed, args.version)
            name = fmt(version)
            log(f"last release {tag}; computed v{fmt(max(computed, next_patch(last)))}; preparing v{name}")

        where = tag_exists(remote, f"v{name}")
        if where:
            raise Stop(REFUSED, f"tag v{name} already exists {where}")
        changelog = show(develop, CHANGELOG) or ""
        if section(changelog, name) is not None:
            raise Stop(REFUSED, f"{CHANGELOG} on {develop} already has a section [{name}]")
        branch = f"chore/{args.issue}-release-v{name}"
        if git_ok("rev-parse", "-q", "--verify", f"refs/heads/{branch}") or git("ls-remote", "--heads", remote, branch):
            raise Stop(REFUSED, f"branch {branch} already exists")

        rendered = git_cliff(config, *skips, commits, "--tag", f"v{name}").strip()
    if section(rendered, name) is None:
        raise Stop(FAILED, f"git-cliff rendered no section [{name}]:\n{rendered}")
    if not section(rendered, name):
        log(f"warning: no commit since {tag} goes into the notes (only docs, chore, ci, …); "
            f"write the section [{name}] by hand in the prep pull request")

    start = run("git", "symbolic-ref", "--quiet", "--short", "HEAD", check=False).stdout.strip() or git("rev-parse", "HEAD")
    git("switch", "--quiet", "--no-track", "-c", branch, develop)
    try:
        problems, rows = release_gate(args.issue, consistency.closes_epic(version, last))
    except (OSError, subprocess.SubprocessError, Stop) as error:
        problems, rows = [f"the release gate could not run: {error}"], set()
    if problems:
        git("switch", "--quiet", *(() if run("git", "show-ref", "--verify", "--quiet", f"refs/heads/{start}",
                                             check=False).returncode == 0 else ("--detach",)), start)
        git("branch", "--quiet", "-D", branch)
        raise Stop(REFUSED, "the release gate refuses v" + name + " (core ADR-0076); nothing created:\n  - "
                   + "\n  - ".join(problems))
    Path(CHANGELOG).write_text(insert_section(changelog, rendered, compare_link(repo_url, fmt(last), name)))
    Path(ROADMAP).write_text(set_states(Path(ROADMAP).read_text(encoding="utf-8"), rows, "done"), encoding="utf-8")
    git("add", CHANGELOG, ROADMAP)
    message = f"chore(release): #{args.issue} v{name}"
    if left_out:  # the review of the notes sees them in the commit and the pull request (ADR-0085)
        message += ("\n\nLeft out of the notes, released in a patch (ADR-0085):\n"
                    + "\n".join(f"- {item.line()}" for item in left_out))
    git("commit", "--quiet", "-m", message)
    log(f"set {', '.join(sorted(rows))} done in {ROADMAP}")
    log(f"committed the section [{name}] of {CHANGELOG} on {branch} ({git('rev-parse', '--short', 'HEAD')}); nothing pushed")
    log(f"next: review and edit the notes, then the lean-path pull request "
        f"'chore(release): #{args.issue} v{name}' into develop ({RUNBOOK})")
    if left_out:
        log("quote the left-out commits of the commit message in the pull request description (ADR-0085)")
    if args.hotfix:
        log(f"after it merged: release.py publish --hotfix --version {name} on the maintainer's yes (ADR-0085)")
    return DONE


# --- release branch (#635, ADR-0111) ----------------------------------------------------------

def release_branch(args: argparse.Namespace) -> int:
    """develop's tip plus one merge commit of main's tip with develop's tree, for a release whose merge conflicts
    although develop holds all of main (a hotfix whose twin develop changed again)."""
    remote = args.remote
    name = fmt(parse_version(args.version))
    tag, branch = f"v{name}", f"chore/{args.issue}-release-v{name}"
    git("fetch", "--quiet", "--tags", remote, "main", "develop")
    develop, main = git("rev-parse", f"{remote}/develop"), git("rev-parse", f"{remote}/main")
    if not section(show(develop, CHANGELOG) or "", name):
        raise Stop(REFUSED, f"{CHANGELOG} on {remote}/develop has no notes for [{name}]; merge the release-prep "
                            f"pull request first ({RUNBOOK})")
    prep = re.compile(rf"^chore\(release\): #{args.issue} {re.escape(tag)} \(#\d+\)$")
    since = git("describe", "--abbrev=0", "--match", TAG_GLOB, main) if git_ok(
        "describe", "--abbrev=0", "--match", TAG_GLOB, main) else ""
    subjects = git("log", "--format=%s", f"{since}..{develop}" if since else develop).splitlines()
    if not any(prep.match(subject) for subject in subjects):
        raise Stop(REFUSED, f"{remote}/develop has no release-prep commit 'chore(release): #{args.issue} {tag} (#…)'; "
                            "the issue or the version does not match the release")
    where = tag_exists(remote, tag)
    if where:
        raise Stop(REFUSED, f"tag {tag} already exists {where}")
    if git_ok("rev-parse", "-q", "--verify", f"refs/heads/{branch}") or git("ls-remote", "--heads", remote, branch):
        raise Stop(REFUSED, f"branch {branch} already exists; delete it first (locally: git branch -D {branch})")
    try:
        if base_check.contains(main, develop) or base_check.adds_nothing(main, develop):
            raise Stop(REFUSED, f"merging {remote}/main into {remote}/develop gives develop's tree: release from "
                                f"develop as usual (af-merge --release, {RUNBOOK})")
        proof = base_check.provenance(develop, main)
    except base_check.Failure as error:
        raise Stop(REFUSED, str(error)) from None
    if not proof.ok:
        raise Stop(REFUSED, f"{remote}/main may hold changes develop lacks ({proof.reason}); bring them to develop "
                            f"through a back-merge pull request first ({RUNBOOK})")
    message = (f"chore: #{args.issue} merge main into the release {tag}\n\n"
               f"The release branch carries develop {develop[:7]} with its tree and contains main {main[:7]}, which "
               "adds nothing develop lacks (#635):\n" + "\n".join(f"- {line}" for line in proof.lines))
    commit = git("commit-tree", f"{develop}^{{tree}}", "-p", develop, "-p", main, "-m", message)
    git("branch", branch, commit)
    for line in proof.lines:
        log(line)
    log(f"created {branch} at {commit[:7]}: develop {develop[:7]} plus a merge of main {main[:7]} with develop's tree; "
        "nothing pushed")
    log("next, with the maintainer's approval to push and open the pull request:")
    log(f"  git push -u {remote} {branch}")
    log(f"  scripts/release.py pr-body --issue {args.issue} --version {name} > <body file>   (quote the lines above in it)")
    log(f"  gh pr create --base main --head {branch} --title 'chore(release): #{args.issue} {tag}' --body-file <body file>")
    log(f"  close the release pull request from develop; then af-merge --release on the new one ({RUNBOOK})")
    return DONE


# --- pr-body --------------------------------------------------------------------------------

def pr_body(args: argparse.Namespace) -> int:
    ref = args.ref or f"{args.remote}/develop"
    name = fmt(parse_version(args.version))
    template = show(ref, PR_TEMPLATE)
    if template is None:
        raise Stop(REFUSED, f"{PR_TEMPLATE} is missing on {ref}")
    changelog = show(ref, CHANGELOG) or ""
    notes = section(changelog, name)
    if not notes:
        raise Stop(REFUSED, f"{CHANGELOG} on {ref} has no notes for [{name}]; merge the release-prep pull request first")
    older = [v for v in versions_in(changelog) if parse_version(v) < parse_version(name)]
    previous = max(older, key=parse_version) if older else "–"
    body = (template.replace("{{version}}", name).replace("{{previous}}", previous)
            .replace("{{issue}}", str(args.issue)).replace("{{notes}}", notes))
    sys.stdout.write(body if body.endswith("\n") else body + "\n")
    return DONE


# --- publish --------------------------------------------------------------------------------

def gh_repo(args: argparse.Namespace) -> str:
    if args.repo:
        return args.repo
    owner_name = remote_repo(args.remote)
    if owner_name is None:
        raise Stop(USAGE, f"{args.remote} is not a GitHub URL; pass --repo <owner>/<name>")
    return "/".join(owner_name)


def release_notes_at(rev: str, name: str) -> str:
    changelog = show(rev, CHANGELOG)
    notes = section(changelog or "", name)
    if not notes:
        raise Stop(REFUSED, f"{CHANGELOG} at {rev[:7]} has no notes for [{name}]")
    return notes


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def release_id(repo: str, tag: str) -> str | None:
    result = gh("release", "view", tag, "--repo", repo, "--json", "databaseId", "--jq", ".databaseId", check=False)
    return result.stdout.strip() or None if result.returncode == 0 else None


def delete_draft(repo: str, tag: str) -> bool:
    """Delete the draft Release of `tag`; True when none is left."""
    ident = release_id(repo, tag)
    if ident is None:
        return True
    result = gh("api", "-X", "DELETE", f"repos/{repo}/releases/{ident}", check=False)
    if result.returncode == 0:
        log(f"deleted the draft Release {tag}")
        return True
    log(f"could not delete the draft Release {tag} (id {ident}): {result.stderr.strip()}; delete it by hand")
    return False


def asset_digests(repo: str, ident: str) -> dict[str, str]:
    result = gh("api", "--paginate", f"repos/{repo}/releases/{ident}/assets",
                "--jq", '.[] | [.name, (.digest // "")] | @tsv')
    pairs = (line.split("\t") for line in result.stdout.splitlines() if line.strip())
    return {name: digest for name, digest in pairs}


def build_dashboard(target: str, tag: str, tmp: Path) -> Path:
    """The dashboard archive of `target` in `tmp` (US-17, spec 541): Node 26, a detached worktree of
    exactly that commit (never the maintainer's working tree), `npm ci`, `npm run build`, the
    deterministic pack of `dist` with the commit's time. Stop(REFUSED) before anything is created."""
    try:
        node = run("node", "--version", check=False)
    except FileNotFoundError:
        node = None
    version = node.stdout.strip() if node is not None and node.returncode == 0 else ""
    if not version.startswith(NODE_MAJOR):
        raise Stop(REFUSED, f"the dashboard asset needs Node 26 (found {version or 'no node'}); nothing created")
    if not git_ok("cat-file", "-e", f"{target}:{DASHBOARD}/package.json"):
        raise Stop(REFUSED, f"{target[:7]} has no {DASHBOARD}/package.json: no dashboard to build; nothing created")
    tree = tmp / "core"
    git("worktree", "add", "--quiet", "--detach", str(tree), target)
    try:
        app = tree / DASHBOARD
        for step in (("ci", "--no-audit", "--no-fund"), ("run", "build")):
            try:
                done = run("npm", *step, check=False, cwd=app)  # from the dashboard directory, not --prefix (#637)
            except FileNotFoundError:
                raise Stop(REFUSED, "the dashboard asset needs npm; nothing created") from None
            if done.returncode != 0:
                tail = "\n".join((done.stderr or done.stdout).strip().splitlines()[-5:])
                raise Stop(REFUSED, f"npm {' '.join(step)} of the dashboard failed: {tail}; nothing created")
        archive = tmp / dashboard_bundle.asset_name(tag)
        try:
            dashboard_bundle.pack(app / "dist", archive, int(git("log", "-1", "--format=%ct", target)))
        except ValueError as exc:
            raise Stop(REFUSED, f"the dashboard build cannot be packed: {exc}; nothing created") from None
        return archive
    finally:
        removed = run("git", "worktree", "remove", "--force", str(tree), check=False)
        if removed.returncode != 0:
            log(f"warning: the temporary worktree {tree} is still registered "
                f"({removed.stderr.strip()}); remove it with `git worktree remove --force {tree}` or `git worktree prune`")


def is_release_merge(subject: str, tag: str, target: str, repo: str) -> bool:
    """The subject of the merge train, or GitHub's default merge subject of a merged release pull request from develop
    or from the release branch of that version (#635)."""
    if re.fullmatch(rf"chore\(release\): #\d+ {re.escape(tag)} \(#\d+\)", subject):
        return True
    head = rf"develop|chore/[1-9][0-9]*-release-{re.escape(tag)}"  # the release branch (#635)
    match = re.fullmatch(rf"Merge pull request #(\d+) from [^/\s]+/(?:{head})", subject)
    if not match:
        return False
    view = gh("pr", "view", match[1], "--repo", repo, "--json", "title,baseRefName,headRefName,state,mergeCommit",
              check=False)
    if view.returncode != 0:
        raise Stop(REFUSED, f"gh pr view {match[1]} failed: {view.stderr.strip()}")
    pr = json.loads(view.stdout)
    return (merged_into(pr, "main", head, target)
            and re.fullmatch(rf"chore\(release\): #\d+ {re.escape(tag)}", pr.get("title", "")) is not None)


def publish(args: argparse.Namespace) -> int:
    with tempfile.TemporaryDirectory(prefix="release-") as work:  # the dashboard archive lives until the digest check
        return publish_from(args, Path(work))


def publish_from(args: argparse.Namespace, work: Path) -> int:
    remote, repo = args.remote, gh_repo(args)
    name = fmt(parse_version(args.version))
    tag = f"v{name}"
    git("fetch", "--quiet", "--tags", remote, "main", *(("develop",) if args.hotfix else ()))
    target = git("rev-parse", f"{remote}/main")
    subject = git("log", "-1", "--format=%s", target)
    if args.hotfix:
        notes, records = hotfix_notes(remote, repo, name), f"{remote}/develop"
    else:
        parents = git("rev-list", "--parents", "-n", "1", target).split()[1:]
        if len(parents) != 2 or not is_release_merge(subject, tag, target, repo):
            raise Stop(REFUSED, f"{remote}/main {target[:7]} is not the merge commit of the release pull request "
                                f"for {tag} ('{subject}'); merge it with af-merge --release first")
        notes, records = release_notes_at(target, name), target

    where = tag_exists(remote, tag)
    if where:
        raise Stop(REFUSED, f"tag {tag} already exists {where}; a release is never re-tagged")
    if gh("release", "view", tag, "--repo", repo, "--json", "isDraft", check=False).returncode == 0:
        raise Stop(REFUSED, f"a Release {tag} already exists in {repo}; see {RUNBOOK}")

    assets: list[tuple[Path, str]] = []
    for item in args.asset:
        path = Path(item)
        if not path.is_file():
            raise Stop(REFUSED, f"asset {item} does not exist; nothing created")
        assets.append((path, sha256(path)))
    names = [dashboard_bundle.asset_name(tag), *(path.name for path, _ in assets)]
    if len(set(names)) != len(names):
        raise Stop(REFUSED, f"two assets share a file name: {', '.join(names)}")

    # The dashboard archive comes first (US-17, ADR-0062); ADR-0060's digest check below covers it.
    log(f"building the dashboard of {target[:7]} (Node, npm ci, npm run build) …")
    archive = build_dashboard(target, tag, work)
    assets.insert(0, (archive, sha256(archive)))

    log(f"{tag} on {target[:7]} ('{subject}') in {repo}")
    for path, digest in assets:
        extra = f" (dashboard, built from {target[:7]})" if path == archive else ""
        log(f"asset {path.name}: sha256 {digest}{extra}")
    confirm(f"create the Release {tag} with {len(assets)} asset(s), the annotated tag {tag}, push the tag and publish?",
            args.yes)

    try:
        with tempfile.TemporaryDirectory() as tmp:
            notes_file = Path(tmp) / "notes.md"
            notes_file.write_text(notes + "\n")
            message_file = Path(tmp) / "tag.txt"
            message_file.write_text(f"{tag}\n\n{notes}\n")

            created = gh("release", "create", tag, "--repo", repo, "--draft", "--target", target, "--title", tag,
                         "--notes-file", str(notes_file), *(str(path) for path, _ in assets), check=False)
            if created.returncode != 0:
                raise Stop(FAILED, f"gh release create failed: {created.stderr.strip()}")
            log(f"draft Release {tag} created")

            ident = release_id(repo, tag)
            if ident is None:
                raise Stop(FAILED, f"the draft Release {tag} cannot be read back")
            reported = asset_digests(repo, ident)
            problems = [f"{path.name}: digest {reported.get(path.name) or 'missing'}, local sha256:{digest}"
                        for path, digest in assets if reported.get(path.name) != f"sha256:{digest}"]
            problems += [f"{extra}: not in the asset list" for extra in sorted(set(reported) - set(names))]
            if problems:
                raise Stop(FAILED, "asset check failed – " + "; ".join(problems))
            if assets:
                log(f"{len(assets)} asset digest(s) match")

            # --cleanup=verbatim: the default cleanup strips the notes' "### Added" lines as comments.
            git("tag", "-a", "--cleanup=verbatim", "-F", str(message_file), tag, target)
        if git("cat-file", "-t", tag) != "tag":
            raise Stop(FAILED, f"{tag} is not an annotated tag")
        pushed = run("git", "push", "--quiet", remote, f"refs/tags/{tag}", check=False)
        if pushed.returncode != 0:
            raise Stop(FAILED, f"pushing {tag} failed: {pushed.stderr.strip()}")
    except (Stop, subprocess.CalledProcessError) as exc:
        # Any failure between the draft and the pushed tag leaves nothing behind (ADR-0060).
        reason = str(exc) if isinstance(exc, Stop) else f"{' '.join(exc.cmd[:3])} failed: {(exc.stderr or '').strip()}"
        tag_left = "no tag left"
        if git_ok("rev-parse", "-q", "--verify", f"refs/tags/{tag}"):  # absent before the step (checked above)
            deleted = run("git", "tag", "-d", tag, check=False)
            if deleted.returncode != 0:
                tag_left = f"delete the local tag by hand (git tag -d {tag}: {deleted.stderr.strip()})"
        left = "no draft left" if delete_draft(repo, tag) else f"delete the draft by hand ({RUNBOOK})"
        raise Stop(FAILED, f"{reason}; {tag_left}, {left} – then rerun from the start") from None
    log(f"annotated tag {tag} pushed to {remote}")

    published = gh("release", "edit", tag, "--repo", repo, "--draft=false", "--verify-tag", check=False)
    if published.returncode != 0:
        raise Stop(PUBLISH_FAILED, f"publishing the draft failed: {published.stderr.strip()}; the tag {tag} and the "
                                   f"draft stay – publish it by hand ({RUNBOOK}, 'Publish a draft by hand')")
    view = gh("release", "view", tag, "--repo", repo, "--json", "isDraft,tagName", check=False)
    state = json.loads(view.stdout) if view.returncode == 0 and view.stdout.strip() else {}
    if state.get("isDraft") is not False or state.get("tagName") != tag:
        raise Stop(PUBLISH_FAILED, f"the Release {tag} does not read back as published ({state}); see {RUNBOOK}")
    log(f"published the Release {tag}")
    close_issues(repo, records, name)
    return DONE


def hotfix_notes(remote: str, repo: str, name: str) -> str:
    """The notes of a patch after a hotfix (ADR-0085): the version is the next patch of main's last tag, main holds
    only hotfix squash commits since it, and the section on develop names each hotfix's pull request."""
    tag = last_tag(remote)
    expected = fmt(next_patch(parse_version(tag)))
    if name != expected:
        raise Stop(REFUSED, f"v{name} is not the next patch of {tag} (v{expected}); publish --hotfix releases only "
                            "that (ADR-0085)")
    hotfixes = hotfix_commits(remote, tag, repo)
    notes = section(show(f"{remote}/develop", CHANGELOG) or "", name)
    if not notes:
        raise Stop(REFUSED, f"{CHANGELOG} on {remote}/develop has no notes for [{name}]; merge the release-prep pull "
                            f"request 'chore(release): #<issue> v{name}' into develop first ({RUNBOOK})")
    missing = [h for h in hotfixes if not re.search(rf"#{h.pr}\b", notes)]
    if missing:
        names = ", ".join(f"#{h.issue} (#{h.pr}, {h.sha[:7]})" for h in missing)
        raise Stop(REFUSED, f"the section [{name}] on {remote}/develop does not name the hotfix(es) {names} on "
                            f"{remote}/main; add them through a pull request into develop first (ADR-0085)")
    return notes


def close_issues(repo: str, records: str, name: str) -> None:
    """Close the release issue and, on a minor release, the issues of the epic rows that are done (core ADR-0076).
    `records` is the revision holding the release-prep commit and its roadmap: the release merge commit, or develop
    for a patch after a hotfix (ADR-0085). A failure is a warning: the release stands, and the router's consistency
    check lists the open issue."""
    where = records[:7] if re.fullmatch(r"[0-9a-f]{40}", records) else records
    numbers: list[int] = []
    try:
        found = consistency.release_issue(Path("."), records, name)
    except consistency.Unavailable as error:
        log(f"warning: {error}; close the release issue by hand")
    else:
        if found is not None:
            numbers.append(found)
        else:
            log(f"warning: no commit 'chore(release): #<issue> v{name}' on {where}; close the release issue by hand")
    older = [v for v in consistency.changelog_versions(show(records, CHANGELOG) or "") if v < parse_version(name)]
    if consistency.closes_epic(parse_version(name), older[-1] if older else None):
        text = show(records, ROADMAP) or ""
        items, _ = roadmap_rules.parse_items(roadmap_rules.sections(text.splitlines()))
        numbers += [item.issue for item in items if roadmap_rules.is_epic(item) and item.state == "done"
                    and item.issue is not None and item.issue not in numbers]
    for number in numbers:
        view = gh("issue", "view", str(number), "--repo", repo, "--json", "state", "--jq", ".state", check=False)
        if view.returncode == 0 and view.stdout.strip() != "OPEN":
            continue
        closed = gh("issue", "close", str(number), "--repo", repo, "--comment", f"Released in v{name}.", check=False)
        if closed.returncode == 0:
            log(f"closed #{number}")
        else:
            log(f"warning: could not close #{number}: {closed.stderr.strip()}; close it by hand")


# --- notes ----------------------------------------------------------------------------------

def notes(args: argparse.Namespace) -> int:
    remote, repo = args.remote, gh_repo(args)
    name = fmt(parse_version(args.version))
    tag = f"v{name}"
    git("fetch", "--quiet", "--tags", remote, "main")
    text = release_notes_at(f"{remote}/main", name)
    view = gh("release", "view", tag, "--repo", repo, "--json", "isDraft,tagName", check=False)
    if view.returncode != 0:
        raise Stop(REFUSED, f"no Release {tag} in {repo}; publish creates one")
    if not tag_exists(remote, tag):
        raise Stop(REFUSED, f"no tag {tag}; the notes step only edits an existing Release")
    log(f"set the notes of the Release {tag} in {repo} to the section [{name}] of {CHANGELOG} on {remote}/main")
    confirm(f"replace the notes of the Release {tag}? (the tag is not touched)", args.yes)
    with tempfile.TemporaryDirectory() as tmp:
        notes_file = Path(tmp) / "notes.md"
        notes_file.write_text(text + "\n")
        edited = gh("release", "edit", tag, "--repo", repo, "--notes-file", str(notes_file), check=False)
    if edited.returncode != 0:
        raise Stop(FAILED, f"gh release edit failed: {edited.stderr.strip()}")
    log(f"notes of the Release {tag} updated")
    return DONE


# --- command line ---------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(prog="release.py", description=__doc__.splitlines()[0],
                                   formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    commands = main.add_subparsers(dest="command", required=True)

    def common(sub: argparse.ArgumentParser) -> None:
        sub.add_argument("--remote", default="origin", help="the remote of the core repository (default origin)")

    sub = commands.add_parser("prepare", help="compute the version and commit its CHANGELOG.md section")
    sub.add_argument("--issue", type=int, required=True, help="the release's Task issue (for example 204)")
    sub.add_argument("--version", help="a version at least the computed one (default: the computed one)")
    sub.add_argument("--repo-url", help="https://github.com/<owner>/<name> for the compare link (default: from the remote)")
    sub.add_argument("--hotfix", action="store_true",
                     help="a patch release from main after a hotfix (ADR-0085); run from a develop checkout")
    common(sub)
    sub.set_defaults(func=prepare)

    sub = commands.add_parser("release-branch",
                              help="create the release branch: develop plus a merge of main with develop's tree (#635)")
    sub.add_argument("--issue", type=int, required=True, help="the release's Task issue")
    sub.add_argument("--version", required=True, help="the version the release-prep pull request wrote")
    common(sub)
    sub.set_defaults(func=release_branch)

    sub = commands.add_parser("pr-body", help="print the release pull request description")
    sub.add_argument("--issue", type=int, required=True)
    sub.add_argument("--version", required=True)
    sub.add_argument("--ref", help="revision to read CHANGELOG.md and the template from (default <remote>/develop)")
    common(sub)
    sub.set_defaults(func=pr_body)

    for name, func, text in (("publish", publish, "draft Release, digests, annotated tag, push, publish"),
                             ("notes", notes, "set an existing Release's notes from CHANGELOG.md on main")):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("--version", required=True)
        if name == "publish":
            sub.add_argument("--asset", action="append", default=[], help="a file to attach (repeatable)")
            sub.add_argument("--hotfix", action="store_true",
                             help="tag the tip of main after a hotfix, with the notes from develop (ADR-0085)")
        sub.add_argument("--yes", action="store_true", help="the maintainer already confirmed in this session")
        sub.add_argument("--repo", help="<owner>/<name> on GitHub (default: from the remote)")
        common(sub)
        sub.set_defaults(func=func)
    return main


def main(argv: list[str] | None = None) -> int:
    try:
        args = parser().parse_args(argv)
    except SystemExit as exc:
        return USAGE if exc.code not in (0, None) else DONE
    try:
        return args.func(args)
    except Stop as stop:
        print(f"release: error: {stop}", file=sys.stderr)
        return stop.code


if __name__ == "__main__":
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    sys.exit(main())
