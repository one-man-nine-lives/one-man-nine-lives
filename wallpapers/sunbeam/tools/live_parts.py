#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Cut the moving parts of Sunbeam Live out of the finished Sunbeam pictures.

Usage: python3 -I wallpapers/sunbeam/tools/live_parts.py

Reads  Sunbeam/contents/{images,images_dark}/3840x2160.jpg (never changes them).
Writes live/contents/images/{day,night}/:
  room.jpg    the picture without its steam, clouds, stars or tail tip
  window.png  the window frame and wall, see-through where the glass is (clouds pass behind it)
  breath.png  4 x 4 frames: Casper's back, breathed out to breathed in
  tail.png    4 x 8 frames: the tip of his tail, from lowered to lifted
and the shared cloud-a.png, cloud-b.png, steam.png (8 x 8 frames, one loop) and stars.js.
Every position is in pixels of the 3840 x 2160 picture.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "live" / "contents" / "images"
W, H = 3840, 2160

WINDOW = (2320, 280, 3040, 1170)     # x0, y0, x1, y1
STEAM = (884, 1010, 1044, 1250)
BREATH = (2330, 1120, 2810, 1392)
TAIL = (2476, 1316, 2676, 1436)
# The tail tip, with a clean round end, up to where it joins the rest of the tail
TAIL_OUTLINE = [(2690, 1370.5), (2660, 1377.5), (2633, 1381.2), (2616, 1381.7), (2604, 1381.4), (2593, 1379.3), (2581, 1374.3),
                (2570, 1369.3), (2558.6, 1365.7), (2548.6, 1364.8), (2538.6, 1367.4), (2530.7, 1373.6), (2525.7, 1382),
                (2524, 1390.7), (2526.4, 1400), (2534.3, 1407), (2547, 1412), (2561.4, 1414.6), (2578.6, 1415.7), (2590, 1415.4),
                (2604, 1414.3), (2618.6, 1412), (2633, 1408.4), (2660, 1399), (2690, 1382)]
TAIL_SPUR = [(2511, 1405), (2515.5, 1392.5), (2523, 1384), (2533.5, 1382), (2541, 1385), (2545, 1395), (2530, 1410)]
TAIL_ANGLES = range(-8, 24)          # degrees; frame 8 is at rest


def load(name):
    return np.asarray(Image.open(HERE / "Sunbeam" / "contents" / name / "3840x2160.jpg").convert("RGB")).astype(np.float32)


def image(a):
    return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8))


def crop(a, box):
    x0, y0, x1, y1 = box
    return a[y0:y1, x0:x1]


def fill(a, hole, rounds=4000):
    """Fill the hole smoothly from the pixels around it (coarse to fine, so big holes settle too)."""
    known = ~hole
    if min(a.shape[:2]) > 16:
        k = known[..., None].astype(np.float32)
        h2, w2 = a.shape[0] // 2, a.shape[1] // 2
        box = lambda v: v[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2, -1).mean((1, 3))
        weight = box(k)
        small = box(a * k) / np.maximum(weight, 1e-6)
        small = fill(small, weight[..., 0] == 0, rounds)
        up = np.stack([ndi.zoom(small[..., c], (a.shape[0] / h2, a.shape[1] / w2), order=1, mode="nearest", grid_mode=True)
                       for c in range(a.shape[2])], -1)
        out = np.where(hole[..., None], up, a)
        rounds = 60
    else:
        out = np.where(hole[..., None], a[known].mean(0) if known.any() else 0, a)
    for _ in range(min(rounds, 400)):
        p = np.pad(out, ((1, 1), (1, 1), (0, 0)), "edge")
        mean = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        out = np.where(hole[..., None], mean, out)
    return out


