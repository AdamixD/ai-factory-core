#!/usr/bin/env python3
"""tracker-sync: the one writer to the Jira project of the overlay (FR-49, ADR-0078; spec 424).

A deterministic script without an LLM that never writes to the repository. It reads
`external-tracker` and the `jira:` block of `.factory/factory.yaml` (the rules of US-34, spec 416)
and does nothing without `external-tracker: jira`. Otherwise it calls Jira only through the
gateway `https://api.atlassian.com/ex/jira/<cloudId>` (the cloudId from the site's tenant
information) with the platform account's scoped token `JIRA_TOKEN`: Bearer, or Basic
`JIRA_USER:JIRA_TOKEN` when `JIRA_USER` is set. The token is never printed (GR-SEC-004).

Modes:
  bootstrap  check the Jira project before the overlay writes to it: the states per issue type,
             the issue types' hierarchy levels, the account's permissions, the resolutions, the
             link type "relates to" and the token's scope (ADR-0078, ADR-0079, ADR-0081);
             stops with the list of gaps
  project    projection after a push to develop or main (spec 429): one registered ticket per E,
             US- and T- roadmap row and per Bug issue, created when missing; writes only to the
             tickets whose computed state, summary or fixVersion differs from the register
  full       the same for every registered ticket, read from Jira: corrections of manual moves
             with the fuse, label ownership (ADR-0079, ADR-0081)

The projection reads GitHub (GITHUB_TOKEN or GH_TOKEN, read access to issues and pull requests;
GITHUB_REPOSITORY or the origin remote) and git under --root (main, develop, tags) before any Jira
call. --dry-run sends no write to Jira and lists the writes it would make; `bootstrap` then skips
its write probe ("not checked").

Usage:
  tracker_sync.py --mode {bootstrap,project,full} [--dry-run] [--root DIR] [--json] [--report FILE]
  tracker_sync.py --print-tracker [--root DIR]     # none | jira (the workflow's profile job)

Exit code: 0 ok, 1 gaps (bootstrap) or an open alarm (project, full), 2 configuration, usage or
connection error.
Standard library only; managed into every product (stacks/common/stack.yaml).
"""

from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Mapping

PROFILE = Path(".factory/factory.yaml")
GATEWAY = "https://api.atlassian.com"
TIMEOUT = 30  # seconds per request
ATTEMPTS = 4  # one request and at most 3 retries on 429, 5xx or a network error
RETRY_AFTER_MAX = 60  # seconds; a longer Retry-After is capped

# The profile rules of US-34, mirrored from generator/factory/profile.py (the bot runs without the
# generator); generator/tests/test_tracker_sync_profile.py keeps them equal.
TRACKERS = ("none", "jira")
JIRA_KEYS = ("site", "project", "label")
TECHNICAL_LABELS = ("af-intake", "af-wrong-product", "af-outside-repo")
LABEL_MAX = 255
LABEL = re.compile(r"af-[a-z0-9]+(?:-[a-z0-9]+)*")
JIRA_SITE = re.compile(r"https://[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.atlassian\.net")
JIRA_PROJECT = re.compile(r"[A-Z][A-Z0-9_]{1,9}")

# What bootstrap requires (ADR-0078, ADR-0079, ADR-0081; spec 424 Clarifications).
STATES = ("New", "Refining", "Ready for AI Intake Review", "AI Intake Review", "Approved Backlog",
          "To Do", "In Progress", "In Review", "Ready for Deployment", "Done")
BOT_TYPES = {"Epic": 1, "Story": 0, "Task": 0, "Bug": 0}  # the types the bot creates -> hierarchy level
INTAKE_TYPE = "Initiative"  # recommended for people; Task is the fallback (ADR-0079)
PERMISSIONS = ("BROWSE_PROJECTS", "CREATE_ISSUES", "EDIT_ISSUES", "TRANSITION_ISSUES", "RESOLVE_ISSUES",
               "LINK_ISSUES", "ADD_COMMENTS")
ADMIN_PERMISSIONS = ("ADMINISTER", "ADMINISTER_PROJECTS")
RESOLUTIONS = ("Done", "Won't Do", "Duplicate")
LINK = "relates to"
SCOPES = ("read:jira-work", "write:jira-work", "read:jira-user")

# Every Jira operation the bot calls: name -> (method, path template, read | write). The client,
# the fake Jira, the pinned OpenAPI extract and the contract test share this one list.
OPERATIONS: dict[str, tuple[str, str, str]] = {
    "myself": ("GET", "/rest/api/3/myself", "read"),
    "project": ("GET", "/rest/api/3/project/{projectIdOrKey}", "read"),
    "statuses": ("GET", "/rest/api/3/project/{projectIdOrKey}/statuses", "read"),
    "createmeta": ("GET", "/rest/api/3/issue/createmeta/{projectIdOrKey}/issuetypes", "read"),
    "mypermissions": ("GET", "/rest/api/3/mypermissions", "read"),
    "resolutions": ("GET", "/rest/api/3/resolution/search", "read"),
    "linktypes": ("GET", "/rest/api/3/issueLinkType", "read"),
    "search": ("POST", "/rest/api/3/search/jql", "read"),
    "create_issue": ("POST", "/rest/api/3/issue", "write"),
    # the projection (spec 429)
    "get_issue": ("GET", "/rest/api/3/issue/{issueIdOrKey}", "read"),
    "edit_issue": ("PUT", "/rest/api/3/issue/{issueIdOrKey}", "write"),
    "transitions": ("GET", "/rest/api/3/issue/{issueIdOrKey}/transitions", "read"),
    "do_transition": ("POST", "/rest/api/3/issue/{issueIdOrKey}/transitions", "write"),
    "add_comment": ("POST", "/rest/api/3/issue/{issueIdOrKey}/comment", "write"),
    "remote_link": ("POST", "/rest/api/3/issue/{issueIdOrKey}/remotelink", "write"),
    "set_issue_property": ("PUT", "/rest/api/3/issue/{issueIdOrKey}/properties/{propertyKey}", "write"),
    "get_user_property": ("GET", "/rest/api/3/user/properties/{propertyKey}", "read"),
    "set_user_property": ("PUT", "/rest/api/3/user/properties/{propertyKey}", "write"),
    "versions": ("GET", "/rest/api/3/project/{projectIdOrKey}/versions", "read"),
}


class ConfigError(Exception):
    """The profile, the environment or the command line is wrong (exit 2)."""


class TrackerError(Exception):
    """Jira or its tenant information cannot be reached or answers unusably (exit 2)."""


# --- profile ------------------------------------------------------------------


@dataclass(frozen=True)
class Target:
    site: str  # https://<name>.atlassian.net
    project: str  # project key
    label: str  # the repository's exact Jira label


def _scalar(raw: str) -> str:
    raw = raw.strip()
    if raw and raw[0] in "\"'":
        end = raw.find(raw[0], 1)
        if end < 0:
            raise ConfigError(f"{PROFILE}: unterminated string {raw!r}")
        return raw[1:end]
    return re.sub(r"(^|\s+)#.*$", "", raw).strip()


def label_error(label: str) -> str | None:
    """The first rule of ADR-0079 and spec 416 FR-005 that a repository label breaks, or None."""
    if len(label) > LABEL_MAX:
        return f"has {len(label)} characters; Jira allows at most {LABEL_MAX}"
    if ":" in label:
        return "must not contain a colon (colons break JQL, ADR-0079)"
    if label in TECHNICAL_LABELS:
        return f"is one of the platform's technical labels ({', '.join(TECHNICAL_LABELS)}; ADR-0079)"
    if not label.startswith("af-"):
        return "must start with af- (ADR-0079)"
    if label != label.lower():
        return "must be lower-case"
    if not LABEL.fullmatch(label):
        return "must be af- and lower-case kebab-case: letters and digits joined by single hyphens, as in af-invoices"
    return None


