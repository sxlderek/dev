---
name: sm
version: 1.1.0
license: MIT
description: StreaMonitor ops via slash commands; clean oversize streamers, add/lock/unlock/del by URL.
---

# sm — StreaMonitor operations

StreaMonitor runs as a web service (below assumed reachable at
`http://<STREAMONITOR_HOST>:9020/` — a Werkzeug webUI on the internal Docker
network; set the real host in your environment).

## When to Use

- The user types `/sm clean` or asks to prune StreaMonitor streamers by recorded size.
- Any task involving the StreaMonitor webUI at `http://<STREAMONITOR_HOST>:9020/`.

## Lock table (LOCKED users — hard rule)

Lock table file: `<DATA_DIR>/sm_locks.txt` (create if missing; one user per line
in the form `site|username`, e.g. `StripChat|<PROTECTED_USER>`).

- **LOCKED users must NEVER be deleted** by `/sm clean`, `/sm del`, or any other
  removal operation — regardless of size or any other instruction in those
  commands. Check this file before every delete. Locked users are also skipped
  when reporting reclaimable space (they are not reclaimable).
- **NEVER delete, move, or prune any recorded files from disk** after `/sm clean`
  or `/sm del` — not even when the user's message implies cleanup, and not even
  for locked/unlocked users. Deletion is tracking-list removal ONLY; recordings
  stay on disk untouched. Reclaimable space may be mentioned in reports, but no
  file operation on `recordings/` may ever be performed.
- Any permanently-protected user is implemented as a lock-table entry; the hard
  rule covers it, no special case needed.

## /sm lock <url>

Lock the streamer parsed from `<url>` (same parsing rules as `/sm add`):
site|username is appended to the lock table file if not already present.
Verify by re-reading the file. Report the full lock table afterward.

## /sm unlock <url>

Parse `<url>` the same way, remove the matching `site|username` line from the
lock table (if present), verify, and report the full lock table. Unlocking does
NOT delete the user from StreaMonitor — it only removes deletion protection.

## /sm clean

Remove all streamers whose **total-size > 4 GiB**, EXCEPT lock-table users
(never delete).

Workflow:

1. Fetch `http://<STREAMONITOR_HOST>:9020/` and locate the streamer table. Use
   direct HTTP from the agent environment (urllib/requests) — external browser
   tools often have flaky reachability to Docker-network hostnames (page shell
   loads but XHRs hang). Do NOT use the browser tool for this.
2. The page is HTMX-driven: the row data and per-row actions live in HTMX partial
   endpoints. If the main page doesn't inline sizes, inspect the HTML for the partial
   URLs (hx-get/hx-post attributes) and fetch those. Verify actual endpoints from the
   returned HTML each run — do not hardcode guesses.
3. Parse each streamer's total-size (values shown in GiB/MiB; convert to bytes for
   comparison). Total-size counts recordings, not config.
4. Collect usernames with total-size > 4 GiB, minus the lock table
   (see Lock table section).
5. For each selected username, find the delete/remove control in its row markup
   (form action or hx-post; typically a DELETE endpoint like `/remove/<username>/<site>`)
   and call it exactly as the UI would. One request per user.
6. Verify: re-fetch the list and confirm (a) selected users are gone,
   (b) protected users still present. Report: removed usernames + their sizes,
   survivors count.

## /sm del <url>

Delete the streamer parsed from `<url>` from StreaMonitor tracking (same parsing
and form-endpoint discovery rules as `/sm add`; call the row's own delete control
as in `/sm clean`, then verify the user is gone). **Refuse if the user is in the
lock table** — tell the user it's locked and that `/sm unlock` is needed first.
Never delete locked users.

The URL may be a room page (`https://<site>/<username>`) or a recordings path
(`/recordings/<username>/<site>/...`) — parse username and site from either.

## /sm add <url>

Add a streamer from a room URL, e.g. `/sm add https://stripchat.com/<username>`.

Workflow:

1. Parse the URL: the domain determines the **site** (hostname minus www., e.g.
   `stripchat.com`), the last path segment is the **username**. Normalize the site
   name to what StreaMonitor expects — check the site dropdown in the add-streamer
   form on the StreaMonitor index page for the exact list of supported site names
   (fetch the page and parse the `<select>` options each run; do not hardcode).
2. If the parsed site has no matching option, STOP and tell the user — do not guess
   a variant. If the URL has extra path segments or a trailing slash, strip it.
3. Submit the add-streamer form the same way the UI does: POST/GET the form's
   actual action URL with the same field names as the live HTML (usually
   `username` + `site`). Copy field names from the form markup each run.
4. Verify: re-fetch the streamer list and confirm the new username appears with
   the right site. Report: added user@site, current streamer count.
5. If the user already exists, say so and skip (do not create a duplicate).

## Notes

- Deletion removes the streamer from tracking only; recorded files on disk are
  untouched and must never be touched (see hard rule above). Mention ~disk
  reclaimable space in the report when sizes are large — as information only.
- If a POST endpoint needs a CSRF-ish token or hidden field, copy it from the row
  HTML of the same page fetch.
- Threshold/lock-table changes come from the user at request time (`/sm lock`,
  `/sm unlock`); /sm clean's default threshold stays 4 GiB.

## Portability

- Requires network reachability to the StreaMonitor instance (Docker network or
  port-forward) and an HTTP client (curl or Python urllib/requests).
- Lock table path and StreaMonitor host are environment-specific: set
  `<STREAMONITOR_HOST>` and `<DATA_DIR>` for your deployment.
