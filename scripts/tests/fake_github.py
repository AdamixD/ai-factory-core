"""A fake GitHub REST API for the projection tests of tracker-sync (spec 429; FR-49, ADR-0078).

It serves, on 127.0.0.1, the two listings the bot reads – `GET /repos/{owner}/{repo}/issues` and
`GET /repos/{owner}/{repo}/pulls` with `state=all` – from in-memory lists, paged by `per_page`
with a `Link: <…>; rel="next"` header as GitHub does, and refuses a request without the token.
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
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:  # quiet
                pass

            def do_GET(self) -> None:
                fake._handle(self)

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
              reason: str | None = None) -> dict:
        """Add or replace an issue; `kind` is its issue type (None: no type)."""
        issue = {"number": number, "title": title, "state": state, "state_reason": reason,
                 "type": {"id": 1, "name": kind} if kind else None,
                 "html_url": f"https://github.com/{self.repository}/issues/{number}"}
        self.issues = [i for i in self.issues if i["number"] != number] + [issue]
        return issue

    def close(self, number: int, reason: str = "completed") -> None:
        for issue in self.issues:
            if issue["number"] == number:
                issue.update(state="closed", state_reason=reason)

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
        if not parsed.path.startswith(prefix) or query.get("state") != ["all"]:
            return self._send(handler, 404, {"message": "Not Found"})
        what = parsed.path[len(prefix):]
        if what == "issues":  # GitHub lists pull requests among the issues
            items = self.issues + [{"number": p["number"], "title": f"PR {p['number']}", "state": p["state"],
                                    "state_reason": None, "type": None, "pull_request": {"url": p["html_url"]},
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
