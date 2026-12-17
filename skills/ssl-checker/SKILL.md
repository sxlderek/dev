---
name: ssl-checker
description: Check SSL/TLS certificate expiry for a list of hosts and ports.
version: 1.0.0
license: MIT
---

# ssl-checker

Check SSL/TLS certificate expiry across a set of endpoints — HTTPS web sites,
SMTPS/IMAPS/POP3S mail services, or any custom port — and print one markdown
table sorted nearest-expiry-first.

## When to use

- "Check my certificates", "when does TLS expire", "anything expiring soon".
- Periodic cert-expiry sweeps over a self-hosted fleet before a renewal window.
- An ad-hoc check of one host: pass it as an argument.

## Usage

```bash
python3 scripts/check_ssl.py                          # default list
python3 scripts/check_ssl.py https://example.com smtps://mail.example.com
python3 scripts/check_ssl.py example.net:8443         # bare host or host:port
```

Edit the `DEFAULT_URIS` list at the top of `scripts/check_ssl.py` to pin your
own inventory; with no arguments the script checks that list.

Supported schemes and their default ports: `https` 443, `smtps` 465,
`imaps` 993, `pop3s` 995. A bare hostname defaults to `https`/443. An explicit
`:port` in the URI always wins.

## Output

A markdown table, sorted so the certificate expiring soonest is first. An
unreachable host or a handshake error appears as its own row with the error
text instead of aborting the run, so one dead endpoint does not hide the rest.

| Target URI | Port / Protocol | Expiry Date (UTC) | Days Remaining | Subject (CN) | Issuer |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`https://example.com`** | 443 / HTTPS | **2027-02-22 23:53:08** | 67 days | `example.com` | SSL Corporation |
| **`imaps://mail.example.com`** | 993 / IMAPS | **2026-12-01 08:36:00** | EXPIRED (5 days ago) | `mail.example.com` | Let's Encrypt (`R11`) |

Report the table as-is; call out anything under ~14 days remaining or already
expired, and mention that the issuer tells you which renewal path to use
(Let's Encrypt ACME vs a commercial CA).

## How it works

`ssl.get_server_certificate()` opens a TLS connection and returns the leaf
certificate in PEM form; the PEM is piped to `openssl x509 -noout -dates
-subject -issuer` for parsing, so fields come from OpenSSL's own formatter
rather than a hand-rolled ASN.1 parser. Only the leaf is inspected — chain and
hostname validation are not performed, so the check works against hosts with
self-signed or hostname-mismatched certs, which is usually what you want when
auditing expiry.

## Requirements

- Python 3.8+ (stdlib only: `ssl`, `subprocess`, `urllib.parse`).
- The `openssl` binary on `PATH`.
- Outbound TCP to the target ports.

## Portability

No credentials, no config files, no network services of its own. Set
`DEFAULT_URIS` to your inventory or drive it entirely from arguments.
