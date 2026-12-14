---
name: sink
description: "sink <url> shortens a URL on your self-hosted Sink (miantiao-me/Sink) with auto comment and tags read from the target page, printing the short link in a code block. Also list/search/query/edit/delete short links."
version: 1.0.0
license: MIT
---

# sink

Manage a self-hosted [Sink](https://github.com/miantiao-me/Sink) URL
shortener. Short URL form: `<SINK_BASE_URL>/<slug>`.

## Setup

Two environment variables (never hardcode them in files or chat):

- `SINK_BASE_URL` — your Sink origin, e.g. `https://sink.example.com`
- `SINK_SITE_TOKEN` — the instance's `NUXT_SITE_TOKEN` (dashboard login
  and API password), sent as `Authorization: Bearer <token>`

## Primary flow: `sink <url>`

Trigger: message starts with `sink` followed by one or more URLs.
Strictly URLs only, no slug/tag override syntax (custom slug only when
the user asks in words, e.g. "sink this as abc").

For each URL, in input order:

1. **Dedupe**: `scripts/sink.py search-url <url>`. If a link with that
   exact URL exists, return it. Mark it "already existed" and show its
   current comment/tags outside the code block. Do not create a duplicate.
2. **Read the target page** with your web fetch tool to determine:
   - **comment**: 1-5 words, English, describing the page. Goes in the
     `comment` field only, never `title`.
   - **tags**: 1-3 tags, lowercase, single word or hyphenated, English.
     Run `scripts/sink.py tags` first and reuse existing tags when they
     fit; invent new ones only when nothing matches.
   - If the page cannot be read (login wall, bot block, dead): still
     create the link, label from URL/domain only, and notify the user
     that the tags/title could not be determined from the page.
3. **Create**: random auto slug, no expiration, no password:
   `scripts/sink.py create <url> "" "<comment>" "<tag1,tag2>"`
4. **Verify**: `curl -sI <SINK_BASE_URL>/<slug>` must 301 to the target
   before printing. If verification fails, say so instead of printing a
   broken link.

## Output format

Comment, tags, "already existed", and any notes go as plain text
**outside** the code block. The code block contains **only** the short
link URL(s), one per line, nothing else, so the user can copy/paste it.

Example:

```
Google Map - Harry Indl Bldg · tags: maps, hong-kong
```

```text
https://sink.example.com/6g5ebx
```

## Helper

```bash
python3 scripts/sink.py <command>
```

- `verify` — auth check
- `list [limit]`, `count`, `query <slug>`, `search <text>`,
  `search-url <url>`, `tags`, `export` — reads
- `create <url> [slug] [comment] [tags-csv]`,
  `upsert <url> [slug] [comment] [tags-csv]` — writes
- `edit <slug> <url> [comment]`, `delete <slug>` — only on the user's
  explicit instruction naming the slug; `query` first and confirm the
  current destination before deleting
- `migration-status`, `migration-run`, `backup`

Notes:

- The helper sends a custom `User-Agent`; Cloudflare bot rules return
  403 error 1010 for the default Python user agent.
- HTTP 423 "storage not ready": open Dashboard → Links once after a
  deploy; do not run migration unprompted.
- Never print the site token or accept it in chat. On 401, the stored
  token is wrong or rotated; ask the user to update `SINK_SITE_TOKEN`.

## Portability

Python 3 standard library only, plus `curl` for redirect verification
and a web fetch tool for reading target pages.
