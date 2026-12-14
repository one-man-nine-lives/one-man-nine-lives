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

# Every package carries NOTICE (credit) and its licences: LICENSE (GPL-3.0-or-later, code) and,
# when it holds artwork, LICENSE-ART (CC BY-SA 4.0).
ROOT=$PWD
CODE=(LICENSE NOTICE)
ART=(LICENSE LICENSE-ART NOTICE)
# pack <parent dir> <folder> <archive> <legal files...>: the legal files land inside <folder>
pack() {
  local parent=$1 folder=$2 out=$3; shift 3
  "${TAR[@]}" --transform="s,^\(LICENSE\|LICENSE-ART\|NOTICE\)\$,$folder/&," -czf "$out" \
    -C "$parent" "$folder" -C "$ROOT" "$@"
}
# plasmoid <dir> <archive>: .plasmoid zip with metadata.json and the legal files at the top
plasmoid() {
  (cd "$1" && zip -qr -X "$ROOT/$2" metadata.json contents "${ZIP_DEV[@]}")
  zip -qj -X "$2" "${ART[@]}"
}

# Morning Stretch - splash screen (KDE Store: "Plasma 6 Splashscreens", Uncompress=kpackage)
V=$(version splash/morning-stretch/metadata.json)
pack splash morning-stretch "dist/morning-stretch-$V.tar.gz" "${ART[@]}"

# Whiskers widget (KDE Store: "Plasma 6 Widgets") - .plasmoid is a zip with metadata.json at the top
V=$(version whiskers/widget/metadata.json)
plasmoid whiskers/widget "dist/whiskers-widget-$V.plasmoid"

# Name Tag widget (KDE Store: "Plasma 6 Widgets")
V_NAMETAG=$(version widgets/name-tag/metadata.json)
plasmoid widgets/name-tag "dist/name-tag-$V_NAMETAG.plasmoid"

# Lap Time widget (KDE Store: "Plasma 6 Widgets")
V_LAPTIME=$(version widgets/lap-time/metadata.json)
plasmoid widgets/lap-time "dist/lap-time-$V_LAPTIME.plasmoid"

# Window Perch window decoration: a compiled KDecoration plugin, shipped as source to build with CMake
# (KDE Store: "Plasma 6 Window Decorations")
pack window-decoration window-perch "dist/window-perch-$SUITE_VERSION-source.tar.gz" NOTICE   # has its own LICENSE + LICENSES/

# Window Perch, Aurorae edition: SVG themes Get New can install (KDE Store: "Plasma 6 Window
# Decorations", Uncompress=archive into aurorae/themes), one archive per variant
for v in light dark; do
  pack window-decoration/window-perch-aurorae "window-perch-$v" "dist/window-perch-$v-aurorae-$SUITE_VERSION.tar.gz" "${ART[@]}"
done

# Night Shift plasma style (KDE Store: "Plasma 6 Desktop Themes")
V_NIGHTSHIFT=$(version plasma-style/night-shift/night-shift/metadata.json)
pack plasma-style/night-shift night-shift "dist/plasma-style-night-shift-$V_NIGHTSHIFT.tar.gz" "${CODE[@]}"

# Night Shift Konsole color schemes & profile
pack plasma-style/night-shift konsole "dist/konsole-night-shift-$SUITE_VERSION.tar.gz" "${CODE[@]}"

# Doorstep SDDM theme
pack sddm/doorstep doorstep "dist/sddm-doorstep-$SUITE_VERSION.tar.gz" "${ART[@]}"

# Whiskers full tool (CLI + timer + widget) - GitHub release asset
pack . whiskers "dist/whiskers-$V.tar.gz" "${ART[@]}"

# Thumbs & Paws icons (KDE Store: "Full Icon Themes")
for t in thumbs-and-paws thumbs-and-paws-dark; do
  pack icons/thumbs-and-paws "$t" "dist/$t-$SUITE_VERSION.tar.gz" "${ART[@]}"
done

# Tabby & Tweed colour schemes (KDE Store: "Plasma 6 Color Schemes")
pack color-scheme tabby-and-tweed "dist/tabby-and-tweed-$SUITE_VERSION.tar.gz" "${CODE[@]}"

# One Man Nine Lives global themes (KDE Store: "Plasma 6 Global Themes"), one archive per variant
for v in light dark; do
  pack look-and-feel/one-man-nine-lives "$v" "dist/one-man-nine-lives-$v-$SUITE_VERSION.tar.gz" "${ART[@]}"
done

# Catnap lock-screen wallpaper (KDE Store: "Plasma 6 Wallpapers")
V_CATNAP=$(version look-and-feel/one-man-nine-lives/catnap/metadata.json)
pack look-and-feel/one-man-nine-lives catnap "dist/catnap-$V_CATNAP.tar.gz" "${ART[@]}"

# Laser Pointer cursors (KDE Store: "Cursors"), both variants in one archive: the global themes
# install the first file of the listing and need both
"${TAR[@]}" --transform='s,^\(LICENSE\|LICENSE-ART\|NOTICE\)$,laser-pointer/&,' -czf "dist/laser-pointer-$SUITE_VERSION.tar.gz" \
  -C cursors/laser-pointer laser-pointer laser-pointer-dark -C "$ROOT" "${ART[@]}"

# Sunbeam wallpapers (KDE Store: "Wallpapers 16:9" / "Wallpapers 16:10")
pack wallpapers/sunbeam Sunbeam "dist/sunbeam-$SUITE_VERSION.tar.gz" "${ART[@]}"
# Sunbeam Live, the animated one (KDE Store: "Plasma 6 Wallpaper Plugins")
"${TAR[@]}" --transform='s,^live,sunbeam-live,;s,^\(LICENSE\|LICENSE-ART\|NOTICE\)$,sunbeam-live/&,' -czf "dist/sunbeam-live-$SUITE_VERSION.tar.gz" \
  -C wallpapers/sunbeam live -C "$ROOT" "${ART[@]}"

# The whole suite in one download (GitHub release asset): the installable tree with install.sh and
# uninstall.sh, so `./install.sh` sets everything up. Development files stay out (see DEV).
BUNDLE=one-man-nine-lives-$SUITE_VERSION
"${TAR[@]}" --exclude='test-*.sh' --exclude='*.plasmoid' --transform="s,^,$BUNDLE/," -czf "dist/$BUNDLE.tar.gz" \
  README.md LICENSE LICENSE-ART NOTICE install.sh uninstall.sh \
  color-scheme cursors icons look-and-feel plasma-style sddm splash wallpapers whiskers \
  widgets/lap-time widgets/name-tag window-decoration
# same file under a fixed name, so .../releases/latest/download/one-man-nine-lives.tar.gz always works
cp "dist/$BUNDLE.tar.gz" dist/one-man-nine-lives.tar.gz

ls -l dist
