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
               "LINK_ISSUES", "ADD_COMMENTS")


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
        "permissions": {name: True for name in PERMISSIONS} | {"ADMINISTER": False, "ADMINISTER_PROJECTS": False},
        "resolutions": ["Done", "Won't Do", "Duplicate", "Cannot Reproduce"],
        "link_types": [("Blocks", "is blocked by", "blocks"), ("Cloners", "is cloned by", "clones"),
                       ("Duplicate", "is duplicated by", "duplicates"), ("Relates", "relates to", "relates to")],
        "labelled": [],  # keys of tickets with the repository label
        "confluence": False,  # True: the token also reaches Confluence
        "page_size": 2,  # createmeta and resolution pages, to exercise paging
        "tenant_info": True,  # False: /_edge/tenant_info answers 404
    }


class FakeJira:
    def __init__(self) -> None:
        self.project = trial_project()
        self.violations: list[str] = []
        self.requests: list[dict] = []
        self.fail_next: list[tuple] = []  # (status, headers[, raw body]) answered before routing
        self.created = 0
        self.refuse: set[str] = set()  # operationIds answered 401 "scope does not match" (a granular token)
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
        status, payload = getattr(self, "_op_" + operation["operationId"])(params, query, body)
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
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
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
            kind = "GLOBAL" if name == "ADMINISTER" else "PROJECT"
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
        keys = self.project["labelled"][: body.get("maxResults", 50)]
        issues = [{"id": str(30000 + index), "key": key, "self": self._self(f"issue/{30000 + index}"),
                   "fields": {}} for index, key in enumerate(keys)]
        return 200, {"issues": issues, "isLast": True}

    def _op_createIssue(self, params, query, body):
        fields = (body or {}).get("fields") or {}
        if "project" not in fields:
            return 400, {"errorMessages": [], "errors": {"project": "Specify a valid project ID or key"}}
        if not self.project["permissions"].get("CREATE_ISSUES"):
            return 403, {"errorMessages": ["You do not have permission to create issues in this project."],
                         "errors": {}}
        self.created += 1
        return 201, {"id": str(40000 + self.created), "key": f"{self.project['key']}-{self.created}",
                     "self": self._self(f"issue/{40000 + self.created}")}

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