def profile_errors(text: str) -> tuple[str, dict[str, str], list[str]]:
    """(tracker, jira values, errors) of a profile's text, with the rules of US-34."""
    top: dict[str, str] = {}
    block: dict[str, str] = {}
    errors: list[str] = []
    section = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        match = re.match(r"^\s*([A-Za-z0-9_.-]+):(?:\s+(.*))?$", line.rstrip())
        if indent == 0:
            section = match.group(1) if match else None
            if section in ("external-tracker", "jira"):
                try:
                    top[section] = _scalar(match.group(2) or "")
                except ConfigError as exc:
                    errors.append(str(exc))
            continue
        if section != "jira":
            continue
        if indent != 2 or not match or top.get("jira"):
            errors.append(f"{PROFILE}:{number}: jira must be a block of site, project and label, one key per line "
                          "indented by 2")
            continue
        try:
            block[match.group(1)] = _scalar(match.group(2) or "")
        except ConfigError as exc:
            errors.append(str(exc))
    tracker = "none"
    if "external-tracker" in top:
        value = top["external-tracker"]
        if value in TRACKERS:
            tracker = value
        else:
            errors.append(f"{PROFILE}: external-tracker must be none | jira, not {value!r} (ADR-0078)")
    if tracker != "jira":
        if "jira" in top:
            errors.append(f"{PROFILE}: jira is allowed only with `external-tracker: jira` (ADR-0078)")
        return tracker, {}, errors
    if "jira" not in top:
        errors.append(f"{PROFILE}: jira: is required with external-tracker: jira (site, project and label; ADR-0078)")
        return tracker, {}, errors
    for key in block:
        if key not in JIRA_KEYS:
            errors.append(f"{PROFILE}: unknown key jira.{key} (known: {', '.join(JIRA_KEYS)})")
    values = {key: block[key] for key in JIRA_KEYS if block.get(key)}
    for key in JIRA_KEYS:
        if key not in values:
            errors.append(f"{PROFILE}: jira.{key} is required with external-tracker: jira (ADR-0078)")
    if "site" in values and not JIRA_SITE.fullmatch(values["site"]):
        errors.append(f"{PROFILE}: jira.site {values['site']!r} must be https://<name>.atlassian.net "
                      "(a lower-case name, no path, port or trailing slash; Jira Cloud)")
    if "project" in values and not JIRA_PROJECT.fullmatch(values["project"]):
        errors.append(f"{PROFILE}: jira.project {values['project']!r} must be a Jira project key: an upper-case letter "
                      "followed by 1-9 upper-case letters, digits or underscores")
    if "label" in values:
        problem = label_error(values["label"])
        if problem:
            errors.append(f"{PROFILE}: jira.label {values['label']!r} {problem}")
    return tracker, values, errors


def read_target(root: Path) -> Target | None:
    """The Jira target of the repository at `root`, or None while the overlay is off (FR-49)."""
    path = root / PROFILE
    if not path.is_file():
        raise ConfigError(f"{path} not found: give --root a repository or a directory with {PROFILE}")
    tracker, values, errors = profile_errors(path.read_text(encoding="utf-8"))
    if errors:
        raise ConfigError("\n".join(errors))
    if tracker != "jira":
        return None
    return Target(values["site"], values["project"], values["label"])


# --- Jira client ----------------------------------------------------------------


@dataclass
class Response:
    status: int
    body: object  # parsed JSON, or None
    headers: dict = field(default_factory=dict)


class Jira:
    """The gateway client: only the operations of OPERATIONS, writes held back in a dry-run."""

    def __init__(self, site_url: str, gateway: str, token: str, user: str | None, dry_run: bool,
                 sleep: Callable[[float], None] = time.sleep, timeout: float = TIMEOUT):
        self.site_url = site_url.rstrip("/")
        self.gateway = gateway.rstrip("/")
        self.dry_run = dry_run
        self.sleep = sleep
        self.timeout = timeout
        self.planned: list[dict] = []  # writes a dry-run held back
        if user:
            pair = base64.b64encode(f"{user}:{token}".encode()).decode()
            self._authorization = f"Basic {pair}"
        else:
            self._authorization = f"Bearer {token}"
        self._cloud_id: str | None = None

    def __repr__(self) -> str:  # never shows the token
        return f"Jira(site_url={self.site_url!r}, dry_run={self.dry_run})"

    def cloud_id(self) -> str:
        if self._cloud_id is None:
            url = f"{self.site_url}/_edge/tenant_info"
            response = self._send("GET", url, None, authenticated=False, label="GET /_edge/tenant_info")
            body = response.body if isinstance(response.body, dict) else {}
            cloud = body.get("cloudId")
            if response.status != 200 or not isinstance(cloud, str) or not re.fullmatch(r"[0-9A-Za-z-]+", cloud):
                raise TrackerError(f"cannot read the cloudId of {self.site_url} (GET /_edge/tenant_info answered "
                                   f"{response.status})")
            self._cloud_id = cloud
        return self._cloud_id

    def call(self, name: str, params: dict | None = None, query: dict | None = None,
             body: object = None, probe: bool = False) -> Response | None:
        """One operation of OPERATIONS. A write in a dry-run is not sent and returns None; it is listed
        in `planned` unless it is a probe (bootstrap's deliberately invalid request)."""
        method, template, kind = OPERATIONS[name]
        path = template
        for key, value in (params or {}).items():
            path = path.replace("{" + key + "}", urllib.parse.quote(str(value), safe=""))
        if kind == "write" and self.dry_run:
            if not probe:
                self.planned.append({"operation": name, "method": method, "path": path, "body": body})
            return None
        url = f"{self.gateway}/ex/jira/{self.cloud_id()}{path}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        return self._send(method, url, body, authenticated=True, label=f"{method} {template}")

    def confluence_probe(self) -> Response:
        url = f"{self.gateway}/ex/confluence/{self.cloud_id()}/wiki/rest/api/space?limit=1"
        return self._send("GET", url, None, authenticated=True, label="GET /ex/confluence/…/space")

    def _send(self, method: str, url: str, body: object, *, authenticated: bool, label: str) -> Response:
        headers = {"Authorization": self._authorization} if authenticated else {}
        return _request(method, url, body, headers, label, sleep=self.sleep, timeout=self.timeout)


def _request(method: str, url: str, body: object, headers: Mapping[str, str], label: str, *,
             sleep: Callable[[float], None], timeout: float) -> Response:
    """One HTTP request with JSON in and out and the bounded retries on 429, 5xx and network errors
    (Jira and GitHub alike). A 4xx other than 429 is returned; the headers never reach a message."""
    data = json.dumps(body).encode() if body is not None else None
    sent = {"Accept": "application/json", "User-Agent": "ai-factory-tracker-sync", **headers}
    if data is not None:
        sent["Content-Type"] = "application/json"
    for attempt in range(1, ATTEMPTS + 1):
        request = urllib.request.Request(url, data=data, method=method, headers=sent)
        retry_after = None
        try:
            with urllib.request.urlopen(request, timeout=timeout) as answer:  # noqa: S310 (https or the test fakes)
                raw = answer.read()
                try:
                    return Response(answer.status, _json(raw), dict(answer.headers.items()))
                except ValueError:
                    raise TrackerError(f"{label} answered {answer.status} with a body that is not JSON") from None
        except urllib.error.HTTPError as error:
            with error:  # the error holds the open answer; close it (ResourceWarning otherwise)
                try:
                    payload = _json(error.read())
                except ValueError:  # an error page; the status says enough
                    payload = None
            if error.code != 429 and error.code < 500:
                return Response(error.code, payload, dict(error.headers.items()) if error.headers else {})
            status = f"answered {error.code}"
            retry_after = error.headers.get("Retry-After") if error.headers else None
        except OSError as error:  # URLError and TimeoutError included
            reason = getattr(error, "reason", error)
            status = f"failed ({type(reason).__name__})"
        if attempt == ATTEMPTS:
            raise TrackerError(f"{label} {status} {ATTEMPTS} times; giving up")
        sleep(_delay(retry_after, attempt))
    raise AssertionError("unreachable")


def _json(raw: bytes) -> object:
    """The parsed body, None for an empty one; ValueError for one that is not JSON."""
    return json.loads(raw) if raw else None


def _delay(retry_after: str | None, attempt: int) -> float:
    if retry_after and retry_after.strip().isdigit():
        return min(float(retry_after.strip()), RETRY_AFTER_MAX)
    return float(2 ** attempt)


# --- report ---------------------------------------------------------------------


@dataclass
class Check:
    id: str
    title: str
    facts: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    scope_refused: bool = False  # a read here was answered 401


