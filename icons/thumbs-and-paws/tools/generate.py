#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Generate the Thumbs & Paws icon themes: thumbs-and-paws (light) and thumbs-and-paws-dark.

Every icon is a normal, instantly recognisable icon plus one small cat interrupting your work.
Casper is the same cat as in Doorstep and Catnap (his head comes from sddm/doorstep/tools/casper_parts.py):
outlined in the light theme, no outline in the dark one. That outline is the only difference between
the two themes.

Sizes: scalable/ (drawn on a 64 canvas, used from 32 px up), 22/ and 16/ (on the pixel grid; at 22 the
cat shrinks to two ears, at 16 it is gone). Symbolic icons use ColorScheme-Text and recolour themselves.
Colours: Tabby & Tweed palette only (color-scheme/tabby-and-tweed/tools/generate.py).

Run: python3 -I icons/thumbs-and-paws/tools/generate.py
"""
import configparser
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
from generate import CASPER_DARK, CASPER_LIGHT, DARK, LIGHT  # noqa: E402
sys.path.append(str(ROOT / "sddm" / "doorstep" / "tools"))
import casper_parts  # noqa: E402

THEMES = {
    "thumbs-and-paws": dict(name="Thumbs & Paws", dark=False, inherits="breeze,hicolor", breeze=["breeze"],
                            comment="One Man Nine Lives icons: tabby folders and a white cat who won't let you work. "
                                    "For light colour schemes."),
    "thumbs-and-paws-dark": dict(name="Thumbs & Paws Dark", dark=True, inherits="breeze-dark,hicolor",
                                 breeze=["breeze-dark", "breeze"],
                                 comment="One Man Nine Lives icons: tabby folders and a white cat who won't let you "
                                         "work. For dark colour schemes."),
}

# ---------------------------------------------------------------- palette
BACK, FRONT, LIP = DARK["selection"], DARK["accent"], DARK["hover"]   # folder: back, front, top lip
TAB_SHADE = LIGHT["hover"]
EMBLEM = LIGHT["visited"]                    # deep amber: folder emblems, tonal on the front
INK = LIGHT["text"]
PAPER = LIGHT["view"]
PAPER_EDGE = DARK["inactive"]
SLATE, SLATE_LIGHT, SLATE_DEEP = LIGHT["inactive"], DARK["inactive"], DARK["button_alt"]
SCREEN = DARK["view"]
ROSE = CASPER_LIGHT["inner_ear"]
EYE = CASPER_LIGHT["eye"]
LED = DARK["positive"]
TYPE = {"text": SLATE, "image": LIGHT["positive"], "audio": LIGHT["neutral"], "video": LIGHT["negative"],
        "pdf": LIGHT["negative"], "script": LIGHT["link"]}


def svg(body, n=64):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="0 0 {n} {n}">\n'
            f'{body}\n</svg>\n')


def inner(text):
    return text[text.index(">", text.index("<svg")) + 1:text.rindex("</svg>")]


# ---------------------------------------------------------------- Casper parts
def cat(dark):
    c = CASPER_DARK if dark else CASPER_LIGHT
    return dict(coat=c["coat"], shade=c["coat_shade"], rim=None if dark else c["rim"], dark=dark)


def coat(t, width=1.4):
    rim = f' stroke="{t["rim"]}" stroke-width="{width}" stroke-linejoin="round"' if t["rim"] else ""
    return f'fill="{t["coat"]}"{rim}'


def head(t, cx, cy, k=1.0, eyes="closed", tilt=0):
    """Casper's head from Doorstep (80 x 80, face centre (40, 44)), about 18 px wide at k=1."""
    st = casper_parts.style(t["dark"])
    layers = [casper_parts.head] + ([casper_parts.eyes_closed] if eyes == "closed"
                                    else [casper_parts.eyes_open, casper_parts.pupils])
    sc = 0.30 * k
    rot = f" rotate({tilt} 40 44)" if tilt else ""
    return (f'<g transform="translate({cx - 40 * sc:.2f} {cy - 44 * sc:.2f}) scale({sc:.3f}){rot}">'
            + "".join(inner(f(st)) for f in layers) + "</g>")


def paw(t, cx, cy, k=1.0):
    """A front paw from above: rounded, toes marked by two short creases."""
    crease = t["rim"] or CASPER_DARK["coat_shade"]
    return (f'<path d="M{cx - 3.4 * k:.2f} {cy + 1.6 * k:.2f} q0 {-3.6 * k:.2f} {3.4 * k:.2f} {-3.6 * k:.2f} '
            f'q{3.4 * k:.2f} 0 {3.4 * k:.2f} {3.6 * k:.2f} q0 {1.2 * k:.2f} {-1.2 * k:.2f} {1.2 * k:.2f} '
            f'h{-4.4 * k:.2f} q{-1.2 * k:.2f} 0 {-1.2 * k:.2f} {-1.2 * k:.2f} Z" {coat(t, 1.0)}/>'
            + "".join(f'<path d="M{cx + d * k:.2f} {cy + 2.6 * k:.2f} v{-1.5 * k:.2f}" stroke="{crease}" '
                      f'stroke-width="{0.6 * k:.2f}" stroke-linecap="round"/>' for d in (-1.1, 1.1)))


def ears(t, cx, cy, k=1.0):
    """Two ears peeking over an edge, base centred at (cx, cy)."""
    out = []
    for s in (-1, 1):
        x = cx + s * 5.0 * k
        out.append(f'<path d="M{x - 4.2 * k:.2f} {cy:.2f} Q{x - s * 1.4 * k:.2f} {cy - 4 * k:.2f} '
                   f'{x - s * 1.0 * k:.2f} {cy - 8 * k:.2f} Q{x + s * 2.8 * k:.2f} {cy - 4.6 * k:.2f} '
                   f'{x + 4.2 * k:.2f} {cy:.2f} Z" {coat(t, 1.2)}/>'
                   f'<path d="M{x - 2.2 * k:.2f} {cy - 0.4 * k:.2f} Q{x - s * 0.9 * k:.2f} {cy - 3 * k:.2f} '
                   f'{x - s * 0.8 * k:.2f} {cy - 5.4 * k:.2f} Q{x + s * 1.6 * k:.2f} {cy - 3 * k:.2f} '
                   f'{x + 2.2 * k:.2f} {cy - 0.4 * k:.2f} Z" fill="{ROSE}"/>')
    return "".join(out)


