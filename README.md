# EnhanceYT — YouTube & YouTube Music client for Android

EnhanceYT is an independent, open-source YouTube and YouTube Music client for Android.
It talks to YouTube directly from the device and keeps your subscriptions, history and
playlists on the phone. No account, no Google sign-in and no tracking.

This repository contains:

- **`app/`** — the Android app (Kotlin + Jetpack Compose, Media3/ExoPlayer) and the shared
  desktop code. The Android build is the main target of this repository.
- **`web/` and `server/`** — the optional self-hosted web app and server for LAN use.
- **`tv-apps/`** — optional Samsung Tizen and LG webOS apps for a self-hosted server.

> EnhanceYT is not affiliated with, endorsed by or sponsored by YouTube or Google.
> "YouTube" is a trademark of Google LLC. See `app/README.md` for the full disclaimer.

## Android app

- **YouTube and YouTube Music** — video and music playback, search, home feed, subscriptions,
  playlists, queue, history and library.
- **Player** — quality, speed, captions, audio track, fullscreen, locked controls, sleep timer,
  picture-in-picture, background play, lock-screen and notification controls, Android Auto.
- **YouTube links** — open `youtube.com`, `youtu.be` and `music.youtube.com` links, or share a
  link to the app.
- **Music** — synced lyrics (LRCLIB, NetEase, lyrics.ovh), lyrics shift and tap-to-sync,
  romanized lyrics and translation.
- **Offline downloads** — save videos on the device and play them without internet.
- **Privacy** — recommendations are learned on the device; data can be exported as a backup.
- **Android 15 ready** — `compileSdk`/`targetSdk` 36, edge-to-edge insets, cutouts and
  predictive back are handled. The app runs on Android 8.0 (API 25) and newer.
- **Low-RAM phones** — lighter image caches, reduced animations and bounded player read-ahead.
- **Phone layout** — Android TV, Leanback and update-channel UI are removed (`app/ENHANCEYT.md`).

App identity: application ID `app.enhanceyt`, version `1.0.0` (code `1`), label `EnhanceYT`.

## Build the APK with GitHub Actions (no local Android SDK needed)

The cloud build is in [`.github/workflows/build-android-apk.yml`](.github/workflows/build-android-apk.yml).
It runs on an Ubuntu runner with JDK 21, Android SDK platform 36 and build-tools 36.0.0.

1. Push the repository to GitHub.
2. Open the **Actions** tab → **Build Android APK** → **Run workflow**.
   Pick `both`, `debug` or `release`, then **Run workflow**.
3. When the job finishes, download **EnhanceYT-apk-<run number>** from the run's
   **Artifacts** section. It contains:
   - `EnhanceYT-1.0.0-debug.apk` — debug-signed, for testing.
   - `EnhanceYT-1.0.0-release.apk` — minified release build. Without a keystore it is
     signed with the debug key, which is fine for sideloading.
   - `SHA256SUMS.txt` — checksums.

The workflow also runs on every push to `main` and on pull requests that change `app/`.
The debug and release builds are produced and the Android unit tests run.

### Optional release signing

To sign the release APK with your own key, add these repository secrets
(**Settings → Secrets and variables → Actions**):

| Secret | Meaning |
| --- | --- |
| `KEYSTORE_B64` | Base64 of the keystore file: `base64 -w0 release.jks` |
| `KEYSTORE_PASSWORD` | Keystore password |
| `KEY_ALIAS` | Key alias inside the keystore |
| `KEY_PASSWORD` | Key password (optional; defaults to the keystore password) |

Never commit a keystore or its passwords. `*.jks` and `*.keystore` are ignored.

## Build locally

You need JDK 21 and the Android SDK with platform 36 and build-tools 36.0.0.

```bash
cd app
./gradlew --no-daemon :android:assembleDebug      # debug APK
./gradlew --no-daemon :android:assembleRelease    # release APK
./gradlew --no-daemon :android:testDebugUnitTest  # unit tests
```

Outputs:

