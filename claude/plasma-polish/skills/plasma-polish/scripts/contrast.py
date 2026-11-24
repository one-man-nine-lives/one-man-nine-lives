#!/usr/bin/env python3
"""contrast: WCAG contrast of a KDE colour scheme, including the faded and tinted text widgets draw.

Reads .colors files only; never changes anything. Standard library only. Run with `python3 -I`.

    python3 -I contrast.py [scheme.colors ...] [--opacity 0.6,0.7] [--tint 0.18] [--json]

With no scheme given it checks Breeze Light and Breeze Dark from /usr/share/color-schemes (the
schemes most users have), so a widget is checked against more than the author's own theme.

For every colour set (Window, View, Button, Tooltip, Complementary, Header, Selection) it reports:
  - each foreground role on BackgroundNormal and BackgroundAlternate;
  - ForegroundNormal faded to each --opacity (what `opacity: 0.6` on a Label really shows);
  - Positive/Neutral/Negative text on a --tint of itself (a status "pill").
Text needs 4.5:1; ForegroundInactive (secondary text) is held to 3:1, the KDE convention.
Large text (18 pt, or 14 pt bold) and non-text marks only need 3:1, so a FAIL on those is a judgement call.

SPDX-License-Identifier: GPL-3.0-or-later
"""
from __future__ import annotations

import configparser
import json
import pathlib
import sys

DEFAULT_SCHEMES = [
    pathlib.Path("/usr/share/color-schemes/BreezeLight.colors"),
    pathlib.Path("/usr/share/color-schemes/BreezeDark.colors"),
]
SETS = ["Window", "View", "Button", "Tooltip", "Complementary", "Header", "Selection"]
ROLES = ["ForegroundNormal", "ForegroundInactive", "ForegroundLink", "ForegroundNegative",
         "ForegroundNeutral", "ForegroundPositive", "ForegroundActive"]
FADED_SETS = {"Window", "View", "Tooltip", "Header", "Complementary"}
PILL_SETS = {"Window", "View"}
STATUS = ["ForegroundNegative", "ForegroundNeutral", "ForegroundPositive"]


def parse_rgb(v: str) -> tuple:
    parts = [int(x) for x in v.split(",")[:3]]
    return tuple(parts)


def lum(c: tuple) -> float:
    def lin(x):
        x /= 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = map(lin, c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: tuple, b: tuple) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def over(fg: tuple, bg: tuple, alpha: float) -> tuple:
    return tuple(round(f * alpha + b * (1 - alpha)) for f, b in zip(fg, bg))


def load(path: pathlib.Path) -> tuple[str, dict]:
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(path, encoding="utf-8")
    name = cp.get("General", "Name", fallback=path.stem)
    sets = {}
    for s in SETS:
        sec = f"Colors:{s}"
        if cp.has_section(sec):
            sets[s] = {k: parse_rgb(v) for k, v in cp.items(sec) if "," in v}
    return name, sets


def check(path: pathlib.Path, opacities: list, tint: float) -> list:
    name, sets = load(path)
    rows = []

    def row(kind, cset, fg_label, bg_label, c, need):
        rows.append(dict(scheme=name, set=cset, kind=kind, fg=fg_label, bg=bg_label,
                         ratio=round(c, 2), need=need, ok=c >= need))

    for cset, roles in sets.items():
        for bg_key in ("BackgroundNormal", "BackgroundAlternate"):
            bg = roles.get(bg_key)
            if not bg:
                continue
            for role in ROLES:
                if role in roles:
                    if cset == "Selection" and role != "ForegroundNormal":
                        continue  # other roles are rarely drawn on a selection
                    if cset == "Selection" and bg_key == "BackgroundAlternate":
                        continue  # the alternate selection background is a fill, not a text background
                    need = 3.0 if role == "ForegroundInactive" else 4.5
                    row("role", cset, role, bg_key, ratio(roles[role], bg), need)
            if bg_key != "BackgroundNormal" or "ForegroundNormal" not in roles:
                continue
            if cset not in FADED_SETS:
                continue
            for a in opacities:
                row("faded", cset, f"ForegroundNormal @ opacity {a}", bg_key,
                    ratio(over(roles["ForegroundNormal"], bg, a), bg), 4.5)
            for role in STATUS:
                if role in roles and cset in PILL_SETS:
                    pill = over(roles[role], bg, tint)
                    row("pill", cset, f"{role} on {int(tint * 100)}% tint of itself", bg_key,
                        ratio(roles[role], pill), 4.5)
    return rows


def main(argv: list[str]) -> int:
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    opacities, tint, files, i = [0.5, 0.6, 0.7], 0.18, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--opacity":
            opacities = [float(x) for x in argv[i + 1].split(",")]
            i += 2
            continue
        if a == "--tint":
            tint = float(argv[i + 1])
            i += 2
            continue
        if not a.startswith("--"):
            files.append(pathlib.Path(a))
        i += 1
    files = files or [p for p in DEFAULT_SCHEMES if p.exists()]
    if not files:
        print("No colour schemes given and Breeze's aren't in /usr/share/color-schemes.", file=sys.stderr)
        return 2
    rows = [r for f in files for r in check(f, opacities, tint)]
    if "--json" in argv:
        print(json.dumps(rows, indent=2))
    else:
        current = None
        for r in rows:
            if r["scheme"] != current:
                current = r["scheme"]
                print(f"\n== {current}")
            if r["ok"] and r["kind"] == "role":
                continue  # passing role pairs are noise; faded and pill rows are always shown
            mark = "ok  " if r["ok"] else "FAIL"
            print(f"  {mark} {r['ratio']:5.2f}:1 (needs {r['need']})  {r['set']:13} {r['fg']} on {r['bg']}")
        bad = sum(1 for r in rows if not r["ok"])
        print(f"\n{len(rows)} pairs checked, {bad} below the minimum")
    return 1 if any(not r["ok"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