def ears_px(t, cx, cy, n):
    """Ears for 22 px: two crisp triangles on the pixel grid, no inner detail."""
    return "".join(f'<path d="M{x - 2} {cy} L{x + (0.5 if x < cx else -0.5)} {cy - 3.5} L{x + 2} {cy} Z" '
                   f'fill="{t["coat"]}" stroke="{SLATE}" stroke-width="0.7" stroke-linejoin="round"/>'
                   for x in (cx - 3, cx + 3))


def paw_print(cx, cy, k, color):
    """The suite mark: main pad and four toes."""
    toes = [(-4.6, -3.4, 1.6), (-1.6, -6.0, 1.7), (1.6, -6.0, 1.7), (4.6, -3.4, 1.6)]
    return (f'<path d="M{cx - 4.2 * k:.2f} {cy + 2.6 * k:.2f} q0 {-4.6 * k:.2f} {4.2 * k:.2f} {-4.6 * k:.2f} '
            f'q{4.2 * k:.2f} 0 {4.2 * k:.2f} {4.6 * k:.2f} q0 {1.8 * k:.2f} {-2 * k:.2f} {1.8 * k:.2f} '
            f'q{-2.2 * k:.2f} {-0.8 * k:.2f} {-4.4 * k:.2f} 0 q{-2 * k:.2f} 0 {-2 * k:.2f} {-1.8 * k:.2f} Z" fill="{color}"/>'
            + "".join(f'<ellipse cx="{cx + x * k:.2f}" cy="{cy + y * k:.2f}" rx="{r * k:.2f}" ry="{r * 1.25 * k:.2f}" '
                      f'fill="{color}"/>' for x, y, r in toes))


# ---------------------------------------------------------------- emblem glyphs (16-unit box, stroked)
GLYPHS = {
    "home": "M2 8.2 L8 2.6 L14 8.2 M4 6.8 V14 H12 V6.8 M6.8 14 V10.4 H9.2 V14",
    "download": "M8 2 V10.6 M4.2 7 L8 10.8 L11.8 7 M3 14 H13",
    "documents": "M4 2 H9.4 L12 4.6 V14 H4 Z M6.2 8 H9.8 M6.2 11 H9.8",
    "pictures": "M2 3.5 H14 V12.5 H2 Z M3.2 11.2 L6.6 7.4 L9.4 10.2 L10.8 8.8 L12.8 11.2",
    "music": "M6.2 12 V3.6 L13 2.2 V10.6",
    "videos": "M2 3.6 H14 V12.4 H2 Z",
    "desktop": "M2 2.6 H14 V10.6 H2 Z M8 10.8 V13.4 M5 13.8 H11",
    "git": "M4.4 5.2 V10.8 M11.6 6.6 C11.6 9.6 4.4 8.6 4.4 10.8",
    "development": "M5.4 4 L2 8 L5.4 12 M10.6 4 L14 8 L10.6 12 M9.2 2.8 L6.8 13.2",
    "network": "M8 4.6 L4.2 11 M8 4.6 L11.8 11 M5.6 12.6 H10.4",
    "cloud": "M4.6 12.6 A2.9 2.9 0 0 1 4.3 6.8 A3.9 3.9 0 0 1 11.6 5.8 A3.4 3.4 0 0 1 11.6 12.6 Z",
    "templates": "M3 2.6 H13 V13.4 H3 Z M5.4 5.6 H10.6 M5.4 8 H10.6 M5.4 10.4 H8.4",
    "public": "M3 13.6 A5 5 0 0 1 13 13.6",
    "locked": "M3.6 7.2 H12.4 V14 H3.6 Z M5.4 7.2 V5.2 A2.6 2.6 0 0 1 10.6 5.2 V7.2",
    "temp": "M8 4.8 V8.2 L10.6 9.6",
}
GLYPH_FILLS = {  # filled details on top of the stroked lines
    "pictures": '<circle cx="11" cy="6" r="1.3"/>',
    "music": '<ellipse cx="4.6" cy="12.2" rx="2" ry="1.7"/><ellipse cx="11.4" cy="10.8" rx="2" ry="1.7"/>',
    "videos": '<path d="M6.4 5.6 V10.4 L10.6 8 Z"/>',
    "git": '<circle cx="4.4" cy="3.6" r="1.8"/><circle cx="4.4" cy="12.4" r="1.8"/><circle cx="11.6" cy="5" r="1.8"/>',
    "network": '<circle cx="8" cy="3.6" r="2"/><circle cx="3.6" cy="12.4" r="2"/><circle cx="12.4" cy="12.4" r="2"/>',
    "public": '<circle cx="8" cy="5.4" r="2.8"/>',
    "locked": '<circle cx="8" cy="10.6" r="1.2" fill-opacity="0"/>',
    "temp": '<path d="M8 1.6 A6.4 6.4 0 1 1 7.99 1.6 Z M8 3 A5 5 0 1 0 8.01 3 Z" fill-rule="evenodd"/>',
}


