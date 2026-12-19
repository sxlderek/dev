#!/usr/bin/env python3
# PURPOSE: Archive an ISPConfig website (web/ + private/ + webdav/ + DB dumps
#          as <dbname>.sql.tar.gz + manifest.txt) into <domain>.yyyymmdd.zip
#          and deliver it to the Syncthing "muse" folder
#          (muse/ispconfig-archive/, shared to the user's desktop), verified.
#          OneDrive (onedrive:ispconfig-archive/) only if --dest onedrive.
# USAGE:   archive.py <server> <domain> [domain ...]
#          archive.py <server> --all-disabled
#          archive.py <server> <domain> --dry-run
#          archive.py <server> <domain> --dest onedrive   (explicit only)
#          Servers are defined in ../servers.json. Unknown server or missing
#          credentials: STOP and ask the user for server name + credentials.
# LICENSE: MIT License / (C) @sxlderek
# REQUIRE: Python 3, ssh/scp, zip+unzip, Syncthing running (binary
#          ~/workspace/tools/bin/syncthing, config ~/workspace/syncthing/config,
#          GUI/API 127.0.0.1:8384; restart it if not running),
#          rclone (onedrive remote) only for --dest onedrive,
#          muse-ispconfig skill (scripts/isp.py) for the Remote API.
"""General ISPConfig website archiver. Archive-only: never deletes/disables."""
import json, os, re, shlex, shutil, subprocess, sys, datetime, time, urllib.request

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISP_PY = os.path.expanduser("~/workspace/custom-skills/muse-ispconfig/scripts/isp.py")
RCLONE = os.path.expanduser("~/workspace/tools/bin/rclone")
SYNCTHING_DIR = os.path.expanduser("~/workspace/syncthing/data/muse/ispconfig-archive")
SYNCTHING_BIN = os.path.expanduser("~/workspace/tools/bin/syncthing")
SYNCTHING_HOME = os.path.expanduser("~/workspace/syncthing/config")
SYNCTHING_API = "http://127.0.0.1:8384"
EXCLUDES = ["web/cache/*", "web/tmp/*", "web/stats/*", "web/error/*",
            "web/logs/*", "web/log/*", "*.log",
            "web/wp-content/cache/*", "web/wp-content/uploads/cache/*",
            "web/administrator/cache/*"]
CONFIG_FILES = ["web/wp-config.php", "web/configuration.php",
                "web/config.php", "web/.env", "private/.env"]


def run(cmd, env=None, check=True, capture=True):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), env=env,
                       capture_output=capture, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {cmd}\n{r.stderr[-800:]}")
    return r


def load_servers():
    with open(os.path.join(SKILL_DIR, "servers.json")) as f:
        return json.load(f)


def api(server, tool, **params):
    env = dict(os.environ, ISPCONFIG_ENV_FILE=os.path.expanduser(server["env_file"]))
    args = [sys.executable, ISP_PY, tool] + [f"{k}={v}" for k, v in params.items()]
    out = run(args, env=env).stdout.strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return out


def ssh_cmd(server, remote, check=True):
    cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
           "-o", "StrictHostKeyChecking=accept-new"]
    if server.get("ssh_key"):
        cmd += ["-i", os.path.expanduser(server["ssh_key"])]
    cmd += [f"{server['ssh_user']}@{server['ssh_host']}", remote]
    return run(cmd, check=check)


