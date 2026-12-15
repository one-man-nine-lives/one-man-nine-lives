#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Make a KDE Store logo in the suite's style from a light and a dark picture of the same thing.

Usage: python3 -I tools/store_logo.py LIGHT DARK OUT_DIR [--size 1000]
LIGHT and DARK are still pictures or animated WebP/GIF (an animation keeps playing underneath).
Writes OUT_DIR/logo.png, split along the diagonal (light bottom-left, dark top-right), and
OUT_DIR/logo.webp, which starts split, sweeps to dark from the top right, holds, sweeps to light from
the bottom left, holds, and comes back to the split: the same moves and timing on every logo.
"""
import argparse
import pathlib

import numpy as np
from PIL import Image, ImageSequence

STEP = 40                          # ms per frame while sweeping
SWEEP_IN, SWEEP_ACROSS, SWEEP_OUT = 10, 20, 10
HOLD = 2300                        # ms on all-dark and on all-light


def load(path, size):
    """(frames, start times, total length in ms) of a still or animated picture."""
    im = Image.open(path)
    frames, starts, t = [], [], 0
    for f in ImageSequence.Iterator(im):
        f.load()                     # WebP fills in the frame's duration only once it is loaded
        frames.append(f.convert("RGB").resize((size, size), Image.LANCZOS))
        starts.append(t)
        t += f.info.get("duration", 0) or 100
    return frames, starts, (t if len(frames) > 1 else 0)


def at(src, t):
    frames, starts, total = src
    if not total:
        return frames[0]
    t %= total
    i = max(k for k, s in enumerate(starts) if s <= t)
    return frames[i]


def changes(src, t0, t1):
    """The times in [t0, t1) where an animated source shows a new frame."""
    frames, starts, total = src
    if not total:
        return []
    out, base = [], (t0 // total) * total
    while base < t1:
        out += [base + s for s in starts if t0 < base + s < t1]
        base += total
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("light"); ap.add_argument("dark"); ap.add_argument("out")
    ap.add_argument("--size", type=int, default=1000)
    a = ap.parse_args()
    n = a.size
    L, K = load(a.light, n), load(a.dark, n)
    y, x = np.mgrid[0:n, 0:n] + 0.5
    g = (y - x) / n                  # +1 bottom-left corner, -1 top-right corner

    def frame(off, t):
        """Light where g > -off, with a one-pixel soft edge."""
        m = np.clip((g + off) * n / 1.4 + 0.5, 0, 1)
        lt, dk = np.asarray(at(L, t), float), np.asarray(at(K, t), float)
        return Image.fromarray((dk + (lt - dk) * m[..., None]).round().astype("uint8"))

    ease = lambda u: u * u * (3 - 2 * u)
    edge = 1.02
    out, durs, t = [], [], 0

    def sweep(a_, b_, count):
        nonlocal t
        for k in range(count):
            out.append(frame(a_ + (b_ - a_) * ease(k / count), t)); durs.append(STEP); t += STEP

    def hold(off, length):
        nonlocal t
        cuts = [t] + changes(L if off > 0 else K, t, t + length) + [t + length]
        for s, e in zip(cuts, cuts[1:]):
            out.append(frame(off, s)); durs.append(e - s)
        t += length

    sweep(0, -edge, SWEEP_IN); hold(-edge, HOLD)
    sweep(-edge, edge, SWEEP_ACROSS); hold(edge, HOLD)
    sweep(edge, 0, SWEEP_OUT)
    o = pathlib.Path(a.out)
    out[0].save(o / "logo.webp", save_all=True, append_images=out[1:], duration=durs, loop=0, quality=86, method=6)
    frame(0, 0).save(o / "logo.png")
    print(f"{o}/logo.webp: {len(out)} frames, {sum(durs) / 1000:.1f} s; {o}/logo.png")


if __name__ == "__main__":
    main()
