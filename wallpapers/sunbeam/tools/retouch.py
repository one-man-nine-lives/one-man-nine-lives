#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Hand fixes for the finished Sunbeam pictures: whiskers, laptop logo, desk specks, skirting board, night window.

Usage: python3 -I wallpapers/sunbeam/tools/retouch.py <folder>

<folder> holds images/ and images_dark/ as package.py wrote them. The fixed pictures go to
Sunbeam/contents/. Run it once, straight after package.py: it expects the unfixed pictures.
Only the fixed areas change. Positions are pixels of the 3840 x 2160 picture.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_parts import HERE, VIEW, W, H, WINDOW, clean_window, crop, curve, fill, image, mix, panes, polygon, smooth  # noqa: E402

SIZES = [(1920, 1080), (1920, 1200), (2560, 1440), (2560, 1600), (3840, 2160)]


def clean_whiskers(a):
    """Repaint the whiskers on his left cheek: three fine ones, and a plain cushion and cheek behind them."""
    box = (2300, 1260, 2460, 1380)
    P = lambda pts: [(2310 + x / 7, 1270 + y / 7) for x, y in pts]           # read off a 7x view
    src = crop(a, box)
    hole = polygon(P([(318, 300), (362, 262), (400, 262), (556, 296), (592, 330), (650, 384), (648, 418), (566, 474),
                      (470, 508), (398, 506), (330, 456)]), box)
    near = lambda pts: fill(src, polygon(P(pts), box) < 0.99)
    cushion = near([(200, 240), (330, 240), (305, 300), (300, 440), (200, 500)])
    side = near([(390, 120), (500, 120), (525, 250), (400, 250)])
    cheek = near([(545, 100), (780, 100), (740, 225), (590, 235)])
    edge = P([(378, 240), (390, 310), (408, 370), (436, 420), (474, 462), (520, 490)])
    face = P([(538, 240), (549, 310), (562, 356), (586, 402), (618, 440), (660, 466)])
    far = P([(800, 520), (800, 200)])
    new = mix(mix(cushion, side, polygon(edge + far, box)), cheek, polygon(face + far, box))
    out = mix(src, new, hole)
    for base, bend, tip in (((578, 352), (490, 326), (398, 322)), ((586, 388), (490, 382), (380, 396)), ((604, 424), (510, 440), (408, 478))):
        (x0, y0), (x1, y1), (x2, y2) = P([base, bend, tip])
        t = np.linspace(0, 1, 30)
        cx, cy = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2
        half = 0.5 + 1.1 * np.sin(np.pi * np.clip(t * 0.86 + 0.10, 0, 1)) ** 0.8
        line = list(zip(cx, cy - half)) + list(zip(cx, cy + half))[::-1]
        out = mix(out, np.full_like(out, 20.0), polygon(line, box, soft=0.5))
    b = a.copy()
    crop(b, box)[:] = out
    return b


def laptop_logo(a):
    """A cat's head on the laptop lid, sized like a maker's logo and lying on the lid with its ears
    towards the chair, so it is upright for others when the lid is open."""
    box = (480, 1440, 590, 1545)
    src = crop(a, box)
    ink = np.median(src[1488 - 1440:1498 - 1440, 528 - 480:546 - 480].reshape(-1, 3), 0)
    ys, xs = np.mgrid[box[1]:box[3], box[0]:box[2]]
    lid = fill(src, (np.abs(xs - 537) < 36) & (np.abs(ys - 1490) < 27))
    # x across, y down, 2 wide: pointed ears either side of a flat crown, round cheeks and chin
    right = [(0.30, -0.62), (0.82, -1.22)] + curve((0.90, -1.16), (0.98, -0.75), (1.0, -0.50), (1.0, -0.12)) \
        + curve((1.0, -0.12), (1.0, 0.50), (0.52, 0.80), (0.0, 0.80))
    head = right + [(-x, y) for x, y in right[::-1]]
    along, across = np.array([357, -163]) / 312, np.array([48, 146]) / 221      # the lid per millimetre, less slanted so it reads
    pts = [tuple(np.array([528.0, 1489.0]) + along * x * 24 - across * y * 27) for x, y in head]
    b = a.copy()
    crop(b, box)[:] = mix(lid, np.broadcast_to(ink, lid.shape), polygon(pts, box, soft=0.6))
    return b