@dataclass
class Report:
    mode: str
    target: Target
    dry_run: bool
    cloud_id: str | None = None
    checks: list[Check] = field(default_factory=list)  # bootstrap
    not_checked: list[str] = field(default_factory=list)
    planned: list[dict] = field(default_factory=list)
    facts: list[str] = field(default_factory=list)  # project and full (spec 429)
    actions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    alarms: list[str] = field(default_factory=list)

    @property
    def gaps(self) -> list[str]:
        return [gap for check in self.checks for gap in check.gaps]

    @property
    def status(self) -> str:
        return "gaps" if self.gaps else "alarms" if self.alarms else "ok"

    @property
    def projecting(self) -> bool:
        return self.mode in ("project", "full")

    def check(self, id: str, title: str) -> Check:
        found = Check(id, title)
        self.checks.append(found)
        return found

    def as_json(self) -> dict:
        answer = {
            "schema": 1,
            "mode": self.mode,
            "dry_run": self.dry_run,
            "target": {"site": self.target.site, "project": self.target.project, "label": self.target.label,
                       "cloud_id": self.cloud_id},
            "status": self.status,
        }
        if self.projecting:
            answer |= {"facts": self.facts, "actions": self.actions, "warnings": self.warnings, "alarms": self.alarms}
        else:
            answer |= {"checks": [{"id": c.id, "title": c.title, "facts": c.facts, "gaps": c.gaps,
                                   "warnings": c.warnings} for c in self.checks],
                       "not_checked": self.not_checked}
        answer["planned"] = self.planned
        return answer

    def as_text(self) -> str:
        t = self.target
        lines = [f"tracker-sync {self.mode}{' (dry-run)' if self.dry_run else ''}: project {t.project} on {t.site}, "
                 f"label {t.label}"]
        for check in self.checks:
            lines.append(f"{check.title}:")
            lines += [f"  {fact}" for fact in check.facts]
            lines += [f"  WARNING {warning}" for warning in check.warnings]
            lines += [f"  GAP {gap}" for gap in check.gaps]
        lines += [f"Not checked: {item}" for item in self.not_checked]
        lines += self.facts + self.actions
        lines += [f"WARNING {warning}" for warning in self.warnings]
        lines += [f"ALARM {alarm}" for alarm in self.alarms]
        lines += [f"Would {w['method']} {w['path']} ({w['operation']})" for w in self.planned]
        if self.projecting:
            lines.append(f"Result: {len(self.alarms)} alarm(s)" + (" – a person must act (ADR-0081)" if self.alarms
                                                                   else f", {len(self.actions)} change(s)"))
        else:
            gaps = self.gaps
            lines.append(f"Result: {len(gaps)} gap(s)" + (" – fix them before the bot writes to Jira (ADR-0078)"
                                                          if gaps else " – the project is ready"))
        return "\n".join(lines) + "\n"

    def as_markdown(self) -> str:
        t = self.target
        mark = "❌" if self.gaps or self.alarms else "✅"
        lines = [f"### tracker-sync {self.mode}{' (dry-run)' if self.dry_run else ''} {mark}", "",
                 f"Project `{t.project}` on {t.site}, label `{t.label}`.", ""]
        if self.projecting:
            for title, items in (("Alarms", self.alarms), ("Warnings", self.warnings), ("Changes", self.actions),
                                 ("Facts", self.facts)):
                if items:
                    lines += [f"**{title}**", ""] + [f"- {_cell(item)}" for item in items] + [""]
        else:
            lines += ["| Check | Gaps | Warnings | Facts |", "|---|---|---|---|"]
            for check in self.checks:
                cells = ["<br>".join(_cell(x) for x in items) or "–" for items in (check.gaps, check.warnings, check.facts)]
                lines.append(f"| {check.title} | " + " | ".join(cells) + " |")
        if self.not_checked:
            lines += ["", "Not checked: " + "; ".join(self.not_checked)]
        if self.planned:
            lines += ["", "Would write: " + "; ".join(f"`{w['method']} {w['path']}`" for w in self.planned)]
        return "\n".join(lines) + "\n"


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


# --- bootstrap ------------------------------------------------------------------


def _fold(text: object) -> str:
    return str(text).casefold().strip()


def _scope_gap(check: Check, response: Response, scope: str) -> bool:
    if response.status == 401:
        check.gaps.append(f"Jira answered 401: the token lacks {scope} (or is not accepted)")
        check.scope_refused = True
        return True
    return False


def _pages(jira: Jira, name: str, params: dict, items_key: str, query: dict | None = None) -> tuple[Response, list]:
    """Every item of a paged GET (startAt/maxResults/total or isLast)."""
    items: list = []
    start = 0
    while True:
        response = jira.call(name, params, {**(query or {}), "startAt": start, "maxResults": 50})
        if response.status != 200 or not isinstance(response.body, dict):
            return response, items
        page = response.body.get(items_key) or []
        items += page
        start += len(page)
        total = response.body.get("total")
        last = response.body.get("isLast")
        if not page or last is True or (isinstance(total, int) and start >= total) or (total is None and last is None):
            return response, items


def bootstrap(jira: Jira, target: Target) -> Report:
    """The checks of ADR-0078 in order; a stopping gap ends them (spec 424 FR-007, FR-008)."""
    report = Report("bootstrap", target, jira.dry_run)
    report.cloud_id = jira.cloud_id()
    key = {"projectIdOrKey": target.project}

    check = report.check("token", "Token and account")
    response = jira.call("myself")
    if response.status != 200 or not isinstance(response.body, dict):
        check.gaps.append(f"the token is not accepted (or lacks read:jira-user): GET /myself answered {response.status}")
        return report
    me = response.body
    check.facts.append(f"account {me.get('displayName', '?')} ({me.get('accountType', '?')}, {me.get('accountId', '?')})")

    check = report.check("project", "Project")
    response = jira.call("project", key)
    if _scope_gap(check, response, "read:jira-work"):
        return report
    if response.status != 200 or not isinstance(response.body, dict):
        check.gaps.append(f"project {target.project} not found or not visible to the account "
                          f"(GET /project/{target.project} answered {response.status})")
        return report
    style = response.body.get("style")
    check.facts.append(f"{response.body.get('key', target.project)} {response.body.get('name', '')}".strip()
                       + {"classic": " (company-managed)", "next-gen": " (team-managed)"}.get(style, ""))

    check = report.check("states", "States per issue type")
    response = jira.call("statuses", key)
    if not _scope_gap(check, response, "read:jira-work"):
        if response.status != 200 or not isinstance(response.body, list):
            check.gaps.append(f"cannot read the statuses (GET /project/{target.project}/statuses answered {response.status})")
        else:
            by_type = {_fold(t.get("name")): t for t in response.body if isinstance(t, dict)}
            for name in (*BOT_TYPES, INTAKE_TYPE):
                found = by_type.get(_fold(name))
                if found is None:
                    if name == INTAKE_TYPE:
                        check.warnings.append(f"no issue type {INTAKE_TYPE}: people use Task for intake (ADR-0079)")
                    else:
                        check.gaps.append(f"no issue type {name} in the project")
                    continue
                have = {_fold(s.get("name")) for s in found.get("statuses") or [] if isinstance(s, dict)}
                missing = [state for state in STATES if _fold(state) not in have]
                if not missing:
                    check.facts.append(f"{name}: the {len(STATES)} states")
                elif name == INTAKE_TYPE:
                    check.warnings.append(f"{INTAKE_TYPE} lacks {', '.join(missing)}: people use Task for intake "
                                          "(ADR-0079)")
                else:
                    check.gaps.append(f"{name} lacks the state(s) {', '.join(missing)} (ADR-0081)")

    check = report.check("hierarchy", "Issue type hierarchy")
    response, types = _pages(jira, "createmeta", key, "issueTypes")
    if not _scope_gap(check, response, "read:jira-work"):
        if response.status != 200:
            check.gaps.append(f"cannot read the create metadata (GET /issue/createmeta/{target.project}/issuetypes "
                              f"answered {response.status})")
        else:
            by_name = {_fold(t.get("name")): t for t in types if isinstance(t, dict)}
            if not by_name:
                check.gaps.append("the create metadata lists no issue type: the account cannot create issues "
                                  "(CREATE_ISSUES)")
            else:
                for name, level in BOT_TYPES.items():
                    found = by_name.get(_fold(name))
                    if found is None:
                        check.gaps.append(f"the account cannot create {name} (not in the create metadata)")
                    elif found.get("subtask"):
                        check.gaps.append(f"{name} is a subtask type")
                    elif found.get("hierarchyLevel") != level:
                        check.gaps.append(f"{name} is at hierarchy level {found.get('hierarchyLevel')}, not {level}")
                    else:
                        check.facts.append(f"{name}: level {level}")
            intake = by_name.get(_fold(INTAKE_TYPE))
            if intake is not None:
                check.facts.append(f"{INTAKE_TYPE}: level {intake.get('hierarchyLevel')}")

    check = report.check("permissions", "Permissions of the account")
    response = jira.call("mypermissions", query={"projectKey": target.project,
                                                 "permissions": ",".join(PERMISSIONS + ADMIN_PERMISSIONS)})
    if not _scope_gap(check, response, "read:jira-work"):
        held = (response.body or {}).get("permissions") if isinstance(response.body, dict) else None
        if response.status != 200 or not isinstance(held, dict):
            check.gaps.append(f"cannot read the permissions (GET /mypermissions answered {response.status})")
        else:
            def has(permission: str) -> bool:
                entry = held.get(permission)
                return isinstance(entry, dict) and entry.get("havePermission") is True
            missing = [p for p in PERMISSIONS if not has(p)]
            if missing:
                check.gaps.append(f"the account lacks {', '.join(missing)} in {target.project}")
            else:
                check.facts.append(f"{len(PERMISSIONS)} project permissions held")
            for permission in ADMIN_PERMISSIONS:
                if has(permission):
                    check.warnings.append(f"the account holds {permission}; the bot needs only ordinary project "
                                          "permissions (ADR-0078)")

    check = report.check("resolutions", "Resolutions")
    response, resolutions = _pages(jira, "resolutions", {}, "values")
    if not _scope_gap(check, response, "read:jira-work"):
        if response.status != 200:
            check.gaps.append(f"cannot read the resolutions (GET /resolution/search answered {response.status})")
        else:
            have = {_fold(r.get("name")) for r in resolutions if isinstance(r, dict)}
            missing = [r for r in RESOLUTIONS if _fold(r) not in have]
            if missing:
                check.gaps.append(f"no resolution {', '.join(missing)} (ADR-0081)")
            else:
                check.facts.append(", ".join(RESOLUTIONS))

    check = report.check("link", "Link type")
    response = jira.call("linktypes")
    if not _scope_gap(check, response, "read:jira-work"):
        types = (response.body or {}).get("issueLinkTypes") if isinstance(response.body, dict) else None
        if response.status != 200 or not isinstance(types, list):
            check.gaps.append(f"cannot read the link types (GET /issueLinkType answered {response.status})")
        else:
            relates = [t for t in types if isinstance(t, dict)
                       and _fold(t.get("inward")) == LINK and _fold(t.get("outward")) == LINK]
            if relates:
                check.facts.append(f"{relates[0].get('name')}: {LINK}")
            else:
                check.gaps.append(f"no link type whose inward and outward are \"{LINK}\" (ADR-0079)")

    check = report.check("label", "Repository label")
    jql = f'project = "{target.project}" AND labels = "{target.label}"'
    response = jira.call("search", body={"jql": jql, "maxResults": 1, "fields": ["key"]})
    if not _scope_gap(check, response, "read:jira-work"):
        issues = (response.body or {}).get("issues") if isinstance(response.body, dict) else None
        if response.status != 200 or not isinstance(issues, list):
            check.gaps.append(f"cannot search by the label (POST /search/jql answered {response.status})")
        else:
            check.facts.append(f"tickets with {target.label}: " + ("yes" if issues else "none yet"))

    check = report.check("scope", "Token scope")
    if not any(c.scope_refused for c in report.checks):
        check.facts.append("read:jira-user and read:jira-work: no read was refused for its scope")
    response = jira.call("create_issue", body={"fields": {}}, probe=True)
    if response is None:
        report.not_checked.append("write:jira-work (the write probe is skipped in a dry-run)")
    elif response.status in (400, 404):
        check.facts.append("write:jira-work: the invalid write probe reached Jira and was refused, nothing created")
    elif response.status == 401:
        check.gaps.append("the token lacks write:jira-work (the write probe answered 401)")
    elif response.status == 403:
        check.gaps.append("the account may not create issues (CREATE_ISSUES; the write probe answered 403)")
    elif 200 <= response.status < 300:
        check.gaps.append("the write probe was accepted – check the project for an empty issue created by the bot")
    else:
        check.gaps.append(f"the write probe answered {response.status}")
    probe = jira.confluence_probe()
    if 200 <= probe.status < 300:
        check.gaps.append("the token is not Jira-only: it reaches Confluence (ADR-0078)")
    else:
        check.facts.append(f"Jira only: Confluence refused the token ({probe.status})")
    report.planned = list(jira.planned)
    return report


