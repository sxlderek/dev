#!/usr/bin/env python3
# PURPOSE: Linkding bookmark cleanup — dedupe normalized URLs, tag untagged (1-3 tags), trim >3 tags, verify by re-export
# USAGE: cleanup.py --check | cleanup.py --apply [--backup-dir DIR]
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: Python 3, linkding API helper module (LINKDING_HELPER env path) with call(method, path, params, body)
"""Dedupe + tag Linkding bookmarks. --check is read-only counts; --apply backs up first."""
import argparse, datetime, json, os, sys
from collections import defaultdict
from urllib.parse import urlparse, parse_qsl, urlencode

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tagger import tag_for

HELPER = os.environ.get(
    "LINKDING_HELPER",
    os.path.expanduser("~/linkding.py"),
)
sys.path.insert(0, os.path.dirname(HELPER))
from linkding import call  # noqa: E402

# Hosts where a Linkding auto-tagging rule merges a tag on every update.
# Trim manual tags to 2 on these hosts so manual + auto stays <= 3.
AUTO_TAGS = {"github.com": "github", "youtube.com": "tube",
             "youtu.be": "tube", "taobao.com": "taobao"}


def host_of(url):
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def norm(url):
    p = urlparse(url.strip())
    path = p.path.rstrip("/") or "/"
    q = [(k, v) for k, v in parse_qsl(p.query)
         if not k.startswith("utm_") and k not in ("fbclid", "gclid", "ref", "source")]
    return f"{host_of(url)}{path}" + (("?" + urlencode(sorted(q))) if q else "")


def cap_tags(bookmark, tags):
    """Cap to 3, dropping generic auto-tags first; reserve room for auto-tag merge."""
    auto = AUTO_TAGS.get(host_of(bookmark["url"]))
    limit = 2 if auto and auto not in tags else 3
    out = [t for t in tags if t != auto]
    if auto and auto in tags:
        out = [auto] + out
    return out[:limit] if auto and auto not in tags else out[:3]


def export_all():
    allb, offset = [], 0
    while True:
        page = call("GET", "/api/bookmarks/", {"limit": 200, "offset": offset})
        allb += page["results"]
        offset += len(page["results"])
        if not page.get("next"):
            return allb


def plan(bookmarks):
    groups = defaultdict(list)
    for b in bookmarks:
        groups[norm(b["url"])].append(b)
    deleted, updates = [], {}
    for group in groups.values():
        if len(group) < 2:
            continue
        keeper = sorted(group, key=lambda x: (-len(x["tag_names"]),
                        -(1 if x.get("notes") else 0), x["date_added"]))[0]
        merged = list(keeper["tag_names"])
        for b in group:
            for t in b["tag_names"]:
                if t not in merged:
                    merged.append(t)
        merged = cap_tags(keeper, merged) or tag_for(keeper)
        if merged != keeper["tag_names"]:
            updates[keeper["id"]] = merged
        deleted += [(b["id"], b["url"], keeper["id"]) for b in group if b["id"] != keeper["id"]]
    del_ids = {d[0] for d in deleted}
    untagged = trimmed = 0
    for b in bookmarks:
        if b["id"] in del_ids or b["id"] in updates:
            continue
        if not b["tag_names"]:
            updates[b["id"]] = cap_tags(b, tag_for(b))
            untagged += 1
        elif len(b["tag_names"]) > 3:
            updates[b["id"]] = cap_tags(b, b["tag_names"])
            trimmed += 1
    return deleted, updates, untagged, trimmed


def counts(bookmarks):
    groups = defaultdict(int)
    for b in bookmarks:
        groups[norm(b["url"])] += 1
    return {
        "total": len(bookmarks),
        "untagged": sum(1 for b in bookmarks if not b["tag_names"]),
        "over3": sum(1 for b in bookmarks if len(b["tag_names"]) > 3),
        "dup_groups": sum(1 for v in groups.values() if v > 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="read-only counts + plan size")
    ap.add_argument("--apply", action="store_true", help="backup, apply, verify")
    ap.add_argument("--backup-dir", default=os.path.expanduser("~/linkding-cleanup"))
    args = ap.parse_args()
    if not (args.check or args.apply):
        ap.error("pass --check or --apply")
    bookmarks = export_all()
    before = counts(bookmarks)
    deleted, updates, untagged, trimmed = plan(bookmarks)
    print(f"before: {before}")
    print(f"plan: delete {len(deleted)} duplicates, update {len(updates)} "
          f"(untagged {untagged}, trimmed {trimmed})")
    for bid, url, kid in deleted:
        print(f"  dup delete id={bid} {url} (keeper {kid})")
    if args.check:
        return
    os.makedirs(args.backup_dir, exist_ok=True)
    stamp = datetime.date.today().strftime("%Y%m%d")
    backup = os.path.join(args.backup_dir, f"backup-{stamp}.json")
    if not os.path.exists(backup):
        json.dump(bookmarks, open(backup, "w"), ensure_ascii=False, indent=1)
    print(f"backup: {backup} ({len(bookmarks)} bookmarks)")
    fails = []
    for i, (bid, tags) in enumerate(updates.items()):
        try:
            call("PATCH", f"/api/bookmarks/{bid}/", body={"tag_names": tags})
        except SystemExit as e:  # helper raises SystemExit on HTTP error; retry once
            try:
                call("PATCH", f"/api/bookmarks/{bid}/", body={"tag_names": tags})
            except SystemExit:
                fails.append((bid, str(e)))
        if (i + 1) % 100 == 0:
            print(f"updated {i + 1}/{len(updates)} fails {len(fails)}")
    for bid, url, kid in deleted:
        try:
            call("DELETE", f"/api/bookmarks/{bid}/")
        except SystemExit as e:
            fails.append((bid, str(e)))
        except Exception:
            pass  # 204 empty body
    after = counts(export_all())
    print(f"after: {after}")
    print(f"fails: {fails}")
    clean = after["untagged"] == 0 and after["over3"] == 0 and after["dup_groups"] == 0
    print("CLEAN" if clean and not fails else "NOT CLEAN — see counts/fails above")
    sys.exit(0 if clean and not fails else 1)


if __name__ == "__main__":
    main()
