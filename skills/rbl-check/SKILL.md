---
name: rbl-check
description: Use when the user asks to check an IP or domain against RBL/DNSBL blacklists (e.g. "rbl-check <ip-or-domain>", "is my mail server blacklisted"), or for scheduled blacklist monitoring of mail servers.
version: 1.0.0
---

# rbl-check

Check IPs/domains against 15 major DNSBLs: Spamhaus ZEN, SpamCop, Barracuda,
SORBS, PSBL, CBL, UCEPROTECT-1, Truncate, Mailspike, InterServer, S5H,
DroneBL, Blocklist.de, Anonmails, 0spam.

## Run

```bash
python3 scripts/rbl_check.py <ip-or-domain> [more...]
```

- Domain input resolves MX host IPs first, then A records.
- Queries use DNS-over-HTTPS (Google, Cloudflare fallback) so results are
  real even where local DNS is proxied/synthetic. Never use local `dig` A
  answers for DNSBL checks in such environments.
- Output per IP: `[ok]`, `[LISTED]` with return codes + TXT reason, or
  `[error]`, plus a summary line. Exit 1 if listed anywhere.
- `127.255.255.x` answers are DNSBL error codes (e.g. Spamhaus refusing
  public-resolver queries), reported as error, never as a listing.
  Authoritative Spamhaus checks need their free DQS key + private resolver.

## Report

- Lead with listed hosts/zones; one line per host if clean.
- For a new listing, give the delist route for that zone (e.g. S5H:
  `curl -4 http://www.usenix.org.uk/content/rblremove` from the listed IP;
  Barracuda: one removal request at barracudacentral.org/rbl/removal-request
  after fixing the cause).
- Do not submit delist requests without the user's explicit go-ahead.

## Scheduled monitoring

For daily monitoring, schedule the script with your agent's scheduler
(e.g. daily 08:00 local time) over the user's mail-server hostnames and
report every run, clean or listed, in a few lines to the user's chosen
chat/channel.