def clean_desk(a, day):
    """Take the small dark specks off the desk. Found in the day picture, so both lose the same ones."""
    box = (0, 1180, 1220, 1890)
    top = polygon([(-40, 1603), (869, 1196), (1200, 1358), (1200, 1382), (97, 1875), (-40, 1822)], box) > 0.99
    laptop = polygon([(258, 1525), (618, 1361), (800, 1458), (800, 1478), (437, 1638), (258, 1548)], box) > 0.01
    mug = np.zeros_like(top)
    mug[1218 - box[1]:1366 - box[1], 900:1050] = True
    top = ndi.binary_erosion(top, iterations=7, border_value=1) & ~ndi.binary_dilation(laptop | mug, iterations=5)
    light = ndi.gaussian_filter(crop(day, box).mean(-1), 0.7)
    disc = np.hypot(*np.mgrid[-11:12, -11:12]) <= 11.5
    specks = (ndi.grey_closing(light, footprint=disc) - light > 3.5) & top
    cover = ndi.gaussian_filter(ndi.binary_dilation(specks, iterations=4).astype(np.float32), 1.2) * top
    view = crop(a, box)
    plain = np.stack([ndi.gaussian_filter(ndi.median_filter(view[..., c], 33), 1.5) for c in range(3)], -1)
    b = a.copy()
    crop(b, box)[:] = mix(view, plain, np.clip(cover * 1.3, 0, 1))
    return b


def skirting(a, day):
    """Carry the skirting board on behind the desk, along the foot of the left wall."""
    x1 = 1400
    ys, xs = np.mgrid[1380:H, 0:x1 + 60].astype(np.float32)
    src, light = a[1380:H, :x1 + 60], day[1380:H, :x1 + 60]
    v = ys - (1410 + (1385 - xs) * 0.4657)                 # 0 at the top edge of the board, 60 at the floor
    board = (xs > 1394) & (xs < 1450)
    steps = np.arange(1.5, 59, 1.0)
    profile = np.stack([np.median(src[board & (np.abs(v - k) < 0.8)], 0) for k in steps])
    paint = np.stack([np.interp(v, steps, profile[:, c]) for c in range(3)], -1)
    cover = np.clip(v + 0.5, 0, 1) * np.clip(60.5 - v, 0, 1) * (1 - smooth(xs, 1388, x1))
    floor = smooth(light[..., 0] - light[..., 2], 30, 42)        # not the desk legs or the chair
    floor = np.where(v < 4, np.maximum(floor, smooth(light[..., 0] - light[..., 2], 18, 30)), floor)
    b = a.copy()
    b[1380:H, :x1 + 60] = mix(src, paint, cover * floor)
    return b


