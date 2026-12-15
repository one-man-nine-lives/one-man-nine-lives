#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Draw Lap Time's Casper parts, light and dark, into widgets/lap-time/contents/ui/casper/.

The stretch-break Casper is drawn live in QML (CasperSide.qml, poses in poses.js) so every move is
smooth; from here it only needs his head (eyes open and closed) and the palette (colors.js).

The eye-break Casper is a hunter in a loaf: body, a head without pupils, wide "killer mode"
pupils on their own layer (the QML aims them at the moth), a raised paw for the pounce, and the moth.

Head, eyes, paws and colours come from sddm/doorstep/tools/casper_parts.py, which takes its
colours from color-scheme/tabby-and-tweed/tools/generate.py.

Run: python3 -I widgets/lap-time/tools/casper_art.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sddm" / "doorstep" / "tools"))
import casper_parts as cp  # noqa: E402

UI = ROOT / "widgets" / "lap-time" / "contents" / "ui"
OUT = UI / "casper"
DETAIL = cp.DETAIL


def face(s):
    """80 x 80, face centre (40, 44): Doorstep's ears on a cat-shaped face, rounded on top, a tuft of
    cheek fur each side and a softer chin, with whisker pads round the mouth instead of one big shade."""
    ear_l = "M15 37 C13 24 13 10 17 2 C25 7 33 14 37 22 Z"
    ear_r = "M65 37 C67 24 67 10 63 2 C55 7 47 14 43 22 Z"
    inner_l = "M19 30 C18 21 18 13 20 8 C25 12 29 16 32 22 Z"
    inner_r = "M61 30 C62 21 62 13 60 8 C55 12 51 16 48 22 Z"
    shape = ("M40 19 C52 19 61.5 25 64 35 C65.2 40 66.5 45 68.5 49.5 C66.6 50 65.6 50.6 66 52 "
             "C63 59.5 53 64.5 40 64.5 C27 64.5 17 59.5 14 52 C14.4 50.6 13.4 50 11.5 49.5 "
             "C13.5 45 14.8 40 16 35 C18.5 25 28 19 40 19 Z")
    tufts = [f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{s["coat"]}" stroke-width="1.2" stroke-linecap="round" opacity="0.9"/>'
             for x0, y0, x1, y1 in [(22, 26, 26, 20), (23, 29, 28, 24), (58, 26, 54, 20), (57, 29, 52, 24)]]
    whiskers = [f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{s["whisker"]}" stroke-width="0.8" stroke-linecap="round" opacity="0.75"/>'
                for x0, y0, x1, y1 in [(32, 50.5, 4, 46), (32, 52, 5, 53.5), (33, 53.5, 8, 60),
                                       (48, 50.5, 76, 46), (48, 52, 75, 53.5), (47, 53.5, 72, 60)]]
    return cp.svg(80, 80, [
        cp.fill(ear_l, s), cp.fill(ear_r, s),
        f'<path d="{inner_l}" fill="{s["ear"]}" fill-opacity="0.45"/>',
        f'<path d="{inner_r}" fill="{s["ear"]}" fill-opacity="0.45"/>',
        *tufts,
        cp.fill(shape, s),
        # whisker pads and a small chin, just a shade off the coat
        f'<ellipse cx="40" cy="58.6" rx="4.4" ry="1.8" fill="{s["shade"]}" fill-opacity="0.6"/>',
        f'<path d="M36.5 46 Q40 44.8 43.5 46 Q41.2 49.6 40 49.6 Q38.8 49.6 36.5 46 Z" fill="{s["bean"]}" fill-opacity="0.85"/>',
        # a soft smile
        f'<path d="M40 49.6 L40 51 M40 51 Q37.8 53.8 35.4 52.2 M40 51 Q42.2 53.8 44.6 52.2" '
        f'fill="none" stroke="{DETAIL}" stroke-width="1.1" stroke-linecap="round"/>',
        *whiskers,
    ])


