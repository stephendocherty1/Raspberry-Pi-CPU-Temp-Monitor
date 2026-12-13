#!/usr/bin/env bash
# Add the Pi Temp Monitor to the desktop and the app menu. Safe to run again.
set -euo pipefail

DIR="$(cd "$(dirname "$0")/.." && pwd)"
chmod +x "$DIR/scripts/launch.sh"
mkdir -p "$HOME/.cache" "$HOME/.local/share/applications"

DESKTOP_FILE="[Desktop Entry]
Type=Application
Name=Pi Temp Monitor
Comment=Live CPU temperature, checked every 2 seconds
Exec=bash \"$DIR/scripts/launch.sh\"
Icon=$DIR/scripts/icon.svg
Terminal=false
Categories=System;Monitor;
"

echo "$DESKTOP_FILE" > "$HOME/.local/share/applications/pi-temp-monitor.desktop"
if [ -d "$HOME/Desktop" ]; then
  echo "$DESKTOP_FILE" > "$HOME/Desktop/pi-temp-monitor.desktop"
  chmod +x "$HOME/Desktop/pi-temp-monitor.desktop"
fi

echo "Done. Double-click 'Pi Temp Monitor' on the desktop (or find it in the menu under System Tools)."
