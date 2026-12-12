#!/usr/bin/env python3
"""Email the blood-pressure CSV database via a Gmail send CLI.

Set BP_GMAIL_CLI to a command that accepts:
  <cli> gmail +send --to ... --subject ... --body ... --attach ...
Run automatically after each new record if the user asked for that.
"""
import csv
import os
import subprocess
import sys
import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GMAIL_CLI = ""


def load_env() -> dict:
    cfg = {}
    env_file = SKILL_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    cfg.update({k: v for k, v in os.environ.items() if k.startswith("BP_")})
    return cfg


def main() -> int:
    cfg = load_env()
    csv_path = Path(cfg.get("BP_CSV_PATH") or (SKILL_DIR / "data" / "blood_pressure_log.csv")).expanduser()
    mail_to = cfg.get("BP_MAIL_TO")
    if not mail_to:
        print("BP_MAIL_TO is not set (env or skill .env)", file=sys.stderr)
        return 1
    if not csv_path.exists():
        print(f"CSV not found: {csv_path}", file=sys.stderr)
        return 1

    with csv_path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    latest = rows[-1] if rows else None

    body_lines = ["Blood pressure database attached (CSV).", f"Records: {len(rows)}"]
    if latest:
        body_lines.append(
            "Latest: {date} {time} - {systolic_mmhg}/{diastolic_mmhg} mmHg, "
            "pulse {pulse_bpm} bpm".format(**latest)
        )
    body = "\n".join(body_lines) + "\n"
    subject = cfg.get("BP_MAIL_SUBJECT") or "blood-pressure database"

    threshold = int(cfg.get("BP_ZIP_THRESHOLD_KB") or 500) * 1024
    if csv_path.stat().st_size > threshold:
        attach_path = csv_path.with_suffix(".zip")
        with zipfile.ZipFile(attach_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(csv_path, arcname=csv_path.name)
    else:
        attach_path = csv_path

    cmd = [
        cfg.get("BP_GMAIL_CLI") or DEFAULT_GMAIL_CLI,
        "gmail",
        "+send",
        "--to", mail_to,
        "--subject", subject,
        "--body", body,
        "--attach", str(attach_path),
    ]
    if cfg.get("BP_GMAIL_ACCOUNT"):
        cmd += ["--account", cfg["BP_GMAIL_ACCOUNT"]]
    result = subprocess.run(cmd, capture_output=True)
    sys.stdout.write(result.stdout.decode(errors="replace"))
    sys.stderr.write(result.stderr.decode(errors="replace"))
    if result.returncode != 0:
        print("SEND FAILED", file=sys.stderr)
        return result.returncode
    print(f"Sent {attach_path.name} ({attach_path.stat().st_size} bytes) to {mail_to}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
