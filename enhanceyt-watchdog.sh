#!/usr/bin/env bash
# Keep the EnhanceYT server and LAN web proxy running.
# Restarts either one within 5 seconds if it stops.
set -u

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1
mkdir -p state

find_lan_ip() {
  local ip
  ip="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src"){print $(i+1); exit}}')"
  if [ -z "$ip" ]; then
    ip="$(hostname -I 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i !~ /^127\./){print $i; exit}}')"
  fi
  [ -z "$ip" ] && ip=127.0.0.1
  printf '%s\n' "$ip"
}

LAST_URL=""
while true; do
  URL="http://$(find_lan_ip):8080"
  # If the LAN IP changed, restart the server with the new public URL.
  if [ -n "$LAST_URL" ] && [ "$URL" != "$LAST_URL" ] && pgrep -f '[e]nhanceyt_server.py' >/dev/null 2>&1; then
    pkill -f '[e]nhanceyt_server.py' 2>/dev/null
    sleep 1
  fi
  LAST_URL="$URL"
  if ! pgrep -f '[e]nhanceyt_server.py' >/dev/null 2>&1; then
    HT_BIND=127.0.0.1 HT_PORT=3010 HT_STATE=./state HT_PUBLIC_URL="$URL" \
    HT_DOWNLOAD_DIR=./state/dl HT_YT_PROXY="" HT_WARP_ROTATE=0 HT_REGION=IN \
    nohup python3 server/enhanceyt_server.py >> state/server.log 2>&1 &
  fi
  if [ -x ".tools/caddy" ] && ! pgrep -f '[c]addy run --config Caddyfile.lan' >/dev/null 2>&1; then
    nohup .tools/caddy run --config Caddyfile.lan >> state/caddy.log 2>&1 &
  fi
  sleep 3
done
