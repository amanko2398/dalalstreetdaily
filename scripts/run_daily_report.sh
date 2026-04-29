#!/bin/zsh
set -euo pipefail

PROJECT_DIR="/Users/fireside/Documents/Codex/2026-04-29/files-mentioned-by-the-user-codex"
cd "$PROJECT_DIR"

export PYTHONPATH="$PROJECT_DIR/src"

"$PROJECT_DIR/.venv/bin/python" -c 'import sys; from dalalstreetdaily.cli import cli; sys.exit(cli())' run --dry