def glyph(name, x, y, size, color, width):
    """A glyph scaled into a size x size box at (x, y); width is the stroke width in output pixels."""
    k = size / 16
    if name == "favorites":
        return paw_print(x + 8 * k, y + 10 * k, k * 0.95, color)
    body = (f'<path d="{GLYPHS[name]}" fill="none" stroke="{color}" stroke-width="{width / k:.2f}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')
    if name in GLYPH_FILLS:
        body += f'<g fill="{color}">{GLYPH_FILLS[name]}</g>'
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.3f})">{body}</g>'


# ---------------------------------------------------------------- folders
def folder64(front="", behind="", over=""):
    return (f'<path d="M6 12 a3 3 0 0 1 3 -3 h13 l4 4 h29 a3 3 0 0 1 3 3 v36 H6 Z" fill="{BACK}"/>'
            f'<path d="M6 12 a3 3 0 0 1 3 -3 h13 l4 4 h29 a3 3 0 0 1 3 3 v2 H6 Z" fill="{TAB_SHADE}" fill-opacity="0.35"/>'
            + behind
            + f'<path d="M4 23 a3 3 0 0 1 3 -3 h50 a3 3 0 0 1 3 3 v29 a4 4 0 0 1 -4 4 H8 a4 4 0 0 1 -4 -4 Z" fill="{FRONT}"/>'
            f'<path d="M4 23 a3 3 0 0 1 3 -3 h50 a3 3 0 0 1 3 3 v1.4 H4 Z" fill="{LIP}"/>'
            + front + over)


def emblem64(name):
    return glyph(name, 22, 28, 20, EMBLEM, 2.6)


def folder_small(n, t, emblem=None, peek=True):
    k = n / 16
    body = (f'<path d="M{1 * k} {3.5 * k} a{0.8 * k} {0.8 * k} 0 0 1 {0.8 * k} {-0.8 * k} h{3.6 * k} '
            f'l{1.2 * k} {1.2 * k} h{8 * k} a{0.8 * k} {0.8 * k} 0 0 1 {0.8 * k} {0.8 * k} v{9.6 * k} H{1 * k} Z" fill="{BACK}"/>')
    if peek and n >= 22:
        body += ears_px(t, 15, 7, n)
    body += (f'<rect x="{0.5 * k}" y="{5.5 * k}" width="{15 * k}" height="{9 * k}" rx="{1.1 * k}" fill="{FRONT}"/>'
             f'<rect x="{0.5 * k}" y="{5.5 * k}" width="{15 * k}" height="{0.75 * k}" fill="{LIP}"/>')
    if emblem:
        size = 7 if n == 16 else 10
        body += glyph(emblem, (n - size) / 2, 5.5 * k + (9 * k - size) / 2 + 0.4, size, EMBLEM, 1.3 if n == 16 else 1.6)
    return svg(body, n)


def quiet(name):
    """Folder with its emblem and Casper's ears peeking over the back."""
    return lambda t: svg(folder64(front=emblem64(name), behind=ears(t, 47, 13.2, 1.0)))


def f_folder(t):
    return svg(folder64(behind=head(t, 44, 14.5), over=paw(t, 39.5, 21.5) + paw(t, 48.5, 21.5)))


def f_home(t):
    return svg(folder64(front=emblem64("home"), behind=ears(t, 47, 13.2)))


def f_documents(t):
    page = (f'<path d="M20 4 h18 l6 6 v22 H20 Z" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/>'
            f'<path d="M38 4 v6 h6" fill="none" stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/>'
            + "".join(f'<path d="M24 {y} h{w}" stroke="{SLATE_LIGHT}" stroke-width="1.6" stroke-linecap="round"/>'
                      for y, w in ((13, 12), (17, 16), (21, 14))))
    return svg(folder64(front=emblem64("documents"), behind=page))


def f_downloads(t):
    return svg(folder64(front=emblem64("download"), behind=ears(t, 47, 13.2)))


def f_pictures(t):
    return svg(folder64(front=emblem64("pictures"), behind=ears(t, 47, 13.2)))


def f_music(t):
    # an ear between the notes
    return svg(folder64(front=emblem64("music"), behind=ears(t, 30, 13.2, 1.0)))


def f_videos(t):
    return svg(folder64(front=emblem64("videos"), behind=ears(t, 47, 13.2)))


def f_desktop(t):
    # Casper's ears over the top of the monitor
    return svg(folder64(front=emblem64("desktop") + ears(t, 32, 30.4, 0.55)))


def f_favorites(t):
    return svg(folder64(front=glyph("favorites", 22, 27, 20, ROSE, 0), behind=ears(t, 47, 13.2)))


def f_trash(t, full=False):
    body = (f'<path d="M15 20 h34 l-3.2 34 a4 4 0 0 1 -4 3.6 H22.2 a4 4 0 0 1 -4 -3.6 Z" fill="{SLATE}"/>'
            + "".join(f'<path d="M{x} 27 l{d} 24" stroke="{SLATE_DEEP}" stroke-opacity="0.55" stroke-width="2" '
                      'stroke-linecap="round"/>' for x, d in ((25, 0.6), (32, 0), (39, -0.6))))
    rim = f'<rect x="12" y="16" width="40" height="5.5" rx="2.5" fill="{SLATE_LIGHT}"/>'
    hole = f'<rect x="15" y="17.5" width="34" height="3" rx="1.5" fill="{SLATE_DEEP}"/>'
    if not full:   # Casper sits in the empty bin
        return svg(body + rim + hole + head(t, 32, 13.5, 0.95, eyes="open") + paw(t, 26, 18.6) + paw(t, 38, 18.6))
    paper = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1"/>'
                    for x, y, r in ((24, 15, 5), (33, 12, 6), (41, 15.5, 4.6)))
    # ... and knocks a paper ball off the edge
    ball = f'<circle cx="8" cy="52" r="4.2" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1"/>'
    return svg(paper + body + rim + ball + paw(t, 14.5, 18.4, 1.1))