- `app/android/build/outputs/apk/debug/` — debug APK
- `app/android/build/outputs/apk/release/` — release APK

To sign a local release build, set `ENHANCEYT_KEYSTORE`, `ENHANCEYT_KEYSTORE_PASSWORD`,
`ENHANCEYT_KEY_ALIAS` and `ENHANCEYT_KEY_PASSWORD`.

Useful Gradle properties: `-Parm64=true` builds a smaller arm64-only APK; `-PsabrOnly=true`
builds a test app (`app.enhanceyt.test`) that plays every video through SABR.

## Install on Android 15 (e.g. POCO M6 5G)

1. Download the APK from the Actions artifact (or build it locally).
2. Copy it to the phone. Open it with the file manager.
3. Allow **Install unknown apps** for the file manager when Android asks.
4. Install and open **EnhanceYT**.
5. Allow notifications when asked (needed for playback controls and new-video alerts).

With USB debugging on, you can also run:

```bash
adb install -r EnhanceYT-1.0.0-release.apk
```

If an older build with a different signature is installed, uninstall it first:
`adb uninstall app.enhanceyt`.

### What was and was not verified

- The project compiles and produces APKs in this environment's build. See the build log
  in the final report or the GitHub Actions run.
- **No physical device was tested.** Android 15 behavior on a POCO M6 5G (HyperOS) was
  checked only against the source and manifest, not on hardware. Check playback, background
  audio, picture-in-picture, notifications and downloads on the real phone.

## Notes for Android 15

- Foreground media playback uses `PlaybackService` (`MediaLibraryService`) and
  `CastService` with `foregroundServiceType="mediaPlayback"`; both required permissions
  (`FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MEDIA_PLAYBACK`) are declared.
- Notification permission (`POST_NOTIFICATIONS`) is requested at first launch.
- New-video alerts use JobScheduler with a persisted job; `RECEIVE_BOOT_COMPLETED` lets
  Android restore it after a reboot.
- Plain HTTP is allowed only for local network use (the in-app local SABR server and a
  home server); the app uses HTTPS for YouTube.
- The optional V8/SABR native code is not bundled by default. The app uses the system
  WebView, then QuickJS. The QuickJS native library is 4 KB page aligned; devices with
  16 KB memory pages (some Android 15 devices) may need an updated library.

## Project layout

| Path | What it is |
| --- | --- |
| `app/android/` | Android module: manifest, Kotlin Android glue, resources, ProGuard |
| `app/common/` | Shared Kotlin sources: YouTube engine, data, Compose UI, fonts |
| `app/desktop/` | Compose Desktop sources and packaging |
| `app/clients.json` | InnerTube player clients for video streams |
| `app/gradle.properties` | Version (`app.version`, `app.versionCode`) and library versions |
| `server/`, `web/` | Optional self-hosted server and web app |
| `tv-apps/` | Optional Tizen and webOS apps |
| `.github/workflows/` | CI: APK build, checks, engine check, images, packaging, TV apps |
| `docs/` | Screenshots and web assets |

More details: [`app/README.md`](app/README.md) and [`app/ENHANCEYT.md`](app/ENHANCEYT.md).
Other languages: [`README.ko.md`](README.ko.md) (Korean), [`README.vi.md`](README.vi.md) (Vietnamese).

## Self-hosted server (optional)

The server and web app can still run on a LAN computer:

```bash
./start-enhanceyt.sh
```

Open `http://127.0.0.1:8080` on the computer or `http://<LAN-IP>:8080` on another device.
Stop it with `./stop-enhanceyt.sh`. Logs are in `state/`. See `.env.example` and
`docker-compose.yml` for the container setup.

## License

- Root project (`server/`, `web/`): GNU Affero General Public License v3.0 — see [`LICENSE`](LICENSE).
- App (`app/`): GNU General Public License v3.0 — see [`app/LICENSE`](app/LICENSE).
- The Pretendard font is under the SIL Open Font License 1.1 (`app/common/fonts/Pretendard-OFL.txt`).
