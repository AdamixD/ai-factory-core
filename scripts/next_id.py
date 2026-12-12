#!/usr/bin/env python3
"""next_id – the next free document ID across parallel branches (core ADR-0069, ADR-0119).

Usage: python3 scripts/next_id.py [--kind ADR|FR|NFR|CR|E|US|T] [--json] [--offline] [--root DIR]

Parallel branches used to take the same next ADR, FR, CR or roadmap number; union merge keeps
both rows (ADR-0003) and CI saw the clash only after the merge train updated the second branch.
This prints, per kind, one above the highest ID found in:
- `origin/develop` (or the local `develop` when there is no remote branch),
- this working tree and every other worktree of the clone (uncommitted files too),
- every local branch, except `develop`, `main`, a branch merged into the base and one whose
  upstream is gone (its pull request ended),
- every remote branch: the live list from GitHub (`gh api …/branches`), else the fetched
  `refs/remotes/origin/*` (offline, `gh` missing or failing),
- the head of every open pull request (`gh pr list`).
A branch counts the ADR files and the registers (`docs/requirements/requirements.md`,
`docs/requirements/changes.md`, `docs/roadmap.md`) it changes against the base; a head that is
not in the clone is read with `gh api`. Every ID above the base's highest is listed with where it
lives (the branch, its pull request, the working tree), and an ID found in two places is a
warning: one of them renumbers before merging. Only a clone elsewhere that has not pushed yet stays
invisible. Deprecated rows, dropped items and rejected ADRs keep their IDs.

Never writes. Exit 0; 2 outside a git repository or on an ADR file name git quotes even with
core.quotepath=off (#203 E-3).
Standard library only; products receive this file as a managed copy, with scripts/ci/process_rules.py.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # never leave __pycache__ in a product's scripts/ci
sys.path.insert(0, str(Path(__file__).resolve().parent / "ci"))
import process_rules  # noqa: E402  (paths from git: core.quotepath=off, #203 E-3)

ADR_DIR = "docs/adr"
REGISTER = "docs/requirements/requirements.md"
CHANGES = "docs/requirements/changes.md"
ROADMAP = "docs/roadmap.md"
FILES = (REGISTER, CHANGES, ROADMAP)
BASE = "develop"
REMOTE = "origin"
NOT_WORK = {BASE, "main", "HEAD"}  # branches that hold no one's new IDs
HERE = "working tree"
GH_TIMEOUT = 20
PR_LIMIT = 200
ADR_PATH = re.compile(r"(?:^|/)ADR-(\d{4})-[^/]*\.md$")
# kind -> (file, row pattern of its first cell, width of the number, prefix)
KINDS: dict[str, tuple[str, re.Pattern[str], int, str]] = {
    "FR": (REGISTER, re.compile(r"^\|\s*FR-(\d+)\s*\|", re.M), 2, "FR-"),
    "NFR": (REGISTER, re.compile(r"^\|\s*NFR-(\d+)\s*\|", re.M), 2, "NFR-"),
    "CR": (CHANGES, re.compile(r"^\|\s*CR-(\d+)\s*\|", re.M), 3, "CR-"),
    "E": (ROADMAP, re.compile(r"^\|\s*E(\d+)\s*\|", re.M), 0, "E"),
    "US": (ROADMAP, re.compile(r"^\|\s*US-(\d+)[a-z]?\s*\|", re.M), 2, "US-"),
    "T": (ROADMAP, re.compile(r"^\|\s*T-(\d+)[a-z]?\s*\|", re.M), 2, "T-"),
}
ORDER = ("ADR", "FR", "NFR", "CR", "E", "US", "T")
Ids = dict[str, set[int]]


class NotARepository(Exception):
    pass


def git(*args: str, cwd: str | Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd)


def gh(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT)


def label(kind: str, number: int) -> str:
    if kind == "ADR":
        return f"ADR-{number:04d}"
    _, _, width, prefix = KINDS[kind]
    return f"{prefix}{number:0{width}d}" if width else f"{prefix}{number}"


def ids_of(adr_names: list[str], texts: dict[str, str]) -> Ids:
    """The IDs in ADR file names and register texts."""
    ids: Ids = {"ADR": {int(m.group(1)) for name in adr_names if (m := ADR_PATH.search(name))}}
    for kind, (file, pattern, _, _) in KINDS.items():
        ids[kind] = {int(n) for n in pattern.findall(texts.get(file, ""))}
    return ids


class Ledger:
    """Every ID found, where it lives (a place: a branch, a pull request, a worktree) and the base's highest."""

    def __init__(self) -> None:
        self.base: Ids = {kind: set() for kind in ORDER}
        self.at: dict[str, dict[int, list[str]]] = {kind: {} for kind in ORDER}  # kind -> number -> place keys
        self.labels: dict[str, str] = {}
        self.heads: dict[str, set[str]] = {}  # place key -> commits in the clone that it was read at

    def add(self, key: str, ids: Ids, sha: str | None = None) -> None:
        if sha:
            self.heads.setdefault(key, set()).add(sha)
        for kind, numbers in ids.items():
            for number in numbers:
                keys = self.at[kind].setdefault(number, [])
                if key not in keys:
                    keys.append(key)

    def name(self, key: str) -> str:
        return self.labels.get(key, key)

    def highest(self, kind: str) -> tuple[int, str | None]:
        if not self.at[kind]:
            return 0, None
        number = max(self.at[kind])
        return number, self.name(self.at[kind][number][0])

    def taken(self, kind: str) -> list[tuple[int, list[str]]]:
        """IDs above the base's highest, each with the places that hold it."""
        floor = max(self.base[kind], default=0)
        return [(n, keys) for n, keys in sorted(self.at[kind].items()) if n > floor]

    def clash(self, kind: str, number: int, keys: list[str], reader: "Reader") -> bool:
        """Whether the places holding one ID are separate work: no two of them share the commit
        that holds it (the same head, or a common ancestor that has it: a branch made from another)."""
        groups: list[set[str]] = []
        for key in keys:
            joined = [g for g in groups if any(self.same_work(key, other, kind, number, reader) for other in g)]
            merged = {key}.union(*joined)
            groups = [g for g in groups if g not in joined] + [merged]
        return len(groups) > 1

    def same_work(self, one: str, other: str, kind: str, number: int, reader: "Reader") -> bool:
        for a in self.heads.get(one, ()):
            for b in self.heads.get(other, ()):
                # the commit both share must hold the ID: two worktrees on one commit that each wrote it
                # uncommitted are separate work
                common = a if a == b else git("merge-base", a, b).stdout.strip()
                if common and number in reader.commit(common, "merge base")[kind]:
                    return True
        return False


