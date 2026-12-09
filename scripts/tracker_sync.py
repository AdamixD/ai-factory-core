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
  project    projection after a push to develop or main (roadmap US-36; nothing to do yet)
  full       projection of every registered ticket (roadmap US-36; nothing to do yet)

--dry-run sends no write to Jira and lists the writes it would make; `bootstrap` then skips its
write probe ("not checked").

Usage:
  tracker_sync.py --mode {bootstrap,project,full} [--dry-run] [--root DIR] [--json]
  tracker_sync.py --print-tracker [--root DIR]     # none | jira (the workflow's profile job)

Exit code: 0 ok, 1 gaps (bootstrap), 2 configuration, usage or connection error.
Standard library only; managed into every product (stacks/common/stack.yaml).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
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
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Accept": "application/json", "User-Agent": "ai-factory-tracker-sync"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        if authenticated:
            headers["Authorization"] = self._authorization
        for attempt in range(1, ATTEMPTS + 1):
            request = urllib.request.Request(url, data=data, method=method, headers=headers)
            retry_after = None
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as answer:  # noqa: S310 (https or the test fake)
                    raw = answer.read()
                    try:
                        return Response(answer.status, _json(raw))
                    except ValueError:
                        raise TrackerError(f"{label} answered {answer.status} with a body that is not JSON") from None
            except urllib.error.HTTPError as error:
                with error:  # the error holds the open answer; close it (ResourceWarning otherwise)
                    try:
                        payload = _json(error.read())
                    except ValueError:  # an error page; the status says enough
                        payload = None
                if error.code != 429 and error.code < 500:
                    return Response(error.code, payload)
                status = f"answered {error.code}"
                retry_after = error.headers.get("Retry-After") if error.headers else None
            except OSError as error:  # URLError and TimeoutError included
                reason = getattr(error, "reason", error)
                status = f"failed ({type(reason).__name__})"
            if attempt == ATTEMPTS:
                raise TrackerError(f"{label} {status} {ATTEMPTS} times; giving up")
            self.sleep(_delay(retry_after, attempt))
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
    checks: list[Check] = field(default_factory=list)
    not_checked: list[str] = field(default_factory=list)
    planned: list[dict] = field(default_factory=list)

    @property
    def gaps(self) -> list[str]:
        return [gap for check in self.checks for gap in check.gaps]

    @property
    def status(self) -> str:
        return "gaps" if self.gaps else "ok"

    def check(self, id: str, title: str) -> Check:
        found = Check(id, title)
        self.checks.append(found)
        return found

    def as_json(self) -> dict:
        return {
            "schema": 1,
            "mode": self.mode,
            "dry_run": self.dry_run,
            "target": {"site": self.target.site, "project": self.target.project, "label": self.target.label,
                       "cloud_id": self.cloud_id},
            "status": self.status,
            "checks": [{"id": c.id, "title": c.title, "facts": c.facts, "gaps": c.gaps, "warnings": c.warnings}
                       for c in self.checks],
            "not_checked": self.not_checked,
            "planned": self.planned,
        }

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
        lines += [f"Would {w['method']} {w['path']} ({w['operation']})" for w in self.planned]
        gaps = self.gaps
        lines.append(f"Result: {len(gaps)} gap(s)" + (" – fix them before the bot writes to Jira (ADR-0078)"
                                                      if gaps else " – the project is ready"))
        return "\n".join(lines) + "\n"

    def as_markdown(self) -> str:
        t = self.target
        mark = "❌" if self.gaps else "✅"
        lines = [f"### tracker-sync {self.mode}{' (dry-run)' if self.dry_run else ''} {mark}", "",
                 f"Project `{t.project}` on {t.site}, label `{t.label}`.", "",
                 "| Check | Gaps | Warnings | Facts |", "|---|---|---|---|"]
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


# --- command line ---------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tracker_sync.py", description=__doc__.split("\n\n")[0])
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--mode", choices=("bootstrap", "project", "full"))
    what.add_argument("--print-tracker", action="store_true", help="print none | jira and exit")
    parser.add_argument("--dry-run", action="store_true", help="send no write to Jira; list the writes instead")
    parser.add_argument("--root", default=".", help="repository root with .factory/factory.yaml (default: .)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    return parser


def main(argv: list[str] | None = None, env: Mapping[str, str] | None = None, *, site_url: str | None = None,
         gateway: str = GATEWAY, sleep: Callable[[float], None] = time.sleep) -> int:
    """`site_url` and `gateway` are for the tests' fake Jira only; a run uses the profile's site."""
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
        if args.mode in ("project", "full"):
            return _notice(args, env, "nothing-to-do",
                           f"mode {args.mode}: the projection arrives with roadmap US-36; nothing to do, no call to Jira")
        jira = Jira(site_url or target.site, gateway, token.strip(), (env.get("JIRA_USER") or "").strip() or None,
                    args.dry_run, sleep=sleep)
        report = bootstrap(jira, target)
    except (ConfigError, TrackerError) as error:
        print(f"tracker-sync: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report.as_json(), indent=2) if args.json else report.as_text(), end="" if not args.json else "\n")
    _summary(env, report.as_markdown())
    return 1 if report.gaps else 0


def _summary(env: Mapping[str, str], markdown: str) -> None:
    """Append to the workflow's job summary when the bot runs in a workflow (FR-010)."""
    path = env.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(markdown)


def _notice(args: argparse.Namespace, env: Mapping[str, str], status: str, message: str) -> int:
    """A run that calls nothing: the message as text or JSON, and in the job summary; exit 0."""
    if args.json:
        print(json.dumps({"schema": 1, "mode": args.mode, "dry_run": args.dry_run, "status": status,
                          "message": message}, indent=2))
    else:
        print(message)
    _summary(env, f"### tracker-sync {args.mode}\n\n{message}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
