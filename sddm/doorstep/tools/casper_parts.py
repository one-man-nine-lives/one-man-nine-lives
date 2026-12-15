#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Draw Casper's Doorstep parts (art/casper-parts/README.md) as clean SVG, dark and light.

Traced by hand from the ComfyUI references (casper-refs/sit.png and friends): big upright ears,
round head, pale yellow-green gold eyes, slim sitting body, tail curling up behind.
Every colour comes from color-scheme/tabby-and-tweed/tools/generate.py.
Run: python3 -I sddm/doorstep/tools/casper_parts.py
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "color-scheme" / "tabby-and-tweed" / "tools"))
from generate import CASPER_DARK, CASPER_LIGHT, LIGHT, MONO_DARK, MONO_LIGHT  # noqa: E402

OUT = ROOT / "sddm" / "doorstep" / "doorstep" / "casper"
DETAIL = LIGHT["text"]          # eyes, mouth and pupils sit on the white coat in both modes


def style(dark):
    """No black outline in either mode. `line` is the soft contour tone inside the white coat (legs,
    thighs, paws, chest); `edge` is the same tone round the silhouette, light mode only, so the
    white cat still stands apart from a pale wall."""
    c, m = (CASPER_DARK, MONO_DARK) if dark else (CASPER_LIGHT, MONO_LIGHT)
    s = dict(coat=c["coat"], shade=c["coat_shade"], eye=c["eye"], ear=c["inner_ear"], bean=c["bean"],
             rim=None, shadow=m["shadow"], whisker=m["fg_muted"], text=m["fg"],
             cursor_fill=m["fg"], cursor_rim=m["bg"])
    s["line"] = mix(s["coat"], s["whisker"], 0.4)
    s["edge"] = None if dark else s["line"]
    return s


def mix(a, b, k):
    """a blended k of the way towards b (both #RRGGBB)."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02X}" for i in (1, 3, 5))


def shadow(s):
    """Qt's SVG renderer ignores rgba(): split it into a fill and a fill-opacity."""
    r, g, b, a = (float(v) for v in s["shadow"][s["shadow"].index("(") + 1:-1].split(","))
    return f'fill="#{int(r):02X}{int(g):02X}{int(b):02X}" fill-opacity="{a:g}"'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            + "\n".join("  " + line for line in body) + "\n</svg>\n")


def fill(d, s, extra="", edge=None):
    """A coat-coloured shape with a thin soft edge (light mode, or wherever `edge` asks for one)."""
    e = edge or s["edge"]
    rim = f' stroke="{e}" stroke-width="1.6" stroke-linejoin="round"' if e else ""
    return f'<path d="{d}" fill="{s["coat"]}"{rim}{extra}/>'


def tube(points, width, s, rim_from=0.0, edge=False):
    """A tail or limb of even width: a round-capped stroke with a soft contour along its sides after
    rim_from, so it reads apart from the white body behind it. (`edge` is kept for old callers.)"""
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    start = max(0, int(round((len(points) - 1) * rim_from)))
    rd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points[start:])
    return [f'<path d="{rd}" fill="none" stroke="{s["line"]}" stroke-width="{width + 3.2}" '
            'stroke-linecap="round" stroke-linejoin="round"/>',
            f'<path d="{d}" fill="none" stroke="{s["coat"]}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>']


