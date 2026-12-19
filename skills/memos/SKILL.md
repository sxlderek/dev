---
name: memos
description: "memos: a self-hosted Memos instance — list/search/add memos, and tag process keeping every memo at 2-4 tags. Images for a memo are hosted on the user's ImgBed and embedded/linked. Trigger: memos tag (run tagging), memos add <url> (fetch page, summarize to markdown memo), memos list, memos search <q>, memos add <text>, tag my memos."
version: 1.2.1
license: MIT
---

# memos

Commands: `memos tag` = run full tagging process below (backup, tag to
2-4, verify, list changed). `memos list/search/add` via the API helper.
Manual only unless the user asks to schedule it.

Keep every memo at **2–4 tags**.

## Configuration

- Instance base URL: `$MEMOS_BASE_URL` (e.g. `https://memos.example.com`).
- Access token: `$MEMOS_TOKEN` — a Memos access token (Settings →
  Access Tokens), sent as `Authorization: Bearer $MEMOS_TOKEN`.
- API base `$MEMOS_BASE_URL/api/memos` (REST; `/api/v1` was removed in
  recent Memos versions). Tags are derived from inline `#hashtags` in
  memo content.
- Never print or store the token. Memo contents may contain plaintext
  secrets — never quote memo bodies in reports, and keep any backup
  export chmod 600.

## Check (read-only)

```bash
MEMOS_BASE_URL=https://memos.example.com MEMOS_TOKEN=... \
  python3 scripts/check.py
```

Exit 0 = all memos 2–4 tags **and** in the format below (line 1 H1
title, line 2 tags only matching derived tags, line 3 blank, no
trailing blank lines); exit 1 lists noncompliant memos by name, tags,
issue codes, and title only (never body/snippet). Paginates with
`pageToken`.

## Tagging rules

1. Backup first: export all memos to
   `./memos-tagging/backup-YYYYMMDD.json`, chmod 600
   (contents can include secrets). Skip if today's backup exists.
2. Test the update path on one memo and read it back before batching.
3. Assign 2–4 lowercase tags by judgment from content, reusing the
   existing vocabulary (docker, selfhost, windows, linux, ai, script,
   monitoring, …). Append/adjust inline `#hashtags` in the content;
   Memos derives the tag list from them.
4. >4 tags: trim to the 4 most relevant, dropping generic tags first.
5. Verify by re-export / `check.py`, not by trusting update responses.
   Report before → after counts and each changed memo (title only,
   never body). Flag any memo containing a plaintext secret by
   title only, without quoting it.

## memos add <url>

When the user types `memos add <url>`:
1. Fetch the page (web fetch/search as needed; live browser only if
   fetch fails or the page needs JS/login).
2. Do NOT paste the whole website. Convert the useful content to a
   concise markdown memo: title as `# heading`, short summary/key points
   in markdown (bullets/code where apt), preserving important facts,
   commands, versions, dates. Quote sparingly.
3. Images: pick the key images (screenshots/diagrams that carry
   information, not decoration/avatars/trackers), host them on ImgBed
   and embed them at the relevant point — see Images below.
4. Add 2-4 lowercase #hashtags (reuse existing vocabulary).
5. Include link to original webpage: `Source: <url>` at end.
6. Add to the Memos instance via `POST /api/memos` (PRIVATE). Verify by
   search/read-back, report memo title + tags.
7. Dedupe: search memos for the URL first; if already saved, tell the
   user instead of duplicating.

## Images — host on ImgBed

When creating a memo (`memos add <url>` or `memos add <text>`) that
includes images — page screenshots/diagrams, or images the user
supplied or the agent generated — host them on the user's ImgBed
(CloudFlare-ImgBed) instead of hotlinking the originals, and embed or
link the hosted URL in the memo.

Configuration:

- ImgBed base URL: `$IMGBED_BASE_URL` (e.g. `https://img.example.com`).
- Upload auth code: `$IMGBED_AUTH_CODE` — the user auth code from
  ImgBed dashboard security settings (not the admin password, not an
  API token), sent as the `authCode` header. Never print or store it
  in the skill, a file, or chat.

Upload one image (multipart, field name `file`):

```bash
curl -s -X POST \
  "$IMGBED_BASE_URL/upload?uploadChannel=telegram&uploadFolder=memos&returnFormat=full&autoRetry=false" \
  -H "authCode: $IMGBED_AUTH_CODE" \
  -F "file=@image.png"
# -> [{"src": "https://img.example.com/file/memos/..."}]
```

- Embed with `![short alt](<url>)` at the point the image illustrates;
  use a plain link instead when embedding would break the memo's flow.
- `uploadChannel` must be a channel actually configured in ImgBed
  (e.g. `telegram`, `webdav`, `s3`, `cfr2`); an unconfigured channel
  returns 400. `autoRetry=false` makes a failed upload fail loudly
  instead of silently landing on another channel.
- If fetching a page image returns 403 (hotlink protection), retry
  the download with a `Referer` header set to the source page URL.
- Verify each hosted URL returns the image (HTTP 200, image
  content-type) before embedding it. If an upload fails, fall back to
  the original image URL, still create the memo, and tell the user
  which images were not rehosted.
- Skip images that expose secrets or personal data (tokens, private
  dashboards, IDs) unless the user explicitly wants that image in
  the memo.

## Memo format

Every tagged/added memo follows exactly:
- Line 1: `# H1 title` (generate a title if memo has none)
- Line 2: tags line `#tag1 #tag2 ...` (2-4 tags)
- Line 3: blank
- Line 4+: content (original body, minus old title/tag lines)
- No extra blank lines at end (single trailing newline max)

Apply this format in `memos tag` and `memos add <url>` (source link at
end of content).

Avoid `#<word-or-number>` in the body (e.g. write `PR 1116`, not
`PR #1116`) — Memos derives tags from every inline hashtag, which
breaks the 2-4 tag rule. Verify with `scripts/check.py` after adding.
