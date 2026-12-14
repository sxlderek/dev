#!/usr/bin/env python3
"""Sink API helper. Requires SINK_BASE_URL and SINK_SITE_TOKEN env vars.

Usage:
  sink.py verify
  sink.py list [limit]
  sink.py count
  sink.py query <slug>
  sink.py search <text>
  sink.py search-url <url>
  sink.py create <url> [slug] [comment] [tag1,tag2,tag3]
  sink.py upsert <url> [slug] [comment] [tag1,tag2,tag3]
  sink.py edit <slug> <url> [comment]
  sink.py delete <slug>
  sink.py tags
  sink.py migration-status
  sink.py migration-run
  sink.py backup
  sink.py export
"""
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = os.environ.get("SINK_BASE_URL", "").rstrip("/")
TOKEN = os.environ.get("SINK_SITE_TOKEN", "")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, body=None):
    if not BASE or not TOKEN:
        print("SINK_BASE_URL and SINK_SITE_TOKEN must be set", file=sys.stderr)
        sys.exit(2)
    data = json.dumps(body).encode() if body is not None else None
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "User-Agent": "sink-skill/1.0",
    }
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {"raw": raw[:2000]}


def show(method, path, body=None):
    status, result = call(method, path, body)
    print(json.dumps({"http_status": status, "result": result}, indent=2, ensure_ascii=False))
    if status >= 400:
        sys.exit(1)


if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = args[0] if args else "verify"
    if cmd == "verify":
        show("GET", "/api/verify")
    elif cmd == "list":
        limit = args[1] if len(args) > 1 else "100"
        show("GET", f"/api/link/list?limit={urllib.parse.quote(limit)}")
    elif cmd == "count":
        show("GET", "/api/link/count")
    elif cmd == "query":
        show("GET", f"/api/link/query?slug={urllib.parse.quote(args[1])}")
    elif cmd == "search":
        show("GET", f"/api/link/search?q={urllib.parse.quote(args[1])}")
    elif cmd == "search-url":
        show("GET", f"/api/link/search?url={urllib.parse.quote(args[1], safe='')}")
    elif cmd in ("create", "upsert"):
        body = {"url": args[1]}
        if len(args) > 2 and args[2]:
            body["slug"] = args[2]
        if len(args) > 3 and args[3]:
            body["comment"] = args[3]
        if len(args) > 4 and args[4]:
            body["tags"] = [t.strip() for t in args[4].split(",") if t.strip()]
        show("POST", f"/api/link/{cmd}", body)
    elif cmd == "edit":
        body = {"slug": args[1], "url": args[2]}
        if len(args) > 3 and args[3]:
            body["comment"] = args[3]
        show("PUT", "/api/link/edit", body)
    elif cmd == "delete":
        show("POST", "/api/link/delete", {"slug": args[1]})
    elif cmd == "tags":
        show("GET", "/api/link/tags")
    elif cmd == "migration-status":
        show("GET", "/api/link/migration/status")
    elif cmd == "migration-run":
        show("POST", "/api/link/migration/run", {})
    elif cmd == "backup":
        show("POST", "/api/backup", {})
    elif cmd == "export":
        show("GET", "/api/link/export")
    else:
        print(__doc__)
        sys.exit(2)