# --- projection: the repository side (spec 429) -----------------------------------------

# Mirrors of core's checks, kept equal by scripts/tests/test_tracker_sync_projection.py: the item
# IDs and the closing keywords of scripts/ci/check_roadmap.py, the branch types of
# scripts/ci/process_rules.py (GR-GIT-003). The bot is self-contained, so it does not import them.
ITEM_ID = re.compile(r"E[1-9]\d*|US-\d{2,}|T-\d{2,}")
CLOSING = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#([1-9]\d*)\b", re.IGNORECASE)
BRANCH_TYPES = ("feat", "fix", "chore", "docs", "refactor", "spike", "hotfix", "sync")
WORK_BRANCH = re.compile(rf"^(?:{'|'.join(BRANCH_TYPES)})/([1-9]\d*)-")
ROADMAP = Path("docs/roadmap.md")

DONE = "Done"
ROW_STATES = {"planned": "Approved Backlog", "deferred": "Approved Backlog", "needs-clarification": "Approved Backlog",
              "ready": "To Do", "in-progress": "In Progress"}  # spec 429 Clarifications; done/dropped: the Done rule
TYPES = {"E": "Epic", "US": "Story", "T": "Task"}
RESOLUTION = {"completed": "Done", "not_planned": "Won't Do", "duplicate": "Duplicate"}  # GitHub state_reason (ADR-0081)
SUMMARY_MAX = 255


@dataclass(frozen=True)
class Row:
    id: str
    item: str
    state: str
    issue: int | None
    section: str
    epic: str | None  # the nearest E row above an item in the same table


def roadmap_rows(text: str) -> tuple[list[Row], list[str]]:
    """The E, US- and T- rows of a roadmap in the format of af-roadmap (a duplicate ID is a warning)."""
    rows: list[Row] = []
    warnings: list[str] = []
    seen: set[str] = set()
    section, header, epic = "", None, None
    for line in text.splitlines():
        if line.startswith("## "):
            section, header, epic = line[3:].strip(), None, None
            continue
        if not line.startswith("|"):
            header, epic = None, None
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells if cells[:2] == ["ID", "Item"] else None
            continue
        if not ITEM_ID.fullmatch(cells[0]) or len(cells) != len(header):
            continue
        value = dict(zip(header, cells))
        issue = re.fullmatch(r"#([1-9]\d*)", value.get("Issue", ""))
        row = Row(cells[0], value.get("Item", ""), value.get("State", ""), int(issue.group(1)) if issue else None,
                  section, None if cells[0].startswith("E") else epic)
        if cells[0].startswith("E"):
            epic = cells[0]
        if row.id in seen:
            warnings.append(f"roadmap ID {row.id} appears twice; the first row is projected")
            continue
        seen.add(row.id)
        rows.append(row)
    return rows, warnings


class GitHub:
    """The two listings the projection reads, with the workflow's token (read access suffices)."""

    def __init__(self, api: str, repository: str, token: str, sleep: Callable[[float], None], timeout: float = TIMEOUT):
        self.api = api.rstrip("/")
        self.repository = repository
        self.sleep = sleep
        self.timeout = timeout
        self._headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                         "X-GitHub-Api-Version": "2022-11-28"}

    def __repr__(self) -> str:  # never shows the token
        return f"GitHub(repository={self.repository!r})"

    def listing(self, what: str) -> list[dict]:
        url: str | None = f"{self.api}/repos/{self.repository}/{what}?state=all&per_page=100"
        items: list[dict] = []
        while url:
            response = _request("GET", url, None, self._headers, f"GitHub GET /repos/{self.repository}/{what}",
                                sleep=self.sleep, timeout=self.timeout)
            if response.status != 200 or not isinstance(response.body, list):
                raise TrackerError(f"GitHub GET /repos/{self.repository}/{what} answered {response.status}: the token "
                                   "needs read access to issues and pull requests")
            items += [item for item in response.body if isinstance(item, dict)]
            url = _next_link(response.headers)
        return items


def _next_link(headers: Mapping[str, str]) -> str | None:
    link = next((value for key, value in headers.items() if key.lower() == "link"), "")
    found = re.search(r'<([^>]+)>;\s*rel="next"', link)
    return found.group(1) if found else None


def repository_name(env: Mapping[str, str], root: Path) -> str:
    """owner/name: GITHUB_REPOSITORY in a workflow, else the origin remote of the repository."""
    name = (env.get("GITHUB_REPOSITORY") or "").strip()
    if not name:
        answer = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True)
        found = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$", answer.stdout.strip())
        name = found.group(1) if found else ""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
        raise ConfigError("cannot name the GitHub repository: set GITHUB_REPOSITORY=owner/name or a github.com origin")
    return name


