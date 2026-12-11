"""Contract of tracker-sync with the Jira Cloud REST API (spec 424 FR-012, FR-013, SC-004; ADR-0078).

The pinned extract (fixtures/jira/swagger-v3.extract.json, written by scripts/jira_openapi_pin.py)
holds exactly the operations of tracker_sync.OPERATIONS; none is deprecated. Each operation,
called on the fake Jira with a valid request, answers a documented status with a body that
matches the pinned schema; the fake refuses requests the pin does not define.

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import json
import re
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))
import fake_jira  # noqa: E402
import openapi_check  # noqa: E402
import tracker_sync  # noqa: E402

PIN = fake_jira.PIN

# One valid request per operation: (path parameters, query, body).
VALID = {
    "myself": ({}, {}, None),
    "project": ({"projectIdOrKey": "FIN"}, {}, None),
    "statuses": ({"projectIdOrKey": "FIN"}, {}, None),
    "createmeta": ({"projectIdOrKey": "FIN"}, {"startAt": 0, "maxResults": 50}, None),
    "mypermissions": ({}, {"projectKey": "FIN", "permissions": "BROWSE_PROJECTS,ADMINISTER"}, None),
    "resolutions": ({}, {"startAt": 0, "maxResults": 50}, None),
    "linktypes": ({}, {}, None),
    "search": ({}, {}, {"jql": 'project = "FIN" AND labels = "af-demo"', "maxResults": 1, "fields": ["key"]}),
    "create_issue": ({}, {}, {"fields": {"project": {"key": "FIN"}, "summary": "Contract",
                                         "issuetype": {"name": "Task"}, "labels": ["af-demo"]},
                              "properties": [{"key": "ai-factory", "value": {"schema": 1, "ref": "demo/app/T-01"}}]}),
    # the projection (spec 429); FIN-1 is the ticket create_issue made above
    "get_issue": ({"issueIdOrKey": "FIN-1"}, {"fields": "summary,status,labels", "properties": "ai-factory"}, None),
    "edit_issue": ({"issueIdOrKey": "FIN-1"}, {}, {"fields": {"summary": "Contract 2"},
                                                   "update": {"labels": [{"add": "af-other"}]}}),
    "transitions": ({"issueIdOrKey": "FIN-1"}, {"expand": "transitions.fields"}, None),
    "do_transition": ({"issueIdOrKey": "FIN-1"}, {}, {"transition": {"id": "109"},
                                                      "fields": {"resolution": {"name": "Won't Do"}}}),
    "add_comment": ({"issueIdOrKey": "FIN-1"}, {}, {"body": {"type": "doc", "version": 1, "content": []}}),
    "remote_link": ({"issueIdOrKey": "FIN-1"}, {}, {"globalId": "ai-factory:demo/app/T-01",
                                                    "object": {"url": "https://github.com/demo/app", "title": "T-01"}}),
    "set_issue_property": ({"issueIdOrKey": "FIN-1", "propertyKey": "ai-factory"}, {}, {"schema": 1}),
    "set_user_property": ({"propertyKey": "ai-factory.demo.app"},
                          {"accountId": "712020:aaaabbbb-cccc-dddd-eeee-ffff00001111"}, {"schema": 1}),
    "get_user_property": ({"propertyKey": "ai-factory.demo.app"},
                          {"accountId": "712020:aaaabbbb-cccc-dddd-eeee-ffff00001111"}, None),
    "versions": ({"projectIdOrKey": "FIN"}, {}, None),
    # the intake gate (spec 435)
    "link_issues": ({}, {}, {"type": {"name": "Relates"}, "inwardIssue": {"key": "FIN-1"},
                             "outwardIssue": {"key": "FIN-1"}}),
    "delete_remote_link": ({"issueIdOrKey": "FIN-1"}, {"globalId": "ai-factory:demo/app/T-01"}, None),
    "delete_issue_property": ({"issueIdOrKey": "FIN-1", "propertyKey": "ai-factory"}, {}, None),
    "user_property_keys": ({}, {"accountId": "712020:aaaabbbb-cccc-dddd-eeee-ffff00001111"}, None),
    # the people map (spec 624): a search, an assignable check and an unassignment (`accountId: null`)
    "user_search": ({}, {"query": "person@example.org", "maxResults": 10}, None),
    "assignable_search": ({}, {"project": "FIN", "accountId": "acc-none"}, None),
    "assign_issue": ({"issueIdOrKey": "FIN-1"}, {}, {"accountId": None}),
    # the agent side (spec 449): the first attachment of FIN-1, added by the test before the call
    "attachment_content": ({"id": "70000"}, {"redirect": "false"}, None),
}


class Pin(unittest.TestCase):
    def test_x_pin(self) -> None:
        pin = PIN["x-pin"]
        self.assertEqual(pin["source"], "https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json")
        self.assertRegex(pin["sha256"], r"^[0-9a-f]{64}$")
        self.assertRegex(pin["fetched"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(pin["operations"], sorted(tracker_sync.OPERATIONS))

    def test_paths_are_exactly_the_operations(self) -> None:
        pinned = {(method.upper(), path) for path, item in PIN["paths"].items() for method in item if method != "parameters"}
        used = {(method, path) for method, path, _ in tracker_sync.OPERATIONS.values()}
        self.assertEqual(pinned, used)

    def test_no_deprecated_operation(self) -> None:
        for path, item in PIN["paths"].items():
            for method, operation in item.items():
                if method != "parameters":
                    self.assertFalse(operation.get("deprecated"), f"{method.upper()} {path} is deprecated")

    def test_every_ref_resolves(self) -> None:
        text = json.dumps(PIN)
        for ref in set(re.findall(r'"\$ref": "(#/[^"]+)"', text)):
            with self.subTest(ref=ref):
                self.assertIsInstance(openapi_check.resolve(PIN, {"$ref": ref}), dict)

    def test_kinds_follow_the_scopes(self) -> None:
        """A `read` operation needs a read scope, a `write` operation write:jira-work (the scope probes rely on it)."""
        for name, (method, path, kind) in tracker_sync.OPERATIONS.items():
            scopes = openapi_check.classic_scopes(PIN["paths"][path][method.lower()])
            self.assertTrue(set(scopes) <= set(tracker_sync.SCOPES), (name, scopes))
            self.assertEqual(kind == "write", scopes == ["write:jira-work"], (name, scopes))

    def test_valid_requests_cover_every_operation(self) -> None:
        self.assertEqual(set(VALID), set(tracker_sync.OPERATIONS))


class FakeAnswersAsJira(unittest.TestCase):
    def setUp(self) -> None:
        self.fake = fake_jira.FakeJira().__enter__()
        self.jira = tracker_sync.Jira(self.fake.url, self.fake.url, fake_jira.TOKEN, None, dry_run=False)

    def tearDown(self) -> None:
        self.fake.__exit__(None, None, None)

    def test_every_operation(self) -> None:
        for name, (params, query, body) in VALID.items():
            with self.subTest(operation=name):
                if name == "attachment_content":
                    self.fake.issues["FIN-1"].setdefault("attachments", []).append(("contract.txt", 8, b"contract"))
                response = self.jira.call(name, params, query or None, body, raw=name == "attachment_content")
                method, path, _ = tracker_sync.OPERATIONS[name]
                documented, _ = openapi_check.response_schema(PIN["paths"][path][method.lower()], response.status)
                self.assertTrue(documented)
                self.assertLess(response.status, 300, response.body)
        self.assertEqual(self.fake.violations, [])
        self.assertEqual({r["operation"] for r in self.fake.requests if r["operation"]},
                         {PIN["paths"][p][m.lower()]["operationId"] for m, p, _ in tracker_sync.OPERATIONS.values()})

    def test_error_answers_match_too(self) -> None:
        self.fake.project["visible"] = False
        self.assertEqual(self.jira.call("project", {"projectIdOrKey": "FIN"}).status, 404)
        self.assertEqual(self.jira.call("mypermissions", query={"projectKey": "FIN", "permissions": "BROWSE_PROJECTS"}).status, 404)
        self.assertEqual(self.jira.call("create_issue", body={"fields": {}}).status, 400)
        self.fake.project["scopes"] = []
        self.assertEqual(self.jira.call("myself").status, 401)
        self.assertEqual(self.fake.violations, [])

    def raw(self, method: str, path: str, body: bytes | None = None, content_type: str = "application/json") -> int:
        request = urllib.request.Request(f"{self.fake.url}/ex/jira/{fake_jira.CLOUD_ID}{path}", data=body, method=method,
                                         headers={"Authorization": f"Bearer {fake_jira.TOKEN}",
                                                  "Content-Type": content_type})
        try:
            with urllib.request.urlopen(request, timeout=5) as answer:
                return answer.status
        except urllib.error.HTTPError as error:
            with error:
                return error.code

    def test_fake_refuses_what_the_pin_does_not_define(self) -> None:
        cases = [
            ("GET", "/rest/api/3/resolution", None, "no such operation"),  # deprecated, not pinned
            ("DELETE", "/rest/api/3/issue", None, "no such operation"),
            ("GET", "/rest/api/3/myself?unknown=1", None, "undefined query parameter unknown"),
            ("GET", "/rest/api/3/mypermissions?projectKey=FIN", None, "missing required query parameter permissions"),
            ("POST", "/rest/api/3/search/jql", None, "required body is missing"),
            ("POST", "/rest/api/3/search/jql", b'{"jql": 5}', "$.jql: expected string"),
            ("POST", "/rest/api/3/search/jql", b'{"jql": "x", "bogus": 1}', "unexpected property bogus"),
            ("POST", "/rest/api/3/issue", b"not json", "not JSON"),
        ]
        for method, path, body, needle in cases:
            with self.subTest(method=method, path=path, body=body):
                self.fake.violations.clear()
                self.assertEqual(self.raw(method, path, body), 400)
                self.assertTrue(any(needle in v for v in self.fake.violations), self.fake.violations)

    def test_fake_checks_its_own_answers(self) -> None:
        self.fake.project["account"]["accountType"] = "robot"  # not in the enum of User.accountType
        self.jira.call("myself")
        self.assertTrue(any("accountType" in v for v in self.fake.violations), self.fake.violations)


class Validator(unittest.TestCase):
    DOC = {"components": {"schemas": {
        "Item": {"type": "object", "additionalProperties": False, "required": ["id"],
                 "properties": {"id": {"type": "string", "maxLength": 3}, "n": {"type": "integer", "nullable": True},
                                "kind": {"type": "string", "enum": ["a", "b"]},
                                "tags": {"type": "array", "uniqueItems": True, "items": {"type": "string"}}}},
        "Both": {"allOf": [{"$ref": "#/components/schemas/Item"}]},
        "Either": {"oneOf": [{"type": "string"}, {"type": "integer"}]},
    }}}

    def errors(self, name: str, value: object) -> list[str]:
        return openapi_check.validate(self.DOC, {"$ref": f"#/components/schemas/{name}"}, value)

    def test_cases(self) -> None:
        self.assertEqual(self.errors("Item", {"id": "1", "n": None, "kind": "a", "tags": ["x"]}), [])
        self.assertEqual(self.errors("Item", {}), ["$: missing required id"])
        self.assertEqual(self.errors("Item", {"id": "1", "x": 1}), ["$: unexpected property x"])
        self.assertEqual(self.errors("Item", {"id": "1234"}), ["$.id: longer than 3"])
        self.assertEqual(self.errors("Item", {"id": 1}), ["$.id: expected string, got int"])
        self.assertEqual(self.errors("Item", {"id": "1", "n": True}), ["$.n: expected integer, got bool"])
        self.assertEqual(self.errors("Item", {"id": "1", "kind": "c"}), ["$.kind: 'c' is not one of ['a', 'b']"])
        self.assertEqual(self.errors("Item", {"id": "1", "tags": ["x", "x"]}), ["$.tags: items are not unique"])
        self.assertEqual(self.errors("Item", {"id": "1", "tags": [1]}), ["$.tags[0]: expected string, got int"])
        self.assertEqual(self.errors("Item", None), ["$: null is not allowed"])
        self.assertEqual(self.errors("Both", {"id": "1"}), [])
        self.assertEqual(self.errors("Both", {}), ["$: missing required id"])
        self.assertEqual(self.errors("Either", 1), [])
        self.assertEqual(self.errors("Either", 1.5), ["$: matches 0 of the oneOf schemas"])

    def test_match_and_parameters(self) -> None:
        template, operation, params = openapi_check.match(PIN, "GET", "/rest/api/3/project/FIN/statuses")
        self.assertEqual((template, operation["operationId"], params),
                         ("/rest/api/3/project/{projectIdOrKey}/statuses", "getAllStatuses", {"projectIdOrKey": "FIN"}))
        self.assertIsNone(openapi_check.match(PIN, "GET", "/rest/api/3/project/FIN/statuses/x"))
        template, operation, _ = openapi_check.match(PIN, "GET", "/rest/api/3/mypermissions")
        required = [p["name"] for p in openapi_check.parameters(PIN, template, operation) if p["required"]]
        self.assertEqual(required, ["permissions"])  # required through x-changes


if __name__ == "__main__":
    unittest.main()