def eyes_content(s):
    """Closed, content eyes: a gentle curve with a little lash flick at the outer corner."""
    parts = []
    for cx, side in ((29, -1), (51, 1)):
        o = cx + 6 * side
        parts.append(f'<path d="M{cx - 6} 38.6 Q{cx} 43.2 {cx + 6} 38.6 M{o} 38.6 L{o + 1.8 * side} 37" '
                     f'fill="none" stroke="{DETAIL}" stroke-width="1.6" stroke-linecap="round"/>')
    return cp.svg(80, 80, parts)


def head(s, eyes):
    """80 x 80, face centre (40, 44): the face with eyes open (and pupils) or closed."""
    layers = [face(s)] + ([eyes_content(s)] if eyes == "closed" else [cp.eyes_open(s), cp.pupils(s)])
    return cp.svg(80, 80, [cp.inner(x) for x in layers])


def hunter_head(s):
    """The head with open eyes and no pupils: the wide pupils sit on their own layer."""
    return cp.svg(80, 80, [cp.inner(face(s)), cp.inner(cp.eyes_open(s))])


# --- side-on head, facing left, on the same 80 x 80 canvas (skull centre near (40, 44), so it drops in
# where the front head was). The neck meets it low at the back of the skull.
SIDE_HEAD = ("M42 20 C52 19.5 60 25 63 34 C65.5 41.5 64 50 59.5 55 C55 59.5 47 61 39 60.5 "
             "C33 60.2 29 59.6 26.5 58.4 C24.6 57.6 24 56 23.2 54.8 C21.4 54.4 19 53.2 17.6 51.2 "
             "C16 49.2 15.2 47.2 14.8 45.4 C14.5 44.2 15 43.4 16 42.6 C18 40.6 20.4 37.6 22.6 34.4 "
             "C25.4 29.6 28.2 25.6 32.4 22.8 C35.2 21 38.5 20.1 42 20 Z")
SIDE_EYE = (30.6, 36.8)


def side_face(s):
    far_ear = "M27 28 C29 20 32 13.5 36 8.5 C38.6 14 40.4 19.5 41 25 Z"
    ear = "M36 25 C40 17 46 10.5 52.5 5 C55.6 12.5 57.6 20.5 58.2 30 Z"
    ear_in = "M41 23.5 C44 18 47.6 13.5 51.6 10 C53.4 15 54.6 20.5 54.8 26.5 Z"
    whiskers = [f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{s["whisker"]}" stroke-width="0.8" stroke-linecap="round" opacity="0.75"/>'
                for x0, y0, x1, y1 in [(21, 48.5, 0, 45), (21, 50, 1, 51.5), (22, 51.5, 4, 57.5)]]
    return cp.svg(80, 80, [
        f'<path d="{far_ear}" fill="{s["shade"]}"/>',
        cp.fill(ear, s),
        f'<path d="{ear_in}" fill="{s["ear"]}" fill-opacity="0.45"/>',
        f'<path d="M45 21 L47.5 16 M49 22.5 L51 17.5" stroke="{s["coat"]}" stroke-width="1.2" stroke-linecap="round" opacity="0.9"/>',
        cp.fill(SIDE_HEAD, s),
        # the whisker pad
        f'<path d="M18.6 47.4 Q22.4 46.8 25.4 49.6" fill="none" stroke="{s["shade"]}" stroke-width="1.4" stroke-linecap="round"/>',
        # nose at the tip of the muzzle, and a small smile under it
        f'<path d="M14.6 43.4 Q17.2 42.4 18.8 43.8 Q17.4 46.4 15.8 46.4 Q14.4 45.4 14.6 43.4 Z" fill="{s["bean"]}" fill-opacity="0.85"/>',
        f'<path d="M16.4 46.4 Q16.8 49.4 18.8 50.6 Q21.2 52.2 23.8 51.6" fill="none" stroke="{DETAIL}" stroke-width="1.1" stroke-linecap="round"/>',
        *whiskers,
    ])


