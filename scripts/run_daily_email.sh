#!/bin/zsh
set -euo pipefail

PROJECT_DIR="/Users/fireside/Documents/Codex/2026-04-29/files-mentioned-by-the-user-codex"
cd "$PROJECT_DIR"

export PYTHONPATH="$PROJECT_DIR/src"

if ! grep -q '^RECIPIENT_EMAIL=[^[:space:]]\+@[^[:space:]]\+' "$PROJECT_DIR/.env"; then
  echo "RECIPIENT_EMAIL is missing in $PROJECT_DIR/.env"
  echo "Open .env and set RECIPIENT_EMAIL=your@email.com"
  exit 1
fi

SEND_PROVIDER="$(grep '^SEND_PROVIDER=' "$PROJECT_DIR/.env" | cut -d= -f2-)"
SEND_PROVIDER="${SEND_PROVIDER:-resend}"

if [ "$SEND_PROVIDER" = "resend" ]; then
  if ! grep -q '^RESEND_API_KEY=[^[:space:]]' "$PROJECT_DIR/.env"; then
    echo "RESEND_API_KEY is missing in $PROJECT_DIR/.env"
    echo "Create a Resend API key, put it in .env, then run this again."
    exit 1
  fi
fi

if [ "$SEND_PROVIDER" = "smtp" ]; then
  if ! grep -q '^SMTP_HOST=[^[:space:]]' "$PROJECT_DIR/.env" ||
     ! grep -q '^SMTP_USERNAME=[^[:space:]]' "$PROJECT_DIR/.env" ||
     ! grep -q '^SMTP_PASSWORD=[^[:space:]]' "$PROJECT_DIR/.env"; then
    echo "SMTP settings are incomplete in $PROJECT_DIR/.env"
    echo "Set SMTP_HOST, SMTP_USERNAME and SMTP_PASSWORD, then run this again."
    exit 1
  fi
fi

"$PROJECT_DIR/.venv/bin/python" -c 'import sys; from dalalstreetdaily.cli import cli; sys.exit(cli())' run
