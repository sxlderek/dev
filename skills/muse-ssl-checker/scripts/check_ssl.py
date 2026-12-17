#!/usr/bin/env python3
# PURPOSE: Check SSL/TLS certificate expiry; manage host list (list/add/del); retry blocked hosts via SSH jump host.
# USAGE: python3 check_ssl.py [uri ...] | list | add <uri> | del <uri>
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: Python 3.8+, openssl binary; optional https_proxy; optional SSH jump host (SSL_CHECK_JUMP_HOST)
"""Check SSL/TLS certificate expiry. See header USAGE."""
import json
import os
import pathlib
import shlex
import socket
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

HOSTS_FILE = pathlib.Path(__file__).resolve().parent.parent / "hosts.txt"
# SSH jump host for hosts blocked from this machine, e.g. user@jump.example.com
# Override with SSL_CHECK_JUMP_HOST; set empty to disable.
JUMP_HOST = os.environ.get("SSL_CHECK_JUMP_HOST", ""  # set SSL_CHECK_JUMP_HOST=user@jump.example.com to enable)
JUMP_KEY = os.environ.get("SSL_CHECK_JUMP_KEY", os.path.expanduser("~/.ssh/id_ed25519"))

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


def fetch_cert_pem(hostname, port, timeout=5):
    """Direct TLS first; on reset, retry through https_proxy CONNECT tunnel.

    Some egress proxies reset direct TLS to certain hosts while CONNECT
    tunnelling passes end-to-end TLS with the real certificate.
    """
    try:
        return ssl.get_server_certificate((hostname, port), timeout=timeout)
    except Exception:
        proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
        if not proxy:
            raise
        pp = urlparse(proxy)
        sock = socket.create_connection((pp.hostname, pp.port or 3128), timeout=timeout)
        sock.sendall(f"CONNECT {hostname}:{port} HTTP/1.1\r\nHost: {hostname}:{port}\r\n\r\n".encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = sock.recv(4096)
            if not chunk:
                break
            resp += chunk
        if b" 200 " not in resp.split(b"\r\n", 1)[0]:
            raise ConnectionError(f"proxy CONNECT failed: {resp[:120]!r}")
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with ctx.wrap_socket(sock, server_hostname=hostname) as tls:
            der = tls.getpeercert(binary_form=True)
        return ssl.DER_cert_to_PEM_cert(der)


def get_cert_info(hostname, port, timeout=5):
    cert_pem = fetch_cert_pem(hostname, port, timeout=timeout)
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


def load_hosts():
    if HOSTS_FILE.exists():
        hosts=[l.strip() for l in HOSTS_FILE.read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
        if hosts:
            return hosts
    return list(DEFAULT_URIS)


def save_hosts(hosts):
    HOSTS_FILE.write_text("\n".join(hosts)+"\n")


def check_uris(uris):
    results=[]
    for uri in uris:
        hostname, port, protocol_label = parse_target(uri)
        try:
            info=get_cert_info(hostname, port)
            info.update(uri=uri, protocol=protocol_label, source="local")
        except Exception as e:
            info=dict(uri=uri, protocol=protocol_label, expiry_dt=datetime.datetime.max.replace(tzinfo=datetime.timezone.utc),
                      expiry_str="Error", days_left=-9999, subject="-", issuer="-", error=str(e), source="local")
        results.append(info)
    return results


def retry_via_jump(failed):
    """Retry failed hosts on SSH jump host; return {uri: info} successes."""
    if not failed or not JUMP_HOST or os.environ.get("SSL_CHECK_NO_JUMP"):
        return {}
    ssh_opts=["-i",JUMP_KEY,"-o","IdentitiesOnly=yes","-o","BatchMode=yes","-o","ConnectTimeout=15",
              "-o","StrictHostKeyChecking=no","-o","UserKnownHostsFile=/dev/null"]
    try:
        subprocess.run(["scp",*ssh_opts,str(pathlib.Path(__file__).resolve()),f"{JUMP_HOST}:/tmp/check_ssl.py"],
                       check=True,capture_output=True,timeout=60)
        remote="SSL_CHECK_NO_JUMP=1 python3 /tmp/check_ssl.py --json "+" ".join(shlex.quote(u) for u in failed)
        proc=subprocess.run(["ssh",*ssh_opts,JUMP_HOST,remote],check=True,capture_output=True,text=True,timeout=120)
        out={}
        for r in json.loads(proc.stdout):
            if not r.get("error"):
                r["expiry_dt"]=datetime.datetime.strptime(r["expiry_str"],"%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
                r["source"]=f"via {JUMP_HOST.split('@')[-1]}"
                out[r["uri"]]=r
        return out
    except Exception:
        return {}


def main():
    args=sys.argv[1:]
    if args and args[0] in ("list","add","del"):
        hosts=load_hosts()
        if args[0]=="list":
            for i,h in enumerate(hosts,1): print(f"{i}. {h}")
            print(f"({len(hosts)} hosts in {HOSTS_FILE})")
        elif len(args)!=2:
            print(f"usage: check_ssl.py {args[0]} <uri>"); return 2
        elif args[0]=="add":
            if args[1] in hosts: print(f"already in list: {args[1]}")
            else:
                hosts.append(args[1]); save_hosts(hosts); print(f"added: {args[1]} ({len(hosts)} hosts)")
        else:
            if args[1] not in hosts: print(f"not found: {args[1]}"); return 1
            hosts.remove(args[1]); save_hosts(hosts); print(f"deleted: {args[1]} ({len(hosts)} hosts)")
        return 0
    json_mode="--json" in args
    args=[a for a in args if a!="--json"]
    uris=args if args else load_hosts()
    results=check_uris(uris)
    failed=[r["uri"] for r in results if r["error"]]
    if failed:
        recovered=retry_via_jump(failed)
        results=[recovered.get(r["uri"],r) for r in results]
    results.sort(key=lambda x: x["expiry_dt"])
    if json_mode:
        print(json.dumps([{k:v for k,v in r.items() if k!="expiry_dt"} for r in results]))
        return 0
    print("| Target URI | Port / Protocol | Expiry Date (UTC) | Days Remaining | Subject (CN) | Issuer | Source |")
    print("| :--- | :---: | :---: | :---: | :--- | :--- | :--- |")
    for r in results:
        if r["error"]:
            print(f"| **`{r['uri']}`** | {r['protocol']} | **Error** | N/A | - | {r['error']} | {r['source']} |")
        else:
            days_str=f"{r['days_left']} days" if r["days_left"]>=0 else f"EXPIRED ({abs(r['days_left'])} days ago)"
            print(f"| **`{r['uri']}`** | {r['protocol']} | **{r['expiry_str']}** | {days_str} | `{r['subject']}` | {r['issuer']} | {r['source']} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
