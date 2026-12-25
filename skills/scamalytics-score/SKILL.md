---
name: scamalytics-score
description: Check an IP address for fraud risk score, proxy/VPN/Tor usage, and ISP reputation using the Scamalytics API. Use when analyzing suspicious IPs, verifying proxy connections, or investigating network traffic (e.g. "scamalytics-score <ip>", "fraud score for <ip>").
version: 1.0.0
license: MIT
platforms: [linux, macos, windows]
---

# Scamalytics IP Fraud Check

Query the Scamalytics IP Fraud Risk API v3 for a fraud score (0–100) and
risk classification (`low`, `medium`, `high`, `very high`) for a public
IPv4 or IPv6 address.

## Prerequisites

- **API key**: held in the registered `custom.scamalytics` credential
  (secure form entry; never paste it in chat, a file, or an env var).
  Muse's egress swaps the surrogate into the `key` query parameter only on
  requests to the registered hosts. Registration / reconnect details:

  ```json
  {
    "provider": "scamalytics",
    "auth_scheme": "api_key",
    "placement": "query_param:key",
    "api_hosts": ["api11.scamalytics.com", "api12.scamalytics.com"]
  }
  ```

- **User-id**: `<USER_ID>` (set `SCAMALYTICS_USER_ID`;
  `SCAMALYTICS_USER_ID` env overrides). Never ask for the API key.
- **Region**: US endpoint `api11.scamalytics.com` (default;
  EU `api12.scamalytics.com` returned 404 for this user 2026-12-25).
- Each lookup may consume an API credit. Check one IP freely when asked;
  ask before bulk-checking a list.

## Execution Workflow

1. Validate the input is a valid **public** IPv4/IPv6 address. The script
   rejects private/loopback/link-local/multicast/reserved ranges
   (e.g. `127.0.0.1`, `192.168.x.x`) before any network call, so no
   credit is spent on them.
2. Run the helper (do not hand-roll curl with the key — there is no key
   to put in a command; the surrogate is injected by egress):

   ```bash
   python3 <SKILL>/../scamalytics-score/scripts/scamalytics_score.py <ip> [ip...]
   # machine-readable: add --json
   ```

   Under the hood: `GET https://api11.scamalytics.com/v3/{username}/?key={key}&ip={ip}`
   — trailing slash required (without it api11 301-redirects).
3. Summarize from the output:
   - **Fraud Score & Risk:** `score` (0–100) and `risk` level
   - **Anonymization Flags:** VPN, Tor exit node, public/web proxy,
     datacenter/server status
   - **Network Context:** ISP, ASN, and geolocation, when the response
     includes them (some plans/responses omit these — report as not
     returned, never invent)
   - **Credits remaining**, when returned, so the user sees consumption

## Decision Rules

- **Score 0–24 (Low):** Generally safe traffic.
- **Score 25–74 (Medium/High):** Flag for review; note if traffic
  originates from a known datacenter or VPN.
- **Score 75–100 (Very High):** Treat as high-risk / likely fraudulent
  or abused proxy infrastructure.

A score is a reputation signal, not proof of abuse by that user: shared
VPN/datacenter egress and carrier NAT inflate scores. Say so when the
flags show anonymization but nothing else corroborates.

## Errors

- Exit 2: invalid/non-public IP, or `SCAMALYTICS_USER_ID` missing —
  fix the input, no credit spent.
- HTTP 401/403 or an error status: check region (`api11` vs `api12`)
  matches the account and the user-id is right before assuming the key
  is wrong; only then re-register the credential with `"reconnect": true`.
- Never print the request URL (it carries the key surrogate) or the key.
- Redirects are refused by the script; a redirect means the endpoint
  changed — verify before following.

## Verification status

Verified live 2026-12-25: `203.0.113.10` score 0/100, risk low,
ISP PCCW IMSBiz, vpn/datacenter false. Private-IP rejection also verified.