class Reader:
    """Reads the IDs a commit adds against the base; a commit not in the clone is read through GitHub."""

    def __init__(self, base: str | None) -> None:
        self.base = base
        self.cache: dict[str, Ids] = {}
        self.warnings: list[str] = []

    def local(self, sha: str) -> bool:
        return git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0

    def commit(self, sha: str, where: str) -> Ids:
        if sha not in self.cache:
            try:
                if self.base is None:
                    changed = process_rules.git_paths("ls-tree", "-r", "--name-only", sha, "--", ADR_DIR, *FILES)
                else:
                    changed = process_rules.git_paths("diff", "--name-only", "--no-renames",
                                                      f"{self.base}...{sha}", "--", ADR_DIR, *FILES)
            except subprocess.CalledProcessError:
                self.warnings.append(f"{where}: its changes could not be read; skipped")
                changed = []
            texts = {}
            for file in FILES:
                if file in changed and (shown := git("show", f"{sha}:{file}")).returncode == 0:
                    texts[file] = shown.stdout
            self.cache[sha] = ids_of(changed, texts)
        return self.cache[sha]

    def remote(self, sha: str, paths: list[str], where: str) -> Ids:
        """A head that is not in the clone: the paths it changes, its registers through `gh api`."""
        texts = {}
        for file in FILES:
            if file not in paths:
                continue
            try:
                shown = gh("api", "-H", "Accept: application/vnd.github.raw",
                           f"repos/{{owner}}/{{repo}}/contents/{file}?ref={sha}")
            except subprocess.TimeoutExpired:
                shown = None
            if shown is None or shown.returncode != 0:
                self.warnings.append(f"{where}: {file} at its head could not be read; skipped")
                continue
            texts[file] = shown.stdout
        return ids_of(paths, texts)

    def tree(self, root: Path) -> Ids:
        adr_dir = root / ADR_DIR
        names = [p.name for p in adr_dir.iterdir()] if adr_dir.is_dir() else []
        texts = {file: (root / file).read_text(encoding="utf-8") for file in FILES if (root / file).is_file()}
        return ids_of(names, texts)


def base_ref() -> str | None:
    for ref in (f"{REMOTE}/{BASE}", BASE):
        if git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0:
            return ref
    return None


