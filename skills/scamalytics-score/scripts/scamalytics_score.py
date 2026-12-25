#!/usr/bin/env python3
# PURPOSE: Check IP fraud risk score / VPN / Tor / proxy / datacenter flags via Scamalytics API v3
# USAGE: SCAMALYTICS_USER_ID=<user-id> scamalytics_score.py [--region us|eu] [--json] <ip> [ip...]
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: Python 3.9+ (stdlib only); SCAMALYTICS_USER_ID env var; registered custom.scamalytics credential (query_param:key, hosts api11.scamalytics.com, api12.scamalytics.com)
"""Scamalytics IP fraud check.

Endpoint: GET https://api11.scamalytics.com/v3/{username}?key={key}&ip={ip}
(EU: api12.scamalytics.com). The API key is never stored here or in the
environment: it is injected by Muse's egress from the registered
``custom.scamalytics`` credential, whose surrogate this script places in the
``key`` query parameter. The username is not secret and comes from the
``SCAMALYTICS_USER_ID`` environment variable.
"""

import argparse
import ipaddress
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")

HOSTS = {"us": "api11.scamalytics.com", "eu": "api12.scamalytics.com"}
CRED = "custom.scamalytics"
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
DEFAULT_USERNAME = ""  # set SCAMALYTICS_USER_ID  # set via SCAMALYTICS_USER_ID env


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError("redirect refused, verify the endpoint")


def validate_public_ip(text):
    """Return ipaddress object, or raise ValueError with a clear reason."""
    try:
        ip = ipaddress.ip_address(text.strip())
    except ValueError:
        raise ValueError(f"{text!r} is not a valid IPv4 or IPv6 address")
    if not ip.is_global:
        kind = (
            "loopback" if ip.is_loopback else
            "link-local" if ip.is_link_local else
            "multicast" if ip.is_multicast else
            "private" if ip.is_private else
            "reserved/documentation" if ip.is_reserved else
            "non-global"
        )
        raise ValueError(f"{ip} is a {kind} address; only public IPs can be scored")
    return ip


