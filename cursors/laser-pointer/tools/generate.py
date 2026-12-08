#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Generate the Laser Pointer cursor themes: laser-pointer (dark cursor, light outline) and
laser-pointer-dark (light cursor, dark outline).

Casper Mono: black, white and greys only, except the laser dot (MONO_*["laser"]).
Each theme gets
  cursors_scalable/<name>/<name>.svg + metadata.json   SVG cursors (KWin on Wayland)
  cursors/<name>                                       Xcursor at 24, 32, 48, 64 (kcursorgen)
plus symlinks for the legacy names (ALIASES) and index.theme (Inherits=breeze_cursors for anything
not drawn here). Drawn on a 32 x 32 canvas at nominal size 24, like Breeze; hotspots in canvas units.

Run: python3 -I cursors/laser-pointer/tools/generate.py
"""
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
from generate import MONO_DARK, MONO_LIGHT  # noqa: E402

OUT = ROOT / "cursors" / "laser-pointer"
SIZES = "24,32,48,64"
WAIT_FRAMES, WAIT_DELAY = 12, 70          # one lap of the dot in 0.84 s

THEMES = {
    "laser-pointer": dict(name="Laser Pointer", fill=MONO_LIGHT["fg"], line=MONO_LIGHT["bg"],
                          laser=MONO_LIGHT["laser"], comment="Dark cursor with a laser dot; for light desktops"),
    "laser-pointer-dark": dict(name="Laser Pointer Dark", fill=MONO_DARK["fg"], line=MONO_DARK["bg"],
                               laser=MONO_DARK["laser"], comment="Light cursor with a laser dot; for dark desktops"),
}

ALIASES = {
    "default": ["arrow", "left_ptr", "top_left_arrow"],
    "pointer": ["hand1", "hand2", "pointing_hand", "9d800788f1b08800ae810202380a0822",
                "e29285e634086352946a0e7090d73106"],
    "text": ["ibeam", "xterm"],
    "help": ["left_ptr_help", "question_arrow", "whats_this", "5c6cd98b3f3ebcb1f9c7f1c204630408",
             "d9ce0ab605698f320427677b458ad60b"],
    "progress": ["left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f",
                 "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"],
    "wait": ["watch"],
    "crosshair": ["cross", "tcross"],
    "cell": ["plus"],
    "not-allowed": ["circle", "crossed_circle", "03b6e0fcb3499374a867c041f52298f0"],
    "no-drop": ["forbidden", "dnd-no-drop"],
    "copy": ["dnd-copy", "1081e37283d90000800003c07f3ef6bf", "6407b0e94181790501fd1e167b474872",
             "b66166c04f8c3109214a4fbd64a50fc8"],
    "alias": ["link", "dnd-link", "3085a0e285430894940527032f8b26df", "640fb0e74195791501fd1ed57b41487f",
              "a2a266d0498c3104214a47bd64ab0fc8"],
    "grab": ["openhand"],
    "grabbing": ["closedhand", "dnd-move", "dnd-none", "4498f0e0c1937ffe01fd06f973665830",
                 "9081237383d90e509aa00f00170e968f", "fcf21c00b30f7e3f83fe0dfd12e71cff"],
    "all-scroll": ["move", "fleur", "size_all"],
    "ns-resize": ["n-resize", "s-resize", "size_ver", "size-ver", "v_double_arrow", "sb_v_double_arrow",
                  "top_side", "bottom_side", "00008160000006810000408080010102"],
    "ew-resize": ["e-resize", "w-resize", "size_hor", "size-hor", "h_double_arrow", "sb_h_double_arrow",
                  "left_side", "right_side", "028006030e0e7ebffc7f7070c0600140"],
    "nesw-resize": ["ne-resize", "sw-resize", "size_bdiag", "size-bdiag", "top_right_corner",
                    "bottom_left_corner", "fcf1c3c7cd4491d801f1e1c78f100000"],
    "nwse-resize": ["nw-resize", "se-resize", "size_fdiag", "size-fdiag", "top_left_corner",
                    "bottom_right_corner", "c7088f0f3e6c8088236ef8e1e3e70000"],
    "col-resize": ["split_h", "14fef782d02440884392942c11205230"],
    "row-resize": ["split_v", "2870a09082c103050810ffdffffe0204"],
}


# ---------------------------------------------------------------- drawing helpers
# Every shape is drawn twice: a wide stroke in the outline colour, then the fill on top, so the
# cursor reads on any background. A soft offset copy underneath gives it a little lift.

class Pen:
    def __init__(self, t):
        self.t = t
        self.under, self.over = [], []      # outline layer, fill layer

    def path(self, d, w=0.0, filled=True, rim=1.4, shadow=True):
        """A filled shape (filled) or a stroked line of width w, with an outline rim around it."""
        t = self.t
        if filled:
            self.under.append(f'<path d="{d}" fill="{t["line"]}" stroke="{t["line"]}" stroke-width="{2 * rim}" '
                              'stroke-linejoin="round"/>')
            self.over.append(f'<path d="{d}" fill="{t["fill"]}"/>')
            sh = f'<path d="{d}" fill="#000000" fill-opacity="0.22" stroke="#000000" stroke-opacity="0.22" ' \
                 f'stroke-width="{2 * rim}" stroke-linejoin="round" transform="translate(0.6 1.1)"/>'
        else:
            common = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
            self.under.append(f'<path d="{d}" {common} stroke="{t["line"]}" stroke-width="{w + 2 * rim}"/>')
            self.over.append(f'<path d="{d}" {common} stroke="{t["fill"]}" stroke-width="{w}"/>')
            sh = f'<path d="{d}" {common} stroke="#000000" stroke-opacity="0.22" stroke-width="{w + 2 * rim}" ' \
                 'transform="translate(0.6 1.1)"/>'
        if shadow:
            self.under.insert(0, sh)

    def circle(self, cx, cy, r, **kw):
        self.path(f"M{cx - r:.2f} {cy:.2f}a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2 * r:.2f} 0",
                  **kw)

    def ellipse(self, cx, cy, rx, ry, rot=0.0, **kw):
        # as a path so the rim and shadow helpers apply; rotation via a point transform
        pts = []
        for i in range(25):
            a = 2 * math.pi * i / 24
            x, y = rx * math.cos(a), ry * math.sin(a)
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            pts.append((cx + x * c - y * s, cy + x * s + y * c))
        self.path("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z", **kw)

    def svg(self, extra=""):
        body = "\n  ".join(self.under + self.over) + (("\n  " + extra) if extra else "")
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n  '
                + body + "\n</svg>\n")


def laser(t, cx, cy, r=2.3):
    """The red laser dot, with a thin ring in the outline colour so it shows on red and on dark."""
    return (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 0.9:.2f}" fill="{t["line"]}"/>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{t["laser"]}"/>')


ARROW = "M4.5 3.5 L4.5 22.5 L9.6 18.1 L13.1 25.8 L16.4 24.4 L13.0 16.9 L19.6 16.9 Z"


def arrow(pen, dx=0.0, dy=0.0, k=1.0):
    pts = [(4.5, 3.5), (4.5, 22.5), (9.6, 18.1), (13.1, 25.8), (16.4, 24.4), (13.0, 16.9), (19.6, 16.9)]
    pen.path("M" + " L".join(f"{x * k + dx:.2f} {y * k + dy:.2f}" for x, y in pts) + "Z")


def paw(pen, cx, cy, k=1.0, rot=0.0, closed=False):
    """A cat paw seen from below: main pad and four toes, toes pointing up before rotation."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def at(x, y):
        return cx + (x * c - y * s) * k, cy + (x * s + y * c) * k

    spread = 0.78 if closed else 1.0
    toes = [(-6.0, -3.0, -28), (-2.3, -6.9, -8), (2.3, -6.9, 8), (6.0, -3.0, 28)]
    for x, y, r in toes:
        tx, ty = at(x * spread, y * spread + (1.2 if closed else 0))
        pen.ellipse(tx, ty, 2.05 * k, 2.6 * k, rot + r, rim=1.2)
    px, py = at(0, 3.2)
    pen.ellipse(px, py, 5.4 * k, 4.4 * k, rot, rim=1.2)