def read_base(ledger: Ledger, ref: str) -> None:
    try:
        listed = process_rules.git_paths("ls-tree", "--name-only", f"{ref}:{ADR_DIR}")
    except subprocess.CalledProcessError:
        listed = []  # no docs/adr on the base
    texts = {}
    for file in FILES:
        shown = git("show", f"{ref}:{file}")
        if shown.returncode == 0:
            texts[file] = shown.stdout
    ledger.base = ids_of(listed, texts)
    ledger.labels[ref] = ref
    ledger.add(ref, ledger.base)


def refs(prefix: str, base: str | None) -> list[tuple[str, str, str]]:
    """(name without the prefix, sha, upstream track) of the refs under prefix not merged into the base."""
    merged = [f"--no-merged={base}"] if base else []
    strip = prefix.rstrip("/").count("/") + 1
    listed = git("for-each-ref", *merged, f"--format=%(refname:lstrip={strip})%00%(objectname)%00%(upstream:track)", prefix)
    return [tuple(line.split("\0")) for line in listed.stdout.splitlines() if line]  # type: ignore[misc]


def worktrees() -> list[tuple[Path, str | None, str | None]]:
    """(path, branch or None when detached, HEAD commit) of every worktree of the clone."""
    listed = git("worktree", "list", "--porcelain")
    found: list[tuple[Path, str | None, str | None]] = []
    path, branch, head = None, None, None
    for line in [*listed.stdout.splitlines(), ""]:
        if line.startswith("worktree "):
            path, branch, head = Path(line[len("worktree "):]), None, None
        elif line.startswith("HEAD "):
            head = line[len("HEAD "):]
        elif line.startswith("branch refs/heads/"):
            branch = line[len("branch refs/heads/"):]
        elif not line and path is not None:
            found.append((path, branch, head))
            path = None
    return found


def pull_requests() -> tuple[list[dict] | None, str | None, list[str]]:
    """Open pull requests: (the list or None, why it could not be read, warnings)."""
    try:
        listed = gh("pr", "list", "--state", "open", "--limit", str(PR_LIMIT), "--json",
                    "number,headRefName,headRefOid,isCrossRepository,files")
    except FileNotFoundError:
        return None, "gh is not installed", []
    except subprocess.TimeoutExpired:
        return None, "gh timed out", []
    if listed.returncode != 0:
        return None, f"gh pr list failed: {(listed.stderr.strip().splitlines() or ['no message'])[0]}", []
    try:
        pulls = json.loads(listed.stdout)
    except json.JSONDecodeError:
        return None, "unexpected gh output", []
    warnings = [f"{PR_LIMIT} open pull requests listed, the limit: later ones were not read"] if len(pulls) >= PR_LIMIT else []
    return sorted(pulls, key=lambda p: p["number"]), None, warnings


def remote_branches() -> dict[str, str] | None:
    """Branch name -> head SHA of the remote's live branches, or None when GitHub cannot be read."""
    try:
        listed = gh("api", "--paginate", "repos/{owner}/{repo}/branches?per_page=100",
                    "--jq", '.[] | .commit.sha + " " + .name')
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if listed.returncode != 0:
        return None
    pairs = (line.split(" ", 1) for line in listed.stdout.splitlines() if " " in line)
    return {name: sha for sha, name in pairs}


def compare_paths(sha: str) -> list[str] | None:
    """The paths a remote head changes against the base, through GitHub."""
    try:
        listed = gh("api", f"repos/{{owner}}/{{repo}}/compare/{BASE}...{sha}", "--jq", ".files[].filename")
    except subprocess.TimeoutExpired:
        return None
    return listed.stdout.splitlines() if listed.returncode == 0 else None


