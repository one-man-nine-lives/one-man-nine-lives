#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Draw Name Tag's icon: a round collar tag on its ring, stamped with the suite's paw print.

Usage: python3 -I widgets/name-tag/tools/icon.py [logo folder]
Writes contents/icons/name-tag.svg and name-tag-symbolic.svg; with an argument also the light and
dark halves of the store logo, which is split along the diagonal like the suite's other logos.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("thumbs", ROOT / "icons/thumbs-and-paws/tools/generate.py")
thumbs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(thumbs)

ICONS = ROOT / "widgets/name-tag/contents/icons"
BROWN, AMBER, INK, PALE, MONO = "#964C12", "#E8A256", "#1C1C1C", "#EFEFEF", "#E6E6E6"     # Tabby & Tweed accents, suite mono


def tag(body, ring, stamp, attr=""):
    """1000 x 1000. The ring goes through a hole near the tag's edge."""
    disc = "M500 320 a290 290 0 1 0 0.01 0 Z M500 342 a31 31 0 1 0 0.01 0 Z"
    return (f'<path d="{disc}" fill="{body}" fill-rule="evenodd"{attr}/>'
            f'<circle cx="500" cy="250" r="112" fill="none" stroke="{ring}" stroke-width="36"{attr}/>'
            + thumbs.paw_print(500, 648, 25, stamp))


def svg(size, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 1000 1000">'
            f'{body}</svg>\n')


def main():
    (ICONS / "name-tag.svg").write_text(svg(64, tag(AMBER, BROWN, INK)), encoding="utf-8")
    # one colour, taken from the colour scheme; the paw is cut out of the tag
    style = ('<defs><style type="text/css" id="current-color-scheme">.ColorScheme-Text { color:#232629; }</style>'
             '<mask id="m"><rect width="1000" height="1000" fill="#fff"/>' + thumbs.paw_print(500, 648, 27, "#000") + '</mask></defs>')
    (ICONS / "name-tag-symbolic.svg").write_text(
        svg(16, style + '<g class="ColorScheme-Text" style="color:inherit" mask="url(#m)">'
            + tag("currentColor", "currentColor", "none") + "</g>").replace(' style="color:inherit"', ""), encoding="utf-8")
    if len(sys.argv) > 1:       # Qt draws no clip paths, so the two halves are joined after rendering
        for name, back, *colours in (("light", PALE, BROWN, INK, PALE), ("dark", INK, AMBER, MONO, INK)):
            (Path(sys.argv[1]) / f"logo-{name}.svg").write_text(
                svg(1000, f'<rect width="1000" height="1000" fill="{back}"/>' + tag(*colours)), encoding="utf-8")


if __name__ == "__main__":
    main()
