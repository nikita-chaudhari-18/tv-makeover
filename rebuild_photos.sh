#!/usr/bin/env bash
# Rebuild + push the rotating family-photo wallpapers. usage: TV_HOST=<tv ip> ./rebuild_photos.sh <photo dir>
set -euo pipefail
cd "$(dirname "$0")"
SRC="${1:?usage: TV_HOST=<tv ip> ./rebuild_photos.sh <photo dir>}"; TMP="$(mktemp -d)"
i=0; for f in "$SRC"/*; do
  case "${f##*.}" in heic|HEIC|jpg|JPG|jpeg|JPEG|png|PNG|webp)
    i=$((i+1)); sips -s format jpeg -s formatOptions 90 -Z 2400 "$f" --out "$TMP/$(printf %02d $i).jpg" >/dev/null 2>&1;; esac
done
echo "$i photos converted"
swiftc -O detect_faces.swift -o "$TMP/faces" && (cd "$TMP" && ./faces [0-9][0-9].jpg > faces.json)
python3 make_home_theme.py "$TMP" "$TMP/faces.json"
python3 make_screensaver_photos.py "$TMP" "$TMP/faces.json"
cd cleanyourtv && export TV_HOST="${TV_HOST:?set TV_HOST=<tv ip>}"
tools/theme.sh work/theme-home
SECONDS_PER_PICTURE=20 IDLE_MINUTES=5 addons/photo-screensaver/sync.sh
rm -rf "$TMP"
