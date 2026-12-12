#!/usr/bin/env bash
# Reinstall docren's system dependencies on a fresh machine.
# Installs OCR system tools, the Python venv, and rclone if missing.
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"

# System tools for ocrmypdf (OCR + deskew) and page rendering
if ! command -v tesseract >/dev/null || ! command -v gs >/dev/null \
   || ! command -v qpdf >/dev/null || ! command -v unpaper >/dev/null; then
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    tesseract-ocr tesseract-ocr-chi-tra tesseract-ocr-chi-sim \
    ghostscript qpdf unpaper pngquant
fi

# Python venv with pymupdf / ocrmypdf / python-docx
if [ ! -x "$SKILL_DIR/.venv/bin/python" ]; then
  python3 -m venv "$SKILL_DIR/.venv"
  "$SKILL_DIR/.venv/bin/pip" install -q --upgrade pip
  "$SKILL_DIR/.venv/bin/pip" install -q pymupdf ocrmypdf python-docx pillow
fi

# rclone binary (persistent workspace location)
if [ ! -x "$HOME/workspace/tools/bin/rclone" ]; then
  mkdir -p "$HOME/workspace/tools/bin" /tmp/rclone-dl
  cd /tmp/rclone-dl
  curl -fsSL -o rclone.zip https://downloads.rclone.org/rclone-current-linux-amd64.zip
  python3 -c "import zipfile; zipfile.ZipFile('rclone.zip').extractall('.')"
  cp rclone-*/rclone "$HOME/workspace/tools/bin/rclone"
  chmod +x "$HOME/workspace/tools/bin/rclone"
fi

mkdir -p "$HOME/workspace/docren/sorted" "$HOME/workspace/docren/failed" \
         "$HOME/.cache/docren/mail_spool" "$HOME/.cache/docren/staging" \
         "$HOME/.cache/docren/sorted"

echo "docren setup ok:"
"$SKILL_DIR/.venv/bin/ocrmypdf" --version
"$HOME/workspace/tools/bin/rclone" version | head -1
tesseract --list-langs 2>/dev/null | tr '\n' ' '; echo
