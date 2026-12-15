#!/data/data/com.termux/files/usr/bin/bash
# EnhanceYT server on a spare Android phone, with Termux (from F-Droid or GitHub, not the Play Store one).
# No root, no Docker. Run inside Termux:
#   curl -fsSL https://raw.githubusercontent.com/biolend83/enhanceyt/main/deploy/termux.sh | bash
# then open http://<the phone's Wi-Fi address>:8080 on any device at home, or connect the EnhanceYT apps to it.
# Run it again to update. Logs: ~/.enhanceyt/server.log and ~/.enhanceyt/caddy.log
set -e
DIR="$HOME/enhanceyt"
STATE="$HOME/.enhanceyt"
PORT="${ENHANCEYT_PORT:-8080}"

echo "== packages"
pkg update -y >/dev/null
pkg install -y python git caddy nodejs-lts termux-services >/dev/null

echo "== EnhanceYT"
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull -q --ff-only; else git clone -q --depth 1 https://github.com/biolend83/enhanceyt "$DIR"; fi
mkdir -p "$STATE"

# the Docker image's Caddyfile, pointed at this folder and the server on this phone
sed -e "s#/srv/web#$DIR/web#g" "$DIR/deploy/Caddyfile.docker" > "$STATE/Caddyfile"

cat > "$STATE/env" <<ENV
export HT_BIND=127.0.0.1
export HT_PORT=3010
export HT_STATE=$STATE
# a phone has no WARP client: YouTube is reached from the phone's own (home) connection
export HT_YT_PROXY=
export HT_WARP_ROTATE=0
export ENHANCEYT_SERVER=127.0.0.1:3010
export ENHANCEYT_SITE=:$PORT
ENV

cat > "$STATE/start.sh" <<START
#!/data/data/com.termux/files/usr/bin/bash
. "$STATE/env"
termux-wake-lock 2>/dev/null || true
pkill -f "$DIR/server/enhanceyt_server.py" 2>/dev/null || true
pkill -f "caddy run --config $STATE/Caddyfile" 2>/dev/null || true
nohup python "$DIR/server/enhanceyt_server.py" > "$STATE/server.log" 2>&1 &
nohup caddy run --config "$STATE/Caddyfile" --adapter caddyfile > "$STATE/caddy.log" 2>&1 &
START
chmod +x "$STATE/start.sh"

# started again after the phone restarts, with the Termux:Boot app installed (F-Droid)
mkdir -p "$HOME/.termux/boot"
printf '#!/data/data/com.termux/files/usr/bin/bash\n%s\n' "$STATE/start.sh" > "$HOME/.termux/boot/enhanceyt"
chmod +x "$HOME/.termux/boot/enhanceyt"

"$STATE/start.sh"
sleep 3
IP=$(ip -4 addr show wlan0 2>/dev/null | sed -n 's/.*inet \([0-9.]*\).*/\1/p' | head -1)
echo
echo "EnhanceYT is running: http://${IP:-PHONE-WIFI-ADDRESS}:$PORT"
echo "Keep the phone on its charger, and in Android's settings let Termux run without battery limits."
echo "Before you open it to the internet, set up sign-in on its Settings page (accounts)."
