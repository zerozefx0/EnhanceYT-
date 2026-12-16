#!/usr/bin/env bash
# Stop the EnhanceYT watchdog, server and LAN web proxy.
pkill -f '[e]nhanceyt-watchdog.sh' 2>/dev/null
pkill -f '[e]nhanceyt_server.py' 2>/dev/null
pkill -f '[c]addy run --config Caddyfile.lan' 2>/dev/null