def badge(pen, t):
    """The round badge at the lower right for help, copy, alias, no-drop and context-menu."""
    pen.circle(23, 23, 6.6, rim=1.2)


def dbl_arrow(pen, angle, length=10.5, bar=None):
    """A double-headed arrow through the centre, at angle degrees (0 = left-right)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def at(x, y):
        return 16 + x * c - y * s, 16 + x * s + y * c

    head, half = 4.6, 4.2
    pts = [(-length, 0), (-length + head, -half), (-length + head, -1.4), (length - head, -1.4),
           (length - head, -half), (length, 0), (length - head, half), (length - head, 1.4),
           (-length + head, 1.4), (-length + head, half)]
    pen.path("M" + " L".join("%.2f %.2f" % at(x, y) for x, y in pts) + "Z")
    if bar:
        x0, y0 = at(0, -bar)
        x1, y1 = at(0, bar)
        pen.path(f"M{x0:.2f} {y0:.2f} L{x1:.2f} {y1:.2f}", w=2.4, filled=False)


# ---------------------------------------------------------------- the cursors
# Each returns a list of (svg, hotspot_x, hotspot_y, delay_ms or None).

def c_default(t):
    pen = Pen(t)
    arrow(pen)
    return [(pen.svg(laser(t, 4.9, 4.1)), 4.5, 3.5, None)]


def c_pointer(t):
    pen = Pen(t)
    paw(pen, 16.5, 19.5, 1.0)
    return [(pen.svg(laser(t, 16.5, 5.0)), 16.5, 5.0, None)]


def c_text(t):
    pen = Pen(t)
    pen.path("M12.5 6 Q16 6 16 8.5 Q16 6 19.5 6 M16 8.5 V23.5 M12.5 26 Q16 26 16 23.5 Q16 26 19.5 26",
             w=1.9, filled=False)
    return [(pen.svg(), 16, 16, None)]


def c_vertical_text(t):
    pen = Pen(t)
    pen.path("M6 12.5 Q6 16 8.5 16 Q6 16 6 19.5 M8.5 16 H23.5 M26 12.5 Q26 16 23.5 16 Q26 16 26 19.5",
             w=1.9, filled=False)
    return [(pen.svg(), 16, 16, None)]


def c_crosshair(t):
    pen = Pen(t)
    pen.path("M16 4 V12 M16 20 V28 M4 16 H12 M20 16 H28", w=2.0, filled=False)
    return [(pen.svg(laser(t, 16, 16, 1.9)), 16, 16, None)]


def c_cell(t):
    pen = Pen(t)
    pen.path("M13.5 6 H18.5 V13.5 H26 V18.5 H18.5 V26 H13.5 V18.5 H6 V13.5 H13.5 Z")
    return [(pen.svg(), 16, 16, None)]


def c_not_allowed(t):
    pen = Pen(t)
    pen.circle(16, 16, 9.5, w=3.0, filled=False)
    pen.path("M9.3 22.7 L22.7 9.3", w=3.0, filled=False)
    return [(pen.svg(), 16, 16, None)]


def with_badge(t, glyph):
    """Arrow plus a badge at the lower right; glyph(t) returns the badge's inner SVG."""
    pen = Pen(t)
    arrow(pen, k=0.92)
    badge(pen, t)
    return [(pen.svg(laser(t, 4.6, 3.8, 2.1) + glyph(t)), 4.15, 3.2, None)]


