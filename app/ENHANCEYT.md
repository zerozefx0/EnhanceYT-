# EnhanceYT (Android, phone only)

This is the phone-only EnhanceYT fork of the EnhanceYT `android-app` branch (Kotlin + Jetpack Compose).
The original server/web copy stays in the parent folder and is not touched by this app module.

## What changed

- **Identity** — application ID `app.enhanceyt`, app label `EnhanceYT`, version `1.0.0` (code 1),
  brand-red adaptive launcher icon, splash and notification icon.
- **Look** — the modern design (`look = 3`) is now the EnhanceYT design: `#FF0033` brand red on
  logo, active tab/chips, Subscribe, progress and LIVE; a new play-mark wordmark; a frosted top bar;
  a floating translucent phone tab bar with a red active pill. The classic look (`0`) is untouched.
- **System bars** — status and navigation bars are transparent (`Theme.EnhanceYT`,
  `enableEdgeToEdge`, navigation-bar contrast enforcement off). Insets are handled for gesture and
  three-button navigation, cutouts and the keyboard.
- **Notches** — water-drop and other display cutouts are part of the window (`shortEdges`, set in the
  theme and in `MainActivity`). The app draws behind the notch, while the shell and every full-screen
  player control (top bar, seek bar, hold/zoom hints, lock, side comments) stay inside the cutout's
  safe insets, in portrait and in landscape.
- **Phone only** — no leanback launcher, TV banner or TV mode setting. The shared TV sources remain
  in the tree but are unreachable.
- **No upstream channel** — no update check, Ko-fi, Discord or GitHub release links in the UI; the
  client list is bundled instead of fetched. Backup import/export keeps the old format so existing
  EnhanceYT backups still open.
- **Low-end devices** — the opening film is skipped when the device reports low RAM; smaller image
  memory/disk caches and no image fades; shorter, bounded player read-ahead with a 64 MB target;
  UI springs and shadows are reduced on weak devices.
- **Video player** — a quiet control surface: leave, the title in full screen, then cast, picture in
  picture, captions and the settings sheet only. The centre is back 10 s / play / forward 10 s, and
  a list playing gets one next button beside full screen. Speed, quality, fit, lock, loop, sleep and
  stats all live in the settings sheet, and double-tap, swipe and hold still work as before.
- **Music player** — the cover is bigger, the line being sung opens the lyrics, and two clear
  buttons lead to the lyrics and the queue; saving, sharing and "watch video" sit in the ⋮ menu.
  On low-RAM phones the drag gestures (pull down to close, swipe the cover) are off, so the page
  keeps its buttons and never stutters following a finger.
- **Library** — the phone "You" page leads with the profile (its red avatar opens the profiles and
  what EnhanceYT learned) and a Settings button beside it. The plain list now reaches Settings and
  Manage subscriptions, and the recap card and shuffle tile use the brand red instead of the old
  teal. Downloads opens with a summary card (how many videos, how much space, what is still coming),
  and downloads in progress sit in rounded cards with their own progress and cancel.
- **Settings** — the category icons are brand red (they were teal), and a small account card above
  the cards shows the profile in use and opens the profiles. Quality gains a Downloads group:
  download quality, sound quality, H.264 compatibility and a shortcut to the Downloads screen.

## Build

Requirements: JDK 21, Android SDK platform 36 (`platforms;android-36`) and build-tools 36.0.0.
Run Gradle from the `app/` folder:

```sh
cd app
./gradlew --no-daemon --max-workers=2 :android:testDebugUnitTest
./gradlew --no-daemon --max-workers=2 :android:assembleDebug
./gradlew --no-daemon --max-workers=2 :android:assembleRelease
```

The APKs are in `app/android/build/outputs/apk/debug/` and `app/android/build/outputs/apk/release/`.
With no release keystore the release APK is signed with the debug key, which is fine for
sideloading. The signing env vars are `ENHANCEYT_KEYSTORE`, `ENHANCEYT_KEYSTORE_PASSWORD`,
`ENHANCEYT_KEY_ALIAS` and `ENHANCEYT_KEY_PASSWORD`; blank values are ignored.

### Cloud build (GitHub Actions)

`.github/workflows/build-android-apk.yml` builds debug and release APKs on an Ubuntu runner and
uploads them as artifacts. Run it from **Actions → Build Android APK → Run workflow**, or push to
`main`. To sign the release APK with your own key, add the secrets `KEYSTORE_B64`,
`KEYSTORE_PASSWORD`, `KEY_ALIAS` and `KEY_PASSWORD` in the repository settings.

This fork's app module is under the GPL-3.0 license (`app/LICENSE`); the upstream server and web
code is under AGPL-3.0 (`LICENSE`). Existing copyright and license notices are kept.