def side_eyes(s, kind):
    """Closed (content, with a lash flick), open with a slit pupil, or open with no pupil (hunting:
    the round pupil is its own layer). Seen side-on the eye is an almond, its upper lid a little heavier."""
    x, y = SIDE_EYE
    if kind == "closed":
        return cp.svg(80, 80, [f'<path d="M{x - 5.6} {y + 0.4} Q{x} {y + 4.2} {x + 5.6} {y - 0.6} M{x - 5.6} {y + 0.4} L{x - 7.2} {y - 0.8}" '
                               f'fill="none" stroke="{DETAIL}" stroke-width="1.6" stroke-linecap="round"/>'])
    almond = f"M{x - 6} {y + 0.8} Q{x - 0.6} {y - 5.8} {x + 6} {y - 0.8} Q{x + 0.8} {y + 4.8} {x - 6} {y + 0.8} Z"
    parts = [f'<path d="{almond}" fill="{s["eye"]}" stroke="{DETAIL}" stroke-width="1" stroke-linejoin="round"/>',
             f'<path d="M{x - 6} {y + 0.8} Q{x - 0.6} {y - 5.8} {x + 6} {y - 0.8}" fill="none" stroke="{DETAIL}" '
             'stroke-width="1.7" stroke-linecap="round"/>']
    if kind == "open":
        parts += [f'<ellipse cx="{x + 0.4}" cy="{y - 0.4}" rx="1.4" ry="3.4" fill="{DETAIL}"/>',
                  f'<circle cx="{x + 1.8}" cy="{y - 2}" r="1" fill="{s["coat"]}"/>']
    return cp.svg(80, 80, parts)


def side_pupil(s):
    """The wide hunting pupil for the side head, on its own layer so the QML can aim it."""
    x, y = SIDE_EYE
    return cp.svg(80, 80, [f'<circle cx="{x + 0.4}" cy="{y - 0.4}" r="3" fill="{DETAIL}"/>',
                           f'<circle cx="{x + 1.6}" cy="{y - 1.7}" r="1" fill="{s["coat"]}"/>'])


def side_head(s, kind):
    return cp.svg(80, 80, [cp.inner(side_face(s)), cp.inner(side_eyes(s, kind))])


def shadow(s):
    """The floor shadow: a soft ellipse, darkest in the middle; the QML stretches it under him.
    Colour and strength come from casper_parts.shadow (the palette)."""
    a = cp.shadow(s).split('"')
    col, op = a[1], float(a[3])
    return cp.svg(200, 20, [
        '<defs><radialGradient id="g" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="{min(1, op * 1.5):.3f}"/>'
        f'<stop offset="0.6" stop-color="{col}" stop-opacity="{op:.3f}"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>',
        '<ellipse cx="100" cy="10" rx="100" ry="10" fill="url(#g)"/>'])


def pupils_wide(s):
    """Hunting pupils: round and wide open, with a catch-light. Same 80 x 80 canvas as the head."""
    parts = []
    for cx in (29, 51):
        parts += [f'<circle cx="{cx}" cy="39.3" r="4.4" fill="{DETAIL}"/>',
                  f'<circle cx="{cx + 1.7}" cy="37.4" r="1.3" fill="{s["coat"]}"/>']
    return cp.svg(80, 80, parts)


def loaf(s):
    """160 x 110, front view: a low loaf pressed to the floor, front paws tucked, tail wrapped round.
    The head (80 x 80) sits with its face centre at (80, 30)."""
    dome = ("M22 100 C14 100 12 90 14 78 C18 54 44 36 80 36 C116 36 142 54 146 78 "
            "C148 90 146 100 138 100 Z")
    toe = s["line"]
    return cp.svg(160, 110, [
        f'<ellipse cx="80" cy="101" rx="70" ry="6" {cp.shadow(s)}/>',
        cp.fill(dome, s),
        f'<path d="M118 56 C134 64 142 80 138 96 C128 88 120 72 118 56 Z" fill="{s["shade"]}"/>',
        f'<path d="M42 56 C26 64 18 80 22 96 C32 88 40 72 42 56 Z" fill="{s["shade"]}"/>',
        f'<ellipse cx="80" cy="50" rx="22" ry="7" fill="{s["shade"]}"/>',
        *cp.tube(cp.curve((140, 94), (128, 104), (98, 104), (84, 100)), 9, s, rim_from=0.2, edge=True),
        cp.fill("M56 98 C56 91 72 91 72 98 C72 103 56 103 56 98 Z", s),
        cp.fill("M88 98 C88 91 104 91 104 98 C104 103 88 103 88 98 Z", s),
        f'<path d="M62 97 L62 100.5 M66 97 L66 100.5 M94 97 L94 100.5 M98 97 L98 100.5" stroke="{toe}" '
        'stroke-width="1.1" stroke-linecap="round"/>',
    ])


