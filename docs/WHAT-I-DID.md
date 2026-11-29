# What was done, step by step

Device: **Xiaomi MiTV-AXFR2** ("watchmen"), Android TV 11 (SDK 30), Amlogic, 1.5 GB RAM, 4 GB data partition, 32-bit ARM.
Method: [CleanYourTV](https://github.com/Gathin23/cleanyourtv) (commit `3de030d`, cloned next to this repo, not vendored) driven over network ADB from a Mac.
Dates: 29 Nov 2026. Everything below was applied to the real TV and checked with screenshots or system dumps unless it says "not verified".

## 0. Starting point (read-only scan)
- 121 packages, 0 disabled, 7 user-installed apps. Data partition **98% full, ~88 MB free**.
- The biggest space users were Google Play Services (289 MB), Google Text-to-Speech (268 MB, mostly voice data) and about ten streaming apps at ~100 MB each.
- Stock home was Google's `launcherx`; Xiaomi PatchWall and sponsored rows were running.
- The repo already had a tested list for this model family (`examples/xiaomi-mitv-axfr2`, tested on a different Google TV 14 / MediaTek build). 17 of its 18 packages exist on this TV, so it was used as a base, not applied blindly.

## 1. Mac setup
Homebrew: `android-platform-tools` (adb), `openjdk@21` (the launcher needs JDK 17-22; the Mac had 25), `android-commandlinetools`;
Android SDK platform 34 and build-tools 34.0.0. Python venv for the repo's `tools/` (`adb-shell`).

## 2. Connecting
The Mac and the TV were first on different subnets (no ping). After joining the TV's Wi-Fi: `adb connect <tv ip>:5555`, accepted the on-screen
"Allow USB debugging?" prompt. A second prompt appeared for the repo tool's own key.

## 3. Backup first
Package lists (all/system/user/disabled), `getprop`, `settings` (system/secure/global) and the Home activity, saved under `cleanyourtv/backup/` (git-ignored, **not in this repo**).
The repo's scripts also keep a restore record in `~/.cleanyourtv/`.

## 4. Debloat (disable, never uninstall system packages) - `lists/`
| Batch | Packages | Purpose |
|---|---|---|
| 1 | `com.miui.tv.analytics`, `com.xiaomi.statistic` | Xiaomi telemetry |
| 2 | PatchWall (`com.mitv.tvhome.atv`), `com.xm.webcontent`, `michannel`, `oemtab`, `mitvplus`, `android.autoinstalls.config.xioami.dangal` | sponsored rows / content / auto-installs |
| 3 | `tvmanager`, `milegal`, `toolhouse`, `overseaservice` | Xiaomi background services |
| 4 | Mi Music, Play Movies, YouTube Music, Mi Manual, Play Games, Xiaomi screen mirroring (2 pkgs) + Zee5, Airtel Xstream, MX Player | preloaded apps and apps I did not use |
| 5 | `setupwraith` | setup wizard (claims Home once the stock launcher is off; verified it does not own the saved Wi-Fi) |

Kept on purpose: Netflix, Prime Video, Hotstar, SonyLIV, YouTube, Live TV, the voice assistant, Chromecast and firmware updates.
Each batch was followed by a check that Wi-Fi, focus and Home were intact. `all-disabled.txt` is the combined undo list; `reapply.txt` re-disables anything an app update turned back on.

## 5. Launcher and theme
- Built the repo's launcher (`com.gathin.tvhome`) from source and made it Home with `launcher/build-and-install.sh`.
  The first run stopped itself (Home resolved to the setup wizard's recovery screen) and handed Home back to the stock launcher, which is the script's safety check working.
  After disabling `setupwraith` (batch 5) the handover succeeded; `mFocusedApp` confirmed the new Home, and a reboot confirmed it persists.
- **Theme** (`theme/`): black with purple (`#7a4fc4`) and amber; glass dock, 6 columns, dock = YouTube, Netflix, Prime Video, Hotstar, SonyLIV, Live TV, Spotify (7 columns).
  App-colour glows turned off so the colours stay on-brand.
- **Rotating photo wallpapers**: personal photos (not in this repo) are cut and tinted by `make_home_theme.py` into faint 1920x1080 wallpapers
  with macOS Vision face detection (`detect_faces.swift`) so faces are never cut or faded; shuffle every 30 minutes.

## 6. Screensaver
The TV's Google screensaver pinned a clock and weather widget in a corner. It was replaced by the repo's **Photo screensaver** add-on:
photos full screen and centred, 20 s each, slow zoom and crossfade, starts after 5 minutes idle. `make_screensaver_photos.py` crops each photo
to a face-centred 16:9 frame. The launcher's own drifting idle clock is off (`home_idle_clock_minutes: 0`). Undo: `sync.sh --off`.

## 7. Remote buttons
Disabling the stock launcher killed the remote's app buttons. The remote is a Bluetooth "Xiaomi RC"; the buttons were identified with `getevent -lt`
(attributing each press to one button by prompting aloud with `say`) and mapped by Linux scancode: YouTube **425**, Netflix **416**, Prime Video **207**.
They are mapped in `theme/home-config.json` (`app_keys`) and answered by the launcher's `InputKeyService` accessibility helper.
**All three buttons were later confirmed working on the real remote.** The PatchWall button (216) has no Android mapping.
Android switches the helper off whenever the launcher is reinstalled; see the README for the re-enable command.

## 8. Speed, space and privacy
- Animation scales 1.0 -> 0.5.
- Caches and Text-to-Speech voice data cleared (88 -> 305 MB free), then I **uninstalled** Zee5, Airtel Xstream, MX Player and JioCinema
  (user-installed, reinstallable from Play Store) -> **645 MB free (15%)**.
- Android Private DNS set to `dns.adguard-dns.com` (does not block YouTube's own ads; a test ad domain resolved to localhost while Google, Netflix and YouTube still resolved).
  Undo: `settings put global private_dns_mode opportunistic`.
- "Stay awake" off; screensaver at 5 min idle, standby at 10 min idle (`secure sleep_timeout 600000`); Wi-Fi "always scan" off. The values are set and read back by the power manager;
  **the actual standby has not been observed**.
- **Sleep Timer** add-on installed (accessibility lock-screen action, overlay, exact alarms, wake lock, start at boot; no network).

## 9. Problems found and what fixed them
| Problem | Cause | Fix |
|---|---|---|
| First launcher install rolled back | Home fell to the setup wizard | Disable `setupwraith` after a Wi-Fi-ownership check, re-run |
| PatchWall reappeared | An app update re-enabled it (package log: `installPackageLI`) | Re-disabled; `lists/reapply.txt` re-applies in one command |
| Photo too bright/big behind the dock | First wallpaper version | Smaller, 30% opacity, per-photo face-aware placement |
| Two wallpapers lost the subject | No face found in beach photos | Manual head positions |
| Standby-bucket trim (Hotstar/SonyLIV) | Android ignored `restricted` | Not applied |

## 10. Open items
Wired Ethernet if available (weak Wi-Fi was the main remaining slowdown), Play Store auto-update off, keep firmware current,
real-remote check of Netflix/Prime/Inputs and casting, then switch off Wireless/USB debugging and Developer options and verify the ADB port is closed.

## 11. Spotify (added later)
The official Spotify TV app (`com.spotify.tv.android`, installed from Google Play, about 11 MB) was added as the seventh dock app, which needed `columns` 6 -> 7 in the theme.
Casting from a phone (Spotify Connect over Chromecast) also works on this TV, so the app is optional.

## 12. Debugging closed (end of session)
All remote buttons were confirmed working on the real remote, and casting from a phone was confirmed too. Network debugging was then switched off (`adb_enabled 0`, Wireless debugging was already off) and
`tools/adb-closed.py <tv ip>` reported **port 5555 closed: the TV refused the connection**. Final state at that point: Home = the CleanYourTV launcher, 21 packages disabled,
Spotify, Sleep Timer and the photo screensaver installed, the key helper and Sleep Timer accessibility services enabled, Private DNS on.
After restarting the TV, the repo's post-reboot check was repeated: **TV reachable, port 5555 closed (connection refused), no Wireless-debugging advertisement,
and 5556/5557/5877 also refused.**
Still to do by hand: Developer options > "Revoke USB debugging authorizations", then switch Developer options off.

### Reconnecting later
Settings > Device Preferences > About > press OK on the build 7 times > Developer options > USB debugging (and Wireless debugging if shown) on,
then `adb connect <tv ip>:5555` and accept the prompt on the TV. After any launcher reinstall, re-enable the key helper (see README). Close it again the same way when finished.