class Git:
    """The local history: ancestry of main and develop, tags, branches and develop's roadmap."""

    def __init__(self, root: Path):
        self.root = root
        if self._run("rev-parse", "--git-dir").returncode != 0:
            raise ConfigError(f"{root} is not a git repository: modes project and full read its history")
        main = self.ref("main")
        if main is None:
            raise TrackerError("no branch main in the history: check out with fetch-depth 0 (FR-49)")
        self.main = main
        self.develop = self.ref("develop")
        self._ancestor: dict[str, bool] = {}

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True)

    def _out(self, *args: str) -> str:
        """The output of a git command that must succeed (spec 429 FR-001: unreadable history stops the run)."""
        answer = self._run(*args)
        if answer.returncode != 0:
            raise TrackerError(f"git {' '.join(args[:2])} failed in {self.root}: {answer.stderr.strip()[:200]}")
        return answer.stdout

    def ref(self, name: str) -> str | None:
        for candidate in (f"refs/remotes/origin/{name}", f"refs/heads/{name}"):
            if self._run("rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}").returncode == 0:
                return candidate
        return None

    def on_main(self, sha: str) -> bool:
        if sha not in self._ancestor:
            answer = self._run("merge-base", "--is-ancestor", sha, self.main)
            if answer.returncode not in (0, 1):
                raise TrackerError(f"commit {sha[:12]} is not in the history: check out with fetch-depth 0")
            self._ancestor[sha] = answer.returncode == 0
        return self._ancestor[sha]

    def tags(self) -> list[str]:
        return self._out("tag", "--list", "v*").split()

    def first_tag(self, sha: str) -> str | None:
        found = self._out("tag", "--list", "v*", "--contains", sha, "--sort=v:refname").split()
        return found[0] if found else None

    def branches(self) -> list[str]:
        refs = self._out("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin").split()
        return [re.sub(r"^refs/(heads|remotes/origin)/", "", ref) for ref in refs]

    def roadmap(self) -> str | None:
        """docs/roadmap.md of develop (a run after a push to main sees the same rows), None when develop
        has none; the working tree only when there is no develop at all (a local run in a fresh clone)."""
        if self.develop:
            if not self._out("ls-tree", "-z", "--name-only", self.develop, "--", str(ROADMAP)).strip():
                return None
            return self._out("show", f"{self.develop}:{ROADMAP}")
        path = self.root / ROADMAP
        return path.read_text(encoding="utf-8") if path.is_file() else None


@dataclass
class Desired:
    """What a Ref's ticket should be (spec 429 FR-006)."""
    ref: str
    kind: str  # Epic, Story, Task, Bug
    summary: str
    url: str
    origin: str  # "roadmap row US-14" or "issue #41", for the description
    state: str
    resolution: str | None = None
    reason: str | None = None  # where a resolution comes from: GitHub's state_reason or the roadmap row
    version: str | None = None  # the release tag of a Done with code


def _title(text: str) -> str:
    text = " ".join(text.replace("`", "").split())
    return text if len(text) <= SUMMARY_MAX else text[: SUMMARY_MAX - 1] + "…"


def compute(repository: str, rows: list[Row], issues: list[dict], pulls: list[dict], git: Git,
            server: str = "https://github.com") -> dict[str, Desired]:
    """Every Ref with its computed ticket: the state table of the Clarifications and ADR-0081's Done rule."""
    by_number = {i["number"]: i for i in issues if isinstance(i.get("number"), int) and "pull_request" not in i}
    pulls_of: dict[int, list[dict]] = {}
    for pull in pulls:
        numbers = {int(n) for n in CLOSING.findall(pull.get("body") or "")}
        head = WORK_BRANCH.match(((pull.get("head") or {}).get("ref")) or "")
        if head:
            numbers.add(int(head.group(1)))
        for number in numbers:
            pulls_of.setdefault(number, []).append(pull)
    with_branch = {int(m.group(1)) for b in git.branches() if (m := WORK_BRANCH.match(b))}
    released = bool(git.tags())

    def of_issue(number: int, open_default: str) -> tuple[str, str | None, str | None, str | None]:
        """(state, resolution, reason, version) of issue N."""
        issue = by_number[number]
        mine = pulls_of.get(number, [])
        if issue.get("state") != "closed":
            if any(p.get("state") == "open" for p in mine):
                return "In Review", None, None, None
            if number in with_branch:
                return "In Progress", None, None, None
            return open_default, None, None, None
        reason = issue.get("state_reason") or "completed"
        if reason in ("not_planned", "duplicate"):
            return DONE, RESOLUTION[reason], f"GitHub state_reason {reason}", None
        merged = [p for p in mine if p.get("merged_at") and p.get("merge_commit_sha")
                  and (p.get("base") or {}).get("ref") in ("develop", "main")]
        if not merged or not released:
            return DONE, "Done", "GitHub state_reason completed", None
        last = max(merged, key=lambda p: p["merged_at"])
        if git.on_main(last["merge_commit_sha"]):
            return DONE, "Done", "GitHub state_reason completed", git.first_tag(last["merge_commit_sha"])
        return "Ready for Deployment", None, None, None

    desired: dict[str, Desired] = {}
    roadmap_url = f"{server}/{repository}/blob/develop/{ROADMAP}"
    for row in rows:
        ref = f"{repository}/{row.id}"
        issue = by_number.get(row.issue) if row.issue else None
        url = issue.get("html_url") if issue and issue.get("html_url") else roadmap_url
        item = Desired(ref, TYPES[row.id.split("-")[0] if "-" in row.id else "E"], _title(f"{row.id} {row.item}"),
                       url, f"roadmap row {row.id}", ROW_STATES.get(row.state, "Approved Backlog"))
        if row.state == "dropped":
            item.state, item.resolution, item.reason = DONE, "Won't Do", "roadmap row dropped"
        elif row.id.startswith(("T-", "E")) and row.state == "done":  # Done without code (ADR-0081)
            item.state, item.resolution, item.reason = DONE, "Done", "roadmap row done"
        elif issue is not None:
            default = "In Progress" if row.state == "done" else item.state
            item.state, item.resolution, item.reason, item.version = of_issue(row.issue, default)
        elif row.state == "done":
            item.state, item.resolution, item.reason = DONE, "Done", "roadmap row done"
        desired[ref] = item
    for row in rows:  # an Epic is Done when every item of it is Done (ADR-0081)
        if row.id.startswith("E"):
            epic = desired[f"{repository}/{row.id}"]
            items = [desired[f"{repository}/{r.id}"] for r in rows if r.epic == row.id]
            if epic.state != DONE and items and all(i.state == DONE for i in items):
                epic.state, epic.resolution, epic.reason = DONE, "Done", "every item of the Epic done"
    for number, issue in sorted(by_number.items()):
        if ((issue.get("type") or {}).get("name")) != "Bug":
            continue
        ref = f"{repository}#{number}"
        item = Desired(ref, "Bug", _title(f"#{number} {issue.get('title', '')}"),
                       issue.get("html_url") or f"{server}/{repository}/issues/{number}", f"issue #{number}", "To Do")
        item.state, item.resolution, item.reason, item.version = of_issue(number, "To Do")
        desired[ref] = item
    return desired


# --- projection: the Jira side (spec 429) ----------------------------------------------

PROPERTY = "ai-factory"  # the ticket property and the register's key prefix (ADR-0079)
REGISTER_PART = 30000  # bytes of one register part; Jira allows 32768 per property value
ALARM_MAX = 1000  # characters of an alarm's message kept in the register
FUSE_DAYS = 7
FUSE_CORRECTIONS = 2  # corrections within FUSE_DAYS after which the next one is not made (the third, ADR-0081)
MAX_STEPS = 12  # transitions on the way to one state
TICKET_FIELDS = ("summary", "status", "labels", "resolution", "fixVersions")


class Refused(Exception):
    """Jira refused a write for one Ref: an alarm, the run goes on."""


@dataclass
class Ticket:
    key: str
    summary: str
    status: str
    labels: list[str]
    resolution: str | None
    versions: dict  # name -> id
    prop: dict | None  # the property ai-factory


def _ticket(bean: dict) -> Ticket:
    fields = bean.get("fields") if isinstance(bean.get("fields"), dict) else {}
    resolution = fields.get("resolution")
    prop = (bean.get("properties") or {}).get(PROPERTY)
    return Ticket(str(bean.get("key")), str(fields.get("summary") or ""), str((fields.get("status") or {}).get("name") or ""),
                  [str(label) for label in fields.get("labels") or []],
                  resolution.get("name") if isinstance(resolution, dict) else None,
                  {v.get("name"): v.get("id") for v in fields.get("fixVersions") or [] if isinstance(v, dict)},
                  prop if isinstance(prop, dict) else None)


