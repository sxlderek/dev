#!/usr/bin/env python3
# PURPOSE: Read-only check that every memo has 2-4 tags and the H1/tags/blank-line format.
# USAGE: check.py [--json]   (exit 0 = all compliant, 1 = some noncompliant, 2 = error)
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: MEMOS_BASE_URL (e.g. https://memos.example.com) and MEMOS_TOKEN env vars
import json, os, re, sys, urllib.request, urllib.parse

BASE = os.environ.get("MEMOS_BASE_URL", "https://memos.example.com").rstrip("/")
TOKEN = os.environ.get("MEMOS_TOKEN", "")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def call(path):
    req = urllib.request.Request(BASE + path, headers={
        "User-Agent": UA, "Content-Type": "application/json",
        "Authorization": f"Bearer {TOKEN}"})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a): raise RuntimeError("redirect refused")
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")

def fetch_all():
    memos, token = [], ""
    while True:
        q = {"pageSize": 100}
        if token:
            q["pageToken"] = token
        data = call("/api/memos?" + urllib.parse.urlencode(q))
        memos += data.get("memos", [])
        token = data.get("nextPageToken") or ""
        if not token:
            return memos

def format_issues(m):
    c = m.get("content") or ""
    lines = c.split("\n")
    issues = []
    if not lines or not re.match(r"^# [^#\s].+", lines[0]):
        issues.append("line1_not_h1_title")
    if len(lines) < 2 or not re.fullmatch(r"(#[A-Za-z0-9_/-]+)( #[A-Za-z0-9_/-]+)*", lines[1].strip()):
        issues.append("line2_not_tags_only")
    else:
        line2 = [t[1:] for t in lines[1].split()]
        if not 2 <= len(line2) <= 4:
            issues.append("line2_tag_count_outside_2_4")
        if sorted(line2) != sorted(m.get("tags") or []):
            issues.append("derived_tags_differ_from_line2")
    if len(lines) < 3 or lines[2].strip() != "":
        issues.append("line3_not_blank")
    if c.endswith("\n\n"):
        issues.append("trailing_blank_lines")
    if not 2 <= len(m.get("tags") or []) <= 4:
        issues.append("tag_count_outside_2_4")
    return issues

def main():
    try:
        memos = fetch_all()
    except Exception as e:
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    bad = []
    for m in memos:
        issues = format_issues(m)
        if issues:
            title = ((m.get("content") or "").split("\n")[0][:80])
            bad.append({"name": m.get("name"), "tags": m.get("tags") or [],
                        "title": title, "issues": issues})
    dist = {}
    for m in memos:
        n = len(m.get("tags") or [])
        dist[n] = dist.get(n, 0) + 1
    if "--json" in sys.argv:
        print(json.dumps({"total": len(memos), "distribution": dist, "noncompliant": bad}))
    else:
        print(f"memos: {len(memos)}  tag-count distribution: {dict(sorted(dist.items()))}")
        for b in bad:
            print(f"  {b['name']} tags={b['tags']} issues={b['issues']} {b['title']!r}")
        print("clean: all memos have 2-4 tags and H1/tags/blank-line format" if not bad else f"{len(bad)} memo(s) noncompliant")
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main())
