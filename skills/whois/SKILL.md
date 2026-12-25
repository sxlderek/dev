---
name: whois
description: "Look up domain WHOIS, DNS records, email security (DMARC/SPF/DKIM), and TLS details with optional screenshot. For an IP address or FQDN, also include the Scamalytics IP fraud score."
version: 1.5.0
license: MIT
platforms: [linux, macos, windows]
---

# whois

Look up domain WHOIS information, DNS records, email security (DMARC/SPF/DKIM), and TLS details with an optional website screenshot.

## When to Use

Trigger when user types `whois` followed by a domain, FQDN, or IP input.

### Input Processing Rules:
- Strip `https://`, `http://`, `www.` prefixes
- If input contains `@`, extract domain part after `@` (e.g., `user@example.com` → `example.com`)
- Convert non-ASCII (IDN) domains to Punycode automatically (e.g., `秒秒指南.com` → `xn--6krx87aehra.com`)
- Bare IP address: RDAP owner/ISP lookup, plus fraud score below.

## IP fraud score (IP / FQDN inputs)

Whenever the user provides an IP address or an FQDN, include the
Scamalytics fraud score in the output:

1. Bare IP: use it directly. FQDN: resolve A/AAAA via DNS-over-HTTPS
   (never local `dig` — synthetic answers), dedupe, keep public IPs only.
2. For each IP run:
   `python3 <SKILL>/../scamalytics-score/scripts/scamalytics_score.py <ip>`
3. Include: fraud score (0–100), risk level (`low`/`medium`/`high`/
   `very high`), VPN/Tor/proxy/datacenter flags, and ISP/ASN when
   returned. Decision rules: 0–24 low, 25–74 flag for review,
   75–100 very high (see `scamalytics-score` skill).
4. Each lookup may consume a Scamalytics API credit: one IP freely;
   if an FQDN resolves to many IPs, check the first few and ask before
   bulk-checking the rest.
5. Private/loopback IPs: script rejects them, no credit spent — say so.
   If the lookup fails, report the failure; never invent a score.

---

## *.pp.ua expiry (free domains from NIC.UA)

`*.pp.ua` are free third-level domains from https://nic.ua/en (1-year delegation,
free renewal, SMS/Telegram `@ppuabot` activation each renewal, registrant data
public in WHOIS with no privacy option). Verified 2026-12-17:

- **RDAP does not work for third-level .pp.ua**: `https://rdap.hostmaster.ua/domain/<name>.pp.ua`
  returns `501 Not Implemented` (RDAP only covers second-level, e.g. `pp.ua` itself).
  Do not report expiry as "no RDAP" and stop — use WHOIS.
- **Expiry is in port-43 WHOIS**: query `whois.pp.ua` (official server for
  third-level .pp.ua; `whois.ua` also works), e.g. `whois -h whois.pp.ua example.pp.ua`,
  and read the `expires:` field (also `created:`, `modified:`, `registrar:`, `status:`).
- **Muse VM limitation**: outbound port-43 connections are reset by the egress
  proxy, so WHOIS cannot be queried directly from the VM. Fallbacks, in order:
  1. Ask the user to run `whois -h whois.pp.ua <domain>` on their own machine/server
     and paste the `expires:` line, or check NIC.UA account → My Domains → Expires.
  2. Web WHOIS tools that query port 43 server-side (e.g. dig.ua domain search,
     upterno.com domain expiry checker — explicitly handles .pp.ua via WHOIS).
     Label dates from these as third-party-sourced, not registry-verified.
- **Renewal timing** (NIC.UA .pp.ua page, checked 2026-12-17): renewal no earlier
  than 60 days before expiry, max 1 year at a time; 28-day priority renewal after
  expiry, then restore costs 996 UAH. (One third-party guide said renewal opens
  4 months before expiry — conflicting, unverified; prefer NIC.UA's 60 days.)
- DNS/email checks (NS/A/MX/SPF/DMARC/DKIM) for .pp.ua work normally via DoH.

---

## *.eu.org expiry (free domains from EU.org)

`*.eu.org` are free subdomains from https://nic.eu.org/ (non-profit, since 1996,
human-validated registration). Verified 2026-12-17:

- **No expiry date exists**: no term, expiry, or renewal step is stated on the
  home/policy/registration pages; the account area (https://nic.eu.org/arf/)
  shows only Created/Updated dates, with Delete/Undelete (30-day grace after
  deletion) and no renewal control. Once approved, the subdomain is permanent
  unless deleted or policy-violating. Do not invent an expiry or renewal reminder.
- **No public WHOIS/RDAP for third-level names**: RDAP lookup for e.g.
  `example.eu.org` returns 400 (not a registry object); there is no eu.org WHOIS
  server. Report registration/expiry as "none — permanent free subdomain",
  not "unverified".
- **Only parent expiry**: `eu.org` itself, registered 1995-08-09 via Gandi SAS,
  expires 2030-08-08 (third-party WHOIS summaries, checked 2026-12-17).
- **Verify ownership/delegation instead**: sign-in account domain list at
  nic.eu.org/arf/ (Created/Updated, NS/glue/DS delegation managed there), plus
  live DNS via DoH (NS delegation present = subdomain active).
- Caveat: new registrations are human-validated and can take days or longer;
  existing domains are unaffected.
- DNS/email checks (NS/A/MX/SPF/DMARC/DKIM) for .eu.org work normally via DoH.

---

## *.us.kg expiry (free domains from DigitalPlat FreeDomain)

`*.us.kg` are free third-level domains from DigitalPlat FreeDomain
(https://domain.digitalplat.org/; other suffixes incl. `.dpdns.org`, `.qzz.io`,
`.xx.kg`, `.qd.je` — renewal rules can vary per suffix, do not assume identical).
Verified 2026-12-17:

- **Expiry exists and is dashboard-only**: default registration period is
  1 year (365 days); free renewal for the next year opens when fewer than
  180 days remain until expiry (official dashboard text, via project docs).
  Renewal is manual — there is no auto-renew.
- **No public WHOIS/RDAP for third-level names**: `.kg` RDAP returns 404 for
  e.g. `example.us.kg`; no public lookup publishes the expiry. Report expiry as
  "dashboard-only", not "unverified — no RDAP".
- **Check expiry in the account**: DigitalPlat dashboard → Domain List shows
  registration status and expiration date; that list is the authoritative
  source. Ask the user for that date if a reminder is wanted.
- **NXDOMAIN is a warning sign**: if a `*.us.kg` name returns NXDOMAIN (no NS
  delegation under `us.kg`, whose NS are `ns1–ns4.digitalplat.org`), the
  delegation is gone — expired, suspended, deleted, or never delegated.
  On expiry the system may remove the parent delegation, and a correct zone
  at the external DNS provider cannot restore it. Only the dashboard can
  distinguish those cases; do not declare the name unregistered/available
  from NXDOMAIN alone.
- DNS/email checks (NS/A/MX/SPF/DMARC/DKIM) for delegated .us.kg names work
  normally via DoH.

---

## Security Considerations

- **Input validation:** Only allow alphanumeric, hyphen, and dot characters after domain extraction. Reject anything else.
- **Command injection prevention:** Never interpolate user input directly into shell strings. Use `shlex.quote()` or subprocess with argument arrays.
- **Timeouts:** Every external call must have a bounded timeout (10s for WHOIS/DNS, 10s for TLS, 5s for screenshot capture).
- **Headless Screenshot Pitfall**: Running headless Chromium or Puppeteer inside minimal Docker containers without display servers can hang indefinitely waiting for IPC/page load events. Apply strict execution timeouts (max 5s) with fallback to external screenshot APIs (e.g., WordPress mShots `https://s0.wp.com/mshots/v1/...`) or omit the screenshot if rendering fails.
- **Error handling:** On failure, return a generic user-friendly message and keep details internal.
- **Output sanitization:** Build the final message as a single string before sending; never send partial responses.