def g_stroke(t, d, w=1.7):
    return (f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="{w}" stroke-linecap="round" '
            'stroke-linejoin="round"/>')


def c_help(t):
    return with_badge(t, lambda t: g_stroke(t, "M20.6 21.2 Q20.6 18.7 23 18.7 Q25.4 18.7 25.4 20.9 "
                                               "Q25.4 22.3 23 23.3 V24.3")
                      + f'<circle cx="23" cy="26.6" r="1.05" fill="{t["line"]}"/>')


def c_copy(t):
    return with_badge(t, lambda t: g_stroke(t, "M23 19.4 V26.6 M19.4 23 H26.6", 2.0))


def c_alias(t):
    return with_badge(t, lambda t: g_stroke(t, "M20 26 Q20 20.6 25.4 20.6 M23.2 18.6 L25.6 20.6 L23.2 22.8"))


def c_no_drop(t):
    return with_badge(t, lambda t: g_stroke(t, "M19.9 23 a3.1 3.1 0 1 0 6.2 0a3.1 3.1 0 1 0 -6.2 0 "
                                               "M20.8 25.2 L25.2 20.8", 1.6))


def c_context_menu(t):
    return with_badge(t, lambda t: g_stroke(t, "M20.2 20.4 H25.8 M20.2 23 H25.8 M20.2 25.6 H25.8", 1.5))


def c_grab(t):
    pen = Pen(t)
    paw(pen, 16, 17.5, 1.05)
    return [(pen.svg(), 16, 16, None)]


def c_grabbing(t):
    pen = Pen(t)
    paw(pen, 16, 17.5, 1.0, closed=True)
    return [(pen.svg(), 16, 16, None)]


def c_all_scroll(t):
    pen = Pen(t)
    dbl_arrow(pen, 0, 11)
    dbl_arrow(pen, 90, 11)
    return [(pen.svg(), 16, 16, None)]


def c_resize(angle, bar=None):
    def f(t):
        pen = Pen(t)
        dbl_arrow(pen, angle, 11 if angle % 90 == 0 else 10, bar)
        return [(pen.svg(), 16, 16, None)]
    return f


