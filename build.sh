#!/bin/bash
# Build KDE Store / release archives for every finished component of the suite.
# Usage: ./build.sh            -> dist/<component>-<version>.<ext>
set -euo pipefail
cd "$(dirname "$0")"

version() { python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["KPlugin"]["Version"])' "$1"; }
SUITE_VERSION=0.1.0   # all components share this until the suite reaches 1.0.0
rm -rf dist && mkdir -p dist

# Only what users install goes in an archive: reviews, task notes, generators, tests, previews
# and build leftovers stay in the repo for development.
DEV=(--exclude='REVIEW*.md' --exclude='TODO*.md' --exclude=tools --exclude=preview --exclude='tst_*'
     --exclude=__pycache__ --exclude='*.pyc' --exclude=build --exclude='.*')
TAR=(tar --owner=0 --group=0 --sort=name "${DEV[@]}")
ZIP_DEV=(-x '*REVIEW*.md' '*/tools/*' '*/preview/*' '*tst_*' '*__pycache__*' '*.pyc' '.*')

# Morning Stretch - splash screen (KDE Store: "Plasma 6 Splashscreens", Uncompress=kpackage)
V=$(version splash/morning-stretch/metadata.json)
"${TAR[@]}" -C splash -czf "dist/morning-stretch-$V.tar.gz" morning-stretch

# Whiskers widget (KDE Store: "Plasma 6 Widgets") - .plasmoid is a zip with metadata.json at the top
V=$(version whiskers/widget/metadata.json)
(cd whiskers/widget && zip -qr -X "../../dist/whiskers-widget-$V.plasmoid" metadata.json contents "${ZIP_DEV[@]}")

# Name Tag widget (KDE Store: "Plasma 6 Widgets")
V_NAMETAG=$(version widgets/name-tag/metadata.json)
(cd widgets/name-tag && zip -qr -X "../../dist/name-tag-$V_NAMETAG.plasmoid" metadata.json contents "${ZIP_DEV[@]}")

# Lap Time widget (KDE Store: "Plasma 6 Widgets")
V_LAPTIME=$(version widgets/lap-time/metadata.json)
(cd widgets/lap-time && zip -qr -X "../../dist/lap-time-$V_LAPTIME.plasmoid" metadata.json contents "${ZIP_DEV[@]}")

# Window Perch window decoration: a compiled KDecoration plugin, shipped as source to build with CMake
# (KDE Store: "Plasma 6 Window Decorations")
"${TAR[@]}" -C window-decoration -czf "dist/window-perch-$SUITE_VERSION-source.tar.gz" window-perch

# Night Shift plasma style (KDE Store: "Plasma 6 Desktop Themes")
V_NIGHTSHIFT=$(version plasma-style/night-shift/night-shift/metadata.json)
"${TAR[@]}" -C plasma-style/night-shift -czf "dist/plasma-style-night-shift-$V_NIGHTSHIFT.tar.gz" night-shift

# Night Shift Konsole color schemes & profile
"${TAR[@]}" -C plasma-style/night-shift -czf "dist/konsole-night-shift-$SUITE_VERSION.tar.gz" konsole

# Doorstep SDDM theme
"${TAR[@]}" -C sddm/doorstep -czf "dist/sddm-doorstep-$SUITE_VERSION.tar.gz" doorstep

# Whiskers full tool (CLI + timer + widget) - GitHub release asset
"${TAR[@]}" --exclude='*.plasmoid' -czf "dist/whiskers-$V.tar.gz" whiskers

# Thumbs & Paws icons (KDE Store: "Full Icon Themes")
"${TAR[@]}" -C icons -czf "dist/thumbs-and-paws-$SUITE_VERSION.tar.gz" thumbs-and-paws

# Tabby & Tweed colour schemes (KDE Store: "Plasma 6 Color Schemes")
"${TAR[@]}" -C color-scheme -czf "dist/tabby-and-tweed-$SUITE_VERSION.tar.gz" tabby-and-tweed

# One Man Nine Lives global themes (KDE Store: "Plasma 6 Global Themes"), one archive per variant
for v in light dark; do
  "${TAR[@]}" -C look-and-feel/one-man-nine-lives -czf "dist/one-man-nine-lives-$v-$SUITE_VERSION.tar.gz" "$v"
done

# Catnap lock-screen wallpaper (KDE Store: "Plasma 6 Wallpapers")
V_CATNAP=$(version look-and-feel/one-man-nine-lives/catnap/metadata.json)
"${TAR[@]}" -C look-and-feel/one-man-nine-lives -czf "dist/catnap-$V_CATNAP.tar.gz" catnap

# Laser Pointer cursors (KDE Store: "Cursors"), one archive per variant
for t in laser-pointer laser-pointer-dark; do
  "${TAR[@]}" -C cursors/laser-pointer -czf "dist/$t-$SUITE_VERSION.tar.gz" "$t"
done

# Sunbeam wallpapers (KDE Store: "Wallpapers 16:9" / "Wallpapers 16:10")
"${TAR[@]}" -C wallpapers/sunbeam -czf "dist/sunbeam-$SUITE_VERSION.tar.gz" Sunbeam

ls -l dist