def night_window(night, day):
    """live_parts.clean_window with the stars put back."""
    x0, y0, x1, y1 = WINDOW
    view = crop(night, WINDOW)
    inner = ndi.binary_erosion(panes(WINDOW) > 0.99, iterations=5)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    good = np.array([row.sum() > 20 for row in inner])
    rows = np.array([np.median(view[y][inner[y]], 0) if good[y] else [0] * 3 for y in range(y1 - y0)])
    fit = [np.polyfit(np.flatnonzero(good), rows[good, c], 2) for c in range(3)]
    sky = lambda y: np.stack([np.polyval(f, y) for f in fit], -1)
    out = clean_window(night, day, sky(np.arange(VIEW[1], VIEW[3]) - y0))
    moon = ndi.binary_dilation((view[..., 0] - view[..., 2] > 12) & (np.hypot(xx - 2857, yy - 714) < 100), iterations=12)
    lab, n = ndi.label((view.max(-1) - sky(np.arange(y1 - y0)).max(-1)[:, None] > 22) & inner & ~moon)
    dots = Image.new("L", ((x1 - x0) * 4, (y1 - y0) * 4), 0)
    d = ImageDraw.Draw(dots)
    for i in range(1, n + 1):
        size = np.sqrt((lab == i).sum())
        if size < 14:
            cy, cx = ndi.center_of_mass(lab == i)
            r = np.clip(size, 3, 9) * 0.57
            d.ellipse([(cx + 0.5 - r) * 4, (cy + 0.5 - r) * 4, (cx + 0.5 + r) * 4, (cy + 0.5 + r) * 4], fill=255)
    cover = np.asarray(dots.resize((x1 - x0, y1 - y0), Image.BOX)).astype(np.float32) / 255
    crop(out, WINDOW)[:] = mix(crop(out, WINDOW), np.full((y1 - y0, x1 - x0, 3), (225, 228, 240), np.float32), cover)
    return out


def place(w, h):
    """(scale, x, y) from the 3840 x 2160 picture to another size of package.py (master 5376 x 3072)."""
    if w * 9 == h * 16:
        return w / W, 0.0, 0.0
    s = h / 3072
    return s * 5376 / W, -round((5376 - 3072 * w / h) * 0.25) * s, 24 * s


def main(folder):
    folder = Path(folder)
    load = lambda d, w, h: np.asarray(Image.open(folder / d / f"{w}x{h}.jpg").convert("RGB")).astype(np.float32)
    day, night = load("images", W, H), load("images_dark", W, H)
    fixed = {"images": skirting(clean_desk(laptop_logo(clean_whiskers(day)), day), day),
             "images_dark": skirting(clean_desk(laptop_logo(clean_whiskers(night_window(night, day))), day), day)}
    for d, before in (("images", day), ("images_dark", night)):
        after = fixed[d]
        changed = ndi.binary_dilation(np.abs(after - before).max(-1) > 1, iterations=4).astype(np.float32) * 255
        for w, h in SIZES:
            s, x, y = place(w, h)
            box = (-x / s, -y / s, (w - x) / s, (h - y) / s)
            if (w, h) == (W, H):
                new, m = after, changed[..., None] / 255
            else:
                pad = 48                                  # the taller sizes show a little more than 3840 x 2160
                P = lambda im, mode: Image.fromarray(np.pad(im, ((pad, pad), (pad, pad)) + ((0, 0),) * (im.ndim - 2), mode).astype(np.uint8))
                b = tuple(v + pad for v in box)
                new = np.asarray(P(np.clip(np.rint(after), 0, 255), "edge").resize((w, h), Image.LANCZOS, box=b)).astype(np.float32)
                m = np.asarray(P(changed, "edge").resize((w, h), Image.BILINEAR, box=b)).astype(np.float32)[..., None] / 255
            old = load(d, w, h)
            still = m[..., 0] == 0
            print(d, f"{w}x{h}", "changed", f"{100 * (~still).mean():.1f} %")
            image(old * (1 - m) + new * m).save(HERE / "Sunbeam/contents" / d / f"{w}x{h}.jpg", "JPEG", quality=94,
                                                optimize=True, progressive=True, subsampling=0)
    shot = Image.new("RGB", (800, 250))
    for i, d in enumerate(("images", "images_dark")):
        shot.paste(Image.open(HERE / "Sunbeam/contents" / d / "2560x1600.jpg").resize((400, 250), Image.LANCZOS), (i * 400, 0))
    shot.save(HERE / "Sunbeam/contents/screenshot.jpg", "JPEG", quality=92, optimize=True, progressive=True, subsampling=0)


if __name__ == "__main__":
    main(sys.argv[1])
