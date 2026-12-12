#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Contact sheet of Thumbs & Paws: icons/thumbs-and-paws/preview.png.

For each theme (the light theme on Breeze's light panel colour, the dark theme on the dark one):
every icon at 64, 48 and 32 px (scalable/) and at 22 and 16 px (their own drawings), then the symbolic
icons. Rendered with Qt's SVG engine (the one Plasma uses) through tools/render_harness.cpp.
Run: python3 -I icons/thumbs-and-paws/tools/preview.py
"""
import importlib.util
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
# the icon generator, loaded under its own name (the palette module is also called generate)
_spec = importlib.util.spec_from_file_location("icons_generate", HERE / "tools" / "generate.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)
ICONS = gen.ICONS
SYMBOLIC = ("folder-symbolic folder-downloads-symbolic user-home-symbolic user-desktop-symbolic user-trash-symbolic user-trash-full-symbolic "
            "system-search-symbolic configure color-picker yakuake-symbolic network-wireless-100 network-wireless-60-locked network-wired "
            "network-bluetooth audio-volume-medium audio-volume-muted microphone-sensitivity-high audio-headphones battery-060 "
            "battery-060-charging battery-profile-performance brightness-high redshift-status-on notifications notifications-disabled "
            "klipper-symbolic device-notifier-symbolic kdeconnect-tray update-low security-high state-sync clock system-shutdown system-reboot "
            "system-suspend system-lock-screen system-log-out system-switch-user user-identity").split()   # a sample of the solid system icons

HARNESS = Path("/tmp/wk/bin/render_harness")
BANDS = [("thumbs-and-paws", "#EFF0F1", "#232629"), ("thumbs-and-paws-dark", "#202326", "#FCFCFC")]
SIZES = [(64, "scalable"), (48, "scalable"), (32, "scalable"), (22, "22"), (16, "16")]
CELL_W, PER_ROW = 230, 8
ROW_H = 96


def main():
    names = list(ICONS)
    rows = (len(names) + PER_ROW - 1) // PER_ROW
    band_h = rows * ROW_H + 70
    w, h = CELL_W * PER_ROW, band_h * len(BANDS)
    q = [f'import QtQuick\nRectangle {{\n    width: {w}; height: {h}; color: "#808080"']
    for b, (theme, bg, fg) in enumerate(BANDS):
        y0 = b * band_h
        q.append(f'    Rectangle {{ y: {y0}; width: {w}; height: {band_h}; color: "{bg}" }}')
        q.append(f'    Text {{ x: 8; y: {y0 + 4}; text: "{theme}"; color: "{fg}"; font.pixelSize: 13; font.bold: true }}')
        for i, name in enumerate(names):
            ctx = ICONS[name][0]
            x, y = (i % PER_ROW) * CELL_W + 8, y0 + 22 + (i // PER_ROW) * ROW_H
            for n, sub in SIZES:
                src = (HERE / theme / ctx / sub / f"{name}.svg").as_uri()
                q.append(f'    Image {{ x: {x}; y: {y + 64 - n}; width: {n}; height: {n}; source: "{src}"; '
                         f'sourceSize: Qt.size({n}, {n}) }}')
                x += n + 6
            q.append(f'    Text {{ x: {(i % PER_ROW) * CELL_W + 8}; y: {y + 68}; text: "{name}"; color: "{fg}"; '
                     f'font.pixelSize: 10; width: {CELL_W - 12}; elide: Text.ElideRight }}')
        y = y0 + 22 + rows * ROW_H
        for j, name in enumerate(SYMBOLIC):
            src = (HERE / theme / "system" / "22" / f"{name}.svg").as_uri()
            q.append(f'    Image {{ x: {8 + j * 40}; y: {y}; width: 16; height: 16; source: "{src}"; sourceSize: Qt.size(16, 16) }}')
    q.append("}")
    with tempfile.TemporaryDirectory() as tmp:
        qml = Path(tmp) / "sheet.qml"
        qml.write_text("\n".join(q), encoding="utf-8")
        subprocess.run([str(HARNESS), str(qml), str(HERE / "preview.png"), str(w), str(h)], check=True,
                       capture_output=True, env=dict(os.environ, QT_QPA_PLATFORM="offscreen", QML_DISABLE_DISK_CACHE="1"))
    print("wrote icons/thumbs-and-paws/preview.png")


if __name__ == "__main__":
    main()
