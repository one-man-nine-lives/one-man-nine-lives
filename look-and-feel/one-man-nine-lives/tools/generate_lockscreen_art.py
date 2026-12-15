#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Generate Catnap: the lock-screen wallpaper of One Man Nine Lives.

Plasma 6 always uses the Breeze lock screen of the desktop shell, so Catnap is
a wallpaper package for it (com.github.techonerd.catnap), not a QML lock
screen. The scene is Doorstep's door, by day or at night with the colour scheme;
Casper asleep on the doormat is the same white cat in both.

  - background.jpg, background-day.jpg: Doorstep's dark and light doors, scaled to 2560 x 1440
  - asleep-*.svg, z.svg: the dark asleep parts from sddm/doorstep/tools/casper_parts.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
sys.path.append(str(ROOT / "sddm" / "doorstep" / "tools"))
import casper_parts  # noqa: E402

W, H = 2560, 1600
PKG = ROOT / "look-and-feel" / "one-man-nine-lives" / "catnap"
DOOR = ROOT / "sddm" / "doorstep" / "doorstep"

METADATA = {
    "KPackageStructure": "Plasma/Wallpaper",
    "KPlugin": {
        "Authors": [{"Name": "techonerd"}],
        "Description": "Casper asleep on the doormat; lock-screen wallpaper of One Man Nine Lives",
        "Id": "com.github.techonerd.catnap",
        "License": "GPL-3.0-or-later AND CC-BY-SA-4.0",
        "Copyright": "Copyright (C) 2026 techonerd, One Man Nine Lives",
        "Name": "Catnap",
        "Version": "0.1.0",
        "Website": "https://github.com/one-man-nine-lives/one-man-nine-lives",
    },
    "X-Plasma-API-Minimum-Version": "6.0",
}


HARNESS = Path("/tmp/wk/bin/render_harness")


def qt_render(out: Path, clock_ms: int) -> None:
    """Render the wallpaper QML itself at one moment, via tools/render_harness."""
    src = ROOT / "tools" / "render_harness.cpp"
    if not HARNESS.exists() or src.stat().st_mtime > HARNESS.stat().st_mtime:
        HARNESS.parent.mkdir(parents=True, exist_ok=True)
        flags = subprocess.run(["pkg-config", "--cflags", "--libs", "Qt6Quick", "Qt6Qml"],
                               check=True, capture_output=True, text=True).stdout.split()
        subprocess.run(["g++", "-O2", str(src), *flags, "-o", str(HARNESS)], check=True)
    qml = out.with_suffix(".qml")
    qml.write_text(f'''import QtQuick
Item {{
    width: {W}; height: {H}
    Loader {{
        id: loader
        anchors.fill: parent
        source: "{(PKG / 'contents' / 'ui' / 'main.qml').as_uri()}"
        onLoaded: {{ item.night = true; item.clockMs = {clock_ms} }}
    }}
    // Hold that moment: the wallpaper's own Timer keeps running while the harness waits
    Connections {{
        target: loader.item
        function onClockMsChanged() {{ loader.item.clockMs = {clock_ms} }}
    }}
}}
''', encoding="utf-8")
    env = dict(__import__("os").environ, QT_QPA_PLATFORM="offscreen", QML_DISABLE_DISK_CACHE="1")
    subprocess.run([str(HARNESS), str(qml), str(out)], check=True, env=env)


def main() -> None:
    images = PKG / "contents" / "images"
    images.mkdir(parents=True, exist_ok=True)
    for old in [*images.glob("*.png"), *images.glob("*.svg"), PKG / "contents" / "ui" / "parts.js"]:
        old.unlink(missing_ok=True)

    (PKG / "metadata.json").write_text(json.dumps(METADATA, indent=4) + "\n", encoding="utf-8")
    for source, name in (("background-dark.jpg", "background.jpg"), ("background-light.jpg", "background-day.jpg")):
        Image.open(DOOR / source).convert("RGB").resize((2560, 1440), Image.LANCZOS).save(
            images / name, quality=88, optimize=True, progressive=True)
    for name, text in casper_parts.asleep_parts(dark=True).items():
        (images / f"{name}.svg").write_text(text, encoding="utf-8")
    (images / "z-day.svg").write_text(casper_parts.asleep_parts(dark=False)["z"], encoding="utf-8")

    # screenshot.png: the wallpaper itself, with the first two z's in the air
    with tempfile.TemporaryDirectory() as tmp:
        full = Path(tmp) / "full.png"
        qt_render(full, 2000)
        Image.open(full).convert("RGB").resize((400, 250), Image.LANCZOS).save(
            PKG / "contents" / "screenshot.png", optimize=True)

    print(f"wrote {PKG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
