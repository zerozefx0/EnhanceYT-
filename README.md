# EnhanceYT

EnhanceYT is a personal YouTube web app for your LAN. It runs on your own server and opens in any browser on your network.

- URL on this computer: **http://127.0.0.1:8080**
- URL on other LAN devices: `http://<this-computer-LAN-IP>:8080`
- Region: **India (IN)**
- Theme color: **red `#FF0033`**
- No sign-in and no accounts. It is for personal use only.

## Features

- Home feed, subscriptions feed and channel pages
- Video player with quality and speed controls
- Subscriptions feed with a **Refresh** button. It fetches new uploads at once
- Music player with search and queue
- Synced lyrics from LRCLIB, NetEase and lyrics.ovh
- Lyrics timing controls: shift, reset and tap-to-sync
- Lyrics **Romanized** and **Translate** buttons
- Watch history, playlists and library
- Lightweight look with flat colors and no blur
- PWA manifest and icons. You can add the app to your home screen

## Start and stop

Open the **EnhanceYT** shortcut on the desktop, or run:

```bash
./start-enhanceyt.sh
```

This starts three things:

1. `enhanceyt-watchdog.sh` keeps the server and the web proxy running. It restarts either one within 5 seconds if it stops.
2. `python3 server/enhanceyt_server.py` runs the app server on `127.0.0.1:3010`.
3. Caddy (`Caddyfile.lan`) serves the app on `:8080` and proxies `/api/*` to the app server.

The start script waits for the server and then opens the page in your browser.

To stop everything, run:

```bash
./stop-enhanceyt.sh
```

## Logs

| File | What it shows |
| --- | --- |
| `state/server.log` | App server output |
| `state/caddy.log` | Web proxy output |
| `state/watchdog.log` | Watchdog restarts |

## Check that it is running

```bash
curl http://127.0.0.1:8080/api/p/health
```

A good answer has `"ok": true` and `"name": "EnhanceYT"`.

## Server environment

The watchdog starts the server with these values:

```bash
HT_BIND=127.0.0.1
HT_PORT=3010
HT_STATE=./state
HT_PUBLIC_URL=http://<LAN-IP>:8080
HT_DOWNLOAD_DIR=./state/dl
HT_YT_PROXY=""
HT_WARP_ROTATE=0
HT_REGION=IN
```

`HT_PUBLIC_MODE=0` in `state/config.json` is needed. With public mode on, the server blocks the music and library APIs.

If you change `HT_BIND` or `HT_PORT`, also change the proxy target in `Caddyfile.lan`.

## Fix the server if it does not answer

The page can show 502 for a few seconds after a restart. The watchdog fixes this on its own in about 5 to 8 seconds.

To restart the server by hand:

```bash
pkill -f '[e]nhanceyt_server.py'
```

Then wait for the watchdog, or run `./start-enhanceyt.sh` again.

## Project layout

| Path | What it is |
| --- | --- |
| `server/enhanceyt_server.py` | App server entry point |
| `server/parts/` | Server modules: routes, library, feed, lyrics, search and more |
| `web/` | Web app files: pages, player, music, lyrics UI, CSS and icons |
| `web/y/manifest.webmanifest` | PWA manifest |
| `Caddyfile.lan` | LAN web proxy and cache rules |
| `start-enhanceyt.sh` | One-click start |
| `stop-enhanceyt.sh` | Stop all processes |
| `enhanceyt-watchdog.sh` | Auto-restart loop |
| `state/` | Config, library data, cache and logs |
| `app/` | Optional Android, desktop and TV apps |
| `tv-apps/` | Optional TV apps |

## Notes

- Keep `state/` safe. It holds the library, settings and logs.
- Caddy caches `/y/font/*`, `/y/lib/*` and `/y/icon*` for a long time. App JS and CSS use `no-cache`, so updates show up after a reload.
- Lyrics use three sources in order: LRCLIB, then NetEase, then lyrics.ovh.
- The server refreshes subscriptions in the background every 15 minutes. The **Refresh** button on the subscriptions page asks for new uploads immediately.