# ---------------------------------------------------------------- apps, devices, actions
def a_terminal(t):
    return svg(f'<rect x="5" y="9" width="54" height="46" rx="5" fill="{SCREEN}"/>'
               f'<path d="M5 14 a5 5 0 0 1 5 -5 h44 a5 5 0 0 1 5 5 v2 H5 Z" fill="{SLATE_DEEP}"/>'
               + "".join(f'<circle cx="{x}" cy="12.6" r="1.4" fill="{SLATE_LIGHT}"/>' for x in (10.5, 15, 19.5))
               + f'<path d="M14 27 L22 33 L14 39 M26 41 H38" fill="none" stroke="{LED}" stroke-width="3.4" '
               'stroke-linecap="round" stroke-linejoin="round"/>')


def a_file_manager(t):
    cab = (f'<rect x="10" y="6" width="44" height="52" rx="4" fill="{BACK}"/>'
           f'<rect x="14" y="10" width="36" height="16" rx="2" fill="{FRONT}"/>'
           f'<rect x="28" y="15" width="8" height="3" rx="1.5" fill="{EMBLEM}"/>'
           f'<rect x="8" y="34" width="48" height="20" rx="3" fill="{FRONT}"/>'
           f'<rect x="8" y="34" width="48" height="2" fill="{LIP}"/>'
           f'<rect x="28" y="42" width="8" height="3" rx="1.5" fill="{EMBLEM}"/>')
    inside = f'<rect x="12" y="29" width="40" height="6" fill="{SLATE_DEEP}"/>'
    return svg(cab + inside + head(t, 25, 30.4, 0.8) + paw(t, 34, 34.6, 0.9) + cab[cab.index('<rect x="8"'):])


def silhouette(t, strokes, dots):
    """Coat shapes with one outline round the lot: every rim first, then every fill.
    strokes: [(points, width)], dots: [(cx, cy, r)]."""
    def d(pts):
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    out = []
    for colour, grow in (((t["rim"], 2.2),) if t["rim"] else ()) + ((t["coat"], 0),):
        out += [f'<path d="{d(p)}" fill="none" stroke="{colour}" stroke-width="{w + grow:.2f}" stroke-linecap="round" '
                'stroke-linejoin="round"/>' for p, w in strokes]
        out += [f'<circle cx="{x}" cy="{y}" r="{r + grow / 2:.2f}" fill="{colour}"/>' for x, y, r in dots]
    return "".join(out)