def curve(p0, p1, p2, p3, n=24):
    """Points along a cubic Bezier (used for tubes, which need a polyline)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


# --- body: 160 x 200, sitting, floor at y 177, neck under the head at (80, 60) ------------------------
# Slim and upright like Morning Stretch: a narrow chest, the thighs only a soft bulge low at each side,
# small hind feet peeking out. The front legs are not here: CasperGrabber.qml draws them live from the
# shoulders at (69, 108) and (91, 108), as straight forelegs that swing, swat and pin.
def body(s):
    torso = ("M80 60 C86 60 90 64 90.5 71 C91 77 92.5 81 96 84 C100 87 102 92 102 100 "
             "C102 112 101.5 121 103 132 C110 140 115 151 114 163 "
             "C113 172 108 177 100 177 L60 177 C52 177 47 172 46 163 C45 151 50 140 57 132 "
             "C58.5 121 58 112 58 100 C58 92 60 87 64 84 C67.5 81 69 77 69.5 71 C70 64 74 60 80 60 Z")
    line = s["line"]
    feet = []
    for x, k in ((51, 1), (109, -1)):
        feet += [fill(f"M{x - 8} 175 C{x - 8} 170.5 {x + 8} 170.5 {x + 8} 175 C{x + 8} 178.5 {x - 8} 178.5 {x - 8} 175 Z",
                      s, edge=line),
                 f'<path d="M{x - 2.2 * k} 174 L{x - 2.2 * k} 177.4 M{x + 2.2 * k} 174 L{x + 2.2 * k} 177.4" '
                 f'stroke="{line}" stroke-width="1" stroke-linecap="round"/>']
    return svg(160, 200, [
        f'<ellipse cx="80" cy="179" rx="46" ry="5.5" {shadow(s)}/>',
        fill(torso, s),
        # each thigh: shade on its outer curve and the soft line where it meets the belly
        f'<path d="M103 130 C110 139 115 151 114 163 C113 168 111 172 108 174 C111 158 109 142 103 130 Z" fill="{s["shade"]}"/>',
        f'<path d="M57 130 C50 139 45 151 46 163 C47 168 49 172 52 174 C49 158 51 142 57 130 Z" fill="{s["shade"]}"/>',
        f'<path d="M101 127 C107 138 109 154 105 170 M59 127 C53 138 51 154 55 170" fill="none" stroke="{line}" '
        'stroke-width="1.4" stroke-linecap="round"/>',
        # the belly in shadow between the front legs, so the legs stand out in front of it
        f'<path d="M80 116 C83 132 85 152 86 176 L74 176 C75 152 77 132 80 116 Z" fill="{s["shade"]}"/>',
        # the neck: shadow under the chin, and where it meets the shoulders
        f'<ellipse cx="80" cy="74" rx="9" ry="3" fill="{s["shade"]}"/>',
        f'<path d="M70 77 C69.8 80.5 68 83 65 85 M90 77 C90.2 80.5 92 83 95 85" fill="none" stroke="{line}" '
        'stroke-width="1.1" stroke-linecap="round"/>',
        # a few hairs on the bib
        f'<path d="M75 88 q1.6 3.4 0 6.8 M80 90 q1.6 3.4 0 6.8 M85 88 q-1.6 3.4 0 6.8" fill="none" stroke="{line}" '
        'stroke-width="0.9" stroke-linecap="round" opacity="0.8"/>',
        *feet,
    ])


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


# --- front paws for the live legs: 24 x 24, the wrist at (12, 4), toes pointing down (away from the
# wrist). CasperGrabber.qml turns each paw with the forearm, so the toes always lead.
def front_paw_rest(s):
    """Standing on the floor, seen from the front: a paw flat underneath, two toe lines. The outline
    stops where the leg comes down into it, so paw and leg read as one."""
    line = s["line"]
    paw = ("M3.6 12.4 C3.6 7.6 7.4 5.2 12 5.2 C16.6 5.2 20.4 7.6 20.4 12.4 C20.4 16.4 17.4 17.6 12 17.6 "
           "C6.6 17.6 3.6 16.4 3.6 12.4 Z")
    # round the outside and the bottom, and over the top only as far as the leg
    rim = ("M8.2 5.9 C5.4 6.9 3.6 9.2 3.6 12.4 C3.6 16.4 6.6 17.6 12 17.6 C17.4 17.6 20.4 16.4 20.4 12.4 "
           "C20.4 9.2 18.6 6.9 15.8 5.9")
    return svg(24, 24, [
        f'<path d="{paw}" fill="{s["coat"]}"/>',
        f'<path d="{rim}" fill="none" stroke="{line}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<path d="M9.3 13.2 L9.3 17 M14.7 13.2 L14.7 17" stroke="{line}" stroke-width="1.1" stroke-linecap="round"/>',
    ])


def front_paw_spread(s):
    """Reaching or striking: toes spread and the pads showing."""
    line, bean = s["line"], s["bean"]
    toes = [(5.2, 15.2), (9.4, 18.6), (14.6, 18.6), (18.8, 15.2)]
    parts = [fill(f"M{x - 3.2} {y} C{x - 3.2} {y - 4.2} {x + 3.2} {y - 4.2} {x + 3.2} {y} C{x + 3.2} {y + 3.4} "
                  f"{x - 3.2} {y + 3.4} {x - 3.2} {y} Z", s, edge=line) for x, y in toes]
    parts.append(fill("M4.6 10.4 C4.6 6.2 8 4.4 12 4.4 C16 4.4 19.4 6.2 19.4 10.4 C19.4 14.4 16 16.2 12 16.2 "
                      "C8 16.2 4.6 14.4 4.6 10.4 Z", s, edge=line))
    parts += [f'<ellipse cx="{x}" cy="{y + 0.4}" rx="1.7" ry="1.5" fill="{bean}" fill-opacity="0.85"/>' for x, y in toes]
    parts.append(f'<path d="M8.4 12.6 C8.4 9 15.6 9 15.6 12.6 C15.6 14.8 13.4 15.4 12 14.5 C10.6 15.4 8.4 14.8 8.4 12.6 Z" '
                 f'fill="{bean}" fill-opacity="0.85"/>')
    return svg(24, 24, parts)


def front_paw_curl(s):
    """Holding on: the toes curled under round what he caught."""
    line = s["line"]
    return svg(24, 24, [
        fill("M4.4 10.8 C4.4 6.4 7.8 4.6 12 4.6 C16.2 4.6 19.6 6.4 19.6 10.8 C19.6 15.4 16.6 18.4 12 18.4 "
             "C7.4 18.4 4.4 15.4 4.4 10.8 Z", s, edge=line),
        f'<path d="M6.6 14.4 C8.6 17 15.4 17 17.4 14.4 M9.4 15.6 L9.8 17.8 M14.6 15.6 L14.2 17.8" fill="none" '
        f'stroke="{line}" stroke-width="1.1" stroke-linecap="round"/>',
    ])


def pointer(s):
    """A plain arrow, 12 x 18, tip at (1, 1): no cursor theme's look, so it suits anyone's pointer."""
    return svg(12, 18, [f'<path d="M1 1 L1 15 L4.6 11.8 L7.2 17 L9.4 16 L6.9 10.9 L11.4 10.9 Z" '
                        f'fill="{s["cursor_fill"]}" stroke="{s["cursor_rim"]}" stroke-width="1.2" stroke-linejoin="round"/>'])


# --- older parts, kept because Lap Time draws its pounce paw from paw_open() ------------------------
def paw_base(s, cx=17, cy=67):
    """The paw is its own round shape, edged in the soft tone so it reads apart from the leg."""
    return fill(f"M{cx - 11} {cy} C{cx - 11} {cy - 9} {cx + 11} {cy - 9} {cx + 11} {cy} "
                f"C{cx + 11} {cy + 8} {cx - 11} {cy + 8} {cx - 11} {cy} Z", s, edge=s["line"])


def paw_open(s):
    toes = [(8, 61), (13.5, 57), (20.5, 57), (26, 61)]
    parts = [paw_base(s, 17, 68)]
    for x, y in toes:
        parts.append(fill(f"M{x - 4} {y} C{x - 4} {y - 5} {x + 4} {y - 5} {x + 4} {y} C{x + 4} {y + 4} {x - 4} {y + 4} {x - 4} {y} Z", s, edge=s["line"]))
    parts.append(paw_base(s, 17, 68).replace('stroke-width="1.6"', 'stroke-width="0"'))   # merge toe bases
    for x, y in toes:
        parts.append(f'<ellipse cx="{x}" cy="{y - 0.3}" rx="2.2" ry="2" fill="{s["bean"]}" fill-opacity="0.8"/>')
    parts.append(f'<path d="M11.5 70.5 C11.5 65.5 22.5 65.5 22.5 70.5 C22.5 74 19 75 17 73.6 C15 75 11.5 74 11.5 70.5 Z" '
                 f'fill="{s["bean"]}" fill-opacity="0.8"/>')
    return svg(60, 80, parts)


# --- tail: 70 x 70, base (15, 60); the QML swishes it slowly around the base --------------------------
def tail(s):
    pts = curve((15, 60), (38, 62), (60, 46), (56, 22), 28) + curve((56, 22), (54, 12), (44, 10), (44, 18), 8)[1:]
    return svg(70, 70, tube(pts, 9, s, rim_from=0.12))


# --- asleep: curled up on the floor, from casper-refs/asleep.png --------------------------------------
# All four parts share one 200 x 120 canvas (stack them at the same place), floor at y 107.
# Pivots: body breathes from (112, 106); tail tip twitches at (116, 102.5).
def inner(text):
    return text[text.index(">", text.index("<svg")) + 1:text.rindex("</svg>")].strip()


def soft(s, kind="fill"):
    """The contour tone inside the white coat: the whisker grey mixed into the coat, so thigh, legs and
    tail read apart. Solid, so shapes can overlap without darker patches."""
    mix = (round(int(s["coat"][i:i + 2], 16) * 0.6 + int(s["whisker"][i:i + 2], 16) * 0.4) for i in (1, 3, 5))
    return kind + '="#' + "".join(f"{v:02X}" for v in mix) + '"'


def paw(x, y, s):
    """A front paw seen from the front, resting on the floor, toes marked in the paw-pad colour."""
    return [fill(f"M{x - 11} {y} C{x - 11} {y - 8} {x - 5} {y - 10} {x} {y - 10} C{x + 6} {y - 10} {x + 11} {y - 8} "
                 f"{x + 11} {y} C{x + 11} {y + 5} {x + 6} {y + 6} {x} {y + 6} C{x - 7} {y + 6} {x - 11} {y + 5} {x - 11} {y} Z", s),
            f'<path d="M{x - 4} {y - 1} C{x - 4.6} {y + 1} {x - 4.4} {y + 3} {x - 3.6} {y + 4.6} '
            f'M{x + 3} {y - 1} C{x + 2.6} {y + 1} {x + 2.8} {y + 3} {x + 3.6} {y + 4.6}" fill="none" '
            f'stroke="{s["bean"]}" stroke-width="1.3" stroke-linecap="round"/>']


def asleep_body(s):
    curl = ("M78 44 C88 31 104 25 121 25 C152 25 174 52 174 78 C174 90 168 100 150 104 "
            "L110 106 L62 106 C54 96 60 60 78 44 Z")
    return svg(200, 120, [
        f'<ellipse cx="108" cy="107" rx="80" ry="6.5" {shadow(s)}/>',
        fill(curl, s),
        # the head's shadow on the shoulder, and the dark hollow the front legs come out of
        f'<path d="M84 38 C101 44 108 62 104 78 C103 86 104 98 110 106 L54 106 L60 50 Z" {soft(s)}/>',
        # the thigh, folded up in front of the belly
        fill("M113 106 C102 90 100 68 111 57 C122 47 144 50 154 66 L154 106 Z", {**s, "rim": None}),
        f'<path d="M109 103 C96 88 95 64 108 54 C117 47 130 46 140 51 C130 49.5 119 50.5 112 57 C101 67 101 88 109 103 Z" {soft(s)}/>',
        # a few hairs on the back
        f'<path d="M98 39 Q102 35.5 107 34.5 M117 34 Q121 32 126 32.5 M136 37 Q141 37 145 39.5" {soft(s, "stroke")} '
        'fill="none" stroke-width="1.5" stroke-linecap="round"/>',
        *paw(78, 101, s),
        *paw(52, 101, s),
    ])


def lying_tail(points, r0, r1, s, grow=0.0, tip=False):
    """A stretch of tail lying against the body, radius r0 to r1, with a soft contour along its upper side.
    The contour grows from nothing over the first `grow` of the length, so the base melts into the hip."""
    n = len(points) - 1
    up, down, line = [], [], []
    for i, (x, y) in enumerate(points):
        (x0, y0), (x1, y1) = points[max(0, i - 1)], points[min(n, i + 1)]
        h = math.hypot(x1 - x0, y1 - y0)
        r = r0 + (r1 - r0) * i / n
        nx, ny = -(y1 - y0) / h * r, (x1 - x0) / h * r          # down or outwards for a tail running left
        u = min(1.0, i / n / grow) if grow else 1.0
        k = 1.5 * u * u * (3 - 2 * u)
        up.append((x + nx, y + ny))
        down.append((x - nx, y - ny))
        line.append((x + nx * (1 + k / r), y + ny * (1 + k / r)))
    def d(pts): return " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    def arc(r, to): return f" A{r:g} {r:g} 0 0 0 {to[0]:.2f} {to[1]:.2f} L"
    end = arc(r1, down[-1]) if tip else " L"
    wrap = arc(r1 + 0.75, down[-1]) + d(down[-8::-1]) if tip else " L" + d(up[::-1])    # thins out under the tip
    contour = f'<path d="M{d(line)}{wrap} Z" {soft(s)}/>'
    x, y = points[0]
    return [contour, f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r0:g}" fill="{s["coat"]}"/>',
            f'<path d="M{d(up)}{end}{d(down[::-1])} Z" fill="{s["coat"]}"/>']


def asleep_tail(s):
    """Leaves the hip along the body's own outline and wraps round the front, as far as the thigh."""
    return svg(200, 120, lying_tail(curve((165.5, 78), (169, 107), (142, 102.5), (116, 102.5), 60), 8, 6.6, s, grow=0.45))


