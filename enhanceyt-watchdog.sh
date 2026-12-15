#!/usr/bin/env bash
# Keep the EnhanceYT server and LAN web proxy running.
# Restarts either one within 5 seconds if it stops.
set -u

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1
mkdir -p state

URL="http://192.168.1.71:8080"

while true; do
  if ! pgrep -f '[t]ubehaus_server.py' >/dev/null 2>&1; then
    HT_BIND=127.0.0.1 HT_PORT=3010 HT_STATE=./state HT_PUBLIC_URL="$URL" \
    HT_DOWNLOAD_DIR=./state/dl HT_YT_PROXY="" HT_WARP_ROTATE=0 HT_REGION=IN \
    nohup python3 server/enhanceyt_server.py >> state/server.log 2>&1 &
  fi
  if [ -x ".tools/caddy" ] && ! pgrep -f '[c]addy run --config Caddyfile.lan' >/dev/null 2>&1; then
    nohup .tools/caddy run --config Caddyfile.lan >> state/caddy.log 2>&1 &
  fi
  sleep 3
done