def a_preferences(t):
    # Casper stands up at the left and reaches for the gear with both front paws, just touching
    # its teeth like a toy; one short arc says it is turning
    gx, gy, g = 45.5, 27, 0.62
    teeth = "".join(f'<rect x="28.5" y="7" width="7" height="10" rx="1.5" fill="{SLATE}" transform="rotate({a} 32 32)"/>'
                    for a in range(0, 360, 45))
    gear = (f'<g transform="translate({gx - 32 * g:.2f} {gy - 32 * g:.2f}) scale({g})">'
            + teeth + f'<circle cx="32" cy="32" r="17" fill="{SLATE}"/><circle cx="32" cy="32" r="7.5" fill="{FRONT}"/>'
            f'<circle cx="32" cy="32" r="3.5" fill="{SLATE_DEEP}"/></g>')
    spin = (f'<path d="M{gx + 4:.1f} {gy - 18.5:.1f} A19 19 0 0 1 {gx + 14.5:.1f} {gy - 11:.1f}" fill="none" '
            f'stroke="{SLATE_LIGHT}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
    far_foot = (f'<path d="M9.5 56.2 L15 57.6" fill="none" stroke="{t["rim"] or t["shade"]}" stroke-width="5.4" '
                'stroke-linecap="round"/>' if t["rim"] else "") + \
               f'<path d="M9.5 56.2 L15 57.6" fill="none" stroke="{t["shade"]}" stroke-width="3.4" stroke-linecap="round"/>'
    body = silhouette(t, [
        ([(10, 51.5), (5, 54), (2.8, 48.5), (4.2, 42.5)], 3.0),      # tail, out behind and curling up
        ([(13, 49), (15.6, 41), (17.4, 33.5), (17.8, 29)], 9.0),     # torso and neck, upright, one piece up to the chin
        ([(14, 55.4), (21, 57.4)], 3.6),                            # near hind foot, flat on the floor
        ([(19.5, 35.5), (24.5, 32), (28.6, 29.6)], 3.2),              # front legs out from the chest, paws on the teeth
        ([(19, 39), (24, 37.2), (28.8, 36)], 3.2),
    ], [(13.2, 50.2, 6.4)])                                         # haunch
    detail = (f'<path d="M10.6 47.5 Q12.5 52.8 17.6 53.4" fill="none" stroke="{t["shade"]}" stroke-width="1.4" '
              'stroke-linecap="round"/>')
    floor = (f'<path d="M5 59.4 Q15 58 25 59.4" fill="none" stroke="{SLATE_LIGHT}" stroke-width="1.1" '
             'stroke-linecap="round" opacity="0.55"/>')
    return svg(gear + spin + floor + far_foot + body + detail + head(t, 17.6, 23.5, 0.64, eyes="open", tilt=10))


def a_search(t):
    return svg(f'<path d="M38.5 38.5 L54 54" stroke="{SLATE}" stroke-width="8" stroke-linecap="round"/>'
               f'<circle cx="27" cy="27" r="18" fill="{PAPER}" fill-opacity="0.92"/>'
               f'<circle cx="27" cy="27" r="18" fill="none" stroke="{SLATE}" stroke-width="5"/>'
               f'<ellipse cx="27" cy="27" rx="9.5" ry="8" fill="{EYE}"/>'
               f'<ellipse cx="27" cy="27" rx="2.4" ry="7.2" fill="{INK}"/>'
               f'<circle cx="30" cy="23.5" r="1.6" fill="#FFFFFF" fill-opacity="0.85"/>'
               '<path d="M15 16 a14 14 0 0 1 8 -5" fill="none" stroke="#FFFFFF" stroke-opacity="0.7" '
               'stroke-width="2.2" stroke-linecap="round"/>')


def d_drive(t, removable=False):
    if removable:
        dev = (f'<rect x="22" y="4" width="20" height="14" rx="2" fill="{SLATE_LIGHT}"/>'
               f'<rect x="27" y="8" width="3" height="4" fill="{SLATE_DEEP}"/><rect x="34" y="8" width="3" height="4" fill="{SLATE_DEEP}"/>'
               f'<rect x="16" y="16" width="32" height="44" rx="5" fill="{SLATE}"/>'
               f'<circle cx="32" cy="51" r="2.4" fill="{LED}"/>')
        return svg(dev)
    dev = (f'<rect x="6" y="28" width="52" height="26" rx="5" fill="{SLATE}"/>'
           f'<rect x="6" y="28" width="52" height="3" rx="1.5" fill="{SLATE_LIGHT}"/>'
           f'<rect x="13" y="40" width="26" height="3" rx="1.5" fill="{SLATE_DEEP}"/>'
           f'<circle cx="49" cy="41.5" r="2.4" fill="{LED}"/>')
    # Casper asleep on the warm drive: a loaf with his head at one end
    loaf = f'<path d="M22 29 Q22 17 36 17 Q50 17 50 29 Z" {coat(t)}/>'
    return svg(dev + loaf + head(t, 21, 22, 0.9, tilt=-8) + paw(t, 26, 27, 0.9))


# ---------------------------------------------------------------- file types
def page64(kind, glyph_svg, t, peek=True):
    edge = TYPE[kind]
    return svg((ears(t, 24, 10.5, 0.85) if peek else "")
               + f'<path d="M13 8 H40 L51 19 V59 a2 2 0 0 1 -2 2 H15 a2 2 0 0 1 -2 -2 Z" fill="{PAPER}" '
               f'stroke="{PAPER_EDGE}" stroke-width="1.2" stroke-linejoin="round"/>'
               f'<path d="M40 8 V17 a2 2 0 0 0 2 2 H51" fill="{CREAM_FOLD}" stroke="{PAPER_EDGE}" stroke-width="1.2" '
               'stroke-linejoin="round"/>'
               f'<rect x="13.6" y="53" width="36.8" height="7.4" rx="1.4" fill="{edge}"/>' + glyph_svg)


CREAM_FOLD = LIGHT["view_alt"]


def m_text(t):
    lines = "".join(f'<path d="M19 {y} h{w}" stroke="{SLATE_LIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
                    for y, w in ((26, 22), (32, 26), (38, 24), (44, 16)))
    return page64("text", lines, t)


def m_image(t):
    pic = (f'<rect x="18" y="24" width="28" height="22" rx="2" fill="{TYPE["image"]}" fill-opacity="0.18"/>'
           + glyph("pictures", 17, 22, 30, TYPE["image"], 2.4))
    return page64("image", pic, t)


def m_audio(t):
    return page64("audio", glyph("music", 19, 24, 26, TYPE["audio"], 2.6), t)


def m_video(t):
    return page64("video", glyph("videos", 18, 24, 28, TYPE["video"], 2.4), t)


def m_pdf(t):
    mark = (f'<path d="M20 29 h24 M20 35 h24 M20 41 h14" stroke="{SLATE_LIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<rect x="36" y="39" width="10" height="7" rx="1.5" fill="{TYPE["pdf"]}"/>')
    return page64("pdf", mark, t)


def m_script(t):
    return page64("script", glyph("development", 18, 25, 28, TYPE["script"], 2.6), t)


def m_archive(t):
    box = (f'<path d="M8 26 L32 18 L56 26 V50 L32 58 L8 50 Z" fill="{BACK}"/>'
           f'<path d="M32 34 L56 26 V50 L32 58 Z" fill="{EMBLEM}" fill-opacity="0.35"/>'
           f'<path d="M8 26 L32 34 L56 26" fill="none" stroke="{EMBLEM}" stroke-width="1.2"/>'
           f'<path d="M32 34 V58" stroke="{EMBLEM}" stroke-width="1.2"/>'
           f'<path d="M20 30 L20 37 L44 29 V22" fill="none" stroke="{LIP}" stroke-width="3"/>')
    # Casper in the box, as cats are
    return svg(head(t, 32, 18, 1.05, eyes="open") + box + paw(t, 26, 30, 1.0) + paw(t, 38, 30, 1.0))


# ---------------------------------------------------------------- small sizes
def small_page(n, kind, mark=""):
    k = n / 16
    return svg(f'<path d="M{3 * k} {1 * k} H{9.5 * k} L{13 * k} {4.5 * k} V{15 * k} H{3 * k} Z" fill="{PAPER}" '
               f'stroke="{PAPER_EDGE}" stroke-width="{0.5 * k:.2f}" stroke-linejoin="round"/>'
               f'<path d="M{9.5 * k} {1 * k} V{4.5 * k} H{13 * k}" fill="{CREAM_FOLD}" stroke="{PAPER_EDGE}" '
               f'stroke-width="{0.5 * k:.2f}" stroke-linejoin="round"/>'
               f'<rect x="{3.25 * k}" y="{12.6 * k}" width="{9.5 * k}" height="{2.15 * k}" fill="{TYPE[kind]}"/>' + mark, n)


def small_glyph(name, n, color, kind=None):
    size = 7 if n == 16 else 10
    y = (n - size) / 2 - (1 if n == 16 else 1.5)
    return glyph(name, (n - size) / 2, y, size, color, 1.2 if n == 16 else 1.5)


def small_trash(n, t, full=False):
    k = n / 16
    s = (f'<path d="M{3.5 * k} {4.5 * k} h{9 * k} l{-0.9 * k} {9.5 * k} H{4.4 * k} Z" fill="{SLATE}"/>'
         f'<rect x="{2.5 * k}" y="{3.2 * k}" width="{11 * k}" height="{2 * k}" rx="{0.8 * k}" fill="{SLATE_LIGHT}"/>')
    if full:
        s = "".join(f'<circle cx="{x * k}" cy="{y * k}" r="{r * k}" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="0.6"/>'
                    for x, y, r in ((6, 3, 1.8), (10, 2.6, 2))) + s
    elif n >= 22:
        s += ears_px(t, n / 2, 4.4, n)
    return svg(s, n)


def small_simple(n, t, what):
    k = n / 16
    if what == "terminal":
        return svg(f'<rect x="{1 * k}" y="{2 * k}" width="{14 * k}" height="{12 * k}" rx="{1.4 * k}" fill="{SCREEN}"/>'
                   f'<rect x="{1 * k}" y="{2 * k}" width="{14 * k}" height="{2.2 * k}" rx="{1 * k}" fill="{SLATE_DEEP}"/>'
                   f'<path d="M{3.5 * k} {7 * k} L{6 * k} {9 * k} L{3.5 * k} {11 * k} M{7.5 * k} {11 * k} H{11 * k}" '
                   f'fill="none" stroke="{LED}" stroke-width="{1.1 * k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>', n)
    if what == "files":
        return svg(f'<rect x="{2.5 * k}" y="{1 * k}" width="{11 * k}" height="{14 * k}" rx="{1 * k}" fill="{BACK}"/>'
                   f'<rect x="{3.5 * k}" y="{2 * k}" width="{9 * k}" height="{5 * k}" rx="{0.5 * k}" fill="{FRONT}"/>'
                   f'<rect x="{3.5 * k}" y="{8.5 * k}" width="{9 * k}" height="{5.5 * k}" rx="{0.5 * k}" fill="{FRONT}"/>'
                   f'<rect x="{6.5 * k}" y="{4 * k}" width="{3 * k}" height="{1 * k}" fill="{EMBLEM}"/>'
                   f'<rect x="{6.5 * k}" y="{10.8 * k}" width="{3 * k}" height="{1 * k}" fill="{EMBLEM}"/>', n)
    if what == "settings":
        teeth = "".join(f'<rect x="{6.6 * k}" y="{1 * k}" width="{2.8 * k}" height="{4 * k}" rx="{0.5 * k}" fill="{SLATE}" '
                        f'transform="rotate({a} {8 * k} {8 * k})"/>' for a in range(0, 360, 45))
        return svg(teeth + f'<circle cx="{8 * k}" cy="{8 * k}" r="{5 * k}" fill="{SLATE}"/>'
                   f'<circle cx="{8 * k}" cy="{8 * k}" r="{2.2 * k}" fill="{FRONT}"/>', n)
    if what == "search":
        return svg(f'<path d="M{10 * k} {10 * k} L{14 * k} {14 * k}" stroke="{SLATE}" stroke-width="{2.6 * k:.1f}" stroke-linecap="round"/>'
                   f'<circle cx="{6.8 * k}" cy="{6.8 * k}" r="{4.6 * k}" fill="{PAPER}" stroke="{SLATE}" stroke-width="{1.6 * k:.1f}"/>'
                   f'<ellipse cx="{6.8 * k}" cy="{6.8 * k}" rx="{2.6 * k}" ry="{2.2 * k}" fill="{EYE}"/>'
                   f'<ellipse cx="{6.8 * k}" cy="{6.8 * k}" rx="{0.7 * k}" ry="{1.9 * k}" fill="{INK}"/>', n)
    if what in ("drive", "removable"):
        if what == "removable":
            return svg(f'<rect x="{5.5 * k}" y="{1 * k}" width="{5 * k}" height="{3.5 * k}" fill="{SLATE_LIGHT}"/>'
                       f'<rect x="{4 * k}" y="{4 * k}" width="{8 * k}" height="{11 * k}" rx="{1.2 * k}" fill="{SLATE}"/>'
                       f'<circle cx="{8 * k}" cy="{12.4 * k}" r="{0.8 * k}" fill="{LED}"/>', n)
        return svg(f'<rect x="{1 * k}" y="{5 * k}" width="{14 * k}" height="{7 * k}" rx="{1.4 * k}" fill="{SLATE}"/>'
                   f'<rect x="{3 * k}" y="{8 * k}" width="{6 * k}" height="{1 * k}" fill="{SLATE_DEEP}"/>'
                   f'<circle cx="{12 * k}" cy="{8.5 * k}" r="{0.9 * k}" fill="{LED}"/>', n)
    if what == "archive":
        return svg(f'<path d="M{1.5 * k} {5 * k} L{8 * k} {2.5 * k} L{14.5 * k} {5 * k} V{12 * k} L{8 * k} {14.5 * k} '
                   f'L{1.5 * k} {12 * k} Z" fill="{BACK}"/>'
                   f'<path d="M{1.5 * k} {5 * k} L{8 * k} {7.5 * k} L{14.5 * k} {5 * k} M{8 * k} {7.5 * k} V{14.5 * k}" '
                   f'fill="none" stroke="{EMBLEM}" stroke-width="{0.6 * k:.2f}"/>', n)
    raise ValueError(what)


# ---------------------------------------------------------------- symbolic (16 px, ColorScheme-Text)
SYMBOLIC = {
    "folder-symbolic": "M1.5 3.5 h4 l1.5 1.5 h7.5 v8.5 h-13 Z M3.5 4.6 l1 -2.6 l1 2.6 M9.5 4.6 l1 -2.6 l1 2.6",
    "user-home-symbolic": "M2 8 L8 2.5 L14 8 M3.8 6.6 V13.8 H12.2 V6.6 M6.8 13.8 V10 H9.2 V13.8",
    "user-trash-symbolic": "M2.5 4 H13.5 M6 4 V2.5 H10 V4 M3.8 4 L4.6 14 H11.4 L12.2 4 M6.6 6.5 V11.5 M9.4 6.5 V11.5",
    "system-search-symbolic": "M6.8 2.2 A4.6 4.6 0 1 1 6.79 2.2 Z M10.2 10.2 L14 14",
}


def symbolic(d):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">\n'
            '<style id="current-color-scheme" type="text/css">.ColorScheme-Text { color:#232629; }</style>\n'
            f'<path class="ColorScheme-Text" d="{d}" fill="none" stroke="currentColor" stroke-width="1.3" '
            'stroke-linecap="round" stroke-linejoin="round"/>\n</svg>\n')


