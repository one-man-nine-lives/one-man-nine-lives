#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Solid system icons for Thumbs & Paws: panel, its pop-ups and the power menu.

One style for all of them: filled shapes, details cut out, the unused part of a level faded, and a small
badge in the bottom right corner for states. They are plain on purpose: at 22 px a cat would only be noise.
Every colour is a ColorScheme class, so Plasma recolours them to match the panel they sit on.

Drawn on a 22 grid inside 2..20 (wide ones inside 1..21). Shapes are joined and cut with skia-pathops
(Debian: python3-skia-pathops, python3-fonttools), so the files hold plain filled paths and no masks.
Used by generate.py: icons() returns {name: Icon}.
"""
import math
from dataclasses import dataclass, field

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import SVGPath, parse_path
from pathops import FillType, LineCap, LineJoin, Path, PathOp, op

FADE = 0.35
GAP = 1.1       # clear space round a badge or slash


# ---------------------------------------------------------------- shapes
def P(d):
    p = Path()
    parse_path(d, p.getPen(glyphSet=None))
    return p


def S(d, w, cap=LineCap.ROUND_CAP, join=LineJoin.ROUND_JOIN):
    p = P(d) if isinstance(d, str) else Path(d)
    p.stroke(w, cap, join, 4)
    p.convertConicsToQuads()
    p.simplify()
    return p


def C(x, y, r, ry=None):
    ry = ry or r
    return P(f"M{x - r} {y} A{r} {ry} 0 1 1 {x + r} {y} A{r} {ry} 0 1 1 {x - r} {y} Z")


def R(x, y, w, h, r=0.0):
    if not r:
        return P(f"M{x} {y} H{x + w} V{y + h} H{x} Z")
    return P(f"M{x + r} {y} H{x + w - r} A{r} {r} 0 0 1 {x + w} {y + r} V{y + h - r} A{r} {r} 0 0 1 {x + w - r} {y + h} "
             f"H{x + r} A{r} {r} 0 0 1 {x} {y + h - r} V{y + r} A{r} {r} 0 0 1 {x + r} {y} Z")


def add(*ps):
    out = ps[0]
    for p in ps[1:]:
        out = op(out, p, PathOp.UNION)
    return out


def cut(a, *bs):
    for b in bs:
        a = op(a, b, PathOp.DIFFERENCE)
    return a


def both(a, b):
    return op(a, b, PathOp.INTERSECTION)


def grow(p, by):
    return add(p, S(p, 2 * by))


def soft(d, r):
    """Closed path with its corners rounded by r (the shape grows by r)."""
    return grow(P(d), r)


def at(p, x=0.0, y=0.0, k=1.0):
    """Scale p about (11, 11) by k, then move it."""
    out = Path(fillType=p.fillType)
    p.draw(TransformPen(out.getPen(glyphSet=None), (k, 0, 0, k, 11 - 11 * k + x, 11 - 11 * k + y)))
    return out


def flip(p):
    out = Path(fillType=p.fillType)
    p.draw(TransformPen(out.getPen(glyphSet=None), (-1, 0, 0, 1, 22, 0)))
    return out


# ---------------------------------------------------------------- icons
@dataclass
class Icon:
    layers: list = field(default_factory=list)      # (Path, class, opacity)
    wide: bool = False

    def map(self, fn):
        return Icon([(fn(p), c, o) for p, c, o in self.layers], self.wide)


def solid(*ps, wide=False):
    return Icon([(add(*ps), "Text", 1)], wide)


def faded(icon, o=FADE):
    return Icon([(p, "Text", min(a, o)) for p, c, a in icon.layers], icon.wide)


def badge(icon, shape, colour="Text", gap=GAP):
    """Put shape on top of icon with clear space round it."""
    hole = grow(shape, gap)
    return Icon([(cut(p, hole), c, o) for p, c, o in icon.layers] + [(shape, colour, 1)], icon.wide)


def slashed(icon):
    line = S("M3.6 3.6 L18.4 18.4", 1.7)
    return badge(faded(icon, 0.6), line, gap=0.9)


LOCK = cut(add(R(13, 15.4, 7, 5, 1), cut(R(14.2, 12.4, 4.6, 6, 2.3), R(15.5, 13.7, 2, 5, 1))), C(16.5, 17.8, 0.01))
BANG = add(R(16.6, 11.6, 2.4, 5.6, 1.2), C(17.8, 19.2, 1.3))
CROSS = S("M14.2 14.2 L19 19 M19 14.2 L14.2 19", 1.9)
DOT = C(17, 17, 3)


def locked(i):
    return badge(i, LOCK, gap=0.9)


def limited(i):
    return badge(i, BANG, "NeutralText", 0.9)


def crossed(i):
    return badge(faded(i, 0.6), CROSS, "NegativeText", 0.9)


def glyph(line, fills, x, y, size, width):
    """One of the folder emblems from generate.py (16 unit box) as a shape."""
    raw = S(line, width * 16 / size)
    if fills:
        f = Path(fillType=FillType.EVEN_ODD)
        SVGPath.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{fills}</svg>').draw(f.getPen(glyphSet=None))
        raw = add(raw, f)
    out, k = Path(fillType=raw.fillType), size / 16
    raw.draw(TransformPen(out.getPen(glyphSet=None), (k, 0, 0, k, x, y)))
    return out


def paw(x, y, k):
    """The paw print of the colour icons as a shape."""
    pad = P("M0 -2.3 C1.8 -2.3 2.6 -0.8 3.8 0.5 C5.2 2 4.9 4.6 2.9 4.7 C1.8 4.75 1.1 4 0 4 C-1.1 4 -1.8 4.75 -2.9 4.7 "
            "C-4.9 4.6 -5.2 2 -3.8 0.5 C-2.6 -0.8 -1.8 -2.3 0 -2.3 Z")
    out = add(pad, C(-5.3, -2.3, 1.4, 2), C(-2.1, -5.5, 1.5, 2.2), C(2.1, -5.5, 1.5, 2.2), C(5.3, -2.3, 1.4, 2))
    moved = Path(fillType=out.fillType)
    out.draw(TransformPen(moved.getPen(glyphSet=None), (k, 0, 0, k, x, y)))
    return moved


def icons(folders=None, glyphs=None, fills=None):
    """folders: {symbolic icon name: emblem or None}; glyphs and fills: the emblems, from generate.py."""
    out = {}

    def put(icon, *names):
        for n in names:
            assert n not in out, n
            out[n] = icon

    # ---- Wi-Fi: one solid fan, filled from the bottom up
    fan = soft("M11 18.4 L2.6 9 A12.6 12.6 0 0 1 19.4 9 Z", 0.8)

    def wifi(level):
        if level >= 100:
            return Icon([(fan, "Text", 1)], True)
        reach = C(11, 19, {0: 0.01, 20: 5.2, 40: 7.2, 60: 9.2, 80: 11.2}[level])
        if level == 0:
            return Icon([(fan, "Text", FADE)], True)
        return Icon([(cut(fan, reach), "Text", FADE), (both(fan, reach), "Text", 1)], True)
    for v in (0, 20, 40, 60, 80, 100):
        put(wifi(v), f"network-wireless-{v}", f"network-wireless-connected-{v:02d}")
        put(locked(wifi(v)), f"network-wireless-{v}-locked")
        put(limited(wifi(v)), f"network-wireless-{v}-limited")
    put(wifi(20), "network-wireless-connected-25", "network-wireless-signal-weak")
    put(wifi(40), "network-wireless-connected-50", "network-wireless-signal-ok")
    put(wifi(80), "network-wireless-connected-75", "network-wireless-signal-good")
    put(wifi(100), "network-wireless", "network-wireless-on", "network-wireless-signal-excellent")
    put(wifi(0), "network-wireless-signal-none", "network-wireless-available")
    put(wifi(40), "network-wireless-acquiring")
    put(crossed(wifi(100)), "network-wireless-disconnected")
    put(slashed(wifi(100)), "network-wireless-off")
    ring = cut(C(11, 9.6, 8.2), C(11, 9.6, 6.2))
    inner = cut(C(11, 9.6, 4.6), C(11, 9.6, 2.9))
    wedge = P("M11 9.6 L4 21 H18 Z")
    put(solid(cut(add(ring, inner), wedge), C(11, 9.6, 1.9), R(10, 10, 2, 10, 1)), "network-wireless-hotspot")

    # ---- wired: a network socket
    socket = cut(R(2.5, 3.5, 17, 15, 2.6), soft("M6.6 14.4 V9.9 H8.8 V7.9 H13.2 V9.9 H15.4 V14.4 Z", 0.6))
    pins = add(*(R(x, 12, 1.2, 3.2) for x in (7.2, 9.3, 11.5, 13.6)))
    wired = solid(socket, pins)
    put(wired, "network-wired", "network-wired-activated", "network-rj45-female")
    put(faded(wired), "network-wired-available")
    put(locked(wired), "network-wired-activated-locked")
    put(limited(wired), "network-wired-activated-limited")
    put(crossed(wired), "network-wired-disconnected", "network-wired-unavailable")

    # ---- Bluetooth: the rune cut out of a filled oval
    rune = S("M7.9 8 L14 14 L11 16.9 V5.1 L14 8 L7.9 14", 1.5)
    oval = cut(C(11, 11, 6.6, 9), rune)
    bt = solid(oval)
    put(bt, "network-bluetooth", "network-wireless-bluetooth", "preferences-system-bluetooth-symbolic")
    on = Icon([(add(at(oval, k=0.95), C(2.3, 11, 1.2), C(19.7, 11, 1.2)), "Text", 1)], True)
    put(on, "network-bluetooth-activated", "preferences-system-bluetooth-activated-symbolic")
    put(locked(on), "network-bluetooth-activated-locked")
    put(slashed(bt), "network-bluetooth-inactive-symbolic", "preferences-system-bluetooth-inactive-symbolic")
    cell = cut(R(13.4, 11.4, 6.6, 9.2, 1.4), R(0, 0, 0.1, 0.1))
    put(badge(bt, add(cell, R(15.2, 10.2, 3, 2, 0.6))), "preferences-system-bluetooth-battery-symbolic")

    # ---- devices
    phone = cut(R(5.5, 2, 11, 18, 2.4), R(9.2, 4, 3.6, 1.2, 0.6), R(8.2, 16.9, 5.6, 1.1, 0.55))
    put(solid(phone), "kdeconnect-tray", "phone", "smartphone", "phone-battery", "phone-apple-iphone")
    usb = add(cut(R(7, 2, 8, 7, 1), R(8.8, 4, 1.5, 2), R(11.7, 4, 1.5, 2)), cut(R(5, 8.2, 12, 11.8, 2.4), C(11, 15.8, 1.2)))
    put(solid(cut(usb, R(5, 7.6, 12, 0.9)), cut(R(5, 8.5, 12, 11.5, 2.4), C(11, 15.8, 1.3))), "device-notifier-symbolic")
    card = cut(soft("M6 18.6 V7.6 L10 3.4 H16 V18.6 Z", 1.2), *(R(x, 4.6, 1.3, 3.6, 0.4) for x in (9.6, 12, 14.4)))
    put(solid(card), "media-flash-sd-mmc")
    body = cut(R(2, 7.4, 18, 8.6, 2), C(16.8, 10.2, 1), R(5.2, 12.4, 11.6, 4))
    printer = solid(R(6, 2.6, 10, 3.6, 0.9), body, R(6.4, 13.6, 9.2, 6, 0.9))
    put(printer, "printer", "printer-laser", "printer-network-symbolic", "printer-printing-symbolic")
    put(crossed(printer), "printer-error")
    put(limited(printer), "printer-warning")
    mouse = cut(R(5.5, 2, 11, 18, 5.5), R(10.1, 5, 1.8, 4.6, 0.9))
    put(solid(mouse), "input-mouse", "input-mouse-battery")
    rows = [R(x, y, 1.8, 1.8, 0.4) for y in (7.6, 10.7) for x in (3.9, 7, 10.1, 13.2, 16.3)]
    keys = Icon([(cut(R(1.5, 5, 19, 12, 2.2), *rows, R(6.4, 13.6, 9.2, 1.6, 0.6)), "Text", 1)], True)
    put(keys, "input-keyboard", "input-keyboard-battery", "input-keyboard-virtual", "input-keyboard-virtual-on")
    put(slashed(keys), "input-keyboard-virtual-off")
    lit = add(at(keys.layers[0][0], y=3.6, k=0.9), S("M11 1.8 V4.6 M4.6 3 L6.2 5.4 M17.4 3 L15.8 5.4", 1.6))
    put(Icon([(lit, "Text", 1)], True), "input-keyboard-brightness")
    pad = cut(R(2.5, 4, 17, 14, 2.4), R(2, 13.2, 18, 1.1), R(10.45, 13.5, 1.1, 5))
    put(solid(pad), "input-touchpad", "input-touchpad-on")
    put(slashed(solid(pad)), "input-touchpad-off")
    game = soft("M6.4 6.2 H15.6 C17.6 6.2 18.4 7.6 18.8 9.6 L19.6 14.4 C19.9 16.6 17.4 17 16.4 15.4 L15 13.2 H7 L5.6 15.4 "
                "C4.6 17 2.1 16.6 2.4 14.4 L3.2 9.6 C3.6 7.6 4.4 6.2 6.4 6.2 Z", 0.6)
    game = cut(game, S("M7.2 7.9 V11.5 M5.4 9.7 H9", 1.3, LineCap.BUTT_CAP), C(14.4, 10.9, 0.95), C(16.6, 8.7, 0.95))
    put(Icon([(game, "Text", 1)], True), "input-gamepad")
    web = add(cut(C(11, 9, 7), cut(C(11, 9, 4.3), C(11, 9, 2.5))), soft("M7.4 18.8 L8.6 17.4 H13.4 L14.6 18.8 Z", 0.8))
    put(solid(web), "camera-web")
    film = add(R(2, 5.5, 12.4, 11, 2.4), soft("M16.4 10.2 L19.2 7.8 V14.2 L16.4 11.8 Z", 0.8))
    put(solid(film), "camera-video", "camera-on", "camera-ready")
    put(slashed(solid(film)), "camera-off")
    photo = cut(add(R(2, 6, 18, 12, 2.4), soft("M8.4 4.8 H13.6 L14.8 7 H7.2 Z", 0.8)), cut(C(11, 11.8, 4.2), C(11, 11.8, 2.5)))
    put(solid(photo), "camera-photo")

    # ---- sound
    cone = soft("M2.9 8.9 H5.9 L10.1 5 V17 L5.9 13.1 H2.9 Z", 0.8)
    near = S("M13.6 8 A4.4 4.4 0 0 1 13.6 14", 1.9)
    wide_ = S("M16 4.8 A8.6 8.6 0 0 1 16 17.2", 1.9)

    def volume(a, b, colour="Text"):
        return Icon([(cone, "Text", 1), (near, colour if a == 1 else "Text", a), (wide_, colour if b == 1 else "Text", b)])
    vol = {"audio-volume-high": volume(1, 1), "audio-volume-medium": volume(1, FADE), "audio-volume-low": volume(FADE, FADE),
           "audio-volume-high-warning": volume(1, 1, "NeutralText"), "audio-volume-high-danger": volume(1, 1, "NegativeText"),
           "audio-volume-muted": slashed(volume(1, 1)), "audio-on": volume(1, 1), "audio-ready": volume(FADE, FADE),
           "audio-off": slashed(volume(1, 1))}
    capsule = R(7.6, 2, 6.8, 11, 3.4)
    stand = add(S("M4.9 10.4 A6.1 6.1 0 0 0 17.1 10.4", 1.8), R(10.1, 16.4, 1.8, 3.6, 0.9))

    def mic(level):
        full = R(7, 13 - 11 * level, 8, 11)
        layers = [(stand, "Text", 1), (both(capsule, full), "Text", 1)]
        return Icon(layers + ([(cut(capsule, full), "Text", FADE)] if level < 1 else []))
    vol |= {"microphone-sensitivity-high": mic(1), "microphone-sensitivity-medium": mic(0.62), "microphone-sensitivity-low": mic(0.3),
            "microphone-sensitivity-muted": slashed(mic(1)), "mic-on": mic(1), "mic-ready": mic(0.3)}
    for n, i in vol.items():
        put(i, n)
        if n != "audio-off":
            put(i if "mic" in n else i.map(flip), n + "-rtl")
            put(out[n + "-rtl"], n + "-symbolic-rtl")
    put(vol["audio-off"].map(flip), "audio-off-rtl", "audio-off-symbolic-rtl")
    put(slashed(mic(1)), "mic-off")
    put(mic(1), "audio-input-microphone")
    put(volume(1, 1), "audio-card", "audio-card-bluetooth")
    band = S("M4.2 13 V10.6 A6.8 6.8 0 0 1 17.8 10.6 V13", 1.9)
    cups = add(R(2.4, 11.2, 5, 8, 2), R(14.6, 11.2, 5, 8, 2))
    put(solid(band, cups), "audio-headphones", "audio-headphones-bluetooth")
    put(solid(band, at(cups, y=-1), S("M17.4 16 C17.4 18.8 15.6 19.6 12.6 19.6", 1.5), C(11.6, 19.3, 1.5)), "audio-headset", "audio-headset-bluetooth")
    put(solid(cut(R(5, 2, 12, 18, 2.4), C(11, 6, 1.6), cut(C(11, 13.4, 4.2), C(11, 13.4, 2)))), "audio-speakers", "audio-speakers-bluetooth")

    # ---- battery: a solid cell, the empty part faded
    shell = R(1.6, 6, 16.8, 10, 2.8)
    nub = both(C(18.6, 11, 2.1, 2.4), R(19.1, 8, 4, 6))
    bolt = soft("M10.9 5.4 L6.6 11.6 H9.6 L9 16.6 L13.4 10.4 H10.4 Z", 0.5)

    def battery(level, colour=None):
        colour = colour or ("NegativeText" if level <= 10 else "NeutralText" if level <= 20 else "Text")
        full = R(0, 0, 1.6 + 16.8 * level / 100, 22)
        layers = [(cut(add(shell, nub), full), colour if level == 0 else "Text", FADE if level else 0.6)]
        if level:
            layers.append((both(add(shell, nub), full), colour, 1))
        if level >= 100:
            layers = [(add(shell, nub), colour, 1)]
        return Icon(layers, True)

    def charging(i):
        return badge(Icon([(p, "Text", o) for p, _, o in i.layers], True), bolt, "PositiveText", 0.9)
    leaf_d = "M5 17 C3 8.4 9 4.4 18 4.2 C18.6 13 14 18.4 6.8 16.8 Z"
    leaf = cut(soft(leaf_d, 0.7), S("M6.6 15.4 C8.6 11.8 11 9.6 14 7.9", 1.2))
    leaf = add(leaf, cut(S("M3.4 18.9 L6.4 15.6", 1.6), R(0, 0, 0.1, 0.1)))
    small_leaf = at(soft(leaf_d, 0.7), 5.6, 5.2, 0.46)
    small_up = soft("M16.6 12.4 L19.4 18.6 L16.6 17.2 L13.8 18.6 Z", 0.8)
    rocket = add(soft("M18.6 3.4 C12.6 3.2 9.2 6.4 7.4 11 L11 14.6 C15.6 12.8 18.8 9.4 18.6 3.4 Z", 0.8),
                 soft("M6.6 8.6 L3.6 11.6 L6 12 Z", 0.6), soft("M13.4 15.4 L10.4 18.4 L10 16 Z", 0.6), S("M5.4 15 L3.4 18.6 L7 16.6", 1.5))
    rocket = cut(rocket, C(13.9, 8.1, 1.7))
    level_ = range(0, 101, 10)
    for v in level_:
        for ch in (False, True):
            base = charging(battery(v)) if ch else battery(v)
            n = f"battery-{v:03d}" + ("-charging" if ch else "")
            put(base, n, n + "-profile-balanced")
            put(badge(base, small_leaf, gap=0.9), n + "-profile-powersave")
            put(badge(base, small_up, gap=0.9), n + "-profile-performance")
    for n, v in (("empty", 0), ("caution", 10), ("low", 20), ("good", 60), ("full", 100)):
        put(battery(v), f"battery-{n}")
        put(charging(battery(v)), f"battery-{n}-charging")
    put(crossed(battery(100)), "battery-missing")
    put(charging(battery(100)), "battery-ups", "battery-full-charged-symbolic")
    put(solid(leaf), "battery-profile-powersave")
    put(solid(rocket), "battery-profile-performance")
    scale = add(S("M11 4 V18 M6.6 18.6 H15.4 M4 6.4 H18", 1.8), soft("M2.6 12.6 H7.8 A2.6 2.6 0 0 1 2.6 12.6 Z", 0.6),
                soft("M14.2 12.6 H19.4 A2.6 2.6 0 0 1 14.2 12.6 Z", 0.6), S("M5.2 6.4 L3 12 M5.2 6.4 L7.4 12 M16.8 6.4 L14.6 12 M16.8 6.4 L19 12", 0.9))
    put(Icon([(scale, "Text", 1)], True), "battery-profile-balanced")

    # ---- light
    def sun(r, ray0, ray1, w, cx=11.0, cy=11.0):
        rays = " ".join(f"M{cx + ray0 * math.cos(a):.2f} {cy + ray0 * math.sin(a):.2f} L{cx + ray1 * math.cos(a):.2f} "
                        f"{cy + ray1 * math.sin(a):.2f}" for a in (math.pi / 4 * i for i in range(8)))
        return add(C(cx, cy, r), S(rays, w))
    put(solid(sun(4.4, 7, 8.4, 1.9)), "brightness-high", "redshift-status-day")
    put(solid(sun(3.6, 6.4, 6.5, 1.9)), "brightness-low", "low-brightness")
    screen = add(R(1.6, 3.4, 18.8, 12.6, 2.2), R(6.4, 17.4, 9.2, 1.9, 0.9))
    put(Icon([(cut(screen, sun(2.1, 3.7, 4.5, 1.1, 11, 9.7)), "Text", 1)], True), "video-display-brightness")
    moon_d = "M9.8 2.9 A8.6 8.6 0 1 0 19.1 12.2 A7 7 0 0 1 9.8 2.9 Z"
    bulb = add(soft("M7.8 14 C7.8 12.4 5.4 11.4 5.4 8.2 A5.6 5.6 0 0 1 16.6 8.2 C16.6 11.4 14.2 12.4 14.2 14 Z", 0.5),
               R(7.6, 15.6, 6.8, 1.8, 0.9), R(9, 18.4, 4, 1.8, 0.9))
    bulb = cut(bulb, at(P(moon_d), 0.1, -2.6, 0.36))
    put(solid(bulb), "redshift-status-on")
    put(slashed(solid(bulb)), "redshift-status-off")

    # ---- keep awake: a hot cup
    cup = add(R(3, 8.4, 12.4, 9, 3), cut(R(12.4, 9.8, 7, 5.6, 2.8), R(14, 11.4, 3.8, 2.4, 1.2)), R(3, 18.6, 12.4, 1.6, 0.8))
    cup = add(cup, R(3, 8.4, 12.4, 4, 0.8))
    put(solid(cup, S("M6.6 2.8 C5.6 4.2 7.6 5 6.6 6.4 M11.4 2.8 C10.4 4.2 12.4 5 11.4 6.4", 1.4)), "system-suspend-inhibited")
    put(solid(cup), "system-suspend-uninhibited")

    # ---- notifications and status
    bell = add(soft("M11 3.6 C7.4 3.6 6.2 6.4 6.2 9.4 C6.2 12.4 5.2 13.4 4.2 15.2 H17.8 C16.8 13.4 15.8 12.4 15.8 9.4 C15.8 6.4 14.6 3.6 11 3.6 Z", 0.8),
               C(11, 3, 1.3), both(C(11, 17.2, 2.5), R(5, 17.4, 12, 5)))
    put(solid(bell), "notifications", "notification-inactive", "notification-empty")
    ring_ = S("M3.2 8 C3.4 5.8 4.2 4.2 5.6 2.9 M18.8 8 C18.6 5.8 17.8 4.2 16.4 2.9", 1.7)
    put(solid(at(bell, y=0.8, k=0.92), ring_), "notification-active")
    put(slashed(solid(bell)), "notifications-disabled", "notification-disabled")
    put(solid(at(bell, k=0.62)), "notification-progress-active", "notification-progress-inactive")
    board = cut(R(4, 3.6, 14, 16.4, 2.2), R(6.4, 1, 9.2, 5.6, 1.6), *(R(7, y, w, 1.4, 0.7) for y, w in ((9.2, 8), (12.1, 8), (15, 5))))
    put(solid(board, R(7.5, 1.8, 7, 3.7, 1.2)), "klipper-symbolic")
    disc = C(11, 11, 9)
    arrow = add(soft("M11 6.1 L14.6 10 H7.4 Z", 0.6), R(9.9, 9.6, 2.2, 6.6, 1))
    put(solid(cut(disc, S("M6.8 11.3 L9.8 14.3 L15.3 8.2", 2))), "update-none")
    up = solid(cut(disc, arrow))
    put(badge(up, DOT, "Highlight"), "update-low")
    put(badge(up, DOT, "NeutralText"), "update-medium")
    put(badge(up, DOT, "NegativeText"), "update-high")

    def spin(r=4.6, w=1.8, k=1.0, cx=11.0, cy=11.0):
        """Two arrows chasing each other."""
        arcs = S(f"M{cx - r * 0.87:.2f} {cy - r * 0.5:.2f} A{r} {r} 0 0 1 {cx + r * 0.87:.2f} {cy - r * 0.5:.2f} "
                 f"M{cx + r * 0.87:.2f} {cy + r * 0.5:.2f} A{r} {r} 0 0 1 {cx - r * 0.87:.2f} {cy + r * 0.5:.2f}", w, LineCap.BUTT_CAP)
        h = 2.1 * k
        tip = soft(f"M{cx + r * 0.87 - 1.9 * h:.2f} {cy - r * 0.5 + 0.35 * h:.2f} H{cx + r * 0.87 + 0.5 * h:.2f} V{cy - r * 0.5 - 2 * h:.2f} Z", 0.3)
        tail = soft(f"M{cx - r * 0.87 + 1.9 * h:.2f} {cy + r * 0.5 - 0.35 * h:.2f} H{cx - r * 0.87 - 0.5 * h:.2f} V{cy + r * 0.5 + 2 * h:.2f} Z", 0.3)
        return add(arcs, tip, tail)
    put(solid(cut(disc, spin())), "update-busy")
    tile = R(3, 2.6, 16, 14, 2.4)
    chev = R(6, 18, 10, 1.8, 0.9)
    letter_a = S("M7.8 13 L11 5.8 L14.2 13 M9 10.8 H13", 1.6)
    one = S("M9 7.6 L11.4 6 V13", 1.7)
    put(solid(cut(tile, letter_a), chev), "input-caps-on")
    put(solid(cut(tile, one), chev), "input-num-on")
    put(solid(cut(tile, at(letter_a, -3, 0, 0.8), at(one, 3.8, -0.2, 0.85)), chev), "input-combo-on")
    shield = soft("M11 2.9 C13.4 4.6 15.8 5.2 18 5.3 C18.2 11.8 16.2 16.4 11 19 C5.8 16.4 3.8 11.8 4 5.3 C6.2 5.2 8.6 4.6 11 2.9 Z", 0.8)
    put(solid(cut(shield, S("M7.4 10.8 L10.2 13.6 L14.8 8.2", 2))), "security-high")
    put(Icon([(cut(shield, R(9.9, 5.8, 2.2, 6.2, 1.1), C(11, 14.6, 1.3)), "NeutralText", 1)]), "security-medium")
    put(Icon([(cut(shield, S("M8 7.8 L14 13.8 M14 7.8 L8 13.8", 2)), "NegativeText", 1)]), "security-low")
    cloud = soft("M6 16.8 A3.9 3.9 0 0 1 5.6 9 A5.6 5.6 0 0 1 16.2 8.4 A4.2 4.2 0 0 1 16.4 16.8 Z", 0.8)

    def sky(mark, colour="Text", o=1):
        return Icon([(cut(cloud, mark), colour, o)], True)
    put(sky(spin(2.9, 1.4, 0.62, 11, 12.4)), "state-sync")
    put(sky(S("M8 12.4 L10.2 14.5 L14.2 10", 1.8)), "state-ok")
    put(sky(S("M8.8 10.2 L13.2 14.6 M13.2 10.2 L8.8 14.6", 1.8), "NegativeText"), "state-error")
    put(sky(add(R(10, 7.4, 2, 4.8, 1), C(11, 14.3, 1.2)), "NeutralText"), "state-warning")
    put(sky(add(R(10, 10.6, 2, 5, 1), C(11, 8.5, 1.2))), "state-information")
    put(sky(add(R(8.2, 9.4, 1.9, 5.8, 0.8), R(11.9, 9.4, 1.9, 5.8, 0.8))), "state-pause")
    put(sky(add(R(10, 8, 2, 5, 0.8), soft("M11 15.4 L8.4 12.4 H13.6 Z", 0.4))), "state-download")
    put(slashed(Icon([(cloud, "Text", 1)], True)), "state-offline")
    put(solid(cut(disc, S("M11 5.6 V11.2 L14.6 13.4", 1.9))), "clock", "clock-large")

    # ---- power and session
    power = add(S("M8 7.4 A5 5 0 1 0 14 7.4", 1.9), R(10.05, 4.6, 1.9, 6.6, 0.95))
    put(solid(cut(disc, power)), "system-shutdown")
    put(badge(solid(cut(disc, power)), DOT, "Highlight"), "system-shutdown-update")
    again = add(S("M15.3 9 A4.8 4.8 0 1 0 15.8 11.6", 1.9), soft("M16.6 5.4 V9.9 H12.1 Z", 0.4))
    put(solid(cut(disc, again)), "system-reboot")
    put(badge(solid(cut(disc, again)), DOT, "Highlight"), "system-reboot-update")
    moon = soft(moon_d, 0.5)
    zed = S("M14 3.6 H18.2 L14 8.6 H18.2", 1.6)
    put(Icon([(cut(moon, grow(zed, 0.9)), "Text", 1), (zed, "Text", 1)]), "system-suspend")
    flake = " ".join(f"M11 11 L{11 + 6 * math.cos(a):.2f} {11 + 6 * math.sin(a):.2f} "
                     f"M{11 + 3.6 * math.cos(a) + 1.9 * math.cos(a + 0.9):.2f} {11 + 3.6 * math.sin(a) + 1.9 * math.sin(a + 0.9):.2f} "
                     f"L{11 + 3.4 * math.cos(a):.2f} {11 + 3.4 * math.sin(a):.2f} "
                     f"L{11 + 3.6 * math.cos(a) + 1.9 * math.cos(a - 0.9):.2f} {11 + 3.6 * math.sin(a) + 1.9 * math.sin(a - 0.9):.2f}"
                     for a in (math.pi / 6 + math.pi / 3 * i for i in range(6)))
    put(solid(cut(disc, S(flake, 1.2))), "system-hibernate")
    small_flake = at(S(flake, 1.9), 6, -5.2, 0.5)
    put(Icon([(cut(moon, grow(small_flake, 0.9)), "Text", 1), (small_flake, "Text", 1)]), "system-suspend-hibernate")
    lock = add(cut(R(4, 9.4, 14, 10.6, 2.4), C(11, 13.8, 1.6), R(10.2, 14, 1.6, 3.2, 0.8)),
               cut(R(5.8, 2, 10.4, 14, 5.2), R(7.8, 4, 6.4, 14, 3.2), R(4, 9.4, 14, 12)))
    put(solid(lock), "system-lock-screen")
    door = R(3, 3, 11.4, 16, 2.4)
    way = add(R(8.2, 9.9, 9, 2.2, 1), soft("M15.6 7.4 L19.6 11 L15.6 14.6 Z", 0.6))
    leave = Icon([(cut(door, grow(way, 1)), "Text", 1), (way, "Text", 1)])
    put(leave, "system-log-out")
    put(leave.map(flip), "system-log-out-rtl")

    def person(x=0.0, y=0.0, k=1.0):
        return at(add(C(11, 7, 4.4), soft("M4 18.8 C4 14.8 7 13.4 11 13.4 C15 13.4 18 14.8 18 18.8 Z", 0.7)), x, y, k)
    put(solid(person()), "user-identity")
    front = person(-3.2, 1.8, 0.8)
    put(Icon([(cut(person(4.6, -0.6, 0.72), grow(front, 1)), "Text", 0.6), (front, "Text", 1)], True), "system-switch-user")

    # ---- places, for the dock, Dolphin's sidebar and menus
    lid = add(R(2.8, 4.2, 16.4, 2.6, 1.2), cut(R(7.4, 2, 7.2, 4, 1.4), R(9, 3.5, 4, 3, 0.4)))
    pail = cut(soft("M5 8.6 H17 L16 18.8 H6 Z", 0.9), *(R(x, 10.4, 1.5, 6.8, 0.75) for x in (7.4, 10.25, 13.1)))
    put(solid(lid, pail), "user-trash-symbolic")
    # full: Casper went in head first, so only his hind legs and tail show
    legs = add(S("M8 9.4 C6.6 8 5.9 6.6 5.6 4.6", 2.9, LineCap.BUTT_CAP), S("M14 9.4 C15.4 8 16.1 6.8 16.4 5", 2.9, LineCap.BUTT_CAP),
               C(5.4, 4, 2.2), C(16.6, 4.4, 2.2), S("M11 9 C10.4 6.4 12.6 5.6 11.2 2.8", 1.6), R(6.6, 7.9, 8.8, 1.7))
    low = cut(soft("M5.5 13.4 H16.5 L15.8 19.2 H6.2 Z", 0.8), *(R(x, 14.2, 1.5, 4.2, 0.75) for x in (7.5, 10.25, 13)))
    put(solid(legs, R(2.8, 10.4, 16.4, 1.6, 0.8), low), "user-trash-full-symbolic")
    house = add(soft("M11 3.2 L19.4 10.8 H2.6 Z", 0.9), R(4.4, 9.4, 13.2, 10, 1.4))
    put(solid(cut(house, add(R(8.8, 13, 4.4, 8, 1.2)))), "user-home-symbolic")
    put(solid(R(2, 3.4, 18, 12.4, 2.2), R(6.8, 17.2, 8.4, 1.9, 0.9)), "user-desktop-symbolic")
    lens = cut(C(9.4, 9.4, 7), C(9.4, 9.4, 1.5, 4.6))
    put(solid(lens, S("M15.6 15.6 L18.6 18.6", 2.8)), "system-search-symbolic")
    back = soft("M3 8 V5 H8.4 L10.2 6.8 H19 V8 Z", 0.9)
    front_ = R(1.6, 8.2, 18.8, 10.8, 2)
    plain = cut(add(back, front_), R(1, 8.1, 20, 0.01))
    made = {}
    for name, emblem in (folders or {}).items():
        if emblem not in made:
            mark = (None if not emblem else paw(11, 14.2, 0.62) if emblem == "favorites"
                    else glyph(glyphs[emblem], (fills or {}).get(emblem), 6.9, 9.4, 8.2, 1.35))
            made[emblem] = Icon([(cut(plain, mark) if mark else plain, "Text", 1)], True)
        if name not in out:
            put(made[emblem], name)

    # ---- the few toolbar icons that also sit in the panel
    def toggle(y, on):
        track = R(2, y, 18, 7.4, 3.7)
        return cut(track, C(16.3 if on else 5.7, y + 3.7, 2.2))
    put(solid(toggle(2.8, True), toggle(11.8, False)), "configure", "configure_project")
    tip = soft("M12 7.6 L14.4 10 L6.8 17.6 L4.2 17.8 L4.4 15.2 Z", 0.8)
    top = add(soft("M13.6 5.8 L15.2 4.2 A1.8 1.8 0 0 1 17.8 6.8 L16.2 8.4 Z", 0.8), S("M11.4 5.4 L16.6 10.6", 2))
    put(solid(top, cut(tip, grow(S("M11.4 5.4 L16.6 10.6", 2), 0.8))), "color-picker")
    put(solid(cut(R(2, 3.4, 18, 15.2, 2.6), S("M6 8 L9.2 11 L6 14 M11.4 14.4 H15.6", 1.8))), "yakuake-symbolic")

    # every name also answers to its -symbolic form
    for n in list(out):
        if "-symbolic" not in n and not n.endswith("-rtl"):
            out[n + "-symbolic"] = out[n]
    out["system-log-out-rtl-symbolic"] = out["system-log-out-rtl"]
    return out


def text(path):
    path = Path(path)
    path.simplify()   # leaves an even-odd outline without overlaps
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    path.draw(pen)
    return pen.getCommands()


def to_svg(icon, size, colours):
    """size: 22, 16 or "scalable". colours: {class: hex}, only the fallback for programs that do not recolour."""
    if size == 22:
        box, px = "0 0 22 22", 22
    else:
        box, px = ("1 1 20 20" if icon.wide else "2 2 18 18") if size == 16 else "1 1 20 20", 16 if size == 16 else 32
    used = [c for c in colours if any(k == c for _, k, _ in icon.layers)]
    css = " ".join(f".ColorScheme-{c} {{ color:{colours[c]}; }}" for c in used)
    body = "\n".join(f'<path class="ColorScheme-{c}" fill="currentColor" fill-rule="evenodd"' + (f' fill-opacity="{o:g}"' if o < 1 else "")
                     + f' d="{text(p)}"/>' for p, c, o in icon.layers if text(p))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="{box}">\n'
            f'<style id="current-color-scheme" type="text/css">{css}</style>\n{body}\n</svg>\n')
