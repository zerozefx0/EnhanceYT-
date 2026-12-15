#!/usr/bin/env bash
# Start the EnhanceYT server and LAN web proxy, then open the web page.
# One click on the desktop shortcut runs this file.
set -u

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1

mkdir -p state
URL="http://192.168.1.71:8080"

# Start the watchdog in its own session, so it keeps running after this script exits.
if ! pgrep -f '[e]nhanceyt-watchdog.sh' >/dev/null 2>&1; then
  setsid nohup ./enhanceyt-watchdog.sh >> state/watchdog.log 2>&1 < /dev/null &
fi

# Wait until the server answers, for up to 15 seconds.
ok=""
for _ in $(seq 1 30); do
  if curl -fsS -m 1 "$URL/api/p/health" >/dev/null 2>&1; then ok=1; break; fi
  sleep 0.5
done

if [ -z "$ok" ]; then
  command -v notify-send >/dev/null 2>&1 && notify-send "EnhanceYT" "The server did not start. See $DIR/state/server.log"
  exit 1
fi

# Open the page in the default browser.
if command -v xdg-open >/dev/null 2>&1 && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
  nohup xdg-open "$URL" >/dev/null 2>&1 &
fi
