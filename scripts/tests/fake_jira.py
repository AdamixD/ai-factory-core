"""A fake Jira Cloud for the tests of tracker-sync (spec 424 FR-012; ADR-0078).

It serves, on 127.0.0.1, the site's tenant information, the gateway's Jira operations of the
pinned OpenAPI extract (`fixtures/jira/swagger-v3.extract.json`) and a Confluence probe. Its
`project` is shaped like the trial project: a company-managed project FIN with the 10 states of
ADR-0081 for Epic, Story, Task, Bug and Initiative, a subtask type, the default resolutions, the
link type "Relates", a platform (service) account with an ordinary member's permissions and a
token with the classic scopes. A test changes `project` to remove one element.

Every request to `/ex/jira/<cloudId>/…` is checked against the extract: its method and path, its
query parameters (undefined ones refused, required ones demanded) and its JSON body. Every answer
of a pinned operation is checked against the extract's response schema for its status. A failed
check is appended to `violations` (and the request answered 400), so a test that ends with
`violations == []` has also checked the bot and the fake against the Jira API.

Standard library only.
"""

from __future__ import annotations

import base64
import copy
import json
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import openapi_check

EXTRACT = Path(__file__).resolve().parent / "fixtures/jira/swagger-v3.extract.json"
PIN = json.loads(EXTRACT.read_text(encoding="utf-8"))
TOKEN = "fake-token-for-tests"  # not a secret: only this fake accepts it
CLOUD_ID = "0b7e9b1c-1a2b-4c3d-8e9f-a0b1c2d3e4f5"
STATES = ("New", "Refining", "Ready for AI Intake Review", "AI Intake Review", "Approved Backlog",
          "To Do", "In Progress", "In Review", "Ready for Deployment", "Done")
CATEGORY = {"New": "new", "Refining": "new", "Ready for AI Intake Review": "new", "AI Intake Review": "indeterminate",
            "Approved Backlog": "new", "To Do": "new", "In Progress": "indeterminate", "In Review": "indeterminate",
            "Ready for Deployment": "indeterminate", "Done": "done"}
PERMISSIONS = ("BROWSE_PROJECTS", "CREATE_ISSUES", "EDIT_ISSUES", "TRANSITION_ISSUES", "RESOLVE_ISSUES",
               "LINK_ISSUES", "ADD_COMMENTS", "ASSIGN_ISSUES")


def trial_project() -> dict:
    """The shape of the trial project (a Jira Free company-managed project with a platform account)."""
    types = [
        {"id": "10000", "name": "Epic", "level": 1, "subtask": False, "states": list(STATES)},
        {"id": "10001", "name": "Story", "level": 0, "subtask": False, "states": list(STATES)},
        {"id": "10002", "name": "Task", "level": 0, "subtask": False, "states": list(STATES)},
        {"id": "10003", "name": "Bug", "level": 0, "subtask": False, "states": list(STATES)},
        {"id": "10004", "name": "Subtask", "level": -1, "subtask": True, "states": ["To Do", "In Progress", "Done"]},
        {"id": "10005", "name": "Initiative", "level": 0, "subtask": False, "states": list(STATES)},
    ]
    return {
        "cloud_id": CLOUD_ID,
        "key": "FIN",
        "name": "Finance trial",
        "style": "classic",
        "visible": True,
        "types": types,
        "account": {"accountId": "712020:aaaabbbb-cccc-dddd-eeee-ffff00001111", "accountType": "app",
                    "displayName": "AI Factory", "active": True},
        "user": None,  # JIRA_USER for Basic; None accepts Bearer only
        "token": TOKEN,
        "scopes": ["read:jira-work", "write:jira-work", "read:jira-user"],
        "permissions": {name: True for name in PERMISSIONS} | {"ADMINISTER": False, "ADMINISTER_PROJECTS": False,
                                                               "USER_PICKER": True},  # Browse users and groups
        "resolutions": ["Done", "Won't Do", "Duplicate", "Cannot Reproduce"],
        "link_types": [("Blocks", "is blocked by", "blocks"), ("Cloners", "is cloned by", "clones"),
                       ("Duplicate", "is duplicated by", "duplicates"), ("Relates", "relates to", "relates to")],
        "labelled": [],  # keys of tickets with the repository label
        "confluence": False,  # True: the token also reaches Confluence
        "page_size": 2,  # createmeta and resolution pages, to exercise paging
        "tenant_info": True,  # False: /_edge/tenant_info answers 404
        # the projection (spec 429)
        "initial_status": "New",
        "workflow": None,  # None: every state to every other; else {status: [statuses it may go to]}
        "resolution_field": True,  # transitions to Done offer the field resolution
        "done_sets_resolution": True,  # entering Done without the field sets resolution Done
        "clears_resolution": True,  # leaving Done clears the resolution
        "versions": [],  # names of the project's versions
        "search_page": 3,  # tickets per search page, to exercise nextPageToken
        # the people map (spec 624): each {accountId, name, email, hidden, active, type, assignable}
        "users": [],
    }


