#!/usr/bin/env python3
"""Check SSL/TLS certificate expiry for a list of endpoints.

Usage:
    python3 check_ssl.py [uri ...]

With no arguments the DEFAULT_URIS list below is checked. Each URI may carry a
scheme (https, smtps, imaps, pop3s), a bare hostname, and/or an explicit port:
    https://example.com
    smtps://mail.example.com
    example.net:8443
"""
import sys
import ssl
import subprocess
import datetime
from urllib.parse import urlparse

# Edit this list to pin your own inventory.
DEFAULT_URIS = [
    "https://example.com",
    "https://www.example.com",
    "https://panel.example.com",
    "https://mail.example.com",
    "https://wiki.example.com",
    "https://app.example.com:8080",
    "smtps://mail.example.com",
    "imaps://mail.example.com",
    "pop3s://mail.example.com",
]

PROTOCOL_PORTS = {
    "https": 443,
    "smtps": 465,
    "imaps": 993,
    "pop3s": 995,
}


def parse_target(uri):
    parsed = urlparse(uri if "://" in uri else f"https://{uri}")
    scheme = parsed.scheme.lower() if parsed.scheme else "https"
    hostname = parsed.hostname
    port = parsed.port or PROTOCOL_PORTS.get(scheme, 443)
    protocol_label = f"{port} / {scheme.upper()}"
    return hostname, port, protocol_label


def get_cert_info(hostname, port, timeout=5):
    cert_pem = ssl.get_server_certificate((hostname, port), timeout=timeout)
    proc = subprocess.run(
        ["openssl", "x509", "-noout", "-dates", "-subject", "-issuer"],
        input=cert_pem,
        text=True,
        capture_output=True,
        check=True,
    )

    data = {}
    for line in proc.stdout.strip().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip()

    not_after_str = data.get("notAfter", "")
    parts = not_after_str.split()
    if len(parts) == 5:
        not_after_dt = datetime.datetime.strptime(
            " ".join(parts), "%b %d %H:%M:%S %Y %Z"
        ).replace(tzinfo=datetime.timezone.utc)
    else:
        import email.utils

        not_after_dt = email.utils.parsedate_to_datetime(not_after_str)

    now = datetime.datetime.now(datetime.timezone.utc)
    days_left = (not_after_dt - now).days

    subject_raw = data.get("subject", "")
    cn = "-"
    for item in subject_raw.split(","):
        if "CN" in item:
            cn = item.split("=")[-1].strip()
            break

    issuer_raw = data.get("issuer", "")
    issuer = "Unknown"
    if "Let's Encrypt" in issuer_raw:
        for item in issuer_raw.split(","):
            if "CN" in item:
                issuer = f"Let's Encrypt (`{item.split('=')[-1].strip()}`)"
                break
        if issuer == "Unknown":
            issuer = "Let's Encrypt"
    else:
        for item in issuer_raw.split(","):
            if "O" in item or "CN" in item:
                issuer = item.split("=")[-1].strip()
                break

    return {
        "expiry_dt": not_after_dt,
        "expiry_str": not_after_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "days_left": days_left,
        "subject": cn,
        "issuer": issuer,
        "error": None,
    }


def main():
    uris = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_URIS
    results = []

    for uri in uris:
        hostname, port, protocol_label = parse_target(uri)
        try:
            info = get_cert_info(hostname, port)
            info["uri"] = uri
            info["protocol"] = protocol_label
            results.append(info)
        except Exception as e:
            results.append(
                {
                    "uri": uri,
                    "protocol": protocol_label,
                    "expiry_dt": datetime.datetime.max.replace(
                        tzinfo=datetime.timezone.utc
                    ),
                    "expiry_str": "Error",
                    "days_left": -9999,
                    "subject": "-",
                    "issuer": "-",
                    "error": str(e),
                }
            )

    results.sort(key=lambda x: x["expiry_dt"])

    print(
        "| Target URI | Port / Protocol | Expiry Date (UTC) | Days Remaining | Subject (CN) | Issuer |"
    )
    print("| :--- | :---: | :---: | :---: | :--- | :--- |")
    for r in results:
        if r["error"]:
            print(
                f"| **`{r['uri']}`** | {r['protocol']} | **Error** | N/A | - | {r['error']} |"
            )
        else:
            days_str = (
                f"{r['days_left']} days"
                if r["days_left"] >= 0
                else f"EXPIRED ({abs(r['days_left'])} days ago)"
            )
            print(
                f"| **`{r['uri']}`** | {r['protocol']} | **{r['expiry_str']}** | {days_str} | `{r['subject']}` | {r['issuer']} |"
            )


if __name__ == "__main__":
    main()
