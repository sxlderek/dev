---
name: ispconfig-website-archive
description: "Archive a whole ISPConfig website (web/ + private/ + webdav/ + database dumps) into <domain>.yyyymmdd.zip and deliver to the Syncthing "muse" folder (muse/ispconfig-archive/, shared to the user's desktop); OneDrive only if explicitly requested. Use when user says archive a website/site on an ISPConfig server, or ispconfig-website-archive <server> <domain>."
version: 1.1.0
license: MIT
platforms: [linux, macos]
---

# ispconfig-website-archive

General skill for **any** ISPConfig server (design confirmed by the user
2026-12-17 via grill-me). Archives the whole website so it can be
republished on another ISPConfig/cPanel host: WordPress, DokuWiki, Joomla,
plain HTML all covered.

## Trigger

- `ispconfig-website-archive <server> <domain>`
- Batch: several domains, or "all disabled on <server>"
  (`archive.py <server> --all-disabled`)

## Server registry — ask, never guess

Servers live in `servers.json` (name → muse-ispconfig env file with Remote
API credentials, SSH host/user/key). Register your servers in `servers.json` (see `servers.example.json`).

**If the server is unknown or credentials are missing, STOP and ask the
user for the server name and credentials** (ISPConfig remote API user +
SSH access). Never guess a server, host, or password. Add the new server
to `servers.json` + a chmod-600 env file in the muse-ispconfig skill.

## What goes in the zip

`<domain>.yyyymmdd.zip` (same-day re-archive overwrites), containing:

- `web/` — whole docroot web dir, excluding cache/tmp/stats/error/logs
  (`web/cache`, `web/tmp`, `web/stats`, `web/error`, `web/logs`, `*.log`,
  `wp-content/cache`, …). `.git` is kept.
- `private/`, `webdav/` — if they exist.
- `<dbname>.sql.tar.gz` per database, original DB name.
- `manifest.txt` — domain, server, date, site_id, docroot, PHP mode,
  Apache directives, redirects, aliases/subdomains, cron list, DB
  names/users/hosts, exclusions.

Out of scope (noted in manifest): mail domains/accounts, DNS zone, SSL
certs (reissue via Let's Encrypt on the new host).

## Database discovery

1. ISPConfig API db list for the site.
2. Parse config files (`web/wp-config.php`, `web/configuration.php`,
   `web/config.php`, `.env`) — catches **external databases** the API
   doesn't know about. Dedupe by DB name.
3. Local DB: `mysqldump` root defaults, config-cred fallback.
   External DB: `mysqldump -h <host>` with config credentials from the
   server. **If a dump fails, flag it prominently** in manifest and
   report ("NOT DUMPED — manual export needed"); never silently skip.
   Config passwords are never printed.

## Workflow (scripts/archive.py)

```bash
python3 ~/workspace/custom-skills/ispconfig-website-archive/scripts/archive.py myserver example.com
python3 ~/workspace/custom-skills/ispconfig-website-archive/scripts/archive.py myserver --all-disabled
```

1. API: find site, get settings for manifest.
2. SSH: dump DBs, zip on server (fallback if SSH unavailable: SFTP pull +
   zip on VM — server SSH can be flaky).
3. Download zip, `unzip -t` integrity check.
4. Move zip into the Syncthing folder
   `~/workspace/syncthing/data/muse/ispconfig-archive/` (flat), verify
   local size, then check Syncthing folder status via API
   127.0.0.1:8384 (apikey in `~/workspace/syncthing/config/config.xml`,
   never print it). If Syncthing is not running (process may not survive
   VM replacement), restart it: `~/workspace/tools/bin/syncthing serve
   --home ~/workspace/syncthing/config --no-browser
   --gui-address=127.0.0.1:8384`. The zip syncs to the user's desktop.
   **OneDrive only if the user explicitly requests it**
   (`--dest onedrive`: rclone to `onedrive:ispconfig-archive/`, verify
   remote size via `rclone lsjson`).
5. Only after verification: delete temp zips on server and VM staging.
6. Report: zip name/size, contents, DBs dumped or failed, Syncthing
   folder verify + status.

## Rules

- **Archive only.** Never delete/disable a site unless the user explicitly
  instructs it per site, after destination verification.
- **Servers with live customer data**: read-only archive operations;
  approval required before any destructive change.
- Never print passwords (API, SSH, DB config). Env files chmod 600.
- A failed DB dump or upload does not delete anything; report plainly.