def c_zoom(sign):
    def f(t):
        pen = Pen(t)
        pen.path("M19 19 L26.5 26.5", w=3.4, filled=False)
        pen.circle(13, 13, 7.6, w=2.4, filled=False)
        inner = "M9.8 13 H16.2" + (" M13 9.8 V16.2" if sign == "+" else "")
        return [(pen.svg(g_stroke(dict(t, line=t["fill"]), inner, 2.0)), 13, 13, None)]
    return f


def spinner(t, cx, cy, radius, k, frame, dot_r):
    """The dot runs round a circle; the paw follows 95 degrees behind, toes towards it."""
    pen = Pen(t)
    a = 2 * math.pi * frame / WAIT_FRAMES - math.pi / 2
    b = a - math.radians(95)
    # the paw's toes point along the circle, towards the dot
    paw(pen, cx + radius * math.cos(b), cy + radius * math.sin(b), k, math.degrees(b) + 180)
    return pen, laser(t, cx + radius * math.cos(a), cy + radius * math.sin(a), dot_r)


def c_wait(t):
    frames = []
    for i in range(WAIT_FRAMES):
        pen, dot = spinner(t, 16, 16, 7.6, 0.8, i, 2.7)
        frames.append((pen.svg(dot), 16, 16, WAIT_DELAY))
    return frames


def c_progress(t):
    frames = []
    for i in range(WAIT_FRAMES):
        pen, dot = spinner(t, 23, 22.6, 5.0, 0.42, i, 1.6)
        arrow(pen, k=0.86)
        # the arrow is drawn after the spinner so its outline layers sit under the spinner's fills
        frames.append((pen.svg(laser(t, 4.3, 3.6, 1.9) + dot), 3.9, 3.0, WAIT_DELAY))
    return frames


CURSORS = {
    "default": c_default, "pointer": c_pointer, "text": c_text, "vertical-text": c_vertical_text,
    "help": c_help, "context-menu": c_context_menu, "crosshair": c_crosshair, "cell": c_cell,
    "wait": c_wait, "progress": c_progress, "not-allowed": c_not_allowed, "no-drop": c_no_drop,
    "copy": c_copy, "alias": c_alias, "grab": c_grab, "grabbing": c_grabbing, "all-scroll": c_all_scroll,
    "col-resize": c_resize(0, bar=7.5), "row-resize": c_resize(90, bar=7.5),
    "ew-resize": c_resize(0), "ns-resize": c_resize(90), "nesw-resize": c_resize(-45), "nwse-resize": c_resize(45),
    "zoom-in": c_zoom("+"), "zoom-out": c_zoom("-"),
}


def index_theme(t):
    return f"[Icon Theme]\nName={t['name']}\nComment={t['comment']}\nInherits=breeze_cursors\n"


def build(theme_id, t, xcursor):
    root = OUT / theme_id
    if root.exists():
        shutil.rmtree(root)
    scal = root / "cursors_scalable"
    for name, make in CURSORS.items():
        d = scal / name
        d.mkdir(parents=True)
        meta = []
        frames = make(t)
        for i, (svg, hx, hy, delay) in enumerate(frames):
            fn = f"{name}.svg" if len(frames) == 1 else f"{name}-{i + 1:02d}.svg"
            (d / fn).write_text(svg, encoding="utf-8")
            entry = {"filename": fn, "hotspot_x": hx, "hotspot_y": hy, "nominal_size": 24}
            if delay:
                entry["delay"] = delay
            meta.append(entry)
        (d / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n", encoding="utf-8")
    (root / "index.theme").write_text(index_theme(t), encoding="utf-8")
    subs = ["cursors_scalable"]
    if xcursor:
        subs.append("cursors")
        (root / "cursors").mkdir()
        subprocess.run(["kcursorgen", "--svg-theme-to-xcursor", "--svg-dir", str(scal),
                    "--xcursor-dir", str(root / "cursors"), "--sizes", SIZES, "--scales", "1"],
                       check=True, capture_output=True, env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
    for target, names in ALIASES.items():
        for alias in names:
            for sub in subs:
                (root / sub / alias).symlink_to(target)


def main():
    xcursor = shutil.which("xcursorgen") is not None
    for theme_id, t in THEMES.items():
        build(theme_id, t, xcursor)
    print("wrote", ", ".join(str((OUT / k).relative_to(ROOT)) for k in THEMES))
    if not xcursor:
        sys.exit("SVG cursors only: kcursorgen needs xcursorgen for the Xcursor files (sudo apt install x11-apps)")


if __name__ == "__main__":
    main()
