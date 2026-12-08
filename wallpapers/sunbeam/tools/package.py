#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Build the Sunbeam wallpaper package from a day and a night master image.

Usage: python3 -I wallpapers/sunbeam/tools/package.py <day.png> <night.png>

Writes wallpapers/sunbeam/Sunbeam/ (Plasma 6 image wallpaper: contents/images = day,
contents/images_dark = night, so Plasma swaps them with light/dark), plus
and preview.png next to it.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent.parent
PKG = HERE / "Sunbeam"
VERSION = "0.1.0"
SIZES = [(1920, 1080), (1920, 1200), (2560, 1440), (2560, 1600), (3840, 2160)]
# When the frame is narrower than the master (16:10), trim more from the plain wall on the
# right than from the desk on the left; when it is shorter, trim top and bottom evenly.
KEEP_LEFT = 0.25


def fit(img, w, h):
    sw, sh = img.size
    if sw / sh > w / h:                      # master is wider: crop width
        cw = round(sh * w / h)
        x = round((sw - cw) * KEEP_LEFT)
        img = img.crop((x, 0, x + cw, sh))
    else:                                    # master is taller: crop height
        ch = round(sw * h / w)
        y = (sh - ch) // 2
        img = img.crop((0, y, sw, y + ch))
    return img.resize((w, h), Image.LANCZOS)


def save_jpg(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "JPEG", quality=92, optimize=True, progressive=True, subsampling=0)


def main(day_src, night_src):
    day = Image.open(day_src).convert("RGB")
    night = Image.open(night_src).convert("RGB")
    if day.size != night.size:
        sys.exit(f"day {day.size} and night {night.size} must be the same size")
    if day.width < 3840:
        sys.exit(f"master is {day.size}; upscale it to at least 3840 px wide first")

    for d in ("images", "images_dark"):
        for f in (PKG / "contents" / d).glob("*"):
            f.unlink()
    for w, h in SIZES:
        save_jpg(fit(day, w, h), PKG / "contents/images" / f"{w}x{h}.jpg")
        save_jpg(fit(night, w, h), PKG / "contents/images_dark" / f"{w}x{h}.jpg")

    shot = Image.new("RGB", (800, 250))
    shot.paste(fit(day, 400, 250), (0, 0))
    shot.paste(fit(night, 400, 250), (400, 0))
    save_jpg(shot, PKG / "contents/screenshot.jpg")

    meta = {
        "KPlugin": {
            "Authors": [{"Name": "techonerd"}],
            "Description": "Casper's sunny window seat by day, a lamp-lit desk by night",
            "Id": "com.github.techonerd.sunbeam",
            "License": "GPL-3.0-or-later AND CC-BY-SA-4.0",
            "Copyright": "Copyright (C) 2026 techonerd, One Man Nine Lives",
            "Name": "Sunbeam",
            "Version": VERSION,
            "Website": "https://github.com/one-man-nine-lives/one-man-nine-lives",
        }
    }
    (PKG / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")

    pre = Image.new("RGB", (1920, 600))
    pre.paste(fit(day, 960, 600), (0, 0))
    pre.paste(fit(night, 960, 600), (960, 0))
    pre.save(HERE / "preview.png", optimize=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