def fetch(username, region, ip):
    try:
        from dynamic_credentials import (
            dynamic_credential_entry,
            ensure_allowed_url,
            read_json_response,
        )
    except ImportError as exc:
        raise SystemExit(
            "dynamic_credentials helper unavailable; this script must run "
            f"inside Muse with the {CRED} credential registered ({exc})"
        )
    host = HOSTS[region]
    entry = dynamic_credential_entry(CRED)
    surrogate = str(entry["surrogate"]).strip()
    query = urllib.parse.urlencode({"key": surrogate, "ip": str(ip)})
    # Trailing slash required: without it api11 301-redirects to /v3/{user}/
    url = (
        f"https://{host}/v3/{urllib.parse.quote(username, safe='')}/"
        f"?{query}"
    )
    ensure_allowed_url(url, list(HOSTS.values()))
    req = urllib.request.Request(url, method="GET")
    req.add_header("Accept", "application/json")
    req.add_header(
        "User-Agent",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=15) as resp:
            return read_json_response(resp)
    except urllib.error.HTTPError as exc:
        # Never echo the request URL: it carries the key surrogate.
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise SystemExit(f"Scamalytics HTTP {exc.code} for {ip}: {detail}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"Scamalytics request failed for {ip}: {exc.reason}")


def find_first(obj, keys):
    """Depth-first search for any of `keys` in nested dicts; first hit wins."""
    if isinstance(obj, dict):
        for key in keys:
            if key in obj and obj[key] not in (None, ""):
                return obj[key]
        for value in obj.values():
            found = find_first(value, keys)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = find_first(value, keys)
            if found is not None:
                return found
    return None


def as_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.strip().lower() in ("true", "yes", "1")
    return None


def verdict(score):
    if score is None:
        return "unknown (no score in response)"
    if score <= 24:
        return "LOW - generally safe traffic"
    if score <= 74:
        return "MEDIUM/HIGH - flag for review; note datacenter/VPN origin"
    return "VERY HIGH - treat as high-risk / likely fraudulent or abused proxy"


def summarize(ip, data):
    core = data.get("scamalytics") if isinstance(data, dict) else None
    if not isinstance(core, dict):
        core = data if isinstance(data, dict) else {}

    raw_score = core.get("scamalytics_score", core.get(
        "score", find_first(data, ["scamalytics_score", "score", "fraud_score"])))
    try:
        score = int(float(raw_score)) if raw_score is not None else None
    except (TypeError, ValueError):
        score = None
    risk = core.get("scamalytics_risk") or core.get("risk") or find_first(
        data, ["scamalytics_risk", "risk"])

    flags = {}
    for label, keys in (
        ("vpn", ["is_vpn", "vpn"]),
        ("tor", ["is_tor", "is_tor_exit_node", "tor"]),
        ("proxy", ["is_proxy", "is_public_proxy", "proxy"]),
        ("datacenter", ["is_datacenter", "is_hosting", "is_hosting_provider",
                        "datacenter"]),
    ):
        value = None
        for key in keys:
            if key in core:
                value = as_bool(core[key])
                break
        if value is None:
            value = as_bool(find_first(data, keys))
        flags[label] = value

    isp = find_first(data, ["scamalytics_isp", "isp", "isp_name",
                            "scamalytics_org", "organization", "org", "as_name"])
    asn = find_first(data, ["asn", "as_number", "autonomous_system_number"])
    country = find_first(data, ["country", "country_name", "country_code"])
    region_name = find_first(data, ["region", "region_name", "state"])
    city = find_first(data, ["city", "city_name"])
    geo = ", ".join(str(p) for p in (city, region_name, country) if p) or None

    credits = data.get("credits") if isinstance(data, dict) else None
    remaining = credits.get("remaining") if isinstance(credits, dict) else None

    return {
        "ip": str(ip),
        "score": score,
        "risk": risk,
        "verdict": verdict(score),
        "flags": flags,
        "isp": isp,
        "asn": asn,
        "geo": geo,
        "credits_remaining": remaining,
        "status": core.get("status") or (data.get("status") if isinstance(data, dict) else None),
    }


def print_summary(s):
    score = s["score"] if s["score"] is not None else "?"
    risk = f" ({s['risk']})" if s["risk"] else ""
    print(f"{s['ip']}: score {score}/100{risk} - {s['verdict']}")
    flag_text = " ".join(
        f"{name}={'yes' if value else 'no' if value is False else '?'}"
        for name, value in s["flags"].items()
    )
    print(f"  flags: {flag_text}")
    context = []
    if s["isp"]:
        context.append(f"ISP {s['isp']}")
    if s["asn"]:
        context.append(f"ASN {s['asn']}")
    if s["geo"]:
        context.append(s["geo"])
    if context:
        print(f"  network: {' | '.join(context)}")
    if s["credits_remaining"] is not None:
        print(f"  credits remaining: {s['credits_remaining']}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scamalytics IP fraud score check (public IPs only). "
                    "Username from SCAMALYTICS_USER_ID; API key from the "
                    "registered custom.scamalytics credential."
    )
    parser.add_argument("ips", nargs="+", metavar="IP",
                        help="public IPv4/IPv6 address(es) to check")
    parser.add_argument("--region", choices=sorted(HOSTS),
                        default=os.environ.get("SCAMALYTICS_REGION", "us"),
                        help="us = api11.scamalytics.com (default), "
                             "eu = api12.scamalytics.com; "
                             "or set SCAMALYTICS_REGION")
    parser.add_argument("--json", action="store_true",
                        help="print parsed summary as JSON instead of text")
    args = parser.parse_args(argv)

    # Validate every IP before touching credentials or the network, so a
    # private/invalid address never consumes an API credit.
    ips = []
    for text in args.ips:
        try:
            ips.append(validate_public_ip(text))
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    username = os.environ.get("SCAMALYTICS_USER_ID", "").strip() or DEFAULT_USERNAME
    if not username:
        print("error: SCAMALYTICS_USER_ID is not set (Scamalytics user-id, "
              "not the API key)", file=sys.stderr)
        return 2
    if not USERNAME_RE.match(username):
        print("error: SCAMALYTICS_USER_ID contains unexpected characters",
              file=sys.stderr)
        return 2

    summaries = []
    for ip in ips:
        data = fetch(username, args.region, ip)
        if isinstance(data, dict) and data.get("status") not in (None, "ok"):
            print(f"error: Scamalytics status={data.get('status')!r} for {ip}: "
                  f"{str(data)[:300]}", file=sys.stderr)
            return 1
        summaries.append(summarize(ip, data))

    if args.json:
        print(json.dumps(summaries, ensure_ascii=False, indent=2))
    else:
        for summary in summaries:
            print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