# ---------------------------------------------------------------- the set
# name: (context, 64 px drawing, small drawing(n, t), aliases)
def fs(emblem=None, peek=True):
    return lambda n, t: folder_small(n, t, emblem, peek)


ICONS = {
    "folder": ("places", f_folder, fs(), ["inode-directory", "folder-open"]),
    "folder-home": ("places", f_home, fs("home"), ["user-home"]),
    "folder-documents": ("places", f_documents, fs("documents"), []),
    "folder-downloads": ("places", f_downloads, fs("download"), ["folder-download"]),
    "folder-pictures": ("places", f_pictures, fs("pictures"), ["folder-images"]),
    "folder-music": ("places", f_music, fs("music"), []),
    "folder-videos": ("places", f_videos, fs("videos"), []),
    "folder-desktop": ("places", f_desktop, fs("desktop", False), ["user-desktop"]),
    "folder-favorites": ("places", f_favorites, fs("favorites"), ["folder-bookmark"]),
    "folder-git": ("places", quiet("git"), fs("git"), []),
    "folder-development": ("places", quiet("development"), fs("development"), ["folder-code"]),
    "folder-network": ("places", quiet("network"), fs("network"), ["folder-remote"]),
    "folder-cloud": ("places", quiet("cloud"), fs("cloud"), []),
    "folder-templates": ("places", quiet("templates"), fs("templates"), []),
    "folder-public": ("places", quiet("public"), fs("public"), ["folder-publicshare"]),
    "folder-locked": ("places", quiet("locked"), fs("locked"), ["folder-lock"]),
    "folder-temp": ("places", quiet("temp"), fs("temp"), []),
    "user-trash": ("places", f_trash, small_trash, []),
    "user-trash-full": ("places", lambda t: f_trash(t, True), lambda n, t: small_trash(n, t, True), []),
    "utilities-terminal": ("apps", a_terminal, lambda n, t: small_simple(n, t, "terminal"), ["org.kde.konsole"]),
    "system-file-manager": ("apps", a_file_manager, lambda n, t: small_simple(n, t, "files"), ["org.kde.dolphin"]),
    "preferences-system": ("apps", a_preferences, lambda n, t: small_simple(n, t, "settings"),
                           ["org.kde.systemsettings", "systemsettings"]),
    "system-search": ("actions", a_search, lambda n, t: small_simple(n, t, "search"), ["edit-find"]),
    "drive-harddisk": ("devices", d_drive, lambda n, t: small_simple(n, t, "drive"), ["drive-harddisk-root"]),
    "drive-removable-media": ("devices", lambda t: d_drive(t, True), lambda n, t: small_simple(n, t, "removable"),
                              ["drive-removable-media-usb", "media-removable"]),
    "text-x-generic": ("mimetypes", m_text, lambda n, t: small_page(n, "text", "".join(
        f'<path d="M{5 * n / 16} {y * n / 16} h{w * n / 16}" stroke="{SLATE_LIGHT}" stroke-width="{n / 16:.2f}"/>'
        for y, w in ((6.5, 5), (8.5, 6), (10.5, 4)))), ["text-plain", "text-x-readme"]),
    "image-x-generic": ("mimetypes", m_image, lambda n, t: small_page(n, "image", small_glyph("pictures", n, TYPE["image"])),
                        ["image-png", "image-jpeg", "image-svg+xml", "image-webp", "image-gif"]),
    "audio-x-generic": ("mimetypes", m_audio, lambda n, t: small_page(n, "audio", small_glyph("music", n, TYPE["audio"])),
                        ["audio-mpeg", "audio-x-wav", "audio-flac", "audio-ogg"]),
    "video-x-generic": ("mimetypes", m_video, lambda n, t: small_page(n, "video", small_glyph("videos", n, TYPE["video"])),
                        ["video-mp4", "video-x-matroska", "video-webm"]),
    "application-pdf": ("mimetypes", m_pdf, lambda n, t: small_page(n, "pdf",
                        f'<rect x="{7 * n / 16}" y="{8 * n / 16}" width="{4 * n / 16}" height="{3 * n / 16}" fill="{TYPE["pdf"]}"/>'),
                        []),
    "text-x-script": ("mimetypes", m_script, lambda n, t: small_page(n, "script", small_glyph("development", n, TYPE["script"])),
                      ["application-x-shellscript", "text-x-python", "text-x-csrc", "text-x-c++src",
                       "application-javascript", "text-x-java", "application-json", "text-html"]),
    "package-x-generic": ("mimetypes", m_archive, lambda n, t: small_simple(n, t, "archive"),
                          ["application-x-archive", "application-zip", "application-x-compressed-tar",
                           "application-x-tar", "application-x-7z-compressed", "application-x-xz-compressed-tar"]),
}
SYMBOLIC_CONTEXT = {"folder-symbolic": "places", "user-home-symbolic": "places", "user-trash-symbolic": "places",
                    "system-search-symbolic": "actions"}