def scp_from(server, remote, local):
    cmd = ["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]
    if server.get("ssh_key"):
        cmd += ["-i", os.path.expanduser(server["ssh_key"])]
    cmd += [f"{server['ssh_user']}@{server['ssh_host']}:{remote}", local]
    run(cmd)


def scp_to(server, local, remote):
    cmd = ["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]
    if server.get("ssh_key"):
        cmd += ["-i", os.path.expanduser(server["ssh_key"])]
    cmd += [local, f"{server['ssh_user']}@{server['ssh_host']}:{remote}"]
    run(cmd)


def parse_config(text):
    """Extract DB host/name/user/password from wp-config/Joomla/.env. Never printed."""
    db = {}
    pats = {
        "name": [r"define\(\s*'DB_NAME'\s*,\s*'([^']*)'", r"public \$db = '([^']*)'",
                 r"^DB_DATABASE=(.+)$"],
        "user": [r"define\(\s*'DB_USER'\s*,\s*'([^']*)'", r"public \$user = '([^']*)'",
                 r"^DB_USERNAME=(.+)$"],
        "password": [r"define\(\s*'DB_PASSWORD'\s*,\s*'([^']*)'",
                     r"public \$password = '([^']*)'", r"^DB_PASSWORD=(.+)$"],
        "host": [r"define\(\s*'DB_HOST'\s*,\s*'([^']*)'", r"public \$host = '([^']*)'",
                 r"^DB_HOST=(.+)$"],
    }
    for key, ps in pats.items():
        for p in ps:
            m = re.search(p, text, re.M)
            if m:
                db[key] = m.group(1).strip().strip('"\'')
                break
    return db if db.get("name") else None


def discover_dbs(server, site, docroot):
    """API db list + config-file parsing. Returns list of dicts."""
    dbs, seen = [], set()
    for filt in ('{"server_id":1}', '{}'):
        try:
            rows = api(server, "isp_db_list", primary_id=filt)
        except Exception:
            rows = []
        if isinstance(rows, list):
            for r in rows:
                if str(r.get("parent_domain_id")) == str(site["domain_id"]) \
                        and r.get("database_name") not in seen:
                    seen.add(r["database_name"])
                    dbs.append({"name": r["database_name"],
                                "user": r.get("database_user", ""),
                                "host": "localhost", "source": "ispconfig-api"})
            if rows:
                break
    for rel in CONFIG_FILES:
        r = ssh_cmd(server, f"cat {shlex.quote(docroot + '/' + rel)} 2>/dev/null",
                    check=False)
        if r.returncode == 0 and r.stdout:
            cfg = parse_config(r.stdout)
            if cfg and cfg["name"] not in seen:
                seen.add(cfg["name"])
                cfg.setdefault("host", "localhost")
                cfg["source"] = f"config:{rel}"
                dbs.append(cfg)
            elif cfg:
                for d in dbs:
                    if d["name"] == cfg["name"]:
                        d.update({k: v for k, v in cfg.items() if v})
    return dbs


def syncthing_status():
    """Folder status via local API. API key read from config, never printed.
    Returns dict or None if Syncthing is not running/reachable."""
    try:
        with open(os.path.join(SYNCTHING_HOME, "config.xml")) as f:
            m = re.search(r"<apikey>([^<]+)</apikey>", f.read())
        if not m:
            return None
        # folder id of the "muse" share: first folder whose path contains /muse
        with open(os.path.join(SYNCTHING_HOME, "config.xml")) as f:
            cfg = f.read()
        fid = None
        for fm in re.finditer(r'<folder id="([^"]+)"[^>]*path="([^"]+)"', cfg):
            if fm.group(2).rstrip("/").endswith("/muse"):
                fid = fm.group(1)
                break
        if not fid:
            return None
        req = urllib.request.Request(
            f"{SYNCTHING_API}/rest/db/status?folder={fid}",
            headers={"X-API-Key": m.group(1)})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except Exception:
        return None


def ensure_syncthing():
    """Restart Syncthing if not running (process may not survive VM replacement)."""
    if syncthing_status() is not None:
        return True
    print("Syncthing not reachable; restarting it...")
    log = open(os.path.expanduser("~/workspace/syncthing/syncthing.log"), "ab")
    subprocess.Popen([SYNCTHING_BIN, "serve", "--home", SYNCTHING_HOME,
                      "--no-browser", "--gui-address=127.0.0.1:8384"],
                     stdout=log, stderr=log, start_new_session=True)
    for _ in range(15):
        time.sleep(2)
        if syncthing_status() is not None:
            return True
    return False


def archive_one(server_name, server, domain, dry_run=False, dest="syncthing"):
    sites = api(server, "isp_sites_list", primary_id='{"server_id":1}')
    site = next((s for s in sites if s["domain"] == domain), None)
    if not site:
        raise RuntimeError(f"{domain} not found on {server_name}")
    site = api(server, "isp_site_get", primary_id=site["domain_id"])
    docroot = site["document_root"]
    date = datetime.date.today().strftime("%Y%m%d")
    zipname = f"{domain}.{date}.zip"
    print(f"== {domain} on {server_name}: site_id={site['domain_id']} "
          f"docroot={docroot} active={site['active']}")
    if dry_run:
        where = (os.path.join(SYNCTHING_DIR, zipname) if dest == "syncthing"
                 else f"onedrive:ispconfig-archive/{zipname}")
        print("dry-run: would archive to", where)
        return

    dbs = discover_dbs(server, site, docroot)
    print("databases:", [(d["name"], d.get("host"), d["source"]) for d in dbs] or "none")

    stage = f"/tmp/isp-archive-{domain}-{date}"
    ssh_cmd(server, f"rm -rf {stage} && mkdir -p {stage}")

    # --- DB dumps on server ---
    dump_results = []
    for d in dbs:
        host = (d.get("host") or "localhost").split(":")[0]
        external = host not in ("localhost", "127.0.0.1", "::1", server["ssh_host"])
        outfile = f"{stage}/{d['name']}.sql.tar.gz"
        if external and d.get("password"):
            cmd = (f"MYSQL_PWD={shlex.quote(d['password'])} mysqldump -h {shlex.quote(host)} "
                   f"-u {shlex.quote(d.get('user',''))} --single-transaction "
                   f"{shlex.quote(d['name'])} | gzip > {outfile}")
        else:
            # local: root defaults first, config creds fallback
            cmd = (f"(mysqldump --single-transaction {shlex.quote(d['name'])} 2>/dev/null "
                   f"|| mysqldump --defaults-extra-file=/etc/mysql/debian.cnf "
                   f"--single-transaction {shlex.quote(d['name'])} 2>/dev/null")
            if d.get("password"):
                cmd += (f" || MYSQL_PWD={shlex.quote(d['password'])} mysqldump "
                        f"-u {shlex.quote(d.get('user',''))} --single-transaction "
                        f"{shlex.quote(d['name'])}")
            cmd += f") | gzip > {outfile}"
        r = ssh_cmd(server, cmd, check=False)
        size = ssh_cmd(server, f"stat -c%s {outfile} 2>/dev/null || echo 0").stdout.strip()
        ok = r.returncode == 0 and int(size or 0) > 100
        if not ok:
            ssh_cmd(server, f"rm -f {outfile}", check=False)
        dump_results.append({**{k: d.get(k, "") for k in ("name", "user", "host", "source")},
                             "external": external, "dumped": ok,
                             "bytes": int(size or 0) if ok else 0})
        print(f"  db {d['name']}@{host}: {'dumped ' + size + ' B' if ok else 'FAILED'}")

    # --- manifest ---
    aliases = []
    for tool in ("isp_web_aliasdomain_get", "isp_web_subdomain_get"):
        try:
            rows = api(server, tool, primary_id='{"parent_domain_id":%s}' % site["domain_id"])
            if isinstance(rows, list):
                aliases += [r.get("domain", "?") for r in rows]
        except Exception:
            pass
    crons = []
    try:
        rows = api(server, "isp_cron_list", primary_id='{"parent_domain_id":%s}' % site["domain_id"])
        if isinstance(rows, list):
            crons = [f"{r.get('run_min','')} {r.get('run_hour','')} {r.get('command','')}"
                     for r in rows]
    except Exception:
        pass
    lines = [
        f"domain: {domain}", f"server: {server_name} ({server['ssh_host']})",
        f"archived: {datetime.datetime.now().isoformat(timespec='seconds')}",
        f"site_id: {site['domain_id']}", f"docroot: {docroot}",
        f"active: {site['active']}", f"php_mode: {site.get('php','')}",
        f"server_php_id: {site.get('server_php_id','')}",
        f"subdomain: {site.get('subdomain','')}",
        f"aliases/subdomains: {', '.join(aliases) or 'none found'}",
        f"redirect: {site.get('redirect_type','')} {site.get('redirect_path','')}",
        f"apache_directives: {site.get('apache_directives','') or '(none)'}",
        f"custom_php_ini: {site.get('custom_php_ini','') or '(none)'}",
        f"cron: {'; '.join(crons) or 'none found'}",
        f"exclusions: {', '.join(EXCLUDES)}",
        "databases:",
    ]
    for d in dump_results:
        lines.append(f"  - {d['name']} user={d['user']} host={d['host']} "
                     f"source={d['source']} external={d['external']} "
                     f"dumped={d['dumped']} bytes={d['bytes']}"
                     + ("" if d["dumped"] else "  *** NOT DUMPED - MANUAL EXPORT NEEDED ***"))
    if not dump_results:
        lines.append("  - none found")
    lines += ["note: mail domains/accounts and DNS zone are out of scope; "
              "SSL certs not migrated (reissue via Let's Encrypt on new host)."]
    manifest = "\n".join(lines) + "\n"
    tmpdir = os.path.expanduser("~/workspace/.archive-tmp")
    os.makedirs(tmpdir, exist_ok=True)
    local_manifest = os.path.join(tmpdir, f"manifest-{domain}.txt")
    with open(local_manifest, "w") as f:
        f.write(manifest)
    scp_to(server, local_manifest, f"{stage}/manifest.txt")

    # --- zip on server ---
    excl = " ".join(f"-x {shlex.quote(e)}" for e in EXCLUDES)
    remote_zip = f"{stage}/{zipname}"
    ssh_cmd(server,
            f"cd {shlex.quote(docroot)} && "
            f"for d in web private webdav; do [ -d $d ] && echo $d; done > {stage}/dirs.txt && "
            f"zip -rq {remote_zip} $(cat {stage}/dirs.txt) {excl} && "
            f"cd {stage} && zip -q {zipname} manifest.txt *.sql.tar.gz 2>/dev/null; "
            f"ls -l {remote_zip}")
    local_zip = os.path.join(tmpdir, zipname)  # /tmp may be small tmpfs
    scp_from(server, remote_zip, local_zip)
    run(["unzip", "-t", "-q", local_zip])
    listing = run(["unzip", "-l", local_zip]).stdout
    nfiles = listing.strip().splitlines()[-1].strip()
    size = os.path.getsize(local_zip)
    print(f"zip verified: {zipname} {size} bytes, {nfiles}")

    # --- deliver + verify (default Syncthing; OneDrive only if explicit) ---
    if dest == "onedrive":
        dest_label = f"onedrive:ispconfig-archive/{zipname}"
        run([RCLONE, "copyto", local_zip, dest_label])
        remote = run([RCLONE, "lsjson", dest_label]).stdout
        entries = json.loads(remote)
        rsize = entries[0]["Size"] if entries else -1
        if rsize != size:
            raise RuntimeError(f"OneDrive size mismatch: local {size} remote {rsize}")
        print(f"OneDrive verified: {dest_label} {rsize} bytes")
        os.remove(local_zip)
    else:
        os.makedirs(SYNCTHING_DIR, exist_ok=True)
        dest_path = os.path.join(SYNCTHING_DIR, zipname)
        shutil.move(local_zip, dest_path)
        rsize = os.path.getsize(dest_path)
        if rsize != size:
            raise RuntimeError(f"Syncthing size mismatch: local {size} dest {rsize}")
        print(f"Syncthing folder verified: muse/ispconfig-archive/{zipname} {rsize} bytes")
        if ensure_syncthing():
            st = syncthing_status() or {}
            print(f"Syncthing muse folder: state={st.get('state')} "
                  f"localFiles={st.get('localFiles')} needFiles={st.get('needFiles')}")
        else:
            print("WARNING: Syncthing not running and restart failed; zip is in "
                  "the muse folder and will sync once Syncthing is started "
                  f"({SYNCTHING_BIN} serve --home {SYNCTHING_HOME} --no-browser).")
        dest_label = f"muse/ispconfig-archive/{zipname} (Syncthing)"

    # --- cleanup temps only after verify ---
    ssh_cmd(server, f"rm -rf {stage}", check=False)
    os.remove(local_manifest)
    failed = [d["name"] for d in dump_results if not d["dumped"]]
    print(f"DONE {zipname} ({size} B) -> {dest_label}"
          + (f"  WARNING DB NOT DUMPED: {failed}" if failed else ""))
    return {"zip": zipname, "size": size, "dbs": dump_results}


def main():
    argv = sys.argv[1:]
    if "--help" in argv or "-h" in argv:
        print("usage: archive.py <server> <domain...>|--all-disabled "
              "[--dry-run] [--dest syncthing|onedrive]\n"
              "Default destination: Syncthing muse/ispconfig-archive/ "
              f"({SYNCTHING_DIR}).\n"
              "OneDrive only when explicitly requested with --dest onedrive.")
        return 0
    dest = "syncthing"
    if "--dest" in argv:
        i = argv.index("--dest")
        dest = argv[i + 1] if i + 1 < len(argv) else ""
        argv = argv[:i] + argv[i + 2:]
        if dest not in ("syncthing", "onedrive"):
            print("--dest must be syncthing or onedrive")
            return 2
    args = [a for a in argv if a != "--dry-run"]
    dry = "--dry-run" in argv
    if len(args) < 2:
        print(__doc__ or "usage: archive.py <server> <domain...>|--all-disabled")
        return 2
    server_name, targets = args[0], args[1:]
    servers = load_servers()
    if server_name not in servers:
        print(f"Unknown server '{server_name}'. Ask the user for server name + "
              f"credentials (ISPConfig remote API user + SSH) and add it to "
              f"servers.json. Known: {', '.join(servers)}")
        return 2
    server = servers[server_name]
    if targets == ["--all-disabled"]:
        sites = api(server, "isp_sites_list", primary_id='{"server_id":1}')
        targets = [s["domain"] for s in sites if s["active"] != "y"]
        print("disabled sites:", targets)
    for domain in targets:
        archive_one(server_name, server, domain, dry, dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
