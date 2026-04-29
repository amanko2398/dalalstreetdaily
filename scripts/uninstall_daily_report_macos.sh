#!/bin/zsh
set -euo pipefail

LABEL="com.fireside.dalalstreetdaily.report"
PLIST_TARGET="$HOME/Library/LaunchAgents/$LABEL.plist"

launchctl bootout "gui/$(id -u)" "$PLIST_TARGET" 2>/dev/null || true
rm -f "$PLIST_TARGET"

echo "Uninstalled $LABEL."