CONTEXTS = {"places": "Places", "apps": "Applications", "devices": "Devices", "actions": "Actions",
            "mimetypes": "MimeTypes"}


def index_theme(meta, extra=None):
    """extra: {dir: {key: value}} for the Breeze icons copied in by keep_breeze()."""
    extra = extra or {}
    dirs = [f"{c}/{s}" for c in CONTEXTS for s in ("16", "22", "scalable")] + sorted(extra)
    out = [f"[Icon Theme]\nName={meta['name']}\nComment={meta['comment']}\nInherits={meta['inherits']}\n"
           f"Example=folder\nFollowsColorScheme=true\nDirectories={','.join(dirs)}\n"]
    for c, label in CONTEXTS.items():
        for s in ("16", "22"):
            out.append(f"\n[{c}/{s}]\nSize={s}\nContext={label}\nType=Fixed\n")
        out.append(f"\n[{c}/scalable]\nSize=64\nMinSize=32\nMaxSize=512\nContext={label}\nType=Scalable\n")
    for d in sorted(extra):
        out.append(f"\n[{d}]\n" + "".join(f"{k}={v}\n" for k, v in extra[d].items()))
    return "".join(out)


# ---------------------------------------------------------------- Breeze names we must not capture
# KDE's icon loader (KIconLoaderPrivate::findMatchingIcon in kiconthemes) finishes every fallback in
# a theme before it looks in the inherited one: "audio-volume-high" -> "audio-volume" -> "audio" ->
# "audio-x-generic". So a partial theme that ships audio-x-generic turns Breeze's speaker icons into
# a music file, folder-blue into our plain folder, and so on. For every Breeze name that would land
# on one of ours, we copy Breeze's own icon in, so the exact name is found first. Breeze icons are
# LGPL-3.0-or-later (credited in NOTICE). BREEZE_ICONS overrides where Breeze is read from.
MEDIA_TYPES = {"text", "application", "image", "audio", "inode", "video", "message", "model", "multipart",
               "x-content", "x-epoc"}
