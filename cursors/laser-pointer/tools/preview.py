#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Contact sheet of the Laser Pointer cursors: cursors/laser-pointer/preview.png.

Every cursor at 32 and 48 px on a light and a dark background, for both themes, with a small cyan
cross on its hotspot; below, the 12 frames of `wait`. Rendered with Qt's SVG engine (the one KWin
uses) through tools/render_harness.cpp.
Run: python3 -I cursors/laser-pointer/tools/preview.py
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "cursors" / "laser-pointer"
HARNESS = Path("/tmp/wk/bin/render_harness")
THEMES = ["laser-pointer", "laser-pointer-dark"]
BG = {"light": "#EFF0F1", "dark": "#202326"}
CELL, LABEL = 120, 18


def cursors(theme):
    d = OUT / theme / "cursors_scalable"
    return sorted(p.name for p in d.iterdir() if p.is_dir() and not p.is_symlink())


def item(svg, size, hx, hy, x, y):
    px = size * 32 / 24              # nominal 24 on a 32 canvas: the canvas shows at size * 32 / 24
    return f'''    Image {{ x: {x}; y: {y}; width: {px:.1f}; height: {px:.1f}; source: "{svg.as_uri()}"
             sourceSize: Qt.size({px:.0f}, {px:.0f}) }}
    Rectangle {{ x: {x + hx * px / 32 - 3:.1f}; y: {y + hy * px / 32 - 0.5:.1f}; width: 6; height: 1; color: "#00C8FF" }}
    Rectangle {{ x: {x + hx * px / 32 - 0.5:.1f}; y: {y + hy * px / 32 - 3:.1f}; width: 1; height: 6; color: "#00C8FF" }}
'''


def main():
    names = cursors(THEMES[0])
    cols = len(names)
    rows = []          # (theme, background)
    for theme in THEMES:
        for bg in BG:
            rows.append((theme, bg))
    w = cols * CELL
    h = len(rows) * (CELL + LABEL) + 2 * (CELL // 2 + LABEL)
    parts = [f'import QtQuick\nRectangle {{\n    width: {w}; height: {h}; color: "#808080"\n']
    y = 0
    for theme, bg in rows:
        parts.append(f'    Rectangle {{ y: {y}; width: {w}; height: {CELL + LABEL}; color: "{BG[bg]}" }}\n')
        fg = "#1C1C1C" if bg == "light" else "#E6E6E6"
        for i, name in enumerate(names):
            d = OUT / theme / "cursors_scalable" / name
            meta = json.loads((d / "metadata.json").read_text())[0]
            svg = d / meta["filename"]
            x = i * CELL
            parts.append(item(svg, 32, meta["hotspot_x"], meta["hotspot_y"], x + 12, y + 30))
            parts.append(item(svg, 48, meta["hotspot_x"], meta["hotspot_y"], x + 52, y + 22))
            parts.append(f'    Text {{ x: {x + 4}; y: {y + CELL}; width: {CELL - 8}; text: "{name}"; color: "{fg}"; '
                         'font.pixelSize: 11; elide: Text.ElideRight }\n')
        parts.append(f'    Text {{ x: {w - 240}; y: {y + 4}; text: "{theme} on {bg}"; color: "{fg}"; '
                     'font.pixelSize: 12; font.bold: true }\n')
        y += CELL + LABEL
    for theme in THEMES:
        bg = "light" if theme == "laser-pointer" else "dark"
        parts.append(f'    Rectangle {{ y: {y}; width: {w}; height: {CELL // 2 + LABEL}; color: "{BG[bg]}" }}\n')
        meta = json.loads((OUT / theme / "cursors_scalable" / "wait" / "metadata.json").read_text())
        for i, m in enumerate(meta):
            svg = OUT / theme / "cursors_scalable" / "wait" / m["filename"]
            parts.append(item(svg, 32, m["hotspot_x"], m["hotspot_y"], 12 + i * 60, y + 10))
        y += CELL // 2 + LABEL
    parts.append("}\n")
    with tempfile.TemporaryDirectory() as tmp:
        qml = Path(tmp) / "sheet.qml"
        qml.write_text("".join(parts), encoding="utf-8")
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QML_DISABLE_DISK_CACHE="1")
        subprocess.run([str(HARNESS), str(qml), str(OUT / "preview.png"), str(w), str(h)], check=True, env=env,
                       capture_output=True)
    print("wrote", (OUT / "preview.png").relative_to(ROOT))


if __name__ == "__main__":
    main()
