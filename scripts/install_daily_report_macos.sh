#!/bin/zsh
set -euo pipefail

PROJECT_DIR="/Users/fireside/Documents/Codex/2026-04-29/files-mentioned-by-the-user-codex"
LABEL="com.fireside.dalalstreetdaily.report"
PLIST_SOURCE="$PROJECT_DIR/launchd/$LABEL.plist"
PLIST_TARGET="$HOME/Library/LaunchAgents/$LABEL.plist"

chmod +x "$PROJECT_DIR/scripts/run_daily_report.sh"
mkdir -p "$HOME/Library/LaunchAgents" "$PROJECT_DIR/logs"
cp "$PLIST_SOURCE" "$PLIST_TARGET"

launchctl bootout "gui/$(id -u)" "$PLIST_TARGET" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST_TARGET"
launchctl enable "gui/$(id -u)/$LABEL"

echo "Installed $LABEL. It will update reports weekdays at 08:00 local Mac time."
echo "Test it now with: launchctl kickstart -k gui/$(id -u)/$LABEL"