BREEZE_ICONS = Path(os.environ.get("BREEZE_ICONS", "/usr/share/icons"))
FALLBACK = "breeze"   # folder inside our theme that holds the copied Breeze icons


def lands_on(name, ours):
    """The icon of ours that KIconLoader picks for `name` inside our theme, or None (mirrors kiconthemes)."""
    generic, sym, cur = name.endswith("-x-generic"), name.endswith("-symbolic"), name
    while cur:
        if cur in ours:
            return cur
        if generic:
            return None
        if sym:
            cur = cur[:-len("-symbolic")]
            if cur in ours:
                return cur
        r = cur.rfind("-")
        if r > 1:
            cur = cur[:r]
            if cur.endswith("-x"):
                cur = cur[:-2]
            if sym:
                cur += "-symbolic"
        elif cur in MEDIA_TYPES:
            cur, generic = cur + "-x-generic", True
        else:
            return None
    return None


def breeze_index(theme):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(BREEZE_ICONS / theme / "index.theme", encoding="utf-8")
    return cp


def keep_breeze(root, sources):
    """Copy every Breeze icon that our names would otherwise capture. Returns {dir: index.theme keys}."""
    ours = {p.stem for p in root.rglob("*.svg")}
    where = {}   # name -> (theme, [relative dirs]) from the first theme that has it, as Plasma would
    for theme in sources:
        base = BREEZE_ICONS / theme
        if not (base / "index.theme").exists():
            sys.exit(f"Breeze icons not found at {base}: install breeze-icon-theme or set BREEZE_ICONS")
        for f in base.rglob("*.svg"):
            if f.stem in where and where[f.stem][0] != theme:
                continue
            where.setdefault(f.stem, (theme, []))[1].append(f.parent.relative_to(base).as_posix())
    extra, copied = {}, 0
    for name, (theme, dirs) in where.items():
        if name in ours or not lands_on(name, ours):
            continue
        idx = breeze_index(theme)
        for d in dirs:
            if not idx.has_section(d):
                continue
            dst = root / FALLBACK / d
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BREEZE_ICONS / theme / d / f"{name}.svg", dst / f"{name}.svg")
            extra[f"{FALLBACK}/{d}"] = dict(idx[d])
            copied += 1
    now = {p.stem for p in root.rglob("*.svg")}
    left = sorted(n for n in where if n not in now and lands_on(n, now))
    if left:
        sys.exit(f"{root.name}: still captured: {', '.join(left[:20])}")
    print(f"{root.name}: kept {copied} Breeze files for {len({p.stem for p in (root / FALLBACK).rglob('*.svg')})} names")
    return extra


def build(theme_id, meta):
    root = HERE / theme_id
    if root.exists():
        shutil.rmtree(root)
    t = cat(meta["dark"])
    for name, (ctx, big, small, aliases) in ICONS.items():
        for size, text in (("scalable", big(t)), ("22", small(22, t)), ("16", small(16, t))):
            d = root / ctx / size
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{name}.svg").write_text(text, encoding="utf-8")
            for a in aliases:
                (d / f"{a}.svg").symlink_to(f"{name}.svg")
    for name, d in SYMBOLIC.items():
        for size in ("16", "22", "scalable"):
            p = root / SYMBOLIC_CONTEXT[name] / size
            p.mkdir(parents=True, exist_ok=True)
            (p / f"{name}.svg").write_text(symbolic(d), encoding="utf-8")
    extra = keep_breeze(root, meta["breeze"])
    (root / "index.theme").write_text(index_theme(meta, extra), encoding="utf-8")


def main():
    # the old single-theme layout lived directly in icons/thumbs-and-paws/
    for old in ("places", "apps", "devices", "actions", "mimetypes", "index.theme"):
        p = HERE / old
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    for theme_id, meta in THEMES.items():
        build(theme_id, meta)
    print("wrote", ", ".join(f"icons/thumbs-and-paws/{k}" for k in THEMES))


if __name__ == "__main__":
    main()
