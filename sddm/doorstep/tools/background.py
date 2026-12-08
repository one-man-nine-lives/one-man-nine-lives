#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Build Doorstep's backgrounds from the door scene masters (day and night, at least 3840 px wide).

Usage: python3 -I sddm/doorstep/tools/background.py <door-day.png> <door-night.png>
Writes doorstep/background-light.jpg (day) and doorstep/background-dark.jpg (night) at 3840x2160.
Main.qml places Casper on the doormat at MAT_X / FLOOR_Y of this 16:9 picture.
"""
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "doorstep"
SIZE = (3840, 2160)


def build(src, dest):
    img = Image.open(src).convert("RGB")
    if img.width < SIZE[0]:
        sys.exit(f"{src} is {img.size}; upscale it to at least {SIZE[0]} px wide first")
    img.resize(SIZE, Image.LANCZOS).save(OUT / dest, "JPEG", quality=90, optimize=True, progressive=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], "background-light.jpg")
    build(sys.argv[2], "background-dark.jpg")