def smooth(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def sample(a, xs, ys):
    return np.stack([ndi.map_coordinates(a[..., c], [ys, xs], order=3, mode="nearest") for c in range(a.shape[2])], -1)


def sheet(frames, cols):
    h, w, c = frames[0].shape
    for f in frames:                                       # or it would show as a line beside the next frame
        assert max(f[:2, :, 3].max(), f[-2:, :, 3].max(), f[:, :2, 3].max(), f[:, -2:, 3].max()) < 1, "frame touches its border"
        f[[0, 1, -2, -1], :, 3] = 0
        f[:, [0, 1, -2, -1], 3] = 0
    rows = -(-len(frames) // cols)
    out = np.zeros((rows * h, cols * w, c), np.float32)
    for i, f in enumerate(frames):
        out[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = f
    return image(out)


def glass_mask(night):
    """The night sky is a plain dark blue gradient, so it shows exactly where the glass is."""
    a = crop(night, WINDOW)
    sky = (a[..., 2] - a[..., 0] > 26) & (a[..., 0] < 46)
    sky = ndi.binary_closing(np.pad(sky, 20), iterations=9)[20:-20, 20:-20]      # stars
    lab, n = ndi.label(sky)
    sizes = ndi.sum(sky, lab, range(1, n + 1))
    sky = np.isin(lab, 1 + np.flatnonzero(sizes > 20000))
    return ndi.binary_fill_holes(sky)                                             # the moon


def clean_steam(a):
    """The wall behind the painted steam: one straight blend per row, left of it to right of it."""
    out = a.copy()
    for y in range(1110, 1223):
        x0, x1 = (926, 1006) if y < 1214 else (944, 988)   # keep clear of the desk edge near the mug
        left, right = a[y - 1:y + 1, x0 - 6:x0].mean((0, 1)), a[y - 1:y + 1, x1:x1 + 6].mean((0, 1))
        t = np.linspace(0, 1, x1 - x0)[:, None]
        out[y, x0:x1] = left * (1 - t) + right * t
    return out


def breath_frames(a, n=16):
    """His back rises from the hip; the field fades to nothing before the head, tail and cushion."""
    x0, y0, x1, y1 = BREATH
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    cx, cy = 2610.0, 1372.0
    dx, dy = xs - cx, ys - cy
    r = np.hypot(dx / 1.0, dy)
    back = np.hypot(dx / 152, dy / 186)                   # 1.0 is about the outline of his back
    amount = smooth(r, 30, 150) * (1 - smooth(back, 1.04, 1.22))
    amount *= smooth(xs, 2400, 2520) * (1 - smooth(ys, 1290, 1372))
    reach = 5.5                                           # pixels at 4K, so under 3 at 1080p
    ux, uy = 0.45 * dx / np.maximum(r, 1) * amount * reach, dy / np.maximum(r, 1) * amount * reach
    alpha = smooth(np.hypot(ux, uy), 0.02, 0.35) * 255
    out = []
    for i in range(n):
        k = i / (n - 1)
        out.append(np.dstack([sample(a, xs - ux * k, ys - uy * k), alpha]))
    return out


def polygon(points, box, scale=8, soft=0.9):
    """Soft 0..1 cover of a smooth closed outline."""
    x0, y0, x1, y1 = box
    L = Image.new("L", ((x1 - x0) * scale, (y1 - y0) * scale), 0)
    ImageDraw.Draw(L).polygon([((x - x0) * scale, (y - y0) * scale) for x, y in points], fill=255)
    L = L.filter(ImageFilter.GaussianBlur(scale * soft)).resize((x1 - x0, y1 - y0), Image.BOX)
    return np.asarray(L).astype(np.float32) / 255


def grown(box, by):
    return box[0] - by, box[1] - by, box[2] + by, box[3] + by


def curve(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.array(p, np.float32) for p in (p0, p1, p2, p3))
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3).tolist()


def mix(a, b, cover):
    return a * (1 - cover[..., None]) + b * cover[..., None]


# The two panes and the pale sill strip under each, as straight lines measured on the day picture
PANES = [[(2357, 313.4), (2650.8, 450.5), (2650.8, 1242.5), (2357, 1111)],
         [(2704.6, 476.4), (3019.4, 623.2), (3019.4, 1429.4), (2704.6, 1275.5)]]
SILLS = [[(2338, 1102.5), (2357, 1111), (2650.8, 1242.5), (2650.8, 1264.8), (2357, 1129.7), (2338, 1121)],
         [(2704.6, 1275.5), (3019.4, 1429.4), (3019.4, 1448.2), (2704.6, 1294.3)]]
VIEW = (2310, 280, 3060, 1480)


def panes(box):
    return np.clip(sum(polygon(q, box, scale=4, soft=0.7) for q in PANES), 0, 1)


def clean_window(night, day, rows):
    """Redraw the night window: plain sky, straight frame, and Casper and the plant cut out cleanly.

    The night picture's sky was cut in with a rough mask, which left pale bits of the day along the frame."""
    box = VIEW
    src, light = crop(night, box), crop(day, box)
    ys, xs = np.mgrid[box[1]:box[3], box[0]:box[2]].astype(np.float32)
    glass = panes(box)
    sill = np.clip(sum(polygon(q, box, scale=4, soft=0.7) for q in SILLS), 0, 1) * (1 - glass)
    touched = ndi.binary_dilation(glass + sill > 0.01, iterations=7)

    # Casper and his cushion: cream against pale blue by day; outlined by hand where the sill is behind them
    A = lambda pts: [(2300 + x * 0.4392, 1080 + y * 0.4392) for x, y in pts]
    B = lambda pts: [(2680 + x * 0.4183, 1180 + y * 0.4183) for x, y in pts]
    ear = polygon(A([(300, 310), (340, 296), (362, 279), (380, 250), (397, 235), (412, 231), (428, 234), (443, 248), (450, 266), (458, 283),
                     (500, 273), (560, 268), (600, 275), (690, 305), (780, 345), (900, 420), (900, 700), (300, 700)]), box)
    cushion = polygon(B([(-60, 120), (0, 150), (30, 162), (62, 180), (90, 205), (116, 232), (140, 262), (160, 293), (176, 325), (186, 360),
                         (196, 450), (190, 520), (-60, 520)]), box)
    cream = smooth(light[..., 0] - light[..., 2], -6, 14) * (glass > 0.5) + smooth(light.mean(-1), 165, 215) * (glass <= 0.5) * (ys > 1217)
    cream *= (ys > 1190) * (xs > 2500) * (xs < 2668) * (sill < 0.02)
    cat = np.maximum(np.maximum(ear, cushion), ndi.gaussian_filter(cream, 1.1))
    green = smooth(light[..., 1] - light[..., 2], 10, 32) * (1 - smooth(light.mean(-1), 165, 190))
    dark = (1 - smooth(light[..., 2], 105, 185)) * (glass + sill > 0.9)
    plant = ndi.gaussian_filter(np.maximum(green, dark) * (xs > 2790) * (xs < 3013) * (ys > 1290), 0.9)

    # the frame runs on straight up to the glass: each pixel takes the nearest clean one
    near = ndi.distance_transform_edt(touched | (cat > 0.01) | (plant > 0.01), return_distances=False, return_indices=True)
    frame = src[tuple(near)]
    top = 0.4667 * xs - 787
    for (xl, _), (xr, _), _, (_, low) in PANES:             # square corners: straight down, or straight across
        for band, dy, dx in (((xs >= xl) & (xs <= xr) & (ys > top - 9) & (ys < top + 2), -9, 0),
                             ((xs > xl - 9) & (xs < xl + 2) & (ys > top) & (ys < low), 0, -9),
                             ((xs < xr + 9) & (xs > xr - 2) & (ys > top), 0, 9)):
            frame = np.where(band[..., None], np.roll(src, (-dy, -dx), (0, 1)), frame)
    inner = ndi.binary_erosion(sill > 0.99, iterations=5) & (cat < 0.01) & (plant < 0.01) & (xs < 2840)
    pale = np.median(src[inner], 0)
    sky = np.broadcast_to(rows[:, None, :], src.shape)
    back = mix(mix(frame, np.broadcast_to(pale, src.shape), sill), sky, glass)
    moon = (src[..., 0] - src[..., 2] > 12) & (np.hypot(xs - 2857, ys - 714) < 90)
    back = mix(back, np.broadcast_to(np.median(src[moon], 0), src.shape), np.clip(ndi.gaussian_filter(moon.astype(np.float32), 1.1), 0, 1))
    for cover in (plant, cat):
        solid = np.where(xs < 2505, (ear > 0.9) & ((src.mean(-1) > 150) | (ys > 1200) | (src[..., 0] > src[..., 2])), ndi.binary_erosion(cover > 0.97, iterations=2)) if cover is cat else ndi.binary_erosion(cover > 0.9, iterations=2)
        back = mix(back, np.where(solid[..., None], src, src[tuple(ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True))]), cover)
    halo = slice(340 - box[1], 1122 - box[1]), slice(2328 - box[0], 2337 - box[0])
    back[halo] = src[halo[0], 2319 - box[0]:2328 - box[0]]           # a dark fringe beside the left frame
    touched[halo] = True
    strip = back[500 - box[1]:1150 - box[1], 2687 - box[0]:2702 - box[0]]
    strip[:] = ndi.median_filter(strip, size=(41, 1, 1))           # a stray star on the frame
    touched[500 - box[1]:1150 - box[1], 2687 - box[0]:2702 - box[0]] = True
    out = night.copy()
    crop(out, box)[:] = mix(src, back, ndi.gaussian_filter(touched.astype(np.float32), 0.8) * touched)
    return out


def without_tail(a, day):
    """The cushion and shadow under the tail tip, filled from the shadow around it."""
    box = grown(TAIL, 30)
    src = crop(a, box)
    ys, xs = np.mgrid[box[1]:box[3], box[0]:box[2]]
    hole = ndi.binary_dilation((polygon(TAIL_OUTLINE, box) > 0.01), iterations=4) & (xs < 2640)
    hole &= (xs < 2604) | (ys > 1398)                     # near its root the tail only uncovers what is below it
    spur = polygon(TAIL_SPUR, box)
    hole |= spur > 0.02
    lit = crop(day, box).mean(-1) > 186                    # sunlit cushion and fur are not shadow
    shadow = fill(src, hole | ndi.binary_dilation(lit, iterations=2))
    soft = np.maximum(ndi.gaussian_filter((ndi.binary_dilation((polygon(TAIL_OUTLINE, box) > 0.01), iterations=3) & hole).astype(np.float32), 0.8), spur)[..., None]
    out = a.copy()
    crop(out, box)[:] = src * (1 - soft) + shadow * soft
    return out


def tail_frames(a):
    """The tail tip on its own, curling around the point where it leaves the rest of the tail."""
    pad = 30
    box = grown(TAIL, pad)
    src = crop(a, box)
    ys, xs = np.mgrid[box[1]:box[3], box[0]:box[2]].astype(np.float32)
    cover = polygon(TAIL_OUTLINE, box)
    fur = fill(src, ndi.binary_dilation(cover < 0.99, iterations=3) | (xs < 2562))
    px, py = 2640.0, 1396.0
    out = []
    for deg in TAIL_ANGLES:
        rx, ry = xs - px, ys - py
        bend = np.radians(deg) * smooth(np.hypot(rx, ry), 0, 105) * (rx < 0)
        c, s = np.cos(bend), np.sin(bend)
        u, v = px + c * rx + s * ry - box[0], py - s * rx + c * ry - box[1]
        alpha = np.clip(ndi.map_coordinates(cover, [v, u], order=1), 0, 1) * (1 - smooth(xs, 2640, 2660))
        out.append(np.dstack([sample(fur, u, v), alpha * 255])[pad:-pad, pad:-pad])
    return out


def cloud(seed, w, h, puffs, slope=0.19):
    """A flat cloud like the painted ones: round on top, a straight base slanted like the window."""
    s = 2
    L = Image.new("L", (w * s, h * s), 0)
    d = ImageDraw.Draw(L)
    base = h * 0.70
    for x, y, r in puffs:
        x, y, r = x * w, base - y * h, r * h
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
    a = np.asarray(L).astype(np.float32)
    yy, xx = np.mgrid[0:h * s, 0:w * s].astype(np.float32) / s
    a[yy > base] = 0
    shade = np.clip((yy - base + h * 0.30) / (h * 0.30), 0, 1)
    ys = yy + (w / 2 - xx) * slope
    a = ndi.map_coordinates(a, [ys * s, xx * s], order=1)
    shade = ndi.map_coordinates(shade, [ys * s, xx * s], order=1, mode="nearest")
    light, dark = np.array([250, 246, 236.]), np.array([228, 232, 230.])
    soft = smooth(shade, 0.25, 1.0)[..., None] * 0.75
    rgb = light * (1 - soft) + dark * soft
    out = np.dstack([rgb, a]).astype(np.float32)
    return image(out).resize((w, h), Image.LANCZOS)


def steam_frames(n=64):
    """One loop of thin ribbons that rise from the coffee, sway, thin out and fade."""
    x0, y0, x1, y1 = STEAM
    w, h = x1 - x0, y1 - y0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = 1 - yy / h                                         # 0 at the coffee, 1 at the top
    out = []
    for i in range(n):
        t = i / n
        total = np.zeros((h, w), np.float32)
        for phase, side, strength, curl in ((0.0, -5, 1.0, 1.25), (0.37, 8, 0.75, 1.0), (0.71, 1, 0.55, 1.6)):
            p = 2 * np.pi * (curl * s - t + phase)
            centre = w * 0.49 + side * (1 - s) * 1.6 + (3 + 21 * s) * np.sin(p) + 7 * s * np.sin(2 * p + 1.3)
            width = 4 + 10 * s + 3.5 * np.sin(2 * np.pi * (s * 1.5 - t + phase * 2))
            d = (xx - centre) / width
            ribbon = np.exp(-d * d) * 0.55 + np.exp(-((d - 0.75) * 3.2) ** 2) * 0.5   # soft body, one lit edge
            gaps = 0.62 + 0.38 * np.sin(2 * np.pi * (1.0 * s - t + phase * 1.7))
            total += ribbon * gaps * strength
        total *= smooth(s, 0.02, 0.20) * (1 - smooth(s, 0.45, 0.98))
        a = np.clip(total, 0, 1.6) / 1.6 * 150
        out.append(np.dstack([np.full((h, w, 3), 255, np.float32), a]))
    return out


def main():
    day, night = load("images"), load("images_dark")
    glass = glass_mask(night)
    x0, y0, x1, y1 = WINDOW

    # day: a sky without clouds (the sun and its glow stay)
    sky = crop(day, WINDOW).copy()
    white = sky[..., 0] - sky[..., 2] * 0.80 > 38
    yy, xx = np.mgrid[y0:y1, x0:x1]
    sun = np.hypot(xx - 2870, yy - 733) < 128
    clouds = ndi.binary_dilation(ndi.binary_opening(white & ndi.binary_erosion(glass, iterations=2) & ~sun, iterations=2), iterations=9)
    inside = ndi.binary_erosion(glass, iterations=7)
    hole = clouds & glass
    plain = fill(np.where(glass[..., None], sky, 0), hole | ~inside)
    room = clean_steam(day)
    crop(room, WINDOW)[hole] = plain[hole]
    rim = ndi.binary_dilation(glass, iterations=3) & ~ndi.binary_erosion(glass, iterations=2) & ndi.binary_dilation(clouds, iterations=6)
    crop(room, WINDOW)[rim] = fill(crop(room, WINDOW).copy(), rim)[rim]      # where a cloud touched the frame

    # night: one colour per row, plus the moon; the stars become live ones
    nsky = crop(night, WINDOW).copy()
    moon = ndi.binary_dilation((nsky[..., 0] - nsky[..., 2] > 12) & (np.hypot(xx - 2857, yy - 714) < 90), iterations=4)
    inner = ndi.binary_erosion(glass, iterations=6)
    rows = np.array([np.median(nsky[y][inner[y]], 0) if inner[y].sum() > 20 else [np.nan] * 3 for y in range(nsky.shape[0])])
    good = ~np.isnan(rows[:, 0])
    ry = np.arange(len(rows))
    rows = np.stack([np.polyval(np.polyfit(ry[good], rows[good, c], 2), ry) for c in range(3)], -1)
    bright = (nsky.max(-1) - rows.max(-1)[:, None] > 22) & inner & ~moon
    lab, n = ndi.label(ndi.binary_dilation(bright, iterations=1))
    stars = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        part = (lab == i) & bright
        cy, cx = ndi.center_of_mass(part)
        size = np.sqrt(part.sum())
        if size < 14:
            stars.append((round(cx + x0), round(cy + y0), round(float(np.clip(size, 3, 9)), 1)))
    ry = np.arange(VIEW[1], VIEW[3]) - y0
    nroom = clean_window(clean_steam(night), day, np.stack([np.polyval(np.polyfit(np.arange(len(rows)), rows[:, c], 2), ry) for c in range(3)], -1))

    solid = 1 - panes(WINDOW)
    for name, pic, base in (("day", day, room), ("night", night, nroom)):
        d = OUT / name
        base = without_tail(base, day)
        d.mkdir(parents=True, exist_ok=True)
        image(base).save(d / "room.jpg", quality=92, optimize=True, progressive=True, subsampling=0)
        image(np.dstack([crop(base, WINDOW), solid * 255])).save(d / "window.png", optimize=True)
        sheet(breath_frames(base), 4).save(d / "breath.png", optimize=True)
        sheet(tail_frames(pic), 4).save(d / "tail.png", optimize=True)
    sheet(steam_frames(), 8).save(OUT / "steam.png", optimize=True)
    cloud(1, 420, 260, [(.16, .02, .16), (.32, .12, .27), (.50, .20, .36), (.67, .10, .27), (.83, .02, .17)]).save(OUT / "cloud-a.png", optimize=True)
    cloud(2, 300, 190, [(.18, .03, .18), (.40, .16, .33), (.62, .12, .28), (.82, .02, .17)]).save(OUT / "cloud-b.png", optimize=True)
    (OUT.parent / "ui" / "stars.js").write_text(
        "// Written by tools/live_parts.py: the painted stars as [x, y, size] in picture pixels\n.pragma library\nvar list = "
        + str([list(s) for s in stars]).replace("], [", "],\n    [") + ";\n")
    print(len(stars), "stars;", glass.sum(), "glass pixels")


if __name__ == "__main__":
    main()