def _fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def _iso(moment: datetime.datetime) -> str:
    return moment.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_time(text: object) -> datetime.datetime | None:
    try:
        return datetime.datetime.strptime(str(text), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def _adf(*parts: str | tuple[str, str]) -> dict:
    """An Atlassian document of one paragraph; a part (text, href) is a link."""
    content = [{"type": "text", "text": p} if isinstance(p, str)
               else {"type": "text", "text": p[0], "marks": [{"type": "link", "attrs": {"href": p[1]}}]} for p in parts]
    return {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": content}]}


class Register:
    """The mapping register: properties of the platform account, one key per repository (ADR-0079),
    split over `<key>.<n>` when a value would pass Jira's 32 KB."""

    def __init__(self, repository: str):
        self.repository = repository
        self.key = f"{PROPERTY}.{repository.replace('/', '.')}"
        self.label: str | None = None
        self.tickets: dict[str, dict] = {}  # Ref -> {k: key, s: last state set, h: summary fingerprint, v: tag, l: linked}
        self.alarms: list[dict] = []
        self._saved: str | None = None  # the parts as last read or written (JSON)

    def load(self, jira: Jira, account: str) -> None:
        part = self._get(jira, account, self.key)
        if part is None:
            return
        self.label = part.get("label")
        values = [part] + [self._get(jira, account, f"{self.key}.{index}") or {}
                           for index in range(2, int(part.get("parts") or 1) + 1)]
        for value in values:
            self.tickets.update(value.get("tickets") or {})
            self.alarms += [a for a in value.get("alarms") or [] if isinstance(a, dict)]
        self._saved = json.dumps(self.parts(), sort_keys=True)

    @staticmethod
    def _get(jira: Jira, account: str, key: str) -> dict | None:
        response = jira.call("get_user_property", {"propertyKey": key}, {"accountId": account})
        if response.status == 404:
            return None
        if response.status != 200 or not isinstance(response.body, dict) or not isinstance(response.body.get("value"), dict):
            raise TrackerError(f"cannot read the register {key} (GET /user/properties answered {response.status})")
        return response.body["value"]

    def parts(self) -> list[dict]:
        """The values to write: part 1 with the meta data, then tickets and alarms in order, each part at
        most REGISTER_PART bytes as JSON (one entry is far smaller: an alarm's message is cut at ALARM_MAX)."""
        parts: list[dict] = [{"schema": 1, "repository": self.repository, "label": self.label, "parts": 999,
                              "tickets": {}, "alarms": []}]
        entries = [("tickets", ref, self.tickets[ref]) for ref in sorted(self.tickets)]
        entries += [("alarms", None, {**alarm, "message": str(alarm.get("message", ""))[:ALARM_MAX]})
                    for alarm in self.alarms]
        for kind, ref, value in entries:
            part = parts[-1]
            trial = {**part, kind: ({**part[kind], ref: value} if ref else [*part[kind], value])}
            if len(json.dumps(trial)) > REGISTER_PART and (part["tickets"] or part["alarms"]):
                part = {"tickets": {}, "alarms": []}
                parts.append(part)
                trial = {**part, kind: ({ref: value} if ref else [value])}
            parts[-1] = trial
        parts[0]["parts"] = len(parts)
        return parts

    def save(self, jira: Jira, account: str) -> None:
        parts = self.parts()
        if json.dumps(parts, sort_keys=True) == self._saved:
            return
        for index in range(len(parts), 0, -1):  # part 1, which counts the parts, last
            key = self.key if index == 1 else f"{self.key}.{index}"
            response = jira.call("set_user_property", {"propertyKey": key}, {"accountId": account}, parts[index - 1])
            if response is not None and response.status not in (200, 201):
                raise TrackerError(f"cannot write the register {key} (PUT /user/properties answered {response.status})")
        if not jira.dry_run:
            self._saved = json.dumps(parts, sort_keys=True)


class Projection:
    """Modes project and full against one Jira project (spec 429 FR-002 to FR-015)."""

    def __init__(self, jira: Jira, target: Target, repository: str, mode: str, now: datetime.datetime, report: Report):
        self.jira = jira
        self.target = target
        self.repository = repository
        self.mode = mode
        self.now = now
        self.report = report
        self.register = Register(repository)
        self.alarms: list[dict] = []
        self.examined: set[str] = set()
        self._versions: dict[str, str] | None = None
        self.relabel_from: str | None = None
        self.label_done = False  # the register records the configured label only once every ticket carries it
        self.relabel_refused = False
        self.foreign: set[str] = set()  # keys alarmed as registered to another repository

    # --- run ---

    def run(self, desired: dict[str, Desired]) -> None:
        me = self.jira.call("myself")
        if me.status != 200 or not isinstance(me.body, dict) or not me.body.get("accountId"):
            raise TrackerError(f"the token is not accepted: GET /myself answered {me.status}")
        account = str(me.body["accountId"])
        self.register.load(self.jira, account)
        try:
            self._project(desired)
        finally:
            self._close_alarms()
            if self.label_done or self.register.label is None:
                self.register.label = self.target.label
            self.register.save(self.jira, account)

    def _project(self, desired: dict[str, Desired]) -> None:
        found = self._search()
        self._reconcile(found)
        if self.register.label and self.register.label != self.target.label:
            self.relabel_from = self.register.label
        for ref in sorted(set(self.register.tickets) - set(desired)):
            self.report.warnings.append(f"{ref} is no longer in the repository; its ticket "
                                        f"{self.register.tickets[ref].get('k')} is left as it is")
        rows = sum(1 for ref in desired if "#" not in ref)
        self.report.facts.append(f"{len(desired)} Ref(s): {rows} roadmap row(s), {len(desired) - rows} Bug issue(s)")
        for ref in sorted(desired):
            item = desired[ref]
            entry = self.register.tickets.get(ref)
            if entry is not None and entry.get("s") == DONE and item.state != DONE:  # Done is monotonic (ADR-0081)
                item.state, item.resolution = DONE, entry.get("r") or "Done"
                item.reason = entry.get("q") or "an earlier projection"
            try:
                if entry is None:
                    self._create(item)
                elif self.mode == "full" or self.relabel_from or self._differs(entry, item):
                    self._examine(item, entry, found)
            except Refused as refused:
                self._alarm(ref, self.register.tickets.get(ref, {}).get("k"), str(refused))
        # a relabel ends when no label edit was refused; otherwise the next run resumes it
        self.label_done = not self.relabel_refused

    def _differs(self, entry: dict, item: Desired) -> bool:
        return (entry.get("s") != item.state or entry.get("h") != _fingerprint(item.summary)
                or entry.get("v") != item.version or not entry.get("l"))

    def _search(self) -> dict[str, Ticket]:
        jql = f'project = "{self.target.project}" AND labels = "{self.target.label}" ORDER BY key ASC'
        found: dict[str, Ticket] = {}
        token = None
        while True:
            body = {"jql": jql, "maxResults": 100, "fields": list(TICKET_FIELDS), "properties": [PROPERTY]}
            if token:
                body["nextPageToken"] = token
            response = self.jira.call("search", body=body)
            if response.status != 200 or not isinstance(response.body, dict):
                raise TrackerError(f"cannot search the tickets with {self.target.label} "
                                   f"(POST /search/jql answered {response.status})")
            for bean in response.body.get("issues") or []:
                if isinstance(bean, dict) and bean.get("key"):
                    found[str(bean["key"])] = _ticket(bean)
            token = response.body.get("nextPageToken")
            if response.body.get("isLast", True) or not token:
                return found

    def _reconcile(self, found: dict[str, Ticket]) -> None:
        """Uniqueness of the label and the recovery of tickets a run created but did not register."""
        keys = {entry.get("k") for entry in self.register.tickets.values()}
        candidates = 0
        for ticket in found.values():
            prop = ticket.prop
            if not prop:
                candidates += 1
                continue
            if prop.get("repository") != self.repository:
                self.foreign.add(ticket.key)
                self._alarm(None, ticket.key, f"{ticket.key} carries the label {self.target.label} but is registered to "
                                              f"{prop.get('repository')}: the bot does not write to it (ADR-0079)")
                continue
            ref = str(prop.get("ref"))
            if ticket.key in keys:
                continue
            if ref in self.register.tickets:
                self.report.warnings.append(f"{ticket.key} is registered to {ref} too; the register keeps "
                                            f"{self.register.tickets[ref].get('k')}")
                continue
            self.register.tickets[ref] = {"k": ticket.key, "s": ticket.status, "h": _fingerprint(ticket.summary),
                                          "v": None, "l": False}
            self.report.actions.append(f"recovered {ticket.key} for {ref} into the register")
        self.report.facts.append(f"tickets with {self.target.label} and no registration (intake candidates): {candidates}")

    # --- one Ref ---

    def _create(self, item: Desired) -> None:
        prop = {"schema": 1, "repository": self.repository, "ref": item.ref, "corrections": [], "label_comment": False}
        description = _adf("Mirrored by tracker-sync from ", (item.ref, item.url), f" ({item.origin}). The repository "
                           "decides this ticket's state, summary and label (ADR-0078, ADR-0081): change the work "
                           "there; comments here are welcome.")
        body = {"fields": {"project": {"key": self.target.project}, "issuetype": {"name": item.kind},
                           "summary": item.summary, "labels": [self.target.label], "description": description},
                "properties": [{"key": PROPERTY, "value": prop}]}
        response = self.jira.call("create_issue", body=body)
        if response is None:
            self.report.actions.append(f"would create a {item.kind} for {item.ref} in {item.state}")
            return
        self._ok(response, (201,), f"create the {item.kind} of {item.ref}")
        key = str((response.body or {}).get("key"))
        entry = {"k": key, "s": None, "h": _fingerprint(item.summary), "v": None, "l": False}
        self.register.tickets[item.ref] = entry
        self.report.actions.append(f"created {key} ({item.kind}) for {item.ref}")
        ticket = self._get(key)
        if ticket is None:
            raise Refused(f"{key}, just created for {item.ref}, cannot be read back")
        entry["s"] = ticket.status
        self._examine(item, entry, {key: ticket})

    def _examine(self, item: Desired, entry: dict, found: dict[str, Ticket]) -> None:
        self.examined.add(item.ref)
        key = entry["k"]
        ticket = found.get(key) or self._get(key)
        if ticket is None:
            self._alarm(item.ref, key, f"{key} ({item.ref}) is registered but Jira does not return it (deleted or "
                                       "moved?); the bot does not re-create it")
            return
        if ticket.prop and ticket.prop.get("repository") not in (None, self.repository):
            if key not in self.foreign:  # one alarm per cause: the search found it already otherwise
                self._alarm(item.ref, key, f"{key} is in the register of {self.repository} but registered to "
                                           f"{ticket.prop.get('repository')}; the bot does not write to it")
            return
        prop = dict(ticket.prop or {"schema": 1, "repository": self.repository, "ref": item.ref})
        self._label(item, ticket, prop)
        if ticket.summary != item.summary:
            self._write("edit_issue", key, {"fields": {"summary": item.summary}})
            self.report.actions.append(f"renamed {key}: {item.summary}")
        entry["h"] = _fingerprint(item.summary)
        if not entry.get("l"):
            self._write("remote_link", key, {"globalId": f"{PROPERTY}:{item.ref}", "relationship": "mirrors",
                                             "object": {"url": item.url, "title": item.ref, "summary": item.summary}})
            entry["l"] = not self.jira.dry_run
        status = self._state(item, entry, ticket, prop)
        if item.version and status == DONE:
            self._version(item, ticket)
        entry["v"] = item.version

    def _label(self, item: Desired, ticket: Ticket, prop: dict) -> None:
        label, old = self.target.label, self.relabel_from
        operations = []
        if label not in ticket.labels:
            operations.append({"add": label})
        if old and old in ticket.labels:
            operations.append({"remove": old})
        if not operations:
            return
        try:
            self._write("edit_issue", ticket.key, {"update": {"labels": operations}})
        except Refused:
            self.relabel_refused = bool(old)
            raise
        if old and old in ticket.labels:
            self.report.actions.append(f"relabelled {ticket.key}: {old} -> {label}")
            return
        self.report.actions.append(f"restored the label {label} on {ticket.key}")
        if not prop.get("label_comment"):
            self._comment(ticket.key, f"tracker-sync restored the label {label}: it belongs to the bot and ties this "
                                      f"ticket to {self.repository} (ADR-0079).")
            prop["label_comment"] = True
            self._write("set_issue_property", ticket.key, prop, property_key=PROPERTY)

    def _state(self, item: Desired, entry: dict, ticket: Ticket, prop: dict) -> str:
        """Move the ticket to the computed state; the status it ends in."""
        current = ticket.status
        if _fold(current) == _fold(item.state):
            entry["s"] = item.state
            if item.state == DONE:
                entry["r"], entry["q"] = ticket.resolution or item.resolution, item.reason
            return item.state
        manual = entry.get("s") is not None and _fold(current) != _fold(entry["s"])
        recent: list[datetime.datetime] = []
        if manual:
            window = datetime.timedelta(days=FUSE_DAYS)
            recent = sorted(t for t in map(_parse_time, prop.get("corrections") or []) if t and self.now - t < window)
            if len(recent) >= FUSE_CORRECTIONS:
                self._alarm(item.ref, ticket.key, f"fuse: {ticket.key} ({item.ref}) was moved by hand again after "
                                                  f"{len(recent)} corrections within {FUSE_DAYS} days; it stays in "
                                                  f"{current} (computed: {item.state}) and corrections resume after "
                                                  f"{_iso(recent[0] + window)} (ADR-0081)", until=recent[0] + window)
                return current
        final = self._move(item, ticket)
        if final is None:
            return current
        entry["s"] = final
        if final == DONE:
            entry["r"], entry["q"] = item.resolution, item.reason
        if manual:
            prop["corrections"] = [_iso(t) for t in recent] + [_iso(self.now)]
            self._write("set_issue_property", ticket.key, prop, property_key=PROPERTY)
            if not recent:
                self._comment(ticket.key, f"tracker-sync moved this ticket back from {current} to {final}: its state "
                                          f"follows the repository ({item.ref}, ADR-0081). Change the work in the "
                                          f"repository; a third manual move within {FUSE_DAYS} days stops the "
                                          "corrections and raises an alarm.")
            self.report.actions.append(f"corrected {ticket.key}: {current} -> {final}")
        else:
            self.report.actions.append(f"moved {ticket.key}: {current} -> {final}")
        return final

    def _move(self, item: Desired, ticket: Ticket) -> str | None:
        """Walk the available transitions to the computed state (ADR-0081); None with an alarm or in a dry-run."""
        target, current, key = item.state, ticket.status, ticket.key
        if self.jira.dry_run:
            self.jira.planned.append({"operation": "do_transition", "method": "POST",
                                      "path": f"/rest/api/3/issue/{key}/transitions", "body": {"from": current, "to": target}})
            return None
        visited = {_fold(current)}
        resolution_set = False
        order = [_fold(s) for s in STATES]
        for _ in range(MAX_STEPS):
            if _fold(current) == _fold(target):
                break
            response = self.jira.call("transitions", {"issueIdOrKey": key}, {"expand": "transitions.fields"})
            self._ok(response, (200,), f"read the transitions of {key}")
            options = [t for t in (response.body or {}).get("transitions") or []
                       if isinstance(t, dict) and isinstance(t.get("to"), dict) and t.get("id")]
            direct = [t for t in options if _fold(t["to"].get("name")) == _fold(target)]
            onward = [t for t in options if _fold(t["to"].get("name")) in order and _fold(t["to"].get("name")) not in visited]
            if not direct and not onward:
                self._alarm(item.ref, key, f"no path of transitions from {current} to {target} for {key} ({item.ref}); "
                                           "move it by hand or fix the workflow (ADR-0081)")
                return None
            goal = order.index(_fold(target))
            pick = direct[0] if direct else min(onward, key=lambda t: abs(order.index(_fold(t["to"]["name"])) - goal))
            body: dict = {"transition": {"id": str(pick["id"])}}
            if direct and _fold(target) == _fold(DONE) and item.resolution and "resolution" in (pick.get("fields") or {}):
                body["fields"] = {"resolution": {"name": item.resolution}}
                resolution_set = True
            self._ok(self.jira.call("do_transition", {"issueIdOrKey": key}, body=body), (204,), f"move {key}")
            current = str(pick["to"].get("name"))
            visited.add(_fold(current))
        if _fold(current) != _fold(target):
            self._alarm(item.ref, key, f"no path of transitions from {ticket.status} to {target} for {key} ({item.ref}) "
                                       f"within {MAX_STEPS} steps (ADR-0081)")
            return None
        if _fold(target) == _fold(DONE) and item.resolution not in (None, "Done") and not resolution_set:
            self._comment(key, f"Resolution: {item.resolution} ({item.reason}). The transition to Done takes no "
                               "resolution, so it is recorded here (ADR-0081).")
        if _fold(ticket.status) == _fold(DONE) and _fold(target) != _fold(DONE):
            after = self._get(key)
            if after is not None and after.resolution:
                self._alarm(item.ref, key, f"{key} left Done but keeps the resolution {after.resolution}: the workflow "
                                           "does not clear it; clear it in Jira (ADR-0081)")
        return target

    def _version(self, item: Desired, ticket: Ticket) -> None:
        if self._versions is None:
            response = self.jira.call("versions", {"projectIdOrKey": self.target.project})
            self._ok(response, (200,), f"read the versions of {self.target.project}")
            self._versions = {str(v.get("name")): str(v.get("id")) for v in response.body or [] if isinstance(v, dict)}
        tag = item.version or ""
        found = self._versions.get(tag) or (self._versions.get(tag[1:]) if tag.startswith("v") else None)
        if found is None or found in ticket.versions.values():
            return
        self._write("edit_issue", ticket.key, {"update": {"fixVersions": [{"add": {"id": found}}]}})
        self.report.actions.append(f"added the fixVersion of {tag} to {ticket.key}")

    # --- Jira calls ---

    def _get(self, key: str) -> Ticket | None:
        response = self.jira.call("get_issue", {"issueIdOrKey": key},
                                  {"fields": ",".join(TICKET_FIELDS), "properties": PROPERTY})
        if response.status == 404:
            return None
        self._ok(response, (200,), f"read {key}")
        return _ticket(response.body if isinstance(response.body, dict) else {})

    def _write(self, name: str, key: str, body: object, property_key: str | None = None) -> None:
        params = {"issueIdOrKey": key} | ({"propertyKey": property_key} if property_key else {})
        expected = {"edit_issue": (204, 200), "remote_link": (200, 201), "set_issue_property": (200, 201),
                    "add_comment": (201,)}[name]
        self._ok(self.jira.call(name, params, body=body), expected, f"{name.replace('_', ' ')} on {key}")

    def _comment(self, key: str, text: str) -> None:
        self._write("add_comment", key, {"body": _adf(text)})

    @staticmethod
    def _ok(response: Response | None, expected: tuple[int, ...], what: str) -> None:
        if response is None or response.status in expected:  # None: a write held back in a dry-run
            return
        if response.status == 401:
            raise TrackerError(f"Jira refused the token while trying to {what} (401)")
        messages = []
        if isinstance(response.body, dict):
            messages = list(response.body.get("errorMessages") or []) + [f"{k}: {v}" for k, v in
                                                                          (response.body.get("errors") or {}).items()]
        raise Refused(f"Jira refused to {what} ({response.status}{': ' + '; '.join(map(str, messages)) if messages else ''})")

    # --- alarms ---

    def _alarm(self, ref: str | None, key: str | None, message: str, until: datetime.datetime | None = None) -> None:
        self.alarms.append({"ref": ref, "key": key, "message": message, "until": _iso(until) if until else None})

    def _close_alarms(self) -> None:
        """The run's alarms, plus in `project` the register's open alarms of Refs this run did not examine,
        so the latest run lists every open alarm (spec 429 Clarifications)."""
        carried = []
        if self.mode == "project":
            for alarm in self.register.alarms:
                until = _parse_time(alarm.get("until")) if alarm.get("until") else None
                if alarm.get("ref") and alarm["ref"] not in self.examined and (until is None or until > self.now):
                    carried.append(alarm)
        self.register.alarms = carried + self.alarms
        self.report.alarms = [alarm["message"] for alarm in self.register.alarms]


def projection(jira: Jira, target: Target, repository: str, desired: dict[str, Desired], mode: str,
               now: datetime.datetime, warnings: list[str]) -> Report:
    report = Report(mode, target, jira.dry_run)
    report.cloud_id = jira.cloud_id()
    report.warnings += warnings
    Projection(jira, target, repository, mode, now, report).run(desired)
    report.planned = list(jira.planned)
    return report


def read_repository(env: Mapping[str, str], root: Path, github_url: str | None,
                    sleep: Callable[[float], None]) -> tuple[str, dict[str, Desired], list[str]]:
    """(repository, the computed tickets, warnings): everything GitHub and git say, before any Jira call."""
    repository = repository_name(env, root)
    token = (env.get("GITHUB_TOKEN") or env.get("GH_TOKEN") or "").strip()
    if not token:
        raise ConfigError("GITHUB_TOKEN is not set: modes project and full read the issues and pull requests "
                          "(the workflow passes github.token; locally GH_TOKEN or GITHUB_TOKEN)")
    git = Git(root)
    text = git.roadmap()
    rows, warnings = roadmap_rows(text) if text else ([], [f"no {ROADMAP}: no roadmap row is projected"])
    github = GitHub(github_url or env.get("GITHUB_API_URL") or "https://api.github.com", repository, token, sleep)
    issues, pulls = github.listing("issues"), github.listing("pulls")
    server = (env.get("GITHUB_SERVER_URL") or "https://github.com").rstrip("/")
    return repository, compute(repository, rows, issues, pulls, git, server), warnings


# --- command line ---------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tracker_sync.py", description=__doc__.split("\n\n")[0])
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--mode", choices=("bootstrap", "project", "full"))
    what.add_argument("--print-tracker", action="store_true", help="print none | jira and exit")
    parser.add_argument("--dry-run", action="store_true", help="send no write to Jira; list the writes instead")
    parser.add_argument("--root", default=".", help="repository root with .factory/factory.yaml (default: .)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--report", metavar="FILE", help="also write the JSON report to FILE (the workflow's artifact)")
    return parser


def main(argv: list[str] | None = None, env: Mapping[str, str] | None = None, *, site_url: str | None = None,
         gateway: str = GATEWAY, github_url: str | None = None, sleep: Callable[[float], None] = time.sleep,
         now: datetime.datetime | None = None) -> int:
    """`site_url`, `gateway`, `github_url` and `now` are for the tests' fakes only; a run uses the profile's
    site, GitHub's API and the clock."""
    env = os.environ if env is None else env
    try:
        args = _parser().parse_args(argv)
    except SystemExit as exit_:
        return 0 if exit_.code == 0 else 2
    try:
        target = read_target(Path(args.root))
        if args.print_tracker:
            print("jira" if target else "none")
            return 0
        if target is None:
            return _notice(args, env, "off", "external-tracker is none: the overlay is off, no call to Jira (FR-49)")
        token = env.get("JIRA_TOKEN", "")
        if not token.strip():
            raise ConfigError("JIRA_TOKEN is not set: the platform account's scoped API token (Environment jira; "
                              "docs/runbooks/jira-overlay.md in ai-factory-core)")
        if args.mode in ("project", "full"):  # GitHub and git first: nothing is written to Jira when they fail
            repository, desired, warnings = read_repository(env, Path(args.root), github_url, sleep)
        jira = Jira(site_url or target.site, gateway, token.strip(), (env.get("JIRA_USER") or "").strip() or None,
                    args.dry_run, sleep=sleep)
        if args.mode == "bootstrap":
            report = bootstrap(jira, target)
        else:
            moment = now or datetime.datetime.now(datetime.timezone.utc)
            report = projection(jira, target, repository, desired, args.mode, moment, warnings)
    except (ConfigError, TrackerError) as error:
        print(f"tracker-sync: {error}", file=sys.stderr)
        _report_file(args, {"schema": 1, "mode": args.mode, "dry_run": args.dry_run, "status": "error",
                            "message": str(error)})
        return 2
    print(json.dumps(report.as_json(), indent=2) if args.json else report.as_text(), end="" if not args.json else "\n")
    _summary(env, report.as_markdown())
    _report_file(args, report.as_json())
    if env.get("GITHUB_ACTIONS") == "true":
        for alarm in report.alarms:  # an error annotation per alarm on the run's page (spec 429 FR-015)
            print(f"::error title=tracker-sync::{_annotation(alarm)}", file=sys.stderr)
    return 1 if report.gaps or report.alarms else 0


def _annotation(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _report_file(args: argparse.Namespace, answer: dict) -> None:
    if getattr(args, "report", None):
        Path(args.report).write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")


def _summary(env: Mapping[str, str], markdown: str) -> None:
    """Append to the workflow's job summary when the bot runs in a workflow (FR-010)."""
    path = env.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(markdown)


def _notice(args: argparse.Namespace, env: Mapping[str, str], status: str, message: str) -> int:
    """A run that calls nothing: the message as text or JSON, and in the job summary; exit 0."""
    answer = {"schema": 1, "mode": args.mode, "dry_run": args.dry_run, "status": status, "message": message}
    print(json.dumps(answer, indent=2) if args.json else message)
    _summary(env, f"### tracker-sync {args.mode}\n\n{message}\n")
    _report_file(args, answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
