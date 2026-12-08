#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Draw Casper's Doorstep parts (art/casper-parts/README.md) as clean SVG, dark and light.

Traced by hand from the ComfyUI references (casper-refs/sit.png and friends): big upright ears,
round head, pale yellow-green gold eyes, slim sitting body, tail curling up behind.
Every colour comes from color-scheme/tabby-and-tweed/tools/generate.py.
Run: python3 -I sddm/doorstep/tools/casper_parts.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
from generate import CASPER_DARK, CASPER_LIGHT, LIGHT, MONO_DARK, MONO_LIGHT  # noqa: E402

OUT = ROOT / "sddm" / "doorstep" / "doorstep" / "casper"
DETAIL = LIGHT["text"]          # eyes, mouth and pupils sit on the white coat in both modes


def style(dark):
    c, m = (CASPER_DARK, MONO_DARK) if dark else (CASPER_LIGHT, MONO_LIGHT)
    return dict(coat=c["coat"], shade=c["coat_shade"], eye=c["eye"], ear=c["inner_ear"], bean=c["bean"],
                rim=None if dark else m["outline"], shadow=m["shadow"], whisker=m["fg_muted"], text=m["fg"],
                cursor_fill=m["fg"], cursor_rim=m["bg"])


def shadow(s):
    """Qt's SVG renderer ignores rgba(): split it into a fill and a fill-opacity."""
    r, g, b, a = (float(v) for v in s["shadow"][s["shadow"].index("(") + 1:-1].split(","))
    return f'fill="#{int(r):02X}{int(g):02X}{int(b):02X}" fill-opacity="{a:g}"'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            + "\n".join("  " + line for line in body) + "\n</svg>\n")


def fill(d, s, extra=""):
    """A coat-coloured shape, outlined in light mode."""
    rim = f' stroke="{s["rim"]}" stroke-width="2.5" stroke-linejoin="round"' if s["rim"] else ""
    return f'<path d="{d}" fill="{s["coat"]}"{rim}{extra}/>'


def tube(points, width, s, rim_from=0.0, edge=False):
    """A limb or tail: round-capped thick stroke, light-mode rim only along the sides after rim_from.
    edge: in dark mode (no rim) draw a coat-shade edge, for a tail lying over the white body."""
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    out = []
    start = max(0, int(round((len(points) - 1) * rim_from)))
    rd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points[start:])
    if edge and not s["rim"]:
        out.append(f'<path d="{rd}" fill="none" stroke="{s["shade"]}" stroke-width="{width + 3}" '
                   'stroke-linecap="round" stroke-linejoin="round"/>')
    if s["rim"]:
        out.append(f'<path d="{rd}" fill="none" stroke="{s["rim"]}" stroke-width="{width + 5}" '
                   'stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="{s["coat"]}" stroke-width="{width}" '
               'stroke-linecap="round" stroke-linejoin="round"/>')
    return out