def paw_up(s):
    """40 x 96: a front leg reaching straight up, open paw at the top (the pounce); the QML pivots
    it at the bottom centre (the shoulder)."""
    paw = cp.inner(cp.paw_open(s))          # 60 x 80, pad centre near (17, 68)
    return cp.svg(40, 96, cp.tube(cp.curve((20, 92), (20, 72), (20, 52), (20, 34)), 12, s, rim_from=0.05)
                  + [f'<g transform="translate(3 -38)">{paw}</g>'])


def moth(s):
    """24 x 24, two soft wings round a slim body; the QML flaps it by squashing it sideways."""
    wing = s["shade"] if s["rim"] else s["coat"]
    line = s["rim"] or s["whisker"]
    return cp.svg(24, 24, [
        f'<path d="M12 12 C7 4 1 5 2 10 C3 14 8 14 12 12 Z" fill="{wing}" stroke="{line}" stroke-width="0.9"/>',
        f'<path d="M12 12 C17 4 23 5 22 10 C21 14 16 14 12 12 Z" fill="{wing}" stroke="{line}" stroke-width="0.9"/>',
        f'<path d="M12 12 C8 15 5 19 8 20 C10 20.5 11.5 17 12 12 Z" fill="{wing}" stroke="{line}" stroke-width="0.9"/>',
        f'<path d="M12 12 C16 15 19 19 16 20 C14 20.5 12.5 17 12 12 Z" fill="{wing}" stroke="{line}" stroke-width="0.9"/>',
        f'<ellipse cx="12" cy="12.5" rx="1.4" ry="4.2" fill="{s["text"]}"/>',
        f'<path d="M11.4 8.6 Q10 5.6 8.6 5 M12.6 8.6 Q14 5.6 15.4 5" fill="none" stroke="{s["text"]}" '
        'stroke-width="0.7" stroke-linecap="round"/>',
    ])


def colors_js():
    """The coat colours CasperSide.qml draws with (Shapes can't read SVG)."""
    pick = {}
    for dark in (False, True):
        s = cp.style(dark)
        a = cp.shadow(s)       # 'fill="#RRGGBB" fill-opacity="a"'
        pick["dark" if dark else "light"] = dict(coat=s["coat"], shade=s["shade"], rim=s["edge"] or "", line=s["line"],
                                                 shadow=a.split('"')[1], shadowOpacity=float(a.split('"')[3]))
    return (".pragma library\n// Generated by widgets/lap-time/tools/casper_art.py from the Tabby & Tweed palette.\n"
            f"var light = {json.dumps(pick['light'])}\nvar dark = {json.dumps(pick['dark'])}\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for dark in (False, True):
        s, v = cp.style(dark), ("dark" if dark else "light")
        files = {"head-open": head(s, "open"), "head-closed": head(s, "closed"), "hunter-head": hunter_head(s),
                 "pupils-wide": pupils_wide(s), "shadow": shadow(s),
                 "side-closed": side_head(s, "closed"), "side-open": side_head(s, "open"),
                 "side-hunter": side_head(s, "hunter"), "side-pupil": side_pupil(s), "loaf": loaf(s), "paw-up": paw_up(s), "moth": moth(s)}
        for name, text in files.items():
            (OUT / f"{name}-{v}.svg").write_text(text, encoding="utf-8")
    (UI / "colors.js").write_text(colors_js(), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT.relative_to(ROOT)} and colors.js")


if __name__ == "__main__":
    main()
