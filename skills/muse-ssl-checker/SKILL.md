---
name: muse-ssl-checker
description: "muse-ssl-checker: check SSL/TLS certificate expiry; ssl-checker list/add/del manages the host list (hosts.txt). Trigger: ssl-checker, ssl-checker list, ssl-checker add <uri>, ssl-checker del <uri>."
version: 1.1.0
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
python3 scripts/check_ssl.py                          # check hosts.txt list
python3 scripts/check_ssl.py list                     # list hosts (ssl-checker list)
python3 scripts/check_ssl.py add https://example.com  # add host (dedupes)
python3 scripts/check_ssl.py del https://example.com  # delete host
python3 scripts/check_ssl.py https://example.com smtps://mail.example.com
python3 scripts/check_ssl.py example.net:8443         # bare host or host:port
```

Host list persists in `hosts.txt` in the skill directory (seeded from
`DEFAULT_URIS`); no-arg run checks it. When the user types `ssl-checker list`,
`ssl-checker add <uri>` or `ssl-checker del <uri>`, run the matching subcommand
and report its output.

Hosts that fail direct + https_proxy CONNECT checks are automatically retried
via SSH jump host (`SSL_CHECK_JUMP_HOST`, set SSL_CHECK_JUMP_HOST=user@jump.example.com and SSL_CHECK_JUMP_KEY): script is scp'd to jump /tmp and run there with
SSL_CHECK_NO_JUMP=1; merged rows show Source `via <jump-host>`.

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
