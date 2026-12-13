#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Window Perch, Aurorae edition: the same cat-head title-bar buttons as the compiled Window Perch
decoration, drawn as SVG so it installs from Get New (Aurorae is the only kind of window
decoration Get New can install). Colours are fixed per file, so there is a Light and a Dark theme.

Writes window-perch-light/ and window-perch-dark/ next to this tools/ folder:
  metadata.desktop, <name>rc, decoration.svg, one SVG per button.
Colours: title bar from the Tabby & Tweed .colors files ([WM]), heads from WINDOW_BUTTONS, both
from color-scheme/tabby-and-tweed (the suite's one palette).
"""
import colorsys
import configparser
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
SUITE = HERE.parent.parent
SCHEMES = SUITE / "color-scheme" / "tabby-and-tweed"
sys.path.insert(0, str(SCHEMES / "tools"))
from generate import WINDOW_BUTTONS  # noqa: E402

VERSION = "0.1.0"

# ---------------------------------------------------------------- geometry (px)
SHADOW = 20          # shadow around the window (Aurorae "padding")
UNDER = 12           # how far each frame piece reaches under the window contents (hidden there)
BAR = 30             # title bar height
RADIUS = 6           # rounded top corners
BTN = 20             # button box


def wm_colors(scheme: str) -> dict:
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(SCHEMES / f"{scheme}.colors")
    rgb = lambda s: tuple(int(v) for v in s.split(","))
    wm = cp["WM"]
    return {"bar": rgb(wm["activeBackground"]), "text": rgb(wm["activeForeground"]),
            "bar_in": rgb(wm["inactiveBackground"]), "text_in": rgb(wm["inactiveForeground"]),
            "window": rgb(cp["Colors:Window"]["BackgroundNormal"])}


THEMES = {
    "window-perch-light": dict(name="Window Perch Light", scheme="TabbyAndTweedLight", shadow=0.22),
    "window-perch-dark": dict(name="Window Perch Dark", scheme="TabbyAndTweedDark", shadow=0.55),
}


def hexc(c) -> str:
    return "#%02X%02X%02X" % tuple(round(v) for v in c[:3])


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def parse(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def value(c, f):
    """QColor::lighter/darker: scale the HSV value."""
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
    v = min(1.0, v * f)
    if v >= 1.0 and f > 1:          # Qt lowers saturation once value is maxed out
        s = max(0.0, s - (f - 1) * 0.5)
    return tuple(x * 255 for x in colorsys.hsv_to_rgb(h, s, v))


# ---------------------------------------------------------------- decoration.svg
def shadow_stops(a: float, outward: bool) -> str:
    """Soft falloff: strongest at the window edge."""
    pts = [(0.0, 0.0), (0.35, 0.10), (0.6, 0.30), (0.82, 0.62), (1.0, 1.0)]
    if outward:
        pts = [(1 - o, v) for o, v in reversed(pts)]
    return "".join(f'<stop offset="{o:.2f}" stop-color="#000000" stop-opacity="{a * v:.3f}"/>' for o, v in pts)


class Svg:
    def __init__(self):
        self.defs, self.body, self.n = [], [], 0

    def grad(self, kind, attrs, a, outward):
        self.n += 1
        gid = f"g{self.n}"
        self.defs.append(f'<{kind}Gradient id="{gid}" gradientUnits="userSpaceOnUse" {attrs}>'
                         f'{shadow_stops(a, outward)}</{kind}Gradient>')
        return f"url(#{gid})"

    def text(self, w, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


def frame(svg: Svg, prefix: str, ox: float, oy: float, c: dict, active: bool, a: float):
    """Nine pieces of one window frame laid out side by side from (ox, oy)."""
    S, E = SHADOW, UNDER
    bar = c["bar"] if active else c["bar_in"]
    line = mix(bar, c["text"] if active else c["text_in"], 0.16)
    win = c["window"]
    side_w, top_h, bot_h = S + E, S + BAR + E, S + E
    mid = 24                                     # stretched pieces
    xs = [ox, ox + side_w, ox + side_w + mid]     # left, middle, right columns
    ys = [oy, oy + top_h, oy + top_h + mid]       # top, middle, bottom rows
    ws = [side_w, mid, side_w]
    hs = [top_h, mid, bot_h]
    names = [["topleft", "top", "topright"], ["left", "center", "right"], ["bottomleft", "bottom", "bottomright"]]
    for r in range(3):
        for col in range(3):
            x, y, w, h = xs[col], ys[r], ws[col], hs[r]
            parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000000" fill-opacity="0"/>']
            # where the window edge is inside this piece (None: the piece has no edge on that side)
            left = x + S if col == 0 else None
            right = x + w - S if col == 2 else None
            top = y + S if r == 0 else None
            bottom = y + h - S if r == 2 else None
            wx0 = left if left is not None else x
            wx1 = right if right is not None else x + w
            wy0 = top if top is not None else y
            wy1 = bottom if bottom is not None else y + h
            # shadow: edges by linear gradients, corners by radial ones
            if left is not None:
                g = svg.grad("linear", f'x1="{x}" y1="0" x2="{left}" y2="0"', a, False)
                parts.append(f'<rect x="{x}" y="{wy0}" width="{S}" height="{wy1 - wy0}" fill="{g}"/>')
            if right is not None:
                g = svg.grad("linear", f'x1="{right}" y1="0" x2="{x + w}" y2="0"', a, True)
                parts.append(f'<rect x="{right}" y="{wy0}" width="{S}" height="{wy1 - wy0}" fill="{g}"/>')
            if top is not None:
                g = svg.grad("linear", f'x1="0" y1="{y}" x2="0" y2="{top}"', a, False)
                parts.append(f'<rect x="{wx0}" y="{y}" width="{wx1 - wx0}" height="{S}" fill="{g}"/>')
            if bottom is not None:
                g = svg.grad("linear", f'x1="0" y1="{bottom}" x2="0" y2="{y + h}"', a, True)
                parts.append(f'<rect x="{wx0}" y="{bottom}" width="{wx1 - wx0}" height="{S}" fill="{g}"/>')
            for cx, cy in ((left, top), (right, top), (left, bottom), (right, bottom)):
                if cx is None or cy is None:
                    continue
                g = svg.grad("radial", f'cx="{cx}" cy="{cy}" r="{S}" fx="{cx}" fy="{cy}"', a, True)
                rx = x if cx == left else cx
                ry = y if cy == top else cy
                parts.append(f'<rect x="{rx}" y="{ry}" width="{S}" height="{S}" fill="{g}"/>')
            # behind the rounded top corners the shadow carries on (no gap under the curve)
            if r == 0 and col != 1:
                cx = left if col == 0 else right - RADIUS
                parts.append(f'<rect x="{cx}" y="{top}" width="{RADIUS}" height="{RADIUS}" fill="#000000" fill-opacity="{a:.3f}"/>')
            # the window: 1 px outline, then the title bar (top row) or the window colour under the
            # contents; the top corners are rounded
            for inset, fill in ((0, line), (1, None)):
                x0, x1 = wx0 + (inset if left is not None else 0), wx1 - (inset if right is not None else 0)
                y0, y1 = wy0 + (inset if top is not None else 0), wy1 - (inset if bottom is not None else 0)
                if fill is None:
                    fill = bar if r == 0 else win
                rad = RADIUS - inset
                if r == 0 and col == 0:
                    d = f"M{x0} {y1} V{y0 + rad} A{rad} {rad} 0 0 1 {x0 + rad} {y0} H{x1} V{y1} Z"
                elif r == 0 and col == 2:
                    d = f"M{x0} {y1} V{y0} H{x1 - rad} A{rad} {rad} 0 0 1 {x1} {y0 + rad} V{y1} Z"
                else:
                    d = f"M{x0} {y0} H{x1} V{y1} H{x0} Z"
                parts.append(f'<path d="{d}" fill="{hexc(fill)}"/>')
            # under the title bar the contents begin: paint the window colour there
            if r == 0:
                bx0 = wx0 + (1 if left is not None else 0)
                bx1 = wx1 - (1 if right is not None else 0)
                parts.append(f'<rect x="{bx0}" y="{top + BAR}" width="{bx1 - bx0}" height="{y + h - top - BAR}" fill="{hexc(win)}"/>')
            svg.body.append(f'<g id="{prefix}-{names[r][col]}">' + "".join(parts) + "</g>")
    return xs[2] + side_w - ox, ys[2] + bot_h - oy


def maximized(svg: Svg, prefix: str, ox: float, oy: float, colour):
    """Maximised windows: just the flat title bar, no outline, no shadow."""
    n = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]
    for i, name in enumerate(n):
        x, y = ox + (i % 3) * 10, oy + (i // 3) * 10
        svg.body.append(f'<g id="{prefix}-{name}"><rect x="{x}" y="{y}" width="10" height="10" fill="{hexc(colour)}"/></g>')


def decoration(c: dict, a: float) -> str:
    svg = Svg()
    w, h = frame(svg, "decoration", 0, 0, c, True, a)
    frame(svg, "decoration-inactive", w + 10, 0, c, False, a * 0.6)
    maximized(svg, "decoration-maximized", 0, h + 10, c["bar"])
    maximized(svg, "decoration-maximized-inactive", 40, h + 10, c["bar_in"])
    return svg.text(2 * w + 10, h + 50)


# ---------------------------------------------------------------- buttons
# The cat head from Window Perch (breezebutton.cpp), on an 18-unit grid placed at (1, 1) of the box
HEAD = ("M2.6 1.0 L6.4 4.2 Q9.0 3.6 11.6 4.2 L15.4 1.0 Q16.4 4.6 16.3 7.0 "
        "C17.6 9.2 17.4 17.6 9.0 17.6 C0.6 17.6 0.4 9.2 1.7 7.0 Q1.6 4.6 2.6 1.0 Z")
EY, LX, RX = 10.9, 6.0, 12.0


def eyes(kind: str, colour: str, checked: bool) -> str:
    st = f'fill="none" stroke="{colour}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"'
    out = []
    for x in (LX, RX):
        if kind == "close":
            out.append(f'<path d="M{x - 1.4} {EY - 1.4} L{x + 1.4} {EY + 1.4} M{x + 1.4} {EY - 1.4} L{x - 1.4} {EY + 1.4}" {st}/>')
        elif kind == "maximize":
            out.append(f'<circle cx="{x}" cy="{EY}" r="1.4" {st}/>')
        elif kind == "restore":
            out.append(f'<path d="M{x - 1.6} {EY + 0.8} L{x} {EY - 0.8} L{x + 1.6} {EY + 0.8}" {st}/>')
        elif kind == "minimize":
            out.append(f'<path d="M{x - 1.7} {EY} H{x + 1.7}" {st}/>')
        elif kind == "alldesktops":
            out.append(f'<circle cx="{x}" cy="{EY}" r="{2.4 if checked else 2.0}" fill="{colour}"/>')
        elif kind == "shade":
            out.append(f'<path d="M{x - 1.6} {EY - 0.9} H{x + 1.6} M{x - 1.6} {EY + 0.9} H{x + 1.6}" {st}/>')
        elif kind == "keepbelow":
            out.append(f'<path d="M{x - 1.6} {EY - 0.8} L{x} {EY + 0.8} L{x + 1.6} {EY - 0.8}" {st}/>')
        elif kind == "keepabove":
            out.append(f'<path d="M{x - 1.6} {EY - 0.2} L{x} {EY - 1.8} L{x + 1.6} {EY - 0.2}" {st}/>')
        elif kind == "help":
            out.append(f'<path d="M{x - 1.4} {EY - 1.7} Q{x - 1.4} {EY - 3.1} {x} {EY - 3.1} Q{x + 1.4} {EY - 3.1} {x + 1.4} {EY - 1.8} '
                       f'Q{x + 1.4} {EY - 0.7} {x} {EY - 0.3} V{EY + 0.4}" {st.replace("1.3", "1.1")}/>'
                       f'<circle cx="{x}" cy="{EY + 2.2:.1f}" r="0.7" fill="{colour}"/>')
    return "".join(out)


BUTTONS = {
    "close": "close", "minimize": "minimize", "maximize": "maximize", "restore": "maximize",
    "alldesktops": "on_all_desktops", "keepabove": "keep_above", "keepbelow": "keep_below",
    "shade": "shade", "help": None,
}
TOGGLES = {"alldesktops", "keepabove", "keepbelow", "shade"}


def button(kind: str, c: dict) -> str:
    key = BUTTONS[kind]
    cat = parse(WINDOW_BUTTONS[key]) if key else None
    eye = WINDOW_BUTTONS["eyes"]
    rest_in = c["text_in"]
    if cat is None:                                       # help: a plain head in the text colour
        cat_c, hover_c, press_c = c["text"], c["text"], mix(c["text"], c["bar"], 0.25)
        eye_c = hexc(c["bar"])
    else:
        cat_c, hover_c, press_c = cat, value(cat, 1.12), value(cat, 1 / 1.25)
        eye_c = eye
    # (state, head colour, opacity, show eyes); toggles show their eyes when checked ("pressed")
    states = [
        ("active", cat_c, 1.0 if cat else 0.55, False),
        ("hover", hover_c, 1.0, True),
        ("pressed", press_c, 1.0, True),
        ("inactive", rest_in, 0.28, False),
        ("hover-inactive", hover_c, 1.0, True),
        ("pressed-inactive", press_c, 1.0, True),
        ("deactivated", c["text"], 0.12, False),
        ("deactivated-inactive", rest_in, 0.12, False),
    ]
    body = []
    for i, (state, colour, op, show) in enumerate(states):
        x = i * (BTN + 4)
        checked = state.startswith("pressed") and kind in TOGGLES
        mark = eyes(kind, eye_c, checked) if show else ""
        body.append(f'<g id="{state}-center"><rect x="{x}" y="0" width="{BTN}" height="{BTN}" fill="#000000" fill-opacity="0"/>'
                    f'<g transform="translate({x + 1} 1)"><path d="{HEAD}" fill="{hexc(colour)}" fill-opacity="{op}"/>{mark}</g></g>')
    w = len(states) * (BTN + 4)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{BTN}" viewBox="0 0 {w} {BTN}">'
            + "".join(body) + "</svg>\n")


# ---------------------------------------------------------------- metadata and config
def rgbs(c):
    return ",".join(str(round(v)) for v in c)


def rc(c: dict) -> str:
    return f"""[General]
ActiveTextColor={rgbs(c["text"])}
InactiveTextColor={rgbs(c["text_in"])}
UseTextShadow=false
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=120
Shadow=true

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=5
TitleEdgeBottom=5
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized=5
TitleEdgeBottomMaximized=5
TitleEdgeLeftMaximized=6
TitleEdgeRightMaximized=6
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight={BAR - 10}
ButtonWidth={BTN}
ButtonHeight={BTN}
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop={SHADOW}
PaddingBottom={SHADOW}
PaddingLeft={SHADOW}
PaddingRight={SHADOW}
"""


def metadata(folder: str, t: dict) -> str:
    return f"""[Desktop Entry]
Name={t["name"]}
Comment=Window Perch for Get New: cat-head title-bar buttons, part of One Man Nine Lives
X-KDE-PluginInfo-Author=techonerd
X-KDE-PluginInfo-Email=techonerd1.0@gmail.com
X-KDE-PluginInfo-Name={folder}
X-KDE-PluginInfo-Version={VERSION}
X-KDE-PluginInfo-Website=https://github.com/one-man-nine-lives/one-man-nine-lives
X-KDE-PluginInfo-Category=
X-KDE-PluginInfo-Depends=
X-KDE-PluginInfo-License=GPL-3.0-or-later
X-KDE-PluginInfo-EnabledByDefault=true
"""


def main() -> int:
    for folder, t in THEMES.items():
        c = wm_colors(t["scheme"])
        out = HERE / folder
        out.mkdir(exist_ok=True)
        for old in out.glob("*.svg"):
            old.unlink()
        (out / "metadata.desktop").write_text(metadata(folder, t))
        (out / f"{folder}rc").write_text(rc(c))
        (out / "decoration.svg").write_text(decoration(c, t["shadow"]))
        for kind in BUTTONS:
            (out / f"{kind}.svg").write_text(button(kind, c))
        print(f"wrote {out.relative_to(SUITE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
