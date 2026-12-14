#!/usr/bin/env python3
"""RBL/DNSBL checker: check an IP (or domain's MX/A IPs) against major DNSBLs.

Usage:
  rbl_check.py <ip-or-domain> [more...]
  rbl_check.py --list-zones

Queries go over DNS-over-HTTPS (Google, Cloudflare fallback) so results are
real even where local DNS is proxied/synthetic. Note: Spamhaus refuses
queries arriving via public resolvers. Via Cloudflare DoH that refusal is
127.255.255.254 (reported as ERROR); via Google DoH it is a silent NXDOMAIN
that looks exactly like "clean" -- so Spamhaus/CBL zones are queried via
Cloudflare first. For authoritative Spamhaus checks set SPAMHAUS_DQS_KEY
(free Data Query Service key); ZEN is then queried as
<key>.zen.dq.spamhaus.net, which answers through any resolver.

Exit code: 0 = clean everywhere checked, 1 = listed somewhere, 2 = usage error.
"""
import argparse, concurrent.futures, ipaddress, json, os, sys, urllib.parse, urllib.request

ZONES = [
    ("Spamhaus ZEN", "zen.spamhaus.org"),
    ("SpamCop", "bl.spamcop.net"),
    ("Barracuda", "b.barracudacentral.org"),
    # SORBS removed 2026-12-14: shut down 2024-06-05, zone returns NXDOMAIN
    # for everything including its test entry, i.e. permanent false "clean".
    ("PSBL", "psbl.surriel.com"),
    ("CBL", "cbl.abuseat.org"),
    ("UCEPROTECT-1", "dnsbl-1.uceprotect.net"),
    ("Truncate", "truncate.gbudb.net"),
    ("Mailspike", "bl.mailspike.net"),
    ("InterServer", "rbl.interserver.net"),
    ("S5H", "all.s5h.net"),
    ("DroneBL", "dnsbl.dronebl.org"),
    ("Blocklist.de", "bl.blocklist.de"),
    ("Anonmails", "spam.dnsbl.anonmails.de"),
    ("0spam", "bl.0spam.org"),
]

# 127.255.255.x answers are DNSBL error codes, not listings
# (Spamhaus: 252 typo, 253 rate-limited, 254 public-resolver refused, 255 excessive queries)
ERROR_PREFIX = "127.255.255."

SPAMHAUS_ZONES = {"zen.spamhaus.org", "cbl.abuseat.org"}

def doh(name, rtype="A", cloudflare_first=False):
    """Resolve via DoH. Returns list of answer strings ([] = NXDOMAIN/no data)."""
    urls = (f"https://dns.google/resolve?name={urllib.parse.quote(name)}&type={rtype}",
            f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(name)}&type={rtype}")
    if cloudflare_first:
        urls = urls[::-1]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"accept": "application/dns-json",
                                                        "User-Agent": "rbl-check/1.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.load(r)
            if d.get("Status") in (0, 3):  # NOERROR / NXDOMAIN
                return [a["data"].strip('"') for a in d.get("Answer", [])
                        if a.get("type") == {"A": 1, "TXT": 16, "MX": 15}[rtype]]
        except Exception:
            continue
    return None  # both resolvers failed

def check_zone(ip, name, zone):
    rev = ".".join(reversed(ip.split(".")))
    dqs_key = os.environ.get("SPAMHAUS_DQS_KEY", "").strip()
    if zone == "zen.spamhaus.org" and dqs_key:
        zone = f"{dqs_key}.zen.dq.spamhaus.net"
    qname = f"{rev}.{zone}"
    # Google DoH turns a Spamhaus public-resolver refusal into silent
    # NXDOMAIN (= false clean); Cloudflare DoH surfaces 127.255.255.254.
    ans = doh(qname, "A", cloudflare_first=zone in SPAMHAUS_ZONES)
    if ans is None:
        return name, zone, "ERROR", "resolver unreachable"
    if not ans:
        return name, zone, "OK", ""
    codes = [a for a in ans if not a.startswith(ERROR_PREFIX)]
    if not codes:
        return name, zone, "ERROR", f"query refused ({ans[0]})"
    txt = doh(qname, "TXT") or []
    return name, zone, "LISTED", f"{','.join(codes)}" + (f" — {txt[0]}" if txt else "")

def resolve_target(target):
    """Return list of IPs for an IP literal or a domain (MX hosts first, then A)."""
    try:
        return [str(ipaddress.ip_address(target))]
    except ValueError:
        pass
    ips = []
    for mx in doh(target, "MX") or []:
        host = mx.split()[-1].rstrip(".")
        ips += [a for a in (doh(host, "A") or []) if not a.startswith("198.18.")]
    if not ips:
        ips = [a for a in (doh(target, "A") or []) if not a.startswith("198.18.")]
    return sorted(set(ips))

def main():
    ap = argparse.ArgumentParser(description="Check IP/domain against major RBLs")
    ap.add_argument("targets", nargs="*", help="IP address or domain")
    ap.add_argument("--list-zones", action="store_true")
    args = ap.parse_args()
    if args.list_zones:
        for n, z in ZONES: print(f"{n:15} {z}")
        return 0
    if not args.targets:
        ap.print_usage(sys.stderr); return 2
    any_listed = False
    for target in args.targets:
        ips = resolve_target(target)
        if not ips:
            print(f"{target}: could not resolve to an IP"); continue
        for ip in ips:
            print(f"\n{target} ({ip})")
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
                results = list(ex.map(lambda z: check_zone(ip, *z), ZONES))
            for name, zone, status, detail in results:
                mark = {"OK": "  ok  ", "LISTED": "LISTED", "ERROR": " error"}[status]
                print(f"  [{mark}] {name:15} {zone}" + (f"  {detail}" if detail else ""))
                any_listed |= status == "LISTED"
            listed = sum(r[2] == "LISTED" for r in results)
            errors = sum(r[2] == "ERROR" for r in results)
            print(f"  => {listed} listed, {len(results)-listed-errors} clean, {errors} error(s)")
    return 1 if any_listed else 0

if __name__ == "__main__":
    sys.exit(main())
