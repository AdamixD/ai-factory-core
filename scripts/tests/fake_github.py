"""A fake GitHub REST API for the tests of tracker-sync (specs 429 and 435; FR-49, FR-53, ADR-0078).

It serves, on 127.0.0.1, the two listings the bot reads – `GET /repos/{owner}/{repo}/issues` and
`GET /repos/{owner}/{repo}/pulls` with `state=all` – from in-memory lists, paged by `per_page`
with a `Link: <…>; rel="next"` header as GitHub does, and refuses a request without the token.
For the intake gate (spec 435) it also takes the writes the bot makes: `POST …/issues`,
`PATCH …/issues/{n}`, `POST …/issues/{n}/comments`, `GET …/labels/{name}` and `POST …/labels`,
and reads `GET …/issues/{n}/comments`;
`break_at_write = n` answers 503 from the n-th write on (an interrupted run), and
`drop_labels` drops the labels of a new issue silently, as GitHub does for an account without
push access.
The answers carry only the fields the bot reads, shaped like GitHub's documented responses
(an issue's `type` is the issue type object, ADR-0043; a pull request listed by /issues carries
`pull_request`).

Standard library only.
"""

from __future__ import annotations

import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = "fake-github-token-for-tests"  # not a secret: only this fake accepts it


class FakeGitHub:
    def __init__(self, repository: str = "demo/app") -> None:
        self.repository = repository
        self.issues: list[dict] = []
        self.pulls: list[dict] = []
        self.requests: list[str] = []
        self.page_size = 100  # GitHub's maximum per_page; a test lowers it to exercise paging
        self.down = False  # True: every request answers 503
        self.labels: set[str] = set()  # the repository's labels
        self.comments: dict[int, list[str]] = {}  # issue number -> comment bodies
        self.write_count = 0
        self.break_at_write: int | None = None  # the n-th write and every later one answer 503
        self.drop_labels = False  # a new issue's labels are dropped without an error
        self.refuse_writes: int | None = None  # every write answers this status (401, 403: a token without issues: write)
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:  # quiet
                pass

            def do_GET(self) -> None:
                fake._handle(self)

            def do_POST(self) -> None:
                fake._write(self, "POST")

            def do_PATCH(self) -> None:
                fake._write(self, "PATCH")

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._thread = threading.Thread(target=self._server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)

    def __enter__(self) -> FakeGitHub:
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._server.shutdown()
        self._server.server_close()

    # --- data helpers -------------------------------------------------------------

    def issue(self, number: int, title: str, *, kind: str | None = "User Story", state: str = "open",
              reason: str | None = None, body: str = "", labels: tuple[str, ...] = (),
              assignees: tuple[str, ...] = ()) -> dict:
        """Add or replace an issue; `kind` is its issue type (None: no type)."""
        issue = {"number": number, "title": title, "state": state, "state_reason": reason,
                 "type": {"id": 1, "name": kind} if kind else None, "body": body,
                 "labels": [{"name": name} for name in labels], "assignees": [{"login": a} for a in assignees],
                 "html_url": f"https://github.com/{self.repository}/issues/{number}"}
        self.labels |= set(labels)
        self.issues = [i for i in self.issues if i["number"] != number] + [issue]
        return issue

    def close(self, number: int, reason: str = "completed") -> None:
        for issue in self.issues:
            if issue["number"] == number:
                issue.update(state="closed", state_reason=reason)

    def get(self, number: int) -> dict:
        return next(i for i in self.issues if i["number"] == number)

    def label(self, number: int, name: str) -> None:
        """A person adds a label to an issue."""
        self.labels.add(name)
        self.get(number)["labels"].append({"name": name})

    def assign(self, number: int, login: str) -> None:
        self.get(number)["assignees"].append({"login": login})

    def intake_issues(self) -> list[dict]:
        return [i for i in self.issues if any(label["name"] == "intake" for label in i["labels"])]

    def reopen(self, number: int) -> None:
        for issue in self.issues:
            if issue["number"] == number:
                issue.update(state="open", state_reason="reopened")

    def pull(self, number: int, head: str, *, base: str = "develop", body: str = "", state: str = "open",
             merged_at: str | None = None, sha: str | None = None) -> dict:
        """Add or replace a pull request; merged ones carry `merged_at` and `merge_commit_sha`."""
        pull = {"number": number, "state": state, "head": {"ref": head}, "base": {"ref": base}, "body": body,
                "merged_at": merged_at, "merge_commit_sha": sha,
                "html_url": f"https://github.com/{self.repository}/pull/{number}"}
        self.pulls = [p for p in self.pulls if p["number"] != number] + [pull]
        return pull

    # --- request handling -----------------------------------------------------------

    def _handle(self, handler: BaseHTTPRequestHandler) -> None:
        parsed = urllib.parse.urlsplit(handler.path)
        self.requests.append(handler.path)
        if self.down:
            return self._send(handler, 503, {"message": "Service unavailable"})
        if handler.headers.get("Authorization") != f"Bearer {TOKEN}":
            return self._send(handler, 401, {"message": "Bad credentials"})
        query = urllib.parse.parse_qs(parsed.query)
        prefix = f"/repos/{self.repository}/"
        parts = parsed.path[len(prefix):].split("/") if parsed.path.startswith(prefix) else []
        if parts[:1] == ["issues"] and len(parts) == 3 and parts[1].isdigit() and parts[2] == "comments":
            bodies = self.comments.get(int(parts[1]), [])
            return self._send(handler, 200, [{"id": index + 1, "body": body} for index, body in enumerate(bodies)])
        if parsed.path.startswith(prefix + "labels/"):
            name = urllib.parse.unquote(parsed.path[len(prefix + "labels/"):])
            if name in self.labels:
                return self._send(handler, 200, {"name": name})
            return self._send(handler, 404, {"message": "Not Found"})
        if not parsed.path.startswith(prefix) or query.get("state") != ["all"]:
            return self._send(handler, 404, {"message": "Not Found"})
        what = parsed.path[len(prefix):]
        if what == "issues":  # GitHub lists pull requests among the issues
            items = self.issues + [{"number": p["number"], "title": f"PR {p['number']}", "state": p["state"],
                                    "state_reason": None, "type": None, "body": p["body"], "labels": [],
                                    "assignees": [], "pull_request": {"url": p["html_url"]},
                                    "html_url": p["html_url"]} for p in self.pulls]
        elif what == "pulls":
            items = self.pulls
        else:
            return self._send(handler, 404, {"message": "Not Found"})
        items = sorted(items, key=lambda item: -item["number"])
        size = min(int(query.get("per_page", ["30"])[0]), self.page_size)
        page = int(query.get("page", ["1"])[0])
        chunk = items[(page - 1) * size: page * size]
        headers = {}
        if page * size < len(items):
            following = urllib.parse.urlencode({**{k: v[0] for k, v in query.items()}, "page": page + 1})
            headers["Link"] = f'<{self.url}{parsed.path}?{following}>; rel="next"'
        return self._send(handler, 200, chunk, headers)

    def _write(self, handler: BaseHTTPRequestHandler, method: str) -> None:
        parsed = urllib.parse.urlsplit(handler.path)
        length = int(handler.headers.get("Content-Length") or 0)
        body = json.loads(handler.rfile.read(length)) if length else {}
        self.requests.append(f"{method} {handler.path}")
        if handler.headers.get("Authorization") != f"Bearer {TOKEN}":
            return self._send(handler, 401, {"message": "Bad credentials"})
        self.write_count += 1
        if self.refuse_writes:
            return self._send(handler, self.refuse_writes, {"message": "Resource not accessible by integration"})
        if self.down or (self.break_at_write is not None and self.write_count >= self.break_at_write):
            return self._send(handler, 503, {"message": "Service unavailable"})
        prefix = f"/repos/{self.repository}/"
        what = parsed.path[len(prefix):] if parsed.path.startswith(prefix) else ""
        parts = what.split("/")
        if method == "POST" and what == "labels":
            self.labels.add(body["name"])
            return self._send(handler, 201, {"name": body["name"]})
        if method == "POST" and what == "issues":
            number = max([i["number"] for i in self.issues] + [p["number"] for p in self.pulls] + [0]) + 1
            labels = [] if self.drop_labels else [name for name in body.get("labels", [])]
            self.labels |= set(labels)
            issue = self.issue(number, body["title"], kind=None, body=body.get("body") or "", labels=tuple(labels))
            return self._send(handler, 201, issue)
        if len(parts) >= 2 and parts[0] == "issues" and parts[1].isdigit():
            found = [i for i in self.issues if i["number"] == int(parts[1])]
            if not found:
                return self._send(handler, 404, {"message": "Not Found"})
            issue = found[0]
            if method == "PATCH" and len(parts) == 2:
                for key in ("title", "body", "state", "state_reason"):
                    if key in body:
                        issue[key] = body[key]
                return self._send(handler, 200, issue)
            if method == "POST" and parts[2:] == ["comments"]:
                self.comments.setdefault(issue["number"], []).append(body["body"])
                return self._send(handler, 201, {"id": 1, "body": body["body"]})
        return self._send(handler, 404, {"message": "Not Found"})

    @staticmethod
    def _send(handler: BaseHTTPRequestHandler, status: int, payload: object, headers: dict | None = None) -> None:
        data = json.dumps(payload).encode()
        handler.send_response(status)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            handler.send_header(key, value)
        handler.end_headers()
        handler.wfile.write(data)