def curve(p0, p1, p2, p3, n=24):
    """Points along a cubic Bezier (used for tubes, which need a polyline)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


# --- body: 160 x 200, sitting, floor at y 177, neck under the head at (80, 76) ------------------------
def body(s):
    torso = ("M80 68 C95 68 104 80 106 96 C119 110 134 134 134 158 C134 170 127 177 116 177 "
             "L44 177 C33 177 26 170 26 158 C26 134 41 110 54 96 C56 80 65 68 80 68 Z")
    return svg(160, 200, [
        f'<ellipse cx="82" cy="179" rx="62" ry="7" {shadow(s)}/>',
        fill(torso, s),
        # haunches and the shade under the chin
        f'<path d="M114 118 C130 132 134 154 124 171 C114 158 110 138 114 118 Z" fill="{s["shade"]}"/>',
        f'<path d="M46 118 C30 132 26 154 36 171 C46 158 50 138 46 118 Z" fill="{s["shade"]}"/>',
        f'<ellipse cx="80" cy="86" rx="18" ry="6" fill="{s["shade"]}"/>',
    ])                                  # both front legs are arm.svg copies laid over the body


# --- head: 80 x 80, neck pivot (40, 68); eyes go on a separate layer -------------------------------
def head(s):
    ear_l = "M15 37 C13 24 13 10 17 2 C25 7 33 14 37 22 Z"
    ear_r = "M65 37 C67 24 67 10 63 2 C55 7 47 14 43 22 Z"
    inner_l = "M19 30 C18 21 18 13 20 8 C25 12 29 16 32 22 Z"
    inner_r = "M61 30 C62 21 62 13 60 8 C55 12 51 16 48 22 Z"
    face = "M40 18 C56 18 67 28 67 42 C67 56 56 66 40 66 C24 66 13 56 13 42 C13 28 24 18 40 18 Z"
    tufts = [f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{s["coat"]}" stroke-width="1.2" stroke-linecap="round" opacity="0.9"/>'
             for x0, y0, x1, y1 in [(22, 26, 26, 20), (23, 29, 28, 24), (58, 26, 54, 20), (57, 29, 52, 24)]]
    whiskers = [f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{s["whisker"]}" stroke-width="0.8" stroke-linecap="round" opacity="0.75"/>'
                for x0, y0, x1, y1 in [(28, 50, 2, 46), (28, 52, 3, 53), (29, 54, 6, 60),
                                       (52, 50, 78, 46), (52, 52, 77, 53), (51, 54, 74, 60)]]
    return svg(80, 80, [
        fill(ear_l, s), fill(ear_r, s),
        f'<path d="{inner_l}" fill="{s["ear"]}" fill-opacity="0.45"/>',
        f'<path d="{inner_r}" fill="{s["ear"]}" fill-opacity="0.45"/>',
        *tufts,
        fill(face, s),
        f'<ellipse cx="40" cy="60" rx="14" ry="5" fill="{s["shade"]}"/>',
        f'<path d="M36.5 46 Q40 44.8 43.5 46 Q41.2 49.6 40 49.6 Q38.8 49.6 36.5 46 Z" fill="{s["bean"]}" fill-opacity="0.85"/>',
        f'<path d="M40 49.6 L40 51.2 M40 51.2 Q38 53.6 35.8 52.6 M40 51.2 Q42 53.6 44.2 52.6" '
        f'fill="none" stroke="{DETAIL}" stroke-width="1.1" stroke-linecap="round"/>',
        *whiskers,
    ])


def eyes_open(s):
    parts = []
    for cx in (29, 51):
        parts += [
            f'<ellipse cx="{cx}" cy="39" rx="6.6" ry="6.2" fill="{s["eye"]}" stroke="{DETAIL}" stroke-width="1.3"/>',
            f'<ellipse cx="{cx}" cy="39" rx="4.6" ry="4.4" fill="none" stroke="{s["coat"]}" stroke-width="1.1" opacity="0.25"/>',
        ]
    return svg(80, 80, parts)


def pupils(s):
    """Slit pupils and catch-lights; the QML slides this layer up to 2.5 units so his eyes follow the pointer."""
    parts = []
    for cx in (29, 51):
        parts += [f'<ellipse cx="{cx}" cy="39.3" rx="2.3" ry="4.4" fill="{DETAIL}"/>',
                  f'<circle cx="{cx + 1.9}" cy="36.6" r="1.3" fill="{s["coat"]}"/>']
    return svg(80, 80, parts)


def eyes_closed(s):
    return svg(80, 80, [f'<path d="M{cx - 6} 39 Q{cx} 43.5 {cx + 6} 39" fill="none" stroke="{DETAIL}" '
                        'stroke-width="1.7" stroke-linecap="round"/>' for cx in (29, 51)])


# --- arm and paws: 60 x 80, shoulder (45, 10), wrist (16, 60) --------------------------------------
def arm(s):
    return svg(60, 80, tube(curve((45, 8), (40, 26), (26, 44), (17, 59)), 15, s, rim_from=0.3))


def paw_base(s, cx=17, cy=67):
    return fill(f"M{cx - 11} {cy} C{cx - 11} {cy - 9} {cx + 11} {cy - 9} {cx + 11} {cy} "
                f"C{cx + 11} {cy + 8} {cx - 11} {cy + 8} {cx - 11} {cy} Z", s)


def paw_closed(s):
    line = s["rim"] or s["shade"]
    return svg(60, 80, [
        paw_base(s),
        f'<path d="M13 70 L13 74 M17 70.5 L17 74.5 M21 70 L21 74" stroke="{line}" stroke-width="1.3" stroke-linecap="round"/>',
    ])


def paw_open(s):
    toes = [(8, 61), (13.5, 57), (20.5, 57), (26, 61)]
    parts = [paw_base(s, 17, 68)]
    for x, y in toes:
        parts.append(fill(f"M{x - 4} {y} C{x - 4} {y - 5} {x + 4} {y - 5} {x + 4} {y} C{x + 4} {y + 4} {x - 4} {y + 4} {x - 4} {y} Z", s))
    parts.append(paw_base(s, 17, 68).replace('stroke-width="2.5"', 'stroke-width="0"'))   # merge toe bases
    for x, y in toes:
        parts.append(f'<ellipse cx="{x}" cy="{y - 0.3}" rx="2.2" ry="2" fill="{s["bean"]}" fill-opacity="0.8"/>')
    parts.append(f'<path d="M11.5 70.5 C11.5 65.5 22.5 65.5 22.5 70.5 C22.5 74 19 75 17 73.6 C15 75 11.5 74 11.5 70.5 Z" '
                 f'fill="{s["bean"]}" fill-opacity="0.8"/>')
    return svg(60, 80, parts)


def paw_cursor(s):
    arrow = "M0 0 L0 19 L4.6 14.6 L8.2 22.6 L11.6 21 L8 13.2 L14.2 13.2 Z"
    line = s["rim"] or s["shade"]
    return svg(60, 80, [
        f'<g transform="translate(22 60) rotate(-35)">'
        f'<path d="{arrow}" fill="{s["cursor_fill"]}" stroke="{s["cursor_rim"]}" stroke-width="1.5" stroke-linejoin="round"/></g>',
        paw_base(s, 16, 66),
        f'<path d="M12 69 L12 73 M16 69.5 L16 73.5 M20 69 L20 73" stroke="{line}" stroke-width="1.3" stroke-linecap="round"/>',
    ])


# --- tail: 70 x 70, base (15, 60); the QML swishes it slowly around the base --------------------------
def tail(s):
    pts = curve((15, 60), (38, 62), (60, 46), (56, 22), 28) + curve((56, 22), (54, 12), (44, 10), (44, 18), 8)[1:]
    return svg(70, 70, tube(pts, 9, s, rim_from=0.12))


# --- asleep: curled up on the floor, from casper-refs/asleep.png --------------------------------------
# All four parts share one 200 x 120 canvas (stack them at the same place), floor at y 106.
# Pivots: body breathes from (112, 106); head from the neck (56, 86); tail tip twitches at (86, 102).
def inner(text):
    return text[text.index(">", text.index("<svg")) + 1:text.rindex("</svg>")].strip()


def asleep_body(s):
    curl = ("M54 104 C38 100 38 80 52 64 C68 46 96 36 124 38 C156 40 178 60 180 84 "
            "C181 100 172 106 158 106 L60 106 Z")
    toe = s["rim"] or s["shade"]
    return svg(200, 120, [
        f'<ellipse cx="112" cy="107" rx="80" ry="6" {shadow(s)}/>',
        fill(curl, s),
        f'<path d="M134 56 C160 60 174 76 172 98 C156 94 140 80 134 56 Z" fill="{s["shade"]}"/>',   # haunch
        f'<path d="M100 46 C120 41 144 44 158 54" fill="none" stroke="{s["shade"]}" stroke-width="3" stroke-linecap="round"/>',
        # front paws tucked under the chin
        fill("M46 96 C46 89 64 89 64 96 C64 102 46 102 46 96 Z", s),
        fill("M62 98 C62 91 80 91 80 98 C80 103 62 103 62 98 Z", s),
        f'<path d="M53 96 L53 99.5 M69 98 L69 101.5" stroke="{toe}" stroke-width="1.2" stroke-linecap="round"/>',
    ])


def asleep_tail(s):
    return svg(200, 120, tube(curve((172, 92), (172, 110), (124, 108), (86, 102)), 12, s, edge=True))


def asleep_tail_tip(s):
    """Starts inside the tail's end; its outline begins past the joint so no seam shows."""
    return svg(200, 120, tube(curve((86, 102), (70, 101), (58, 98), (48, 90), 16), 12, s, rim_from=0.3, edge=True))


