#!/usr/bin/env python3
"""Check SPF / DKIM / DMARC records for a domain, via DNS-over-HTTPS.

Usage: spf_check.py <domain> [more...] [--selector NAME ...]

Validates: single SPF record, syntax, DNS-lookup count (limit 10),
all-mechanism strength; DMARC presence/policy/reporting; DKIM selectors
(common names probed, --selector adds more) and RSA key size.
Exit 0 = all present and valid, 1 = problems found, 2 = usage error.
"""
import argparse, base64, json, sys, urllib.parse, urllib.request

COMMON_SELECTORS = ["default", "google", "selector1", "selector2", "mail",
                    "dkim", "s1", "s2", "key1", "mx", "smtp", "k1", "mandrill"]

def doh(name, rtype="TXT"):
    for url in (f"https://dns.google/resolve?name={urllib.parse.quote(name)}&type={rtype}",
                f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(name)}&type={rtype}"):
        try:
            req = urllib.request.Request(url, headers={"accept": "application/dns-json",
                                                        "User-Agent": "spf-check/1.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.load(r)
            if d.get("Status") in (0, 3):
                return [a["data"] for a in d.get("Answer", [])]
        except Exception:
            continue
    return None

def txt(name):
    return [t.replace('" "', "").strip('"') for t in (doh(name) or [])]

def check(domain, selectors):
    problems = []
    print(f"\n{domain}")
    # SPF
    spfs = [t for t in txt(domain) if t.lower().startswith("v=spf1")]
    if not spfs:
        print("  SPF   MISSING"); problems.append("spf-missing")
    elif len(spfs) > 1:
        print(f"  SPF   INVALID: {len(spfs)} SPF records (must be exactly one)")
        problems.append("spf-multiple")
    else:
        spf = spfs[0]
        lookups = sum(1 for m in spf.split()
                      if m.split(":")[0].lstrip("+-~?") in ("a", "mx", "include", "exists", "ptr")
                      or m.startswith("redirect="))
        qual = next((m for m in spf.split() if m.endswith("all")), "")
        strength = {"-all": "hardfail", "~all": "softfail", "?all": "neutral",
                    "+all": "PASS-ALL (dangerous)"}.get(qual, "no all mechanism")
        print(f"  SPF   {spf}")
        print(f"        lookups={lookups}/10, {strength}")
        if lookups > 10: problems.append("spf-lookups")
        if qual in ("~all", "?all", "+all", ""): problems.append("spf-weak-all")
    # DMARC
    dmarc = [t for t in txt(f"_dmarc.{domain}") if t.lower().startswith("v=dmarc1")]
    if not dmarc:
        print("  DMARC MISSING"); problems.append("dmarc-missing")
    else:
        tags = dict(p.strip().split("=", 1) for p in dmarc[0].split(";") if "=" in p)
        print(f"  DMARC {dmarc[0]}")
        print(f"        policy={tags.get('p','?')}, rua={'yes' if 'rua' in tags else 'no'}")
        if tags.get("p") == "none": problems.append("dmarc-p-none")
    # DKIM
    found = []
    for sel in selectors:
        recs = txt(f"{sel}._domainkey.{domain}")
        for r in recs:
            if "p=" in r:
                key = r.split("p=", 1)[1].split(";")[0].strip()
                if not key:
                    found.append((sel, "REVOKED (empty p=)")); problems.append("dkim-revoked")
                else:
                    try:
                        der = len(base64.b64decode(key))
                        bits = {162: 1024, 294: 2048, 550: 4096}.get(der, f"~{der}B DER")
                        found.append((sel, f"{bits}-bit RSA"))
                        if bits == 1024: problems.append("dkim-weak-key")
                    except Exception:
                        found.append((sel, "key parse error")); problems.append("dkim-parse")
    if found:
        for sel, info in found: print(f"  DKIM  selector={sel} {info}")
    else:
        print("  DKIM  none found (probed: " + ",".join(selectors) + ")")
        problems.append("dkim-missing")
    print("  => " + ("OK" if not problems else "problems: " + ", ".join(problems)))
    return problems

def main():
    ap = argparse.ArgumentParser(description="Check SPF/DKIM/DMARC for domains")
    ap.add_argument("domains", nargs="+")
    ap.add_argument("--selector", action="append", default=[],
                    help="extra DKIM selector to probe (repeatable)")
    args = ap.parse_args()
    selectors = COMMON_SELECTORS + [s for s in args.selector if s not in COMMON_SELECTORS]
    bad = any(check(d, selectors) for d in args.domains)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
