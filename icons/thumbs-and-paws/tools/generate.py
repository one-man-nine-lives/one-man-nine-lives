#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Generate the Thumbs & Paws icon themes: thumbs-and-paws (light) and thumbs-and-paws-dark.

Every icon is a normal, instantly recognisable icon. Casper appears only where a real cat would be
(at the door, in the box, in front of the screen, head first in the full bin); the rest have no cat.
Casper is the same cat as in Doorstep and Catnap (his head comes from sddm/doorstep/tools/casper_parts.py):
outlined in the light theme, no outline in the dark one. That outline is the only difference between
the two themes.

Sizes: scalable/ (drawn on a 64 canvas, used from 32 px up), 22/ and 16/ (on the pixel grid; where
the cat is left out so the icon stays clear). Symbolic icons use ColorScheme-Text and recolour themselves.
Colours: Tabby & Tweed palette only (color-scheme/tabby-and-tweed/tools/generate.py).

Run: python3 -I icons/thumbs-and-paws/tools/generate.py
"""
import configparser
import math
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
from generate import CASPER_DARK, CASPER_LIGHT, DARK, LIGHT, WINDOW_BUTTONS  # noqa: E402
sys.path.append(str(ROOT / "sddm" / "doorstep" / "tools"))
import casper_parts  # noqa: E402
sys.path.append(str(HERE / "tools"))
import system_icons  # noqa: E402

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
BLUE, TEAL = WINDOW_BUTTONS["keep_below"], WINDOW_BUTTONS["shade"]
RED = LIGHT["negative"]
TYPE = {"text": SLATE, "image": LIGHT["positive"], "audio": LIGHT["neutral"], "video": LIGHT["negative"],
        "pdf": LIGHT["negative"], "script": LIGHT["link"]}


def svg(body, n=64):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="0 0 {n} {n}">\n'
            f'{body}\n</svg>\n')


def inner(text):
    return text[text.index(">", text.index("<svg")) + 1:text.rindex("</svg>")]


# ---------------------------------------------------------------- Casper parts
def blend(a, b, u):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u):02X}" for i in (1, 3, 5))


def cat(dark):
    c = CASPER_DARK if dark else CASPER_LIGHT
    return dict(inside=blend(c["coat_shade"], PAPER_EDGE, 0.35), coat=c["coat"], shade=c["coat_shade"], rim=None if dark else c["rim"], dark=dark)


LINE = 1.1   # Casper's outline in the light theme: the same width on every part of every 64 px icon


def coat(t, width=LINE):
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
            + "".join(inner(f(st)) for f in layers).replace('stroke-width="2.5"', f'stroke-width="{LINE / sc:.2f}"') + "</g>")


def paw(t, cx, cy, k=1.0):
    """A front paw from above: rounded, toes marked by two short creases."""
    crease = t["rim"] or CASPER_DARK["coat_shade"]
    return (f'<path d="M{cx - 3.4 * k:.2f} {cy + 1.6 * k:.2f} q0 {-3.6 * k:.2f} {3.4 * k:.2f} {-3.6 * k:.2f} '
            f'q{3.4 * k:.2f} 0 {3.4 * k:.2f} {3.6 * k:.2f} q0 {1.2 * k:.2f} {-1.2 * k:.2f} {1.2 * k:.2f} '
            f'h{-4.4 * k:.2f} q{-1.2 * k:.2f} 0 {-1.2 * k:.2f} {-1.2 * k:.2f} Z" {coat(t)}/>'
            + "".join(f'<path d="M{cx + d * k:.2f} {cy + 2.6 * k:.2f} v{-1.5 * k:.2f}" stroke="{crease}" '
                      f'stroke-width="{0.6 * k:.2f}" stroke-linecap="round"/>' for d in (-1.1, 1.1)))


TOES = ((-5.3, -2.3, 1.35, 2.0, -24), (-2.1, -5.5, 1.45, 2.2, -7), (2.1, -5.5, 1.45, 2.2, 7), (5.3, -2.3, 1.35, 2.0, 24))


def paw_print(cx, cy, k, color):
    """A cat's paw print: a three-lobed main pad and four separate oval toes fanned round it."""
    pad = ("M0 -2.3 C1.8 -2.3 2.6 -0.8 3.8 0.5 C5.2 2 4.9 4.6 2.9 4.7 C1.8 4.75 1.1 4 0 4 C-1.1 4 -1.8 4.75 -2.9 4.7 "
           "C-4.9 4.6 -5.2 2 -3.8 0.5 C-2.6 -0.8 -1.8 -2.3 0 -2.3 Z")
    return (f'<g transform="translate({cx} {cy}) scale({k})" fill="{color}"><path d="{pad}"/>'
            + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({a} {x} {y})"/>' for x, y, rx, ry, a in TOES)
            + "</g>")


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
    "games": "M4.8 4.2 H11.2 C13 4.2 14 5.4 14.2 7.2 L14.7 10.8 C14.9 12.6 12.9 13.2 12 11.8 L10.9 10.2 H5.1 L4 11.8 "
             "C3.1 13.2 1.1 12.6 1.3 10.8 L1.8 7.2 C2 5.4 3 4.2 4.8 4.2 Z",
    "mail": "M2 3.8 H14 V12.4 H2 Z M2.4 4.4 L8 9 L13.6 4.4",
    "book": "M8 4.4 C6.4 3.2 4 3 2 3.4 V12.2 C4 11.8 6.4 12 8 13.2 C9.6 12 12 11.8 14 12.2 V3.4 C12 3 9.6 3.2 8 4.4 Z M8 4.4 V13",
    "phone": "M4.8 1.8 H11.2 V14.2 H4.8 Z M7.4 11.9 H8.6",
    "script": "M3 4 L7 8 L3 12 M8.6 12.4 H13.4",
    "print": "M4.4 6 V2.2 H11.6 V6 M4.4 11.4 H2.2 V6 H13.8 V11.4 H11.6 M4.4 9.2 H11.6 V14 H4.4 Z",
    "root": "M10.6 2.2 L5.4 13.8",
    "important": "M8 2.2 V9.4",
    "server": "M2.4 2.6 H13.6 V7 H2.4 Z M2.4 9 H13.6 V13.4 H2.4 Z M8.4 4.8 H11 M8.4 11.2 H11",
    "activities": "M2.6 2.6 H6.6 V6.6 H2.6 Z M9.4 2.6 H13.4 V6.6 H9.4 Z M2.6 9.4 H6.6 V13.4 H2.6 Z M9.4 9.4 H13.4 V13.4 H9.4 Z",
    "calculate": "M3.4 2 H12.6 V14 H3.4 Z M6 5 H10",
    "chart": "M2.4 2.4 V13.6 H13.8 M5.8 10.8 V8.4 M8.8 10.8 V4.8 M11.8 10.8 V6.6",
    "database": "M3 4 C3 1.6 13 1.6 13 4 C13 6.4 3 6.4 3 4 Z M3 4 V12 C3 14.4 13 14.4 13 12 V4 M3 8 C3 10.4 13 10.4 13 8",
    "package": "M2.4 5 L8 2 L13.6 5 V11 L8 14 L2.4 11 Z M2.4 5 L8 8 L13.6 5 M8 8 V14",
    "design": "M2.8 13.2 L3.6 9.8 L10.8 2.6 L13.4 5.2 L6.2 12.4 Z M9 4.4 L11.6 7",
    "extension": "M2.6 5.6 H5.4 A1.9 1.9 0 1 1 9 5.6 H11 V8 A1.9 1.9 0 1 1 11 11.4 V14 H2.6 Z",
    "globe": "M8 2 A6 6 0 1 1 7.99 2 Z M2.2 8 H13.8 M8 2 C4.6 5.6 4.6 10.4 8 14 C11.4 10.4 11.4 5.6 8 2",
    "language": "M3 13.2 L8 2.8 L13 13.2 M4.9 9.4 H11.1",
    "notes": "M2.6 2.6 H13.4 V9.6 L9.6 13.4 H2.6 Z M9.6 13.4 V9.6 H13.4 M5.4 6 H10.6",
    "podcast": "M6 3.8 A2 2 0 0 1 10 3.8 V7.4 A2 2 0 0 1 6 7.4 Z M3.4 7.4 A4.6 4.6 0 0 0 12.6 7.4 M8 12 V14.2",
    "presentation": "M1.8 2.6 H14.2 M3 2.6 V10.2 H13 V2.6 M8 10.2 V11.8 L5.4 14.2 M8 11.8 L10.6 14.2",
    "sign": "M2.2 9.6 C3.4 3.4 6.6 2 6 5.6 C5.4 9.4 3.8 11.2 5.8 9.6 C7.8 7.8 8 10.6 9.6 9.4 C10.8 8.4 11.6 9.8 13.8 9 M2.4 13.4 H13.6",
    "table": "M2.2 3 H13.8 V13 H2.2 Z M2.2 6.4 H13.8 M2.2 9.7 H13.8 M6.2 3 V13",
    "trash": "M3 4.4 H13 M6.2 4.4 V2.4 H9.8 V4.4 M4.2 4.4 L5 14 H11 L11.8 4.4",
    "unlocked": "M3.6 7.2 H12.4 V14 H3.6 Z M5.4 7.2 V4.6 A2.6 2.6 0 0 1 10.4 3.6",
    "build": "M2.8 13.2 L8.6 7.4 M6.4 4.4 L9 1.8 L14.2 7 L11.6 9.6 Z",
}
GLYPH_FILLS = {  # filled details on top of the stroked lines
    "games": '<circle cx="5.2" cy="7.2" r="1.15"/><circle cx="10.8" cy="7.2" r="1.15"/>',
    "important": '<circle cx="8" cy="13.2" r="1.3"/>',
    "server": '<circle cx="5" cy="4.8" r="0.9"/><circle cx="5" cy="11.2" r="0.9"/>',
    "calculate": "".join(f'<circle cx="{x}" cy="{y}" r="0.9"/>' for x in (6, 10) for y in (8.4, 11.4)),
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


def folder_small(n, t, emblem=None):
    k = n / 16
    body = (f'<path d="M{1 * k} {3.5 * k} a{0.8 * k} {0.8 * k} 0 0 1 {0.8 * k} {-0.8 * k} h{3.6 * k} '
            f'l{1.2 * k} {1.2 * k} h{8 * k} a{0.8 * k} {0.8 * k} 0 0 1 {0.8 * k} {0.8 * k} v{9.6 * k} H{1 * k} Z" fill="{BACK}"/>')
    body += (f'<rect x="{0.5 * k}" y="{5.5 * k}" width="{15 * k}" height="{9 * k}" rx="{1.1 * k}" fill="{FRONT}"/>'
             f'<rect x="{0.5 * k}" y="{5.5 * k}" width="{15 * k}" height="{0.75 * k}" fill="{LIP}"/>')
    if emblem:
        size = 7 if n == 16 else 10
        body += glyph(emblem, (n - size) / 2, 5.5 * k + (9 * k - size) / 2 + 0.4, size, EMBLEM, 1.3 if n == 16 else 1.6)
    return svg(body, n)


def plain(name):
    """Folder with its emblem only: no cat where a cat has no business."""
    return lambda t: svg(folder64(front=emblem64(name)))


def f_folder(t):
    return svg(folder64(behind=head(t, 44, 14.5), over=paw(t, 39.5, 21.5) + paw(t, 48.5, 21.5)))


def sitting(t, cx, floor, k=1.0):
    """Casper sitting, small: tail round his side, pear-shaped body, head on top (26 px tall at k=1)."""
    def q(x, y):
        return (cx + x * k, floor + y * k)
    body = silhouette(t, [(curve(q(3, -2), q(9, -0.6), q(11.5, -3), q(10, -7)), 2.8 * k), ([q(0, -6.4), q(0, -11)], 8.6 * k)],
                      [(*q(0, -5.4), 5.6 * k)])
    return body + head(t, *q(0, -15.5), 0.72 * k, eyes="open")


def f_home(t):
    # a cat waits at the door
    house = (f'<path d="M32 24.5 L17.5 37 a1.6 1.6 0 0 0 1 2.8 H20.5 V51 a1.5 1.5 0 0 0 1.5 1.5 H42 a1.5 1.5 0 0 0 1.5 -1.5 '
             f'V39.8 H45.5 a1.6 1.6 0 0 0 1 -2.8 Z" fill="{EMBLEM}" stroke="{EMBLEM}" stroke-width="1" stroke-linejoin="round"/>')
    return svg(folder64(front=house + sitting(t, 31.4, 52, 0.82)))


def f_desktop(t):
    # he sits in front of the screen you are trying to read
    monitor = (f'<rect x="16" y="26.5" width="32" height="20" rx="2" fill="none" stroke="{EMBLEM}" stroke-width="2.8"/>'
               f'<path d="M32 47 V51 M25 52 H39" stroke="{EMBLEM}" stroke-width="2.8" stroke-linecap="round"/>')
    return svg(folder64(front=monitor + sitting(t, 32, 53, 0.82)))


def f_documents(t):
    page = (f'<path d="M20 4 h18 l6 6 v22 H20 Z" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/>'
            f'<path d="M38 4 v6 h6" fill="none" stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/>'
            + "".join(f'<path d="M24 {y} h{w}" stroke="{SLATE_LIGHT}" stroke-width="1.6" stroke-linecap="round"/>'
                      for y, w in ((13, 12), (17, 16), (21, 14))))
    return svg(folder64(front=emblem64("documents"), behind=page))


def f_downloads(t):
    # a parcel has arrived
    box = (f'<rect x="20" y="5" width="24" height="20" rx="1.6" fill="{LIP}" stroke="{EMBLEM}" stroke-width="1.2"/>'
           f'<rect x="29" y="5" width="6" height="20" fill="{PAPER}" stroke="{EMBLEM}" stroke-width="0.8"/>')
    return svg(folder64(front=emblem64("download"), behind=box))


def f_pictures(t):
    # a photo print sticks out; of course it is of the cat
    photo = (f'<g transform="rotate(-5 32 14)"><rect x="18" y="2.5" width="28" height="26" rx="1.4" fill="{PAPER}" '
             f'stroke="{PAPER_EDGE}" stroke-width="1"/><rect x="20.5" y="5" width="23" height="20" fill="{LIGHT["positive"]}" '
             f'/></g>')
    return svg(folder64(front=emblem64("pictures"), behind=photo + head(t, 32, 14.2, 0.78, eyes="open", tilt=-5)))


def f_music(t):
    record = (f'<circle cx="32" cy="19" r="14.6" fill="{INK}" stroke="{SLATE}" stroke-width="1"/>'
              + "".join(f'<circle cx="32" cy="19" r="{r}" fill="none" stroke="{SLATE}" stroke-width="0.9"/>' for r in (12.4, 9.8))
              + f'<circle cx="32" cy="19" r="6" fill="{ROSE}"/><circle cx="32" cy="19" r="1.3" fill="{PAPER}"/>')
    return svg(folder64(front=emblem64("music"), behind=record))


def f_videos(t):
    # a clapperboard
    stripes = "".join(f'<path d="M{x} 6.4 h4.4 l-3 5.6 h-4.4 Z" fill="{PAPER}"/>' for x in (22.4, 30.4, 38.4, 46))
    clap = (f'<rect x="16" y="13" width="32" height="14" rx="1.5" fill="{SLATE_DEEP}"/>'
            f'<g transform="rotate(-7 17 12)"><rect x="16" y="6" width="33" height="6.4" rx="1.4" fill="{SLATE_DEEP}"/>{stripes}</g>')
    return svg(folder64(front=emblem64("videos"), behind=clap))


def f_favorites(t):
    # his favourite things: the wool and the fish treat
    ball = (f'<circle cx="20" cy="15.5" r="9.4" fill="{ROSE}"/>'
            f'<path d="M12.4 10.4 C17 9.4 24 13 27.6 20 M11 14 C16 13 21.4 16.6 24.4 23 M16.4 7 C21.4 7 27 11 29.2 15.4 '
            f'M14.6 22 C14.6 16 18 10 24.4 7.4" fill="none" stroke="{LIGHT["negative"]}" stroke-width="1.2" stroke-linecap="round"/>')
    fish = (f'<g transform="rotate(14 43 14)"><path d="M43 19.5 L38.6 25 H47.4 Z" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1" '
            f'stroke-linejoin="round"/><path d="M43 3.4 C48.6 8 48.6 16 43 21.4 C37.4 16 37.4 8 43 3.4 Z" fill="{PAPER}" '
            f'stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/><circle cx="44.6" cy="8.8" r="1" fill="{INK}"/>'
            f'<path d="M40.4 12.6 Q43 14.6 45.6 12.6 M40.6 16 Q43 18 45.4 16" fill="none" stroke="{PAPER_EDGE}" stroke-width="1" '
            'stroke-linecap="round"/></g>')
    return svg(folder64(front=glyph("favorites", 22, 27, 20, EMBLEM, 0), behind=ball + fish))


def crumpled(cx, cy, r):
    """A ball of scrunched-up paper: uneven corners and a few creases."""
    pts = [(-0.95, -0.2), (-0.6, -0.85), (0.05, -0.75), (0.6, -0.95), (1.0, -0.25), (0.8, 0.45), (0.95, 0.75), (0.2, 1.0),
           (-0.5, 0.8), (-0.9, 0.5)]
    d = " L".join(f"{cx + x * r:.2f} {cy + y * r:.2f}" for x, y in pts)
    def c(*q):
        return "M" + " L".join(f"{cx + x * r:.2f} {cy + y * r:.2f}" for x, y in q)
    creases = " ".join((c((-0.6, -0.85), (-0.2, -0.1), (0.6, -0.95)), c((-0.2, -0.1), (-0.5, 0.8)), c((-0.2, -0.1), (0.8, 0.45))))
    return (f'<path d="M{d} Z" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1" stroke-linejoin="round"/>'
            f'<path d="{creases}" fill="none" stroke="{PAPER_EDGE}" stroke-width="0.8" stroke-linejoin="round"/>')


def curve(p0, p1, p2, p3, n=14):
    """Points along a cubic, for silhouette()."""
    return [tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for u in (i / n for i in range(n + 1))]


def diving(t):
    """Casper head first in the bin: round rump, hind legs in the air, tail up."""
    feet = ((20.4, 7.6, -16), (43.6, 9.4, 18))
    body = silhouette(t, [
        (curve((32, 17), (31, 9.4), (37, 9.4), (34, 3.6)), 3.4),                      # tail
        (curve((27, 22), (22.5, 19), (21.4, 14), (20.8, 9)), 6.2),                # hind legs kicking
        (curve((37, 22), (41.5, 20), (42.8, 15), (43.3, 11)), 6.2),
    ], [(32, 24, 9.6), (27, 22, 6.6), (37, 22, 6.6)] + [(x, y, 3.9) for x, y, _ in feet])
    pads = "".join(f'<g transform="translate({x} {y}) rotate({a})"><ellipse cx="0" cy="1" rx="1.9" ry="1.4" fill="{ROSE}"/>'
                   + "".join(f'<circle cx="{dx}" cy="{-1.3 + abs(dx) * 0.35:.2f}" r="0.75" fill="{ROSE}"/>' for dx in (-1.9, 0, 1.9))
                   + "</g>" for x, y, a in feet)
    seam = f'<path d="M32 19.5 V26" stroke="{t["shade"]}" stroke-width="1.3" stroke-linecap="round"/>'
    return body + seam + pads


def f_trash(t, full=False):
    body = (f'<path d="M15 20 h34 l-3.2 34 a4 4 0 0 1 -4 3.6 H22.2 a4 4 0 0 1 -4 -3.6 Z" fill="{SLATE}"/>'
            + "".join(f'<path d="M{x} 27 l{d} 24" stroke="{SLATE_DEEP}" stroke-opacity="0.55" stroke-width="2" '
                      'stroke-linecap="round"/>' for x, d in ((25, 0.6), (32, 0), (39, -0.6))))
    rim = f'<rect x="12" y="16" width="40" height="5.5" rx="2.5" fill="{SLATE_LIGHT}"/>'
    hole = f'<rect x="15" y="17.5" width="34" height="3" rx="1.5" fill="{SLATE_DEEP}"/>'
    if not full:   # Casper sits in the empty bin
        return svg(body + rim + hole + head(t, 32, 13.5, 0.95, eyes="open") + paw(t, 26, 18.6) + paw(t, 38, 18.6))
    # so full that he has gone in head first; the bin is a little smaller to leave room for his legs
    small = f'<g transform="translate(6.4 11.52) scale(0.8)">{body}{rim}</g>'
    return svg(diving(t) + crumpled(21.4, 22.6, 4.4) + crumpled(42.8, 23, 4.2) + small + crumpled(8.5, 53.2, 4.8))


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


def silhouette(t, strokes, dots=(), paths=(), fill=None):
    """Coat shapes with one outline round the lot: every rim first, then every fill.
    strokes: [(points, width)], dots: [(cx, cy, r)], paths: closed shapes as path data."""
    def d(pts):
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    out = []
    for colour, grow in (((t["rim"], 2 * LINE),) if t["rim"] else ()) + ((fill or t["coat"], 0),):
        edge = f' stroke="{colour}" stroke-width="{grow}" stroke-linejoin="round"' if grow else ""
        out += [f'<path d="{p}" fill="{colour}"{edge}/>' for p in paths]
        out += [f'<path d="{d(p)}" fill="none" stroke="{colour}" stroke-width="{w + grow:.2f}" stroke-linecap="round" '
                'stroke-linejoin="round"/>' for p, w in strokes]
        out += [f'<circle cx="{x}" cy="{y}" r="{r + grow / 2:.2f}" fill="{colour}"/>' for x, y, r in dots]
    return "".join(out)


def placed(d, x, y, k=1.0, deg=0.0):
    """Path data (absolute M/L/C only) scaled by k, turned by deg and moved to (x, y)."""
    c, n = math.cos(math.radians(deg)) * k, math.sin(math.radians(deg)) * k
    return re.sub(r"(-?[\d.]+) (-?[\d.]+)", lambda m: f"{x + float(m[1]) * c - float(m[2]) * n:.2f} "
                  f"{y + float(m[1]) * n + float(m[2]) * c:.2f}", d)


def taper(pts, w0, w1):
    """Closed path along pts, w0 wide at the start narrowing to w1 at the end."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = math.hypot(bx - ax, by - ay)
        h = (w0 + (w1 - w0) * i / (len(pts) - 1)) / 2
        left.append((x - (by - ay) / n * h, y + (bx - ax) / n * h))
        right.append((x + (by - ay) / n * h, y - (bx - ax) / n * h))
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in left + right[::-1]) + " Z"


# Casper's head from the side, facing right, centred on (0, 0): round skull, short blunt muzzle, big ears
SIDE_SKULL = ("M-5.6 2.8 C-6.6 -1 -5 -5 -1.2 -5.8 C2 -6.4 4.6 -4.8 5.2 -1.9 C5.5 -1.2 6.6 -0.9 6.8 0.2 "
              "C6.9 1.2 6.5 1.8 6.3 2.6 C6 4.6 4 5.5 1.6 5.7 C-2 6 -4.6 5.2 -5.6 2.8 Z")
SIDE_EAR = "M-4.9 -2.8 C-5.2 -5.6 -4.9 -8.4 -4 -10.8 C-1.6 -9.6 0.6 -7.8 2 -5.2 Z"
SIDE_EAR_FAR = "M0.6 -5.4 C1.2 -7.4 2.4 -9.2 4 -10.4 C5 -8.4 5.2 -6 4.7 -3.4 Z"


def a_preferences(t):
    # Casper stretches up on his hind legs, as at a scratching post, and pushes a gear bigger than
    # himself round by one tooth; the arc says it is turning
    gx, gy, g = 41.5, 25, 0.74
    teeth = "".join(f'<rect x="28.5" y="7" width="7" height="10" rx="1.5" fill="{SLATE}" transform="rotate({a} 32 32)"/>'
                    for a in range(0, 360, 45))
    gear = (f'<g transform="translate({gx - 32 * g:.2f} {gy - 32 * g:.2f}) scale({g})">'
            + teeth + f'<circle cx="32" cy="32" r="17" fill="{SLATE}"/><circle cx="32" cy="32" r="7.5" fill="{FRONT}"/>'
            f'<circle cx="32" cy="32" r="3.5" fill="{SLATE_DEEP}"/></g>')
    spin = (f'<path d="M{gx - 1} {gy + 22} A22 22 0 0 0 {gx + 14.5} {gy + 16.6}" fill="none" '
            f'stroke="{SLATE_LIGHT}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
    hx, hy, hk, tilt = 14.2, 31.2, 0.98, -20
    # hind leg: full thigh, hock, then up on his toes
    leg = ("M6.2 45.6 C5.2 49.2 5.8 51.6 7.2 53.4 L9.2 57.4 C9.7 58.5 10.5 59 11.5 59 L14.6 59 C16.6 59 16.7 56.2 14.8 55.9 "
           "L12.9 55.5 C12.3 54.8 12 54.1 12 53.3 C15 51.8 16.6 49.4 16.4 45.6 Z")
    toes = "".join(f'<path d="M{x} 58.4 V57.3" stroke="{t["rim"] or t["inside"]}" stroke-width="0.55" stroke-linecap="round"/>'
                   for x in (13.2, 14.7))
    # left side, seen from inside: a darker coat, and the pads of the front paw
    far_leg = leg.replace("49.4 16.4 45.6 Z", "49.4 15.6 46.4 C14.4 43.6 11 42 6.2 45.6 Z")
    px, py = 28.2, 36.2
    far_arm = taper(curve((17.6, 41.4), (21, 41), (24.4, 39.6), (27, 37.2)), 5.0, 2.8)
    far = silhouette(t, [], dots=[(px, py, 2.5)], paths=[placed(far_leg, 4.4, -0.4), far_arm], fill=t["inside"])
    far += (f'<g transform="translate({px} {py}) rotate(38)"><ellipse cx="0" cy="0.7" rx="1.25" ry="0.95" fill="{ROSE}"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="0.52" fill="{ROSE}"/>' for x, y in ((-1.45, -0.6), (0, -1.15), (1.45, -0.6))) + "</g>")
    far += silhouette(t, [], paths=[placed(SIDE_EAR_FAR, hx, hy, hk, tilt)], fill=t["inside"])
    torso = ("M9.2 34 C8 38.4 6.4 42.2 6.2 45.8 C6.2 49.4 8.4 51.4 11 51.4 C14 51.4 16.2 49.4 16.4 46.2 "
             "C16.6 44.4 18.4 42.6 19 39.8 C19.4 37.6 19 35.4 18 33.6 Z")
    nx, ny = 26.4, 30.4
    near_arm = taper(curve((16.6, 38.8), (20.4, 38), (23.4, 35), (25.4, 31.8)), 5.8, 3.1)   # fuller at the shoulder
    body = silhouette(t, [
        (curve((7.8, 48.4), (3.6, 50), (2, 45.4), (4.4, 40.4)), 2.6),                        # tail
    ], dots=[(nx, ny, 2.4)], paths=[torso, leg, near_arm, placed(SIDE_SKULL, hx, hy, hk, tilt), placed(SIDE_EAR, hx, hy, hk, tilt)])
    body += toes + (f'<g transform="translate({nx} {ny}) rotate(38)">' + "".join(
        f'<path d="M{x} -2.2 V-0.9" stroke="{t["rim"] or t["inside"]}" stroke-width="0.55" stroke-linecap="round"/>' for x in (-0.8, 0.8)) + "</g>")
    face = (f'<g transform="translate({hx} {hy}) rotate({tilt}) scale({hk})">'
            f'<path d="M-3.8 -4 C-3.9 -5.8 -3.7 -7.4 -3.3 -8.8 C-1.9 -7.9 -0.7 -6.8 0.2 -5.6 Z" fill="{ROSE}" fill-opacity="0.5"/>'
            f'<ellipse cx="2.5" cy="-0.9" rx="1.75" ry="1.9" fill="{EYE}" stroke="{INK}" stroke-width="0.55"/>'
            f'<ellipse cx="3" cy="-0.9" rx="0.75" ry="1.45" fill="{INK}"/><circle cx="3.2" cy="-1.5" r="0.4" fill="{t["coat"]}"/>'
            f'<path d="M5.7 -0.7 L6.9 0 L6.3 1 Z" fill="{ROSE}" stroke="{ROSE}" stroke-width="0.4" stroke-linejoin="round"/>'
            f'<path d="M6.2 1.5 C5.8 2.6 4.8 2.9 3.9 2.4" fill="none" stroke="{INK}" stroke-width="0.55" stroke-linecap="round"/>'
            + "".join(f'<path d="{w}" fill="none" stroke="{SLATE_LIGHT}" stroke-width="0.45" stroke-linecap="round"/>'
                      for w in ("M3.6 1.5 L-3 1.2", "M3.6 2.1 L-2.6 3.4")) + "</g>")
    haunch = (f'<path d="M9.2 44.4 C13 43.6 15.4 46.4 13.8 50" fill="none" stroke="{t["inside"]}" stroke-width="0.9" '
              'stroke-linecap="round"/>')
    floor = f'<path d="M5 60.6 H23" fill="none" stroke="{SLATE_LIGHT}" stroke-width="1" stroke-linecap="round" opacity="0.5"/>'
    return svg(spin + floor + gear + far + body + haunch + face)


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
    loaf = "M22 29 Q22 17 36 17 Q48.4 17 50.6 24 Q52 29 47.6 29 Z"
    # asleep, tail wrapped round his side on the warm lid, the tip by his paws
    crease = (f'<path d="M49.4 21.2 C48.8 24 46.6 25 43 25 C39.6 25 37 24.7 34.2 24.3 C31.6 24 31 27 33.2 28" fill="none" '
              f'stroke="{t["rim"] or t["inside"]}" stroke-width="{LINE}" stroke-linecap="round"/>')
    return svg(dev + silhouette(t, [], paths=[loaf]) + crease + head(t, 21, 22, 0.9, tilt=-8) + paw(t, 26, 27, 0.9))


def sitting_front(t, cx, floor, k=1.0):
    """Casper sitting and facing us: both front paws together in front, haunches either side, tail round him."""
    def q(x, y):
        return (cx + x * k, floor + y * k)
    # haunches are only the outer outline; the two front legs come down in front and end in proper paws
    body = silhouette(t, [(curve(q(5.4, -1.8), q(12, -0.4), q(14, -4.4), q(10.8, -8.4)), 2.7 * k)], paths=[placed(
        "M-4.2 -14 C-4.6 -11 -7.6 -8.4 -8.2 -4.6 C-8.6 -1.6 -7.4 -0.2 -5.6 -0.2 L5.6 -0.2 C7.4 -0.2 8.6 -1.6 8.2 -4.6 "
        "C7.6 -8.4 4.6 -11 4.2 -14 Z", cx, floor, k)])
    legs = placed("M-4.3 -7.6 C-3.9 -5.6 -4.3 -3.8 -4.5 -2 M4.3 -7.6 C3.9 -5.6 4.3 -3.8 4.5 -2 M0 -5.8 L0 -1.6", cx, floor, k)
    return (body + f'<path d="{legs}" fill="none" stroke="{t["rim"] or t["inside"]}" stroke-width="{LINE * 0.85:.2f}" stroke-linecap="round"/>'
            + paw(t, *q(-2.5, -0.9), 0.78 * k) + paw(t, *q(2.5, -0.9), 0.78 * k) + head(t, *q(0, -17.6), 0.84 * k, eyes="open"))


def bubble(text_path, cx, cy, r, fill, stroke, width):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
            f'<path d="{text_path}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def a_browser(t):
    # the world is a ball of wool: the strands run along its meridians and parallels, and one has come loose
    deep, light = blend(BLUE, INK, 0.42), blend(BLUE, PAPER, 0.45)
    cx, cy, r = 32, 29.5, 25.5
    def meridian(w):
        return f"M{cx} {cy - r} A{abs(w):.2f} {r} 0 0 {1 if w > 0 else 0} {cx} {cy + r}"
    def parallel(y, bend):
        x = math.sqrt(r * r - y * y)
        return f"M{cx - x:.2f} {cy + y:.2f} Q{cx} {cy + y + bend:.2f} {cx + x:.2f} {cy + y:.2f}"
    winds = " ".join(meridian(w) for w in (-21.5, -17.5, -9.5, -5.5, 5.5, 9.5, 17.5, 21.5))
    bands = [(-14, 5), (0, 0), (14, -5)]
    belt = "".join(f'<path d="{" ".join(parallel(y + d, b) for d in (-2.4, 0, 2.4))}" fill="none" stroke="{c}" stroke-width="{w}"/>'
                   for y, b in bands for c, w in ((deep, 3.6), (light, 1.5)))
    return svg(f'<path d="M47 49 C53 54 59 52 58 57 C57 60.6 46 60 36 60 C24 60 18 57.4 8 59.6" fill="none" stroke="{deep}" stroke-width="2.6" stroke-linecap="round"/>'
               f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUE}"/>'
               f'<path d="{winds}" fill="none" stroke="{deep}" stroke-width="1.3"/>' + belt
               + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{deep}" stroke-width="1.4"/>')


def a_mail(t):
    # Casper has posted himself
    back = (f'<path d="M5 27 L30 7.4 a3.2 3.2 0 0 1 4 0 L59 27 V40 H5 Z" fill="{BLUE}" stroke="{PAPER_EDGE}" stroke-width="1.2" stroke-linejoin="round"/>')
    front = (f'<path d="M5 27 L32 45 L59 27 V54 a3.5 3.5 0 0 1 -3.5 3.5 H8.5 a3.5 3.5 0 0 1 -3.5 -3.5 Z" fill="{PAPER}" '
             f'stroke="{PAPER_EDGE}" stroke-width="1.2" stroke-linejoin="round"/>'
             f'<path d="M7 56 L25.6 41.2 M57 56 L38.4 41.2" fill="none" stroke="{PAPER_EDGE}" stroke-width="1.2" stroke-linecap="round"/>')
    chest = silhouette(t, [([(32, 34), (32, 44)], 13)])
    return svg(back + chest + head(t, 32, 26, 1.25, eyes="open") + front + paw(t, 22, 37.2, 1.15) + paw(t, 42, 37.2, 1.15))


def a_calculator(t):
    # the buttons are the pads of a paw; the display shows his lives
    k, cx, cy = 2.4, 32, 45
    def at(x, y):
        return cx + x * k, cy + y * k
    marks = ""
    for (x, y), m in zip((at(x, y) for x, y, *_ in TOES), "+-x/"):
        r = 1.7
        d = {"+": f"M{x - r} {y} H{x + r} M{x} {y - r} V{y + r}", "-": f"M{x - r} {y} H{x + r}",
             "x": f"M{x - 1.4} {y - 1.4} L{x + 1.4} {y + 1.4} M{x + 1.4} {y - 1.4} L{x - 1.4} {y + 1.4}",
             "/": f"M{x - 1.2} {y + 1.8} L{x + 1.2} {y - 1.8}"}[m]
        marks += f'<path d="{d}" stroke="{INK}" stroke-width="1.2" stroke-linecap="round"/>'
    marks += f'<path d="M28.8 47 H35.2 M28.8 50.6 H35.2" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
    return svg(f'<rect x="11" y="4" width="42" height="56" rx="5" fill="{SLATE}"/>'
               f'<rect x="16" y="9" width="32" height="13" rx="2" fill="{LED}"/>'
               f'<path d="M43.6 14.6 A2.4 2.4 0 1 1 38.8 14.6 A2.4 2.4 0 1 1 43.6 14.6 C43.6 17.4 42.8 18.8 40.6 19.2" fill="none" '
               f'stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>' + paw_print(cx, cy, k, ROSE) + marks)


def a_calendar(t):
    # a paw print marks the day
    days = "".join(f'<rect x="{x - 2.4}" y="{y - 2.4}" width="4.8" height="4.8" rx="1.2" fill="{SLATE_LIGHT}" fill-opacity="0.7"/>'
                   for y in (30.5, 40.5, 50.5) for x in (16, 26.6, 37.4, 48) if not (y > 35 and x > 30))
    return svg(f'<rect x="7" y="9" width="50" height="50" rx="5" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1.2"/>'
               f'<path d="M7 23 V14 a5 5 0 0 1 5 -5 H52 a5 5 0 0 1 5 5 V23 Z" fill="{RED}"/>'
               + "".join(f'<rect x="{x}" y="4" width="4.4" height="11" rx="2.2" fill="{SLATE_LIGHT}"/>' for x in (17, 42.6))
               + days + paw_print(43, 47.4, 1.75, FRONT))


def a_discover(t):
    # any bag left open has a cat in it
    deep = blend(TEAL, INK, 0.4)
    handle = f'<path d="M15 30 V17 a11 11 0 0 1 11 -11 H38 a11 11 0 0 1 11 11 V30" fill="none" stroke="{deep}" stroke-width="3"/>'
    bag = (f'<path d="M10 31 H54 L57 55.6 a3.4 3.4 0 0 1 -3.4 3.9 H10.4 a3.4 3.4 0 0 1 -3.4 -3.9 Z" fill="{TEAL}"/>'
           f'<path d="M10 31 H54 L54.4 34.4 H9.6 Z" fill="{deep}" fill-opacity="0.35"/>')
    return svg(handle + head(t, 32, 22.6, 1.4, eyes="open") + bag + paw(t, 22.6, 31.6, 1.2) + paw(t, 41.4, 31.6, 1.2)
               + paw_print(32, 50, 1.5, PAPER))


def a_screenshot(t):
    # a camera in the capture frame; the lens is his eye
    corners = "M12 21 V16.5 H16.5 M47.5 16.5 H52 V21 M52 38 V42.5 H47.5 M16.5 42.5 H12 V38"
    return svg(f'<path d="M26 50 H38 L40 57 H24 Z" fill="{SLATE}"/><rect x="18" y="55.5" width="28" height="3.5" rx="1.7" fill="{SLATE_LIGHT}"/>'
               f'<rect x="4" y="8" width="56" height="43" rx="4.5" fill="{SLATE}"/><rect x="7" y="11" width="50" height="37" rx="2.4" fill="{SCREEN}"/>'
               f'<path d="{corners}" fill="none" stroke="{FRONT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="M20 24.4 H25.4 L27.4 20.8 H36.6 L38.6 24.4 H44 a2.4 2.4 0 0 1 2.4 2.4 V37 a2.4 2.4 0 0 1 -2.4 2.4 H20 a2.4 2.4 0 0 1 -2.4 -2.4 V26.8 a2.4 2.4 0 0 1 2.4 -2.4 Z" fill="{PAPER}"/>'
               f'<circle cx="32" cy="31" r="6.8" fill="{INK}"/><circle cx="32" cy="31" r="5.2" fill="{EYE}"/>'
               f'<ellipse cx="32" cy="31" rx="1.5" ry="4.3" fill="{INK}"/><circle cx="33.8" cy="28.8" r="0.9" fill="{PAPER}"/>'
               f'<circle cx="42.6" cy="28" r="1.2" fill="{ROSE}"/>')


QUESTION = "M{x0} {y0} C{x0} {y1} {x2} {y1} {x2} {y2} C{x2} {y3} {cx} {y4} {cx} {y5}"


def question(cx, cy, k, color, width):
    d = QUESTION.format(x0=cx - 3 * k, y0=cy - 2.6 * k, y1=cy - 7 * k, x2=cx + 3 * k, y2=cy - 2.8 * k, y3=cy - 0.6 * k,
                        cx=cx, y4=cy - 0.6 * k, y5=cy + 1.8 * k)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy + 5.2 * k}" r="{width * 0.6:.2f}" fill="{color}"/>')


def a_help(t):
    # the head tilt every cat gives a question
    return svg(head(t, 27, 41, 1.95, eyes="open", tilt=-14)
               + f'<path d="M50 4 a11 11 0 1 1 -5.4 20.6 L39.6 27 L41 21.4 A11 11 0 0 1 50 4 Z" fill="{BLUE}"/>'
               + question(50, 15.4, 1.0, INK, 2.4))


def s_warning(t):
    # back arched, tail like a bottle brush
    def brush(pts, w0, w1):
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            n, u = math.hypot(bx - ax, by - ay), i / (len(pts) - 1)
            h = (w0 + (w1 - w0) * math.sin(math.pi * min(1, 0.12 + u * 0.8)) ** 0.8) / 2 * (1 if i % 2 else 0.8)
            left.append((x - (by - ay) / n * h, y + (bx - ax) / n * h))
            right.append((x + (by - ay) / n * h, y - (bx - ax) / n * h))
        tip = (pts[-1][0] * 1.6 - pts[-2][0] * 0.6, pts[-1][1] * 1.6 - pts[-2][1] * 0.6)
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in left + [tip] + right[::-1]) + " Z"
    sign = (f'<path d="M32 9 L57 54 H7 Z" fill="{FRONT}" stroke="{FRONT}" stroke-width="8" stroke-linejoin="round"/>')
    # far legs start inside the body, so they hang from it; every leg ends in a paw pointing forward
    far = silhouette(t, [], paths=[
        "M25 34 L33 33.6 C31.6 38 31 43 31.2 48.4 C31.2 50.2 30.6 51 29.6 51 L26 51 C23.8 51 23.8 48.2 25.8 47.9 L27.2 47.6 C27.2 43 26.4 38 25 34 Z",
        "M34 32 L45 34 C43.6 38 42.4 41 42.8 43.6 C43.2 45.4 42.2 47 41.8 49 C41.6 50.4 41 51 40 51 L36.6 51 C34.4 51 34.4 48.2 36.4 47.9 "
        "L37.6 47.6 C38 45.8 37.4 44.6 36.6 43.2 C35.2 40.6 34.4 36.6 34 32 Z"], fill=t["inside"])
    cat_ = ("M17 37 C17.6 33 19.6 30.6 21.4 28.8 L21.8 26.4 L24.2 26.8 L25.2 24.4 L27.6 25.4 L29.2 23 L31.2 24.6 L33.4 22.6 L35 24.8 "
            "L37.8 23.8 L38.8 26.2 L41.4 26 L41.8 28.4 C46 31 48.6 34.6 48.8 38.8 C48.9 41.4 48 43 48.6 45 C49.1 46.6 47.9 48.2 47.6 50.4 "
            "C47.5 51.9 46.9 52.6 45.8 52.6 L41.8 52.6 C39.4 52.6 39.4 49.5 41.6 49.2 L43 48.9 C43.4 47 43 45.8 41.8 44.4 C39.8 42 40 38.8 37.8 36.8 "
            "C35.6 35 31 35 28.6 37 C26.4 39 25.4 41.6 25 44.4 C24.8 46.4 24.9 48.4 24.9 50.4 C24.9 51.9 24.2 52.6 23.2 52.6 "
            "L18.8 52.6 C16.4 52.6 16.4 49.5 18.6 49.2 L20.2 48.9 C20.4 45 19.6 42 18 40 Z")
    body = silhouette(t, [], paths=[cat_, brush(curve((44.6, 33), (50, 31), (52.6, 20), (51.4, 7), 10), 3.6, 10.4)])
    body += line("M18.5 52 V50.8 M20.5 52 V50.8 M41.5 52 V50.8 M43.5 52 V50.8", t["rim"] or t["inside"], 0.7)
    body += line("M41.4 34.6 C39.6 37 40 40 42 42.4", t["inside"], 1)
    return svg(sign + far + body + head(t, 19.6, 35.4, 0.82, eyes="open"))


def s_error(t):
    # who pushed the cup over? the prints lead away
    mug = (f'<path d="M30 25 C30 15.5 43 15.5 43 25" fill="none" stroke="{PAPER_EDGE}" stroke-width="5.4"/>'
           f'<path d="M30 25 C30 15.5 43 15.5 43 25" fill="none" stroke="{PAPER}" stroke-width="3"/>'
           f'<path d="M18 23 H42 C48 23 50 29 50 36 C50 43 48 49 42 49 H18 Z" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1.2"/>'
           f'<path d="M30 23.6 V48.4 M35 23.6 V48.4" stroke="{FRONT}" stroke-width="2.4"/>'
           f'<ellipse cx="18" cy="36" rx="5.4" ry="13" fill="{PAPER}" stroke="{PAPER_EDGE}" stroke-width="1.2"/>'
           f'<ellipse cx="17.6" cy="37" rx="3.6" ry="10.4" fill="{EMBLEM}"/>')
    spill = (f'<path d="M15.6 44 C15 50 12 52.4 7 53 C2.6 53.6 3 58.6 9 58.8 C16 59 18 57.6 25 58.6 C32 59.6 42 59.4 42.4 56 '
             f'C42.6 53 34 53.4 28 52.6 C22.6 52 20 50 19.6 45 Z" fill="{EMBLEM}"/>')
    prints = "".join(f'<g transform="rotate({a} {x} {y})">{paw_print(x, y, 0.62, EMBLEM)}</g>' for x, y, a in ((50.4, 56.4, 62), (59.4, 49.4, 30)))
    badge = bubble("M43.2 10.2 L53.2 20.2 M53.2 10.2 L43.2 20.2", 48.2, 15.2, 12.4, RED, PAPER, 3.6)
    return svg(mug + spill + prints + badge)


def s_password(t):
    # nobody gets past the guard
    lock = (f'<path d="M14 30 V19 a12 12 0 0 1 24 0 V30" fill="none" stroke="{SLATE_LIGHT}" stroke-width="5.6"/>'
            f'<rect x="5" y="27" width="42" height="32" rx="5" fill="{FRONT}"/><path d="M5 32 a5 5 0 0 1 5 -5 H42 a5 5 0 0 1 5 5 Z" fill="{LIP}"/>'
            f'<circle cx="20" cy="41" r="4" fill="{EMBLEM}"/><path d="M20 42 V50" stroke="{EMBLEM}" stroke-width="3.8" stroke-linecap="round"/>')
    return svg(lock + sitting_front(t, 44.4, 59, 1.24))


def tiny(body):
    """Small drawing on a 16 unit grid."""
    return lambda n, t: svg(f'<g transform="scale({n / 16:g})">{body(t) if callable(body) else body}</g>', n)


def line(d, color, width):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


TINY = {
    "browser": f'<circle cx="8" cy="8" r="7" fill="{BLUE}"/>'
               + line("M8 1.4 C4.4 5 4.4 11 8 14.6 C11.6 11 11.6 5 8 1.4 M1.4 8 H14.6", blend(BLUE, INK, 0.5), 1),
    "mail": f'<rect x="1" y="3" width="14" height="10.5" rx="1.2" fill="{PAPER}" stroke="{SLATE_LIGHT}" stroke-width="0.8"/>'
            f'<path d="M1.2 3.8 L8 9.4 L14.8 3.8 a1 1 0 0 0 -1 -0.8 H2.2 a1 1 0 0 0 -1 0.8 Z" fill="{BLUE}"/>',
    "calculator": f'<rect x="2" y="1" width="12" height="14" rx="1.4" fill="{SLATE}"/><rect x="3.5" y="2.5" width="9" height="3" fill="{LED}"/>'
                  + "".join(f'<rect x="{x}" y="{y}" width="2.2" height="2" rx="0.6" fill="{ROSE}"/>' for x in (3.5, 6.9, 10.3) for y in (7.4, 11)),
    "calendar": f'<rect x="1.5" y="2" width="13" height="13" rx="1.3" fill="{PAPER}" stroke="{SLATE_LIGHT}" stroke-width="0.8"/>'
                f'<path d="M1.1 6 V3.2 a1.6 1.6 0 0 1 1.6 -1.6 H13.3 a1.6 1.6 0 0 1 1.6 1.6 V6 Z" fill="{RED}"/>' + paw_print(8, 11.6, 0.62, SLATE),
    "discover": line("M5 6 V4.4 a3 3 0 0 1 6 0 V6", blend(TEAL, INK, 0.4), 1.2)
                + f'<path d="M2.5 5.5 H13.5 L14.3 14 a1 1 0 0 1 -1 1 H2.7 a1 1 0 0 1 -1 -1 Z" fill="{TEAL}"/>' + paw_print(8, 11.4, 0.62, PAPER),
    "screenshot": f'<rect x="0.6" y="1.6" width="14.8" height="12.8" rx="1.6" fill="{SLATE}"/><rect x="1.6" y="2.6" width="12.8" height="10.8" rx="0.8" fill="{SCREEN}"/>'
                  + line("M3 6 V4 H5 M11 4 H13 V6 M13 10 V12 H11 M5 12 H3 V10", FRONT, 1)
                  + f'<circle cx="8" cy="8" r="2.4" fill="{EYE}"/><ellipse cx="8" cy="8" rx="0.7" ry="1.9" fill="{INK}"/>',
    "help": f'<circle cx="8" cy="8" r="7" fill="{BLUE}"/>' + question(8, 7.8, 0.82, INK, 1.6),
    "warning": f'<path d="M8 2.2 L14 13.4 H2 Z" fill="{FRONT}" stroke="{FRONT}" stroke-width="2" stroke-linejoin="round"/>'
               + line("M8 5.6 V9", INK, 1.6) + f'<circle cx="8" cy="11.8" r="0.95" fill="{INK}"/>',
    "error": f'<circle cx="8" cy="8" r="7" fill="{RED}"/>' + line("M5.4 5.4 L10.6 10.6 M10.6 5.4 L5.4 10.6", PAPER, 1.7),
    "password": line("M4.8 8 V5 a3.2 3.2 0 0 1 6.4 0 V8", SLATE_LIGHT, 1.7)
                + f'<rect x="2.5" y="7" width="11" height="8" rx="1.3" fill="{FRONT}"/><circle cx="8" cy="10.2" r="1.1" fill="{EMBLEM}"/>'
                + line("M8 10.4 V12.6", EMBLEM, 1.1),
}


# ---------------------------------------------------------------- file types
def page64(kind, glyph_svg):
    edge = TYPE[kind]
    return svg(f'<path d="M13 8 H40 L51 19 V59 a2 2 0 0 1 -2 2 H15 a2 2 0 0 1 -2 -2 Z" fill="{PAPER}" '
               f'stroke="{PAPER_EDGE}" stroke-width="1.2" stroke-linejoin="round"/>'
               f'<path d="M40 8 V17 a2 2 0 0 0 2 2 H51" fill="{CREAM_FOLD}" stroke="{PAPER_EDGE}" stroke-width="1.2" '
               'stroke-linejoin="round"/>'
               f'<rect x="13.6" y="53" width="36.8" height="7.4" rx="1.4" fill="{edge}"/>' + glyph_svg)


CREAM_FOLD = LIGHT["view_alt"]


def m_text(t):
    lines = "".join(f'<path d="M19 {y} h{w}" stroke="{SLATE_LIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
                    for y, w in ((26, 22), (32, 26), (38, 24), (44, 16)))
    return page64("text", lines)


def m_image(t):
    # a picture of the cat
    pic = (f'<rect x="18" y="23" width="28" height="25" rx="2" fill="{TYPE["image"]}"/>' + head(t, 32, 37.6, 0.98, eyes="open"))
    return page64("image", pic)


def m_audio(t):
    return page64("audio", glyph("music", 19, 24, 26, TYPE["audio"], 2.6))


def m_video(t):
    return page64("video", glyph("videos", 18, 24, 28, TYPE["video"], 2.4))


def m_pdf(t):
    mark = (f'<path d="M20 29 h24 M20 35 h24 M20 41 h14" stroke="{SLATE_LIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<rect x="36" y="39" width="10" height="7" rx="1.5" fill="{TYPE["pdf"]}"/>')
    return page64("pdf", mark)


def m_script(t):
    return page64("script", glyph("development", 18, 25, 28, TYPE["script"], 2.6))


def open_box(cat_svg="", paws=""):
    """An open cardboard box seen from the front: back wall, side flaps, then the front panel over the cat."""
    return (f'<path d="M12 35 L17 28 H47 L52 35 V42 H12 Z" fill="{EMBLEM}"/>'
            f'<path d="M12 35 L17 28 L8 23.5 L2.5 30 Z" fill="{LIP}"/><path d="M52 35 L47 28 L56 23.5 L61.5 30 Z" fill="{LIP}"/>'
            + cat_svg +
            f'<path d="M12 35 H52 V57 a2.5 2.5 0 0 1 -2.5 2.5 H14.5 a2.5 2.5 0 0 1 -2.5 -2.5 Z" fill="{FRONT}"/>'
            f'<path d="M12 35 H52 L54.5 41.5 H9.5 Z" fill="{LIP}"/><path d="M9.5 41.5 H54.5" stroke="{BACK}" stroke-width="1.2"/>'
            f'<rect x="28.5" y="42.1" width="7" height="17.4" fill="{BACK}" fill-opacity="0.75"/>' + paws)


def m_archive(t):
    # if it fits, he sits
    return svg(open_box(head(t, 32, 23.5, 1.5, eyes="open"), paw(t, 24.5, 35.4, 1.25) + paw(t, 39.5, 35.4, 1.25)))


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
    if full:   # hind legs and tail out of the top
        line = "M{} {} L{} {} M{} {} L{} {} M{} {} L{} {}".format(
            *(v * k for v in (6.4, 4, 4.6, 1.2, 9.6, 4, 11.4, 1.2, 8, 4, 8.4, 0.9)))
        w = 1.5 * k
        s = (f'<path d="{line}" fill="none" stroke="{SLATE if t["rim"] else t["shade"]}" stroke-width="{w + 0.9:.2f}" stroke-linecap="round"/>'
             f'<path d="{line}" fill="none" stroke="{t["coat"]}" stroke-width="{w:.2f}" stroke-linecap="round"/>') + s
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
        return svg(f'<path d="M{3 * k} {6.5 * k} L{4.5 * k} {4.5 * k} H{11.5 * k} L{13 * k} {6.5 * k} Z" fill="{EMBLEM}"/>'
                   f'<path d="M{3 * k} {6.5 * k} L{4.5 * k} {4.5 * k} L{2 * k} {3 * k} L{0.5 * k} {5 * k} Z '
                   f'M{13 * k} {6.5 * k} L{11.5 * k} {4.5 * k} L{14 * k} {3 * k} L{15.5 * k} {5 * k} Z" fill="{LIP}"/>'
                   f'<rect x="{3 * k}" y="{6.5 * k}" width="{10 * k}" height="{8 * k}" rx="{0.7 * k}" fill="{FRONT}"/>'
                   f'<rect x="{3 * k}" y="{6.5 * k}" width="{10 * k}" height="{1.5 * k}" fill="{LIP}"/>'
                   f'<rect x="{7 * k}" y="{8 * k}" width="{2 * k}" height="{6.5 * k}" fill="{BACK}"/>', n)
    raise ValueError(what)


# ---------------------------------------------------------------- the set
# name: (context, 64 px drawing, small drawing(n, t), aliases)
def fs(emblem=None):
    def draw(n, t):
        return folder_small(n, t, emblem)
    draw.emblem = emblem
    return draw


ICONS = {
    "folder": ("places", f_folder, fs(), ["inode-directory", "folder-open", "stock_folder"]),
    "folder-home": ("places", f_home, fs("home"), ["user-home"]),
    "folder-documents": ("places", f_documents, fs("documents"), ["folder-text", "folder-txt", "folder-log"]),
    "folder-downloads": ("places", f_downloads, fs("download"), ["folder-download"]),
    "folder-pictures": ("places", f_pictures, fs("pictures"), ["folder-images", "folder-image", "folder-picture"]),
    "folder-music": ("places", f_music, fs("music"), ["folder-sound"]),
    "folder-videos": ("places", f_videos, fs("videos"), ["folder-video"]),
    "folder-desktop": ("places", f_desktop, fs("desktop"), ["user-desktop"]),
    "folder-favorites": ("places", f_favorites, fs("favorites"), ["folder-bookmark"]),
    "folder-git": ("places", plain("git"), fs("git"), []),
    "folder-development": ("places", plain("development"), fs("development"), ["folder-code", "folder-java"]),
    "folder-network": ("places", plain("network"), fs("network"), ["folder-remote"]),
    "folder-cloud": ("places", plain("cloud"), fs("cloud"), ["folder-dropbox", "folder-gdrive", "folder-onedrive", "folder-owncloud"]),
    "folder-templates": ("places", plain("templates"), fs("templates"), []),
    "folder-public": ("places", plain("public"), fs("public"), ["folder-publicshare", "folder-image-people"]),
    "folder-locked": ("places", plain("locked"), fs("locked"), ["folder-lock", "folder-encrypted"]),
    "folder-temp": ("places", plain("temp"), fs("temp"), ["folder-recent"]),
    "folder-games": ("places", plain("games"), fs("games"), ["folder-godot"]),
    "folder-mail": ("places", plain("mail"), fs("mail"), []),
    "folder-book": ("places", plain("book"), fs("book"), ["folder-library", "folder-comic"]),
    "folder-android": ("places", plain("phone"), fs("phone"), []),
    "folder-script": ("places", plain("script"), fs("script"), []),
    "folder-print": ("places", plain("print"), fs("print"), []),
    "folder-root": ("places", plain("root"), fs("root"), []),
    "folder-important": ("places", plain("important"), fs("important"), ["folder-crash"]),
    "folder-activities": ("places", plain("activities"), fs("activities"), []),
    "folder-build": ("places", plain("build"), fs("build"), []),
    "folder-calculate": ("places", plain("calculate"), fs("calculate"), []),
    "folder-chart": ("places", plain("chart"), fs("chart"), []),
    "folder-database": ("places", plain("database"), fs("database"), []),
    "folder-tar": ("places", plain("package"), fs("package"), ["folder-deb", "folder-rpm", "folder-appimage", "folder-flatpak", "folder-snap", "folder-docker"]),
    "folder-design": ("places", plain("design"), fs("design"), ["folder-drawing", "folder-paint", "folder-blender"]),
    "folder-extension": ("places", plain("extension"), fs("extension"), []),
    "folder-html": ("places", plain("globe"), fs("globe"), ["folder_html"]),
    "folder-language": ("places", plain("language"), fs("language"), []),
    "folder-notes": ("places", plain("notes"), fs("notes"), []),
    "folder-podcast": ("places", plain("podcast"), fs("podcast"), []),
    "folder-presentation": ("places", plain("presentation"), fs("presentation"), []),
    "folder-sign": ("places", plain("sign"), fs("sign"), []),
    "folder-table": ("places", plain("table"), fs("table"), []),
    "folder-trash": ("places", plain("trash"), fs("trash"), []),
    "folder-unlocked": ("places", plain("unlocked"), fs("unlocked"), ["folder-decrypted"]),
    "folder-windows": ("places", plain("desktop"), fs("desktop"), ["folder-mac"]),
    "network-server": ("places", plain("server"), fs("server"), []),
    "network-workgroup": ("places", plain("network"), fs("network"), []),
    "user-trash": ("places", f_trash, small_trash, []),
    "user-trash-full": ("places", lambda t: f_trash(t, True), lambda n, t: small_trash(n, t, True), []),
    "utilities-terminal": ("apps", a_terminal, lambda n, t: small_simple(n, t, "terminal"), ["org.kde.konsole"]),
    "system-file-manager": ("apps", a_file_manager, lambda n, t: small_simple(n, t, "files"), ["org.kde.dolphin"]),
    "preferences-system": ("apps", a_preferences, lambda n, t: small_simple(n, t, "settings"),
                           ["org.kde.systemsettings", "systemsettings"]),
    "internet-web-browser": ("apps", a_browser, tiny(TINY["browser"]), ["webbrowser"]),
    "internet-mail": ("apps", a_mail, tiny(TINY["mail"]), ["mail-client", "kmail", "org.kde.kmail2"]),
    "accessories-calculator": ("apps", a_calculator, tiny(TINY["calculator"]), ["kcalc", "org.kde.kcalc"]),
    "office-calendar": ("apps", a_calendar, tiny(TINY["calendar"]), ["korganizer", "org.kde.korganizer"]),
    "plasmadiscover": ("apps", a_discover, tiny(TINY["discover"]), ["muondiscover", "org.kde.discover"]),
    "spectacle": ("apps", a_screenshot, tiny(TINY["screenshot"]), ["ksnapshot", "org.kde.spectacle", "accessories-screenshot-tool"]),
    "system-help": ("apps", a_help, tiny(TINY["help"]), ["help-browser", "org.kde.khelpcenter"]),
    "dialog-warning": ("status", s_warning, tiny(TINY["warning"]), []),
    "dialog-error": ("status", s_error, tiny(TINY["error"]), []),
    "dialog-password": ("status", s_password, tiny(TINY["password"]), []),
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


def folder_symbols():
    """{symbolic name: emblem} for every folder of ours, so the one-colour versions match the colour ones."""
    out = {"folder-symbolic": None}
    for name, (_, _, small, aliases) in ICONS.items():
        if hasattr(small, "emblem"):
            for n in (name, *aliases):
                out.setdefault(f"{n}-symbolic", small.emblem)
    for colour in ("black", "blue", "brown", "cyan", "green", "grey", "magenta", "orange", "red", "violet", "yellow"):
        out[f"folder-{colour}-symbolic"] = None   # one colour anyway
    return out


CONTEXTS = {"places": "Places", "apps": "Applications", "devices": "Devices", "actions": "Actions",
            "status": "Status", "mimetypes": "MimeTypes", "system": "Status"}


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


def large_colour(sources):
    """{name: [(theme, dir)]}: icons that Breeze draws in full colour from 32 px up and as a symbol below that.
    We replace only the symbol, so a 64 px printer stays a printer and not a blown-up panel icon."""
    out = {}
    for theme in sources:
        base = BREEZE_ICONS / theme
        for f in base.rglob("*.svg"):
            d = f.parent.relative_to(base).as_posix()
            size = d.split("/")[-1]
            if size.isdigit() and int(size) >= 32 and "radient" in f.read_text(encoding="utf-8", errors="ignore"):
                if all(t == theme for t, _ in out.get(f.stem, [])):
                    out.setdefault(f.stem, []).append((theme, d))
    return out


def write_system(root, meta, sources):
    """The solid system icons. Returns {dir: index.theme keys} for the large Breeze versions that stay."""
    c = DARK if meta["dark"] else LIGHT
    colours = {"Text": c["text"], "NegativeText": c["negative"], "NeutralText": c["neutral"], "PositiveText": c["positive"],
               "Highlight": c["accent"]}
    large, extra, first = large_colour(sources), {}, {}
    for name, icon in system_icons.icons(folder_symbols(), GLYPHS, GLYPH_FILLS).items():
        keep = large.get(name, []) if name != "system-lock-screen" else []
        for size in ("16", "22", "scalable"):
            if size == "scalable" and keep:
                continue
            f = root / "system" / size / f"{name}.svg"
            f.parent.mkdir(parents=True, exist_ok=True)
            if (id(icon), size) in first:
                f.symlink_to(first[id(icon), size])
            else:
                f.write_text(system_icons.to_svg(icon, size if size == "scalable" else int(size), colours), encoding="utf-8")
                first[id(icon), size] = f.name
        for theme, d in keep:
            dst = root / FALLBACK / d
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BREEZE_ICONS / theme / d / f"{name}.svg", dst / f"{name}.svg")
            extra[f"{FALLBACK}/{d}"] = dict(breeze_index(theme)[d])
    return extra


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
    extra = write_system(root, meta, meta["breeze"])
    extra |= keep_breeze(root, meta["breeze"])
    (root / "index.theme").write_text(index_theme(meta, extra), encoding="utf-8")


def main():
    # the old single-theme layout lived directly in icons/thumbs-and-paws/
    for old in ("places", "apps", "devices", "actions", "status", "mimetypes", "index.theme"):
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
