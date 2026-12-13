#!/usr/bin/env bash
# Start the monitor's server (if it isn't already running) and open it in its own window.
DIR="$(cd "$(dirname "$0")/.." && pwd)"
PORT=8003
URL="http://127.0.0.1:${PORT}"

is_up() { curl -s -o /dev/null --max-time 1 "${URL}/api/stats"; }

if ! is_up; then
  cd "$DIR" && nohup python3 -m pitemp.server --port "$PORT" > "${HOME}/.cache/pi-temp-monitor.log" 2>&1 &
  for _ in $(seq 1 40); do is_up && break; sleep 0.25; done
fi

BROWSER="$(command -v chromium-browser || command -v chromium || command -v firefox)"
if [ -z "$BROWSER" ]; then
  xdg-open "$URL"
else
  exec "$BROWSER" --app="$URL" --window-size=920,780 --class=PiTempMonitor
fi