def zzz(s):
    """One 'z' of the sleep bubbles, 20 x 20; the QML grows and fades each one as it drifts up."""
    return svg(20, 20, [f'<path d="M4.5 4.5 H15.5 L4.5 15.5 H15.5" fill="none" stroke="{s["text"]}" '
                        'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'])


def asleep_head(s):
    """The sitting head and closed eyes, a little smaller and tilted onto the paws."""
    return svg(200, 120, [f'<g transform="translate(22 28.3) scale(0.85) rotate(-14 40 68)">'
                          + inner(head(s)) + inner(eyes_closed(s)) + '</g>'])

# --- pose parts for a cursor above or below Casper (not wired into the QML yet) --------------------
def arm_high(s):
    """60 x 140, shoulder (20, 130), wrist (20, 12) at the top so paw-open attaches there."""
    return svg(60, 140, tube(curve((20, 132), (24, 96), (16, 50), (20, 12)), 15, s, rim_from=0.15))


def arm_low(s):
    """120 x 50, shoulder (110, 15), wrist (12, 32) at the left end, lying along the floor."""
    return svg(120, 50, tube(curve((112, 14), (80, 18), (46, 34), (12, 32)), 15, s, rim_from=0.15))


def body_crouch(s):
    """200 x 150, base (100, 140), neck (70, 40): pressed low, haunches up, ready to pounce."""
    torso = ("M58 46 C76 36 104 40 128 52 C150 44 176 54 182 82 C188 108 180 132 160 137 "
             "L52 137 C36 137 28 126 30 108 C32 84 40 58 58 46 Z")
    toe = s["rim"] or s["shade"]
    return svg(200, 150, [
        f'<ellipse cx="104" cy="139" rx="88" ry="7" {shadow(s)}/>',
        fill(torso, s),
        f'<path d="M150 62 C170 72 178 100 170 126 C156 116 148 90 150 62 Z" fill="{s["shade"]}"/>',
        f'<ellipse cx="72" cy="56" rx="16" ry="6" fill="{s["shade"]}"/>',
        # hind paw tucked under the haunch
        fill("M150 132 C150 125 174 125 174 132 C174 138 150 138 150 132 Z", s),
        f'<path d="M158 131.5 L158 135.5 M166 131.5 L166 135.5" stroke="{toe}" stroke-width="1.3" stroke-linecap="round"/>',
    ])


def asleep_parts(dark=True):
    """Casper asleep, for Catnap (look-and-feel/one-man-nine-lives/tools/generate_lockscreen_art.py)."""
    s = style(dark)
    return {"asleep-body": asleep_body(s), "asleep-tail": asleep_tail(s), "asleep-tail-tip": asleep_tail_tip(s),
            "asleep-head": asleep_head(s), "z": zzz(s)}


def main():
    for dark in (True, False):
        s = style(dark)
        d = OUT / ("dark" if dark else "light")
        d.mkdir(parents=True, exist_ok=True)
        parts = {"body": body(s), "head": head(s), "eyes-open": eyes_open(s), "eyes-closed": eyes_closed(s),
                 "pupils": pupils(s), "tail": tail(s),
                 "arm": arm(s), "paw-open": paw_open(s), "paw-closed": paw_closed(s),
                 "paw-holding-cursor": paw_cursor(s),
                 "arm-high": arm_high(s), "arm-low": arm_low(s), "body-crouch": body_crouch(s)}
        for name, text in parts.items():
            (d / f"{name}.svg").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
