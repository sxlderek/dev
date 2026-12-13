---
name: spf-check
description: Use when the user asks to check SPF, DKIM, or DMARC records of a domain (e.g. "spf-check <domain>", "are my email DNS records valid"), or to audit email authentication setup.
version: 1.0.0
---

# spf-check

Check a domain's email authentication DNS: SPF, DKIM, DMARC.

## Run

```bash
python3 scripts/spf_check.py <domain> [more...] [--selector NAME ...]
```

Queries use DNS-over-HTTPS (Google, Cloudflare fallback) so results are
real even where local DNS is proxied/synthetic.

Checks:
- **SPF**: exactly one record, DNS-lookup mechanisms counted (limit 10),
  `all` strength (`-all` hardfail good; `~all`/`?all`/`+all` flagged).
- **DMARC**: presence, policy (`reject` > `quarantine` > `none` flagged),
  aggregate reporting (`rua`).
- **DKIM**: probes common selectors (default, google, selector1/2, mail,
  dkim, s1, s2, key1, mx, smtp, k1, mandrill; `--selector` adds more),
  reports RSA key size, flags 1024-bit and revoked (empty `p=`) keys.
  A selector not in the probe list will be missed — ask the user for the
  selector name if they know signing is enabled but nothing is found.

Exit 1 if any problem found.

## Report

- One block per domain: SPF / DKIM / DMARC lines with the actual records,
  then verdict. Lead with what's missing or weak.
- Suggest fixes in order: DMARC `p=none` + rua first, then DKIM signing,
  then tighten SPF to `-all` and DMARC to `p=reject`.
- Note over-broad SPF ranges (e.g. a whole /27) as hardening, not breakage.