def asleep_tail_tip(s):
    return svg(200, 120, lying_tail(curve((116, 102.5), (108, 102.5), (102, 102), (97, 100.5), 30), 6.6, 5.8, s, tip=True))


def zzz(s):
    """One 'z' of the sleep bubbles, 20 x 20; the QML grows and fades each one as it drifts up."""
    return svg(20, 20, [f'<path d="M4.5 4.5 H15.5 L4.5 15.5 H15.5" fill="none" stroke="{s["text"]}" '
                        'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'])


def asleep_head(s):
    """The sitting head and closed eyes, tilted and laid on the front paws. No chin shade or ear
    tufts here: they read as smudges at this angle."""
    face = "\n".join(line for line in inner(head(s)).split("\n") if 'cx="40" cy="60"' not in line and 'opacity="0.9"' not in line)
    return svg(200, 120, ['<g transform="translate(28 18.6) scale(1.13) rotate(-14 40 68)">'
                          + face + inner(eyes_closed(s)) + '</g>'])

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
        for old in d.glob("*.svg"):
            old.unlink()
        parts = {"body": body(s), "head": head(s), "eyes-open": eyes_open(s), "eyes-closed": eyes_closed(s),
                 "pupils": pupils(s), "tail": tail(s), "paw-rest": front_paw_rest(s),
                 "paw-spread": front_paw_spread(s), "paw-curl": front_paw_curl(s), "pointer": pointer(s)}
        for name, text in parts.items():
            (d / f"{name}.svg").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
