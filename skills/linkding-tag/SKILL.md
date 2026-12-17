---
name: linkding-tag
description: "linkding-tag: clean up Linkding bookmarks — remove duplicate links, tag untagged bookmarks with 1-3 tags, trim bookmarks with more than 3 tags. Trigger: linkding-tag, tag my bookmarks, dedupe linkding."
version: 1.0.0
license: MIT
---

# linkding-tag

Keep every Linkding bookmark at **1–3 tags**, no duplicates, none untagged.
First run on a 1,141-bookmark instance: untagged 412 → 0, >3 tags
222 → 0, duplicate groups 4 → 0, verified by full re-export.

## Connector

- Instance: your Linkding instance (e.g. `https://linkding.example.com`) via its
  REST API token. Helper: a small module exposing
  `call(method, path, params, body)` (see cleanup.py header)
  (`list` / `search` / `add`, plus importable `call(method, path, params, body)`).
- Auth quirk: Linkding expects header `Authorization: Token <token>`, and if your credential store swaps a stored value into the Authorization
  header, store the **full header value** `Token <token>` — storing only
  the raw token gives 401 "credentials not provided".
- Helper sends a browser User-Agent — default Python UA gets Cloudflare
  error 1010 from this host. Keep redirects disabled on authenticated calls.
- Never print or store the token/surrogate.

## Cleanup script

```bash
python3 scripts/cleanup.py --check   # read-only counts + plan
python3 scripts/cleanup.py --apply   # backup, apply, verify
```

`--apply` exports all bookmarks to `~/linkding-cleanup/backup-YYYYMMDD.json` (or `--backup-dir`)
before any change (skipped if today's backup already exists), then applies
and re-exports to verify. Exit 0 only when untagged=0, >3 tags=0,
duplicate groups=0, and no request failed.

## Rules

1. **Duplicates**: group by normalized URL — lowercase host, strip `www.`,
   trailing slash, fragment, and tracking params (`utm_*`, `fbclid`,
   `gclid`, `ref`, `source`); scheme ignored. Keep the copy with most tags
   (then notes, then oldest), merge all tags into the keeper (cap 3),
   delete the others. Only true same-URL duplicates — never same
   domain/title alone.
2. **Untagged**: assign 1–3 lowercase tags from URL/title/description via
   `scripts/tagger.py` rules, reusing the existing tag vocabulary
   (github, selfhost, gfw/proxy, video/streaming, windows, linux,
   cheatsheet, email/postmaster, …). Generic `web` only as last fallback.
   For a handful of new bookmarks, tagging by judgment with the same
   vocabulary is fine; use the script for bulk.
3. **>3 tags**: trim to 3 most relevant, dropping generic tags first
   (e.g. `github`).
4. **Auto-tag rules merge on every update**: github.com→`github`,
   youtube→`tube`, taobao→`taobao`. On those hosts keep manual tags at 2
   so manual + auto = 3; otherwise the bookmark bounces back over the cap.
5. **Verify by re-export**, not by trusting update responses: total,
   untagged, >3, duplicate groups. Report before → after counts,
   duplicates removed (URLs), and any failures. A transient HTTP 500
   happens; retry the single bookmark once before reporting failure.

## Scheduled use

Run `--check` on a schedule (e.g. daily); if the plan is non-empty run
`--apply`. Report one line: counts changed, or clean.