def person(account: str, name: str, email: str, *, hidden: bool = False, active: bool = True,
           assignable: bool = True, kind: str = "atlassian") -> dict:
    """A Jira user of the fake: `hidden` keeps the e-mail out of answers and out of the search's match, as Jira's
    privacy settings do (spec 624)."""
    return {"accountId": account, "name": name, "email": email, "hidden": hidden, "active": active,
            "assignable": assignable, "type": kind}


class FakeJira:
    def __init__(self) -> None:
        self.project = trial_project()
        self.violations: list[str] = []
        self.requests: list[dict] = []
        self.fail_next: list[tuple] = []  # (status, headers[, raw body]) answered before routing
        self.created = 0
        self.issues: dict[str, dict] = {}  # key -> ticket of the projection
        self.user_properties: dict[tuple[str, str], object] = {}  # (accountId, key) -> value
        self.break_at_write: int | None = None  # the n-th write and every later one answer 503 (an interruption)
        self.write_count = 0
        self.refuse_edit: set[str] = set()  # keys whose edits answer 400
        self.refuse_transition: set[str] = set()  # keys whose transitions answer 400
        self.refuse_assign: set[str] = set()  # keys whose assignee writes answer 400 (spec 624)
        self.refuse: set[str] = set()  # operationIds answered 401 "scope does not match" (a granular token)
        self.links: list[dict] = []  # issue links (spec 435)
        self.link_count = 0
        self.local_ids = 0  # the localIds the fake adds to stored descriptions, as Jira normalises them (spec 523)
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:  # quiet
                pass

            def do_GET(self) -> None:
                fake._handle(self, "GET")

            def do_POST(self) -> None:
                fake._handle(self, "POST")

            def do_PUT(self) -> None:
                fake._handle(self, "PUT")

            def do_DELETE(self) -> None:
                fake._handle(self, "DELETE")

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._thread = threading.Thread(target=self._server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)

    def __enter__(self) -> FakeJira:
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._server.shutdown()
        self._server.server_close()

    def writes(self) -> list[dict]:
        return [r for r in self.requests if r.get("kind") == "write"]

    # --- request handling ---------------------------------------------------

    def _handle(self, handler: BaseHTTPRequestHandler, method: str) -> None:
        parsed = urllib.parse.urlsplit(handler.path)
        length = int(handler.headers.get("Content-Length") or 0)
        raw = handler.rfile.read(length) if length else b""
        record = {"method": method, "path": parsed.path, "query": parsed.query, "kind": None, "operation": None}
        self.requests.append(record)
        record["body"] = None
        if self.fail_next:
            status, headers, *raw_body = self.fail_next.pop(0)
            if raw_body:  # (status, headers, bytes): an answer that is not JSON
                return self._send_raw(handler, status, raw_body[0], headers)
            return self._send(handler, status, {"errorMessages": ["injected"]}, headers)
        if parsed.path == "/_edge/tenant_info" and method == "GET":
            if not self.project["tenant_info"]:
                return self._send(handler, 404, None)
            return self._send(handler, 200, {"cloudId": self.project["cloud_id"]})
        prefix = f"/ex/confluence/{self.project['cloud_id']}/"
        if parsed.path.startswith(prefix):
            if not self._authenticated(handler):
                return self._send(handler, 401, {"message": "Unauthorized"})
            if self.project["confluence"]:
                return self._send(handler, 200, {"results": [], "size": 0})
            return self._send(handler, 401, {"code": 401, "message": "Unauthorized; scope does not match"})
        prefix = f"/ex/jira/{self.project['cloud_id']}"
        if not parsed.path.startswith(prefix + "/rest/"):
            self.violations.append(f"{method} {parsed.path}: not a gateway Jira path")
            return self._send(handler, 404, None)
        path = parsed.path[len(prefix):]
        found = openapi_check.match(PIN, method, path)
        if found is None:
            self.violations.append(f"{method} {path}: no such operation in the pinned extract")
            return self._send(handler, 400, {"errorMessages": ["not pinned"]})
        template, operation, params = found
        record["operation"] = operation["operationId"]
        record["kind"] = "read" if method == "GET" or operation["operationId"].startswith("search") else "write"
        if record["kind"] == "write":
            self.write_count += 1
            if self.break_at_write is not None and self.write_count >= self.break_at_write:
                record["kind"] = "refused"
                return self._send(handler, 503, {"errorMessages": ["interrupted"]})
        query = urllib.parse.parse_qs(parsed.query)
        problems = self._check_request(template, operation, query, raw, handler.headers.get("Content-Type", ""))
        if problems:
            self.violations += [f"{method} {template}: {p}" for p in problems]
            return self._send(handler, 400, {"errorMessages": problems, "errors": {}})
        if not self._authenticated(handler):
            return self._answer(handler, operation, 401, {"errorMessages": ["Client must be authenticated"], "errors": {}})
        needed = openapi_check.classic_scopes(operation)
        if (needed and not set(needed) & set(self.project["scopes"])) or operation["operationId"] in self.refuse:
            return self._answer(handler, operation, 401,
                                {"errorMessages": ["Unauthorized; scope does not match"], "errors": {}})
        body = json.loads(raw) if raw else None
        record["body"] = body
        status, payload = getattr(self, "_op_" + operation["operationId"])(params, query, body)
        if isinstance(payload, bytes):  # an attachment's content (spec 449): the bytes, not JSON
            documented, _schema = openapi_check.response_schema(operation, status)
            if not documented:
                self.violations.append(f"{operation['operationId']}: status {status} is not documented")
            return self._send_raw(handler, status, payload, {"Content-Type": "application/octet-stream"})
        return self._answer(handler, operation, status, payload)

    def _check_request(self, template: str, operation: dict, query: dict, raw: bytes, content_type: str) -> list[str]:
        problems = []
        declared = openapi_check.parameters(PIN, template, operation)
        names = {p["name"] for p in declared if p.get("in") == "query"}
        for name in query:
            if name not in names:
                problems.append(f"undefined query parameter {name}")
        for parameter in declared:
            if parameter.get("in") == "query" and parameter["required"] and parameter["name"] not in query:
                problems.append(f"missing required query parameter {parameter['name']}")
        schema = openapi_check.request_schema(operation)
        required = (operation.get("requestBody") or {}).get("required")
        if operation["operationId"] == "assignIssue" and raw and json.loads(raw) == {"accountId": None}:
            schema = {}  # the operation's description documents `null` as "unassigned"; its User schema does not say so
        if raw:
            if schema is None:
                problems.append("a body the operation does not take")
            elif "application/json" not in content_type:
                problems.append("a body without Content-Type application/json")
            else:
                try:
                    problems += openapi_check.validate(PIN, schema, json.loads(raw))
                except ValueError:
                    problems.append("a body that is not JSON")
        elif required:
            problems.append("the required body is missing")
        return problems

    def _authenticated(self, handler: BaseHTTPRequestHandler) -> bool:
        header = handler.headers.get("Authorization", "")
        token, user = self.project["token"], self.project["user"]
        if user is None:
            return header == f"Bearer {token}"
        return header == "Basic " + base64.b64encode(f"{user}:{token}".encode()).decode()

    def _answer(self, handler: BaseHTTPRequestHandler, operation: dict, status: int, payload: object) -> None:
        documented, schema = openapi_check.response_schema(operation, status)
        if not documented:
            self.violations.append(f"{operation['operationId']}: status {status} is not documented")
        elif schema is not None:
            self.violations += [f"{operation['operationId']} {status}: {e}"
                                for e in openapi_check.validate(PIN, schema, payload)]
        self._send(handler, status, payload)

    @staticmethod
    def _send(handler: BaseHTTPRequestHandler, status: int, payload: object, headers: dict | None = None) -> None:
        FakeJira._send_raw(handler, status, json.dumps(payload).encode() if payload is not None else b"", headers)

    @staticmethod
    def _send_raw(handler: BaseHTTPRequestHandler, status: int, data: bytes, headers: dict | None = None) -> None:
        handler.send_response(status)
        headers = dict(headers or {})
        handler.send_header("Content-Type", headers.pop("Content-Type", "application/json"))
        handler.send_header("Content-Length", str(len(data)))
        for key, value in headers.items():
            handler.send_header(key, value)
        handler.end_headers()
        handler.wfile.write(data)

    # --- operations ------------------------------------------------------------

    def _self(self, path: str) -> str:
        return f"https://api.atlassian.com/ex/jira/{self.project['cloud_id']}/rest/api/3/{path}"

    def _project_found(self, key: str) -> bool:
        return self.project["visible"] and key == self.project["key"]

    def _op_getCurrentUser(self, params, query, body):
        account = self.project["account"]
        return 200, {**account, "self": self._self(f"user?accountId={account['accountId']}")}

    def _op_getProject(self, params, query, body):
        if not self._project_found(params["projectIdOrKey"]):
            return 404, None
        p = self.project
        return 200, {"id": "10100", "key": p["key"], "name": p["name"], "style": p["style"],
                     "projectTypeKey": "software", "simplified": p["style"] == "next-gen",
                     "self": self._self("project/10100")}

    def _op_getAllStatuses(self, params, query, body):
        if not self._project_found(params["projectIdOrKey"]):
            return 404, None
        answer = []
        for t in self.project["types"]:
            statuses = [{"id": str(20000 + STATES.index(s) if s in STATES else 29999), "name": s,
                         "self": self._self(f"status/{s}"), "description": "",
                         "statusCategory": {"id": 2, "key": CATEGORY.get(s, "new"), "colorName": "blue-gray",
                                            "name": CATEGORY.get(s, "new"), "self": self._self("statuscategory/2")}}
                        for s in t["states"]]
            answer.append({"id": t["id"], "name": t["name"], "subtask": t["subtask"], "statuses": statuses,
                           "self": self._self(f"issueType/{t['id']}")})
        return 200, answer

    def _op_getCreateIssueMetaIssueTypes(self, params, query, body):
        if not self._project_found(params["projectIdOrKey"]):
            return 400, None
        if not self.project["permissions"].get("CREATE_ISSUES"):
            types = []
        else:
            types = [{"id": t["id"], "name": t["name"], "subtask": t["subtask"], "hierarchyLevel": t["level"],
                      "description": "", "iconUrl": "", "self": self._self(f"issuetype/{t['id']}")}
                     for t in self.project["types"]]
        return 200, self._page(query, types, "issueTypes", total=True)

    def _op_getMyPermissions(self, params, query, body):
        if query.get("projectKey", [None])[0] not in (None, self.project["key"]) or not self.project["visible"]:
            return 404, {"errorMessages": ["No project could be found"], "errors": {}}
        wanted = query["permissions"][0].split(",")
        answer = {}
        for index, name in enumerate(wanted):
            kind = "GLOBAL" if name in ("ADMINISTER", "USER_PICKER") else "PROJECT"
            answer[name] = {"id": str(index + 1), "key": name, "name": name.title(), "type": kind, "description": "",
                            "havePermission": bool(self.project["permissions"].get(name))}
        return 200, {"permissions": answer}

    def _op_searchResolutions(self, params, query, body):
        values = [{"id": str(index + 1), "name": name, "description": "", "default": False,
                   "self": self._self(f"resolution/{index + 1}")}
                  for index, name in enumerate(self.project["resolutions"])]
        return 200, self._page(query, values, "values", total=True, last=True)

    def _op_getIssueLinkTypes(self, params, query, body):
        return 200, {"issueLinkTypes": [{"id": str(10000 + index), "name": name, "inward": inward, "outward": outward,
                                         "self": self._self(f"issueLinkType/{10000 + index}")}
                                        for index, (name, inward, outward) in enumerate(self.project["link_types"])]}

    def _op_searchAndReconsileIssuesUsingJqlPost(self, params, query, body):
        if not isinstance(body, dict) or not body.get("jql"):
            return 400, None
        jql = body["jql"]
        labels = re.findall(r'labels\s*=\s*"([^"]+)"', jql)
        status = re.search(r'status\s*=\s*"([^"]+)"', jql)
        not_status = re.search(r'status\s*!=\s*"([^"]+)"', jql)
        kind = re.search(r'issuetype\s*=\s*"([^"]+)"', jql)
        resolved = re.search(r"resolution\s+IS\s+(NOT\s+)?EMPTY", jql, re.IGNORECASE)
        stored = [t for t in self.issues.values() if all(label in t["labels"] for label in labels)
                  and (status is None or t["status"] == status.group(1))
                  and (not_status is None or t["status"] != not_status.group(1))
                  and (kind is None or t["type"] == kind.group(1))
                  and (resolved is None or bool(t["resolution"]) == bool(resolved.group(1)))]
        if re.search(r"ORDER\s+BY\s+created\s+DESC", jql, re.IGNORECASE):
            stored.reverse()
        if self.project["labelled"] and not (status or not_status or kind or resolved):
            # bootstrap's synthetic tickets (keys only) for its label search
            issues = [{"id": str(30000 + index), "key": key, "self": self._self(f"issue/{30000 + index}"),
                       "fields": {}} for index, key in enumerate(self.project["labelled"][: body.get("maxResults", 50)])]
            return 200, {"issues": issues, "isLast": True}
        start = int(body.get("nextPageToken") or 0)
        size = min(body.get("maxResults", 50), self.project["search_page"])
        page = stored[start:start + size]
        answer = {"issues": [self._bean(t, body.get("fields") or [], body.get("properties") or []) for t in page],
                  "isLast": start + size >= len(stored)}
        if not answer["isLast"]:
            answer["nextPageToken"] = str(start + size)
        return 200, answer

    def _op_createIssue(self, params, query, body):
        fields = (body or {}).get("fields") or {}
        if "project" not in fields:
            return 400, {"errorMessages": [], "errors": {"project": "Specify a valid project ID or key"}}
        if not self.project["permissions"].get("CREATE_ISSUES"):
            return 403, {"errorMessages": ["You do not have permission to create issues in this project."],
                         "errors": {}}
        types = {t["name"]: t for t in self.project["types"]}
        kind = (fields.get("issuetype") or {}).get("name")
        if kind not in types or not fields.get("summary"):
            return 400, {"errorMessages": [], "errors": {"issuetype": "Specify a valid issue type and a summary"}}
        self.created += 1
        key = f"{self.project['key']}-{self.created}"
        self.issues[key] = {
            "id": str(40000 + self.created), "key": key, "type": kind, "summary": fields["summary"],
            "labels": list(fields.get("labels") or []), "description": self._normalised(fields.get("description")),
            "status": self.project["initial_status"], "resolution": None, "fixVersions": [],
            "properties": {p["key"]: p["value"] for p in (body or {}).get("properties") or []},
            "comments": [], "remote_links": {}, "attachments": [], "links": [], "assignee": None,
        }
        return 201, {"id": str(40000 + self.created), "key": key, "self": self._self(f"issue/{40000 + self.created}")}

    # --- the projection's tickets (spec 429) ---------------------------------------

    def _status(self, name: str) -> dict:
        index = STATES.index(name) if name in STATES else 99
        return {"id": str(20000 + index), "name": name, "self": self._self(f"status/{20000 + index}"),
                "description": "", "iconUrl": "",
                "statusCategory": {"id": 2, "key": CATEGORY.get(name, "new"), "colorName": "blue-gray",
                                   "name": CATEGORY.get(name, "new"), "self": self._self("statuscategory/2")}}

    def _version(self, name: str) -> dict:
        index = self.project["versions"].index(name)
        return {"id": str(10500 + index), "name": name, "self": self._self(f"version/{10500 + index}"),
                "archived": False, "released": True, "projectId": 10100}

    def _bean(self, ticket: dict, fields: list[str], properties: list[str]) -> dict:
        everything = "*all" in fields or not fields
        values = {
            "summary": ticket["summary"],
            "status": self._status(ticket["status"]),
            "labels": list(ticket["labels"]),
            "resolution": ({"id": "1", "name": ticket["resolution"], "self": self._self("resolution/1")}
                           if ticket["resolution"] else None),
            "fixVersions": [self._version(name) for name in ticket["fixVersions"]],
            "issuetype": {"id": "1", "name": ticket["type"]},
            "description": ticket["description"],
            "assignee": self._user_bean(self._user(ticket.get("assignee"))) if ticket.get("assignee") else None,
            "attachment": [{"id": str(70000 + index), "filename": name, "size": size, "mimeType": "application/octet-stream",
                            "self": self._self(f"attachment/{70000 + index}")}
                           for index, (name, size, *_content) in enumerate(ticket.get("attachments", []))],
            "issuelinks": [self._link_bean(ticket["key"], link) for link in ticket.get("links", [])],
            "comment": {"comments": [self._comment_bean(index, comment) for index, comment in enumerate(ticket["comments"])],
                        "maxResults": len(ticket["comments"]), "total": len(ticket["comments"]), "startAt": 0},
        }
        bean = {"id": ticket["id"], "key": ticket["key"], "self": self._self(f"issue/{ticket['id']}"),
                "fields": {name: value for name, value in values.items() if everything or name in fields}}
        wanted = {key: ticket["properties"][key] for key in properties if key in ticket["properties"]}
        if properties:
            bean["properties"] = wanted
        return bean

    @staticmethod
    def _comment_bean(index: int, comment: object) -> dict:
        """A comment: its body (the bot's comments), or a dict with `author`, `body` and optionally `updated`
        (a person's comment, spec 449)."""
        if isinstance(comment, dict) and "author" in comment and "body" in comment:
            bean = {"id": str(50001 + index), "body": comment["body"], "created": "2026-12-09T10:00:00.000+0000",
                    "updated": comment.get("updated", "2026-12-09T10:00:00.000+0000")}
            bean["author"] = {"accountId": f"acc-{comment['author']}", "displayName": comment["author"]}
            return bean
        return {"id": str(50001 + index), "body": comment, "created": "2026-12-09T10:00:00.000+0000"}

    def _link_bean(self, key: str, link: dict) -> dict:
        """A link as GET /issue shows it on one side: the other issue as inwardIssue or outwardIssue."""
        name, inward, outward = next(t for t in self.project["link_types"] if t[0] == link["type"])
        bean = {"id": link["id"], "type": {"id": "10003", "name": name, "inward": inward, "outward": outward}}
        if link["outward"] == key:
            bean["inwardIssue"] = {"key": link["inward"]}
        else:
            bean["outwardIssue"] = {"key": link["outward"]}
        return bean

    def _ticket(self, key: str) -> dict | None:
        return self.issues.get(key)

    # --- people (spec 624) ---------------------------------------------------------

    def _user(self, account: str | None) -> dict | None:
        return next((u for u in self.project["users"] if u["accountId"] == account), None)

    def _user_bean(self, user: dict | None) -> dict | None:
        if user is None:
            return None
        bean = {"accountId": user["accountId"], "accountType": user["type"], "active": user["active"],
                "displayName": user["name"], "self": self._self(f"user?accountId={user['accountId']}")}
        if not user["hidden"]:
            bean["emailAddress"] = user["email"]
        return bean

    def _op_findUsers(self, params, query, body):
        if not self.project["permissions"].get("USER_PICKER"):
            return 200, []  # "calls by users without the required permission return empty search results"
        text = (query.get("query") or [""])[0].lower()
        account = (query.get("accountId") or [None])[0]
        if bool(text) == bool(account):
            return 400, None
        found = [u for u in self.project["users"]
                 if (account and u["accountId"] == account)
                 or (text and (u["name"].lower().startswith(text) or (not u["hidden"] and u["email"].lower() == text)))]
        return 200, [self._user_bean(u) for u in found]

    def _op_findAssignableUsers(self, params, query, body):
        if not self._project_found((query.get("project") or [""])[0]):
            return 404, None
        account = (query.get("accountId") or [None])[0]
        found = [u for u in self.project["users"] if u["accountId"] == account and u["assignable"] and u["active"]]
        return 200, [self._user_bean(u) for u in found]

    def _op_assignIssue(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        if not self.project["permissions"].get("ASSIGN_ISSUES"):
            return 403, None
        account = (body or {}).get("accountId")
        user = self._user(account)
        if ticket["key"] in self.refuse_assign or (account is not None and (user is None or not user["assignable"])):
            return 400, None
        ticket["assignee"] = account
        return 204, None

    def _targets(self, status: str) -> list[str]:
        workflow = self.project["workflow"]
        if workflow is None:
            return [s for s in STATES if s != status]
        return list(workflow.get(status, []))

    def _op_getIssue(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        fields = ",".join(query.get("fields", [])).split(",") if query.get("fields") else []
        properties = ",".join(query.get("properties", [])).split(",") if query.get("properties") else []
        return 200, self._bean(ticket, [f for f in fields if f], [p for p in properties if p])

    def _op_editIssue(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        if ticket["key"] in self.refuse_edit:
            return 400, {"errorMessages": ["Field 'labels' cannot be set. It is not on the appropriate screen."],
                         "errors": {}}
        fields = (body or {}).get("fields") or {}
        update = (body or {}).get("update") or {}
        if "summary" in fields:
            ticket["summary"] = fields["summary"]
        if "description" in fields:
            ticket["description"] = self._normalised(fields["description"])
        if "labels" in fields:
            ticket["labels"] = list(fields["labels"])
        for operation in update.get("labels", []):
            if "add" in operation and operation["add"] not in ticket["labels"]:
                ticket["labels"].append(operation["add"])
            if "remove" in operation and operation["remove"] in ticket["labels"]:
                ticket["labels"].remove(operation["remove"])
        for operation in update.get("fixVersions", []):
            wanted = (operation.get("add") or {}).get("id")
            names = [v for v in self.project["versions"] if self._version(v)["id"] == wanted]
            if not names:
                return 400, {"errorMessages": [], "errors": {"fixVersions": f"Version id {wanted} is not valid"}}
            if names[0] not in ticket["fixVersions"]:
                ticket["fixVersions"].append(names[0])
        return 204, None

    def _op_getTransitions(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        transitions = []
        for target in self._targets(ticket["status"]):
            transition = {"id": str(100 + STATES.index(target)), "name": f"To {target}", "to": self._status(target),
                          "hasScreen": False, "isGlobal": True, "isInitial": False, "isAvailable": True,
                          "isConditional": False}
            if "transitions.fields" in ",".join(query.get("expand", [])):
                transition["fields"] = {}
                if target == "Done" and self.project["resolution_field"]:
                    transition["fields"]["resolution"] = {
                        "key": "resolution", "name": "Resolution", "required": False, "operations": ["set"],
                        "schema": {"type": "resolution", "system": "resolution"},
                        "allowedValues": [{"name": name} for name in self.project["resolutions"]]}
            transitions.append(transition)
        return 200, {"transitions": transitions}

    def _op_doTransition(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        if ticket["key"] in self.refuse_transition:
            return 400, {"errorMessages": ["The transition is blocked by a validator."], "errors": {}}
        wanted = ((body or {}).get("transition") or {}).get("id")
        targets = {str(100 + STATES.index(t)): t for t in self._targets(ticket["status"])}
        if wanted not in targets:
            return 400, {"errorMessages": [f"Transition id '{wanted}' is not valid for this issue."], "errors": {}}
        resolution = (((body or {}).get("fields") or {}).get("resolution") or {}).get("name")
        if resolution is not None and (targets[wanted] != "Done" or not self.project["resolution_field"]):
            return 400, {"errorMessages": [], "errors": {"resolution": "Field 'resolution' cannot be set."}}
        if resolution is not None and resolution not in self.project["resolutions"]:
            return 400, {"errorMessages": [], "errors": {"resolution": f"Resolution '{resolution}' is not valid."}}
        self._set_status(ticket, targets[wanted], resolution)
        return 204, None

    def _set_status(self, ticket: dict, status: str, resolution: str | None = None) -> None:
        if ticket["status"] == "Done" and status != "Done" and self.project["clears_resolution"]:
            ticket["resolution"] = None
        if status == "Done":
            if resolution:
                ticket["resolution"] = resolution
            elif self.project["done_sets_resolution"] and not ticket["resolution"]:
                ticket["resolution"] = "Done"
        ticket["status"] = status

    def _op_addComment(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        ticket["comments"].append((body or {}).get("body"))
        number = 50000 + len(ticket["comments"])
        return 201, {"id": str(number), "self": self._self(f"issue/{ticket['id']}/comment/{number}"),
                     "body": (body or {}).get("body"), "created": "2026-12-09T10:00:00.000+0000"}

    def _op_createOrUpdateRemoteIssueLink(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        global_id = body.get("globalId") or f"anonymous-{len(ticket['remote_links'])}"
        status = 200 if global_id in ticket["remote_links"] else 201
        ticket["remote_links"][global_id] = body
        number = 60000 + list(ticket["remote_links"]).index(global_id)
        return status, {"id": number, "self": self._self(f"issue/{ticket['id']}/remotelink/{number}")}

    def _op_setIssueProperty(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None:
            return 404, None
        status = 200 if params["propertyKey"] in ticket["properties"] else 201
        ticket["properties"][params["propertyKey"]] = body
        return status, None

    def _op_getUserProperty(self, params, query, body):
        account = query.get("accountId", [None])[0]
        if account != self.project["account"]["accountId"]:
            return 403, None
        key = (account, params["propertyKey"])
        if key not in self.user_properties:
            return 404, None
        return 200, {"key": params["propertyKey"], "value": copy.deepcopy(self.user_properties[key])}

    def _op_setUserProperty(self, params, query, body):
        account = query.get("accountId", [None])[0]
        if account != self.project["account"]["accountId"]:
            return 403, None
        if len(json.dumps(body).encode()) > 32768:
            return 400, None
        key = (account, params["propertyKey"])
        status = 200 if key in self.user_properties else 201
        self.user_properties[key] = copy.deepcopy(body)
        return status, None

    # --- the intake gate (spec 435) ---------------------------------------------------

    def _op_linkIssues(self, params, query, body):
        name = ((body or {}).get("type") or {}).get("name")
        inward = ((body or {}).get("inwardIssue") or {}).get("key")
        outward = ((body or {}).get("outwardIssue") or {}).get("key")
        if name not in [t[0] for t in self.project["link_types"]]:
            return 404, None
        if self._ticket(inward) is None or self._ticket(outward) is None:
            return 404, None
        self.link_count += 1
        link = {"id": str(80000 + self.link_count), "type": name, "inward": inward, "outward": outward}
        self.links.append(link)
        for key in {inward, outward}:
            self.issues[key]["links"].append(link)
        return 201, {}

    def _op_deleteRemoteIssueLinkByGlobalId(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        global_id = query.get("globalId", [None])[0]
        if ticket is None or global_id not in ticket["remote_links"]:
            return 404, None
        del ticket["remote_links"][global_id]
        return 204, None

    def _op_deleteIssueProperty(self, params, query, body):
        ticket = self._ticket(params["issueIdOrKey"])
        if ticket is None or params["propertyKey"] not in ticket["properties"]:
            return 404, None
        del ticket["properties"][params["propertyKey"]]
        return 204, None

    def _op_getUserPropertyKeys(self, params, query, body):
        account = query.get("accountId", [None])[0]
        if account != self.project["account"]["accountId"]:
            return 403, None
        keys = sorted(key for owner, key in self.user_properties if owner == account)
        return 200, {"keys": [{"key": key, "self": self._self(f"user/properties/{key}?accountId={account}")}
                              for key in keys]}

    def _op_getAttachmentContent(self, params, query, body):
        """The bytes of an attachment (spec 449): `content` of the ticket's attachment, or `size` bytes."""
        if query.get("redirect") != ["false"]:
            self.violations.append("getAttachmentContent: without redirect=false the answer is a redirect")
        for ticket in self.issues.values():
            for index, attachment in enumerate(ticket.get("attachments", [])):
                if str(70000 + index) == params["id"]:
                    name, size, *content = attachment
                    return 200, content[0] if content else b"a" * size
        return 404, {"errorMessages": ["The attachment does not exist."], "errors": {}}

    def _op_getProjectVersions(self, params, query, body):
        if not self._project_found(params["projectIdOrKey"]):
            return 404, None
        return 200, [self._version(name) for name in self.project["versions"]]

    def _normalised(self, document: object) -> object:
        """A description as Jira stores it: a fresh `localId` on every paragraph (spec 523: the bot compares what
        Jira returns after its write, never its own document)."""
        document = copy.deepcopy(document)

        def walk(node: object) -> None:
            if isinstance(node, dict):
                if node.get("type") == "paragraph":
                    self.local_ids += 1
                    node["attrs"] = {**(node.get("attrs") or {}), "localId": f"fake-{self.local_ids}"}
                for child in node.get("content") or []:
                    walk(child)

        walk(document)
        return document

    # --- helpers for the tests ---------------------------------------------------

    def person_edit(self, key: str, description: object) -> None:
        """A person's edit of a ticket's description in the Jira UI (spec 523)."""
        self.issues[key]["description"] = self._normalised(description)

    def move(self, key: str, status: str) -> None:
        """A person's move in the Jira UI (no workflow check)."""
        self._set_status(self.issues[key], status)

    def person_ticket(self, summary: str, labels: list[str], *, description: object = None, kind: str = "Initiative",
                      status: str = "Ready for AI Intake Review", attachments: list[tuple] | None = None) -> str:
        """A ticket a person created in the Jira UI (no property); its key."""
        self.created += 1
        key = f"{self.project['key']}-{self.created}"
        self.issues[key] = {
            "id": str(40000 + self.created), "key": key, "type": kind, "summary": summary, "labels": list(labels),
            "description": description, "status": status, "resolution": None, "fixVersions": [], "properties": {},
            "comments": [], "remote_links": {}, "attachments": list(attachments or []), "links": [],
        }
        return key

    def by_ref(self, ref: str) -> dict | None:
        found = [t for t in self.issues.values() if (t["properties"].get("ai-factory") or {}).get("ref") == ref]
        assert len(found) <= 1, f"{len(found)} tickets for {ref}"
        return found[0] if found else None

    def _page(self, query: dict, items: list, key: str, *, total: bool, last: bool = False) -> dict:
        start = int(query.get("startAt", ["0"])[0])
        size = min(int(query.get("maxResults", ["50"])[0]), self.project["page_size"])
        page = copy.deepcopy(items[start:start + size])
        answer = {key: page, "startAt": start, "maxResults": size}
        if total:
            answer["total"] = len(items)
        if last:
            answer["isLast"] = start + size >= len(items)
        return answer
