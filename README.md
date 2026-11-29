# Android TV makeover with CleanYourTV (Xiaomi MiTV-AXFR2, Android TV 11)

Lists, theme settings and helper scripts from cleaning up a Xiaomi MiTV-AXFR2: ads and telemetry out, a clean launcher in,
the remote's app buttons working again, and a photo screensaver. It was done with
[CleanYourTV](https://github.com/Gathin23/cleanyourtv) (tested at commit `3de030d`), from a Mac, over Wi-Fi.

<p align="center"><img src="docs/home.png" width="720" alt="The launcher's home screen: clock, a seven-app dock and an app grid on a dark purple background"></p>
<p align="center"><sub>Home screen with the purple/amber theme (an early build, before Spotify and the 7th dock slot were added).</sub></p>

> **Read this first.** The package lists here are for **one TV model and firmware** (Xiaomi MiTV-AXFR2, Android TV 11).
> Do not apply them to a different TV. Everything is reversible (see [Undo](#undo)), but you do this at your own risk.
> This is not affiliated with or endorsed by Xiaomi, Google, Netflix, Spotify or CleanYourTV.

## Result

| | Before | After |
|---|---|---|
| Free storage | 88 MB (98% full) | about 620 MB |
| Home screen | Stock launcher with sponsored rows (PatchWall) | CleanYourTV's launcher, custom theme, 7-app dock |
| Background junk | Xiaomi telemetry and content services running | 21 system packages disabled (none uninstalled) |
| Remote's YouTube / Netflix / Prime buttons | Worked | Worked again after the stock launcher was disabled (remapped by scancode) |
| Screensaver | Google's, with a clock and weather pinned in a corner | Your own photos, full screen, centred |
| Extras | | Sleep Timer, ad-blocking Private DNS, standby timers (set; not observed), animations at half length |

The full step-by-step, including what went wrong and how it was fixed, is in [`docs/WHAT-I-DID.md`](docs/WHAT-I-DID.md).

## What is in this repo

| Path | What |
|---|---|
| [`docs/WHAT-I-DID.md`](docs/WHAT-I-DID.md) | The build log |
| `lists/` | Debloat batches `batch1.txt` to `batch5.txt`, `all-disabled.txt` (the undo list) and `reapply.txt` |
| `theme/home-config.json` | Launcher theme settings: dock, columns, remote-key mapping, wallpaper rotation |
| `make_home_theme.py`, `make_screensaver_photos.py`, `detect_faces.swift`, `rebuild_photos.sh` | Build faint, face-aware wallpapers and a full-screen screensaver from **your own photos** (none are included) |

CleanYourTV itself is not included: get it from upstream (below).

## Quick start (macOS; Linux is similar)

You need `adb`, JDK 17 to 22, the Android SDK (platform 34, build-tools 34) and Python 3.

1. **On the TV:** Settings > Device Preferences > About > press OK on *Build* seven times > Developer options > turn on USB debugging (and Wireless debugging if shown).
   Keep the TV on and on the same Wi-Fi as your computer. Accept the "Allow USB debugging?" prompt when you connect.
2. **Get CleanYourTV** next to these files and set up its tools:
   ```bash
   git clone https://github.com/Gathin23/cleanyourtv && git -C cleanyourtv checkout 3de030d
   python3 -m venv cleanyourtv/tools/venv && cleanyourtv/tools/venv/bin/pip install -r cleanyourtv/tools/requirements.txt
   mkdir -p cleanyourtv/work && cp lists/*.txt theme/home-config.json cleanyourtv/work/
   ```
3. **Check it is the right TV, and back up.** `adb shell getprop ro.product.model` must say `MiTV-AXFR2`. Save `pm list packages -f`, `getprop` and `settings list` output somewhere safe first.
4. **Disable in small batches** and look at the TV after each one:
   ```bash
   export TV_HOST=<tv ip>
   cleanyourtv/tools/disable.sh cleanyourtv/work/batch1.txt     # then batch2 ... batch4
   ```
   CleanYourTV's scripts refuse to disable Android's core packages and keep a restore record. `batch5.txt` (the setup wizard) is only needed once the launcher takes over Home.
5. **Install the launcher** (it refuses to disable the stock one until the new one is Home, and rolls back if something else claims Home):
   ```bash
   JAVA_HOME=<jdk 17-22> TV_HOST=<tv ip> cleanyourtv/launcher/build-and-install.sh
   ```
   If the first run stops because the setup wizard claims Home, apply `batch5.txt` and run it again.
6. **Push the theme:** put `home-config.json` in a folder named like your theme as `config.json`, then `cleanyourtv/tools/theme.sh <folder>`.

## Remote buttons

Disabling the stock launcher kills the remote's app buttons, because it was the one answering them. This remote is a Bluetooth "Xiaomi RC".
The buttons were identified with `adb shell getevent -lt` and mapped by Linux scancode: **YouTube 425, Netflix 416, Prime Video 207**
(the PatchWall button, 216, has no Android mapping). The mapping is `app_keys` in `theme/home-config.json`, answered by the launcher's `InputKeyService`
accessibility helper. **Android switches that helper off whenever the launcher APK is reinstalled**; re-enable it with:

```bash
SKIP_BUILD=1 INPUT_KEY_SERVICE=1 TV_HOST=<tv ip> cleanyourtv/launcher/build-and-install.sh
TV_HOST=<tv ip> cleanyourtv/tools/theme.sh <your theme folder>
```

On some TVs a bound key helper stops held buttons (volume) from repeating. If that happens, reinstall without `INPUT_KEY_SERVICE=1`.

## Photos: wallpapers and screensaver (bring your own)

Google's screensaver pins a clock in a corner, so it is replaced by CleanYourTV's **Photo screensaver** add-on: pictures full screen and centred, with a slow zoom and a crossfade.
The scripts here prepare your photos:

- `make_home_theme.py` makes faint home-screen wallpapers. It fades each photo in at the lower right over the purple/amber background.
- `make_screensaver_photos.py` crops each photo to a 16:9 frame centred on the faces, so vertical phone photos keep everyone in view.
- `detect_faces.swift` finds the faces with macOS's Vision framework (macOS only); `rebuild_photos.sh` runs everything and pushes it to the TV.

Install the add-on once, then build and push your photos:

```bash
JAVA_HOME=<jdk 17-22> TV_HOST=<tv ip> cleanyourtv/addons/photo-screensaver/build-and-install.sh
TV_HOST=<tv ip> ./rebuild_photos.sh /path/to/your/photos
```

Photos stay on your machine and on the TV. The generated files go to `cleanyourtv/work/` and the add-on's git-ignored `pictures/` folder, never into this repo.

## Power, DNS and speed

- **Standby:** the screensaver starts after 5 minutes idle (`screen_off_timeout 300000`) and `settings put secure sleep_timeout 600000` asks for standby at 10 minutes idle.
  The values are set and read back by Android's power manager, but I have not watched the TV actually go to standby, so treat that part as unverified.
  Turn off "Stay awake" in Developer options, otherwise the TV never sleeps.
- **Private DNS** `dns.adguard-dns.com` blocks many ad and tracker domains (not YouTube's own ads).
  Skip it if your router already filters DNS. Undo: `settings put global private_dns_mode opportunistic`.
- **Animations** at half length: `window_animation_scale`, `transition_animation_scale` and `animator_duration_scale` set to `0.5`.
- **Sleep Timer** add-on from CleanYourTV: 15 to 120 minute timer with a one-minute warning (accessibility lock-screen action, overlay, exact alarms, wake lock; no network).
- Weak Wi-Fi was the main slowdown left after all this: use wired Ethernet if the TV has a port.

## Undo

```bash
export TV_HOST=<tv ip>
cleanyourtv/tools/restore.sh cleanyourtv/work/all-disabled.txt     # re-enables every disabled package, including the stock launcher
cleanyourtv/tools/theme.sh --reset                                  # drop the theme
cleanyourtv/addons/photo-screensaver/sync.sh --off                  # bring back Google's screensaver
```

Four user-installed streaming apps I never used were **uninstalled**, not just disabled; reinstall them from Google Play if you want them.

## Troubleshooting

- **A disabled app came back.** An app update (Google Play or Xiaomi) can re-enable a disabled system package; PatchWall did once.
  Re-apply with `cleanyourtv/tools/disable.sh cleanyourtv/work/reapply.txt` (packages already off are left alone). Turning off Play Store auto-update stops it.
- **Remote buttons dead after a launcher reinstall.** The key helper was switched off; see [Remote buttons](#remote-buttons).
- **Install stops at the setup wizard.** That is the launcher's safety check, not a failure; see step 5.

## Credits and license

Almost everything that does the work is [CleanYourTV](https://github.com/Gathin23/cleanyourtv) by Gathin and its contributors
(the Sleep Timer add-on is by [@luyzfernando08](https://github.com/luyzfernando08)). My own scripts and notes are under the [MIT License](LICENSE);
the package lists and theme settings derive from CleanYourTV and keep its MIT licence, see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
Product and brand names belong to their owners and are used only to name apps.