def collect(offline: bool) -> dict:
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        raise NotARepository("not a git repository")
    ledger = Ledger()
    base = base_ref()
    if base is not None:
        read_base(ledger, base)
    reader = Reader(base)
    pulls, unread, warnings = (None, "offline", []) if offline else pull_requests()

    current = git("branch", "--show-current").stdout.strip() or "HEAD"
    keys: dict[int, str] = {}  # pull request -> its place key
    numbers: dict[str, list[int]] = {}  # place key -> its open pull requests (one head may have several)
    for pull in pulls or []:
        key = f"#{pull['number']}" if pull.get("isCrossRepository") or not pull.get("headRefName") else pull["headRefName"]
        keys[pull["number"]] = key
        numbers.setdefault(key, []).append(pull["number"])
    for key, listed in numbers.items():
        ledger.labels[key] = key if key.startswith("#") else f"{key} ({', '.join(f'#{n}' for n in listed)})"
    ledger.labels[current] = HERE

    # this working tree, its branch's commits
    head = git("rev-parse", "--verify", "--quiet", "HEAD^{commit}").stdout.strip() or None
    ledger.add(current, reader.tree(Path(".")), head)
    # local branches and the other worktrees
    gone = {name for name, _, track in refs("refs/heads/", None) if track == "[gone]"}
    for name, sha, _ in refs("refs/heads/", base):
        if name not in NOT_WORK and name not in gone:
            ledger.add(name, reader.commit(sha, name), sha)
    here = Path(git("rev-parse", "--show-toplevel").stdout.strip()).resolve()
    for path, branch, its_head in worktrees():
        if branch is None or branch in gone or path.resolve() == here or not path.is_dir():
            continue
        try:  # its files only, read-only: another session's worktree is never locked or changed
            ledger.add(branch, reader.tree(path), its_head)
        except (OSError, UnicodeDecodeError):
            reader.warnings.append(f"worktree {path}: could not be read; skipped")
    # open pull requests
    for pull in pulls or []:
        key = keys[pull["number"]]
        paths = [entry.get("path", "") for entry in pull.get("files") or []]
        sha = pull["headRefOid"]
        if reader.local(sha):
            ledger.add(key, reader.commit(sha, ledger.name(key)), sha)
        else:
            ledger.add(key, reader.remote(sha, paths, ledger.name(key)))
    # remote branches: live from GitHub, else the fetched ones
    live = None if offline or unread else remote_branches()
    if live is None:
        if not offline and not unread:
            warnings.append("remote branches could not be listed on GitHub: the fetched ones were read")
        live = {name: sha for name, sha, _ in refs(f"refs/remotes/{REMOTE}/", base)}
        branches = "fetched"
    else:
        branches = "github"
    for name, sha in sorted(live.items()):
        if name in NOT_WORK or name in numbers:
            continue  # a pull request's head was read above
        if reader.local(sha):
            ledger.add(name, reader.commit(sha, name), sha)
        else:
            paths = compare_paths(sha)
            if paths is None:
                reader.warnings.append(f"{name}: its changes could not be read on GitHub; skipped")
                continue
            ledger.add(name, reader.remote(sha, paths, name))

    result = {}
    for kind in ORDER:
        number, source = ledger.highest(kind)
        result[kind] = {"highest": label(kind, number) if number else None, "next": label(kind, number + 1),
                        "source": source,
                        "taken": [{"id": label(kind, n), "on": [ledger.name(k) for k in keys],
                                   "clash": ledger.clash(kind, n, keys, reader)} for n, keys in ledger.taken(kind)]}
    return {"base": base, "ids": result, "pull_requests": unread is None, "unread": unread,
            "remote_branches": branches, "warnings": warnings + reader.warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kind", choices=ORDER, help="print only this kind")
    parser.add_argument("--json", action="store_true", help="print a JSON document")
    parser.add_argument("--offline", action="store_true", help="do not read GitHub (open pull requests, live branches)")
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root (default: .)")
    args = parser.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as error:
        print(f"next_id: cannot enter {args.root}: {error.strerror}", file=sys.stderr)
        return 2
    try:
        state = collect(args.offline)
    except (NotARepository, process_rules.QuotedPath) as error:
        print(f"next_id: {error}", file=sys.stderr)
        return 2
    except FileNotFoundError as error:
        if error.filename != "git":
            raise
        print("next_id: git is not installed", file=sys.stderr)
        return 2
    kinds = [args.kind] if args.kind else list(ORDER)
    state["ids"] = {kind: state["ids"][kind] for kind in kinds}
    clashes = [entry for kind in kinds for entry in state["ids"][kind]["taken"] if entry["clash"]]
    notes = [f"{clash['id']} is taken by separate work on {', '.join(clash['on'])}: all but one renumber before merging"
             for clash in clashes]
    if args.json:
        print(json.dumps(state, indent=2, sort_keys=True))
    else:
        for note in notes:  # first, so that an agent reading only the result sees it
            print(f"clash: {note}")
        for kind in kinds:
            entry = state["ids"][kind]
            seen = f"highest {entry['highest']} on {entry['source']}" if entry["highest"] else "none yet"
            print(f"{entry['next']}  ({seen})")
            for taken in entry["taken"]:
                print(f"  {taken['id']} taken on {', '.join(taken['on'])}")
    for note in notes:
        print(f"warning: {note}", file=sys.stderr)
    if not args.json:
        for warning in state["warnings"]:
            print(f"warning: {warning}", file=sys.stderr)
        if state["unread"]:
            print(f"open pull requests and live remote branches not read: {state['unread']}", file=sys.stderr)
        if state["base"] is None:
            print(f"neither {REMOTE}/{BASE} nor {BASE} exists: only branches and worktrees were read", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
