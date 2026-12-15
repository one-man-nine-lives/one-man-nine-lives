#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Lap Time icons: Casper curled up asleep (nose on his tail), the countdown ring running round him.

  contents/icons/lap-time.svg           colour, 64 px canvas: widget list, About page
  contents/icons/lap-time-face.svg      colour, no progress arc: the panel (the widget draws the live arc on top)
  contents/icons/lap-time-symbolic.svg  one colour (ColorScheme-Text), 22 px grid: popup header

Casper's head and colours come from the Thumbs & Paws generator (one cat, one palette).
Run: python3 -I widgets/lap-time/tools/icon.py [logo folder]
(with a folder it also writes the light and dark halves of the store logo there)
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
_spec = importlib.util.spec_from_file_location("tp_icons", ROOT / "icons" / "thumbs-and-paws" / "tools" / "generate.py")
tp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tp)


def colour(arc: bool = True) -> str:
    """Casper asleep on the screen-dark disc, no outline (like the dark icon theme)."""
    t = tp.cat(True)
    disc_fill, track = tp.SCREEN, tp.SLATE_DEEP
    ring = tp.FRONT
    edge = f' stroke="{t["rim"]}" stroke-width="1.1" stroke-linejoin="round"' if t["rim"] else ""
    disc = (f'<circle cx="32" cy="32" r="30" fill="{disc_fill}" stroke="{track}" stroke-width="1.2"/>'
            f'<circle cx="32" cy="32" r="25.5" fill="none" stroke="{track}" stroke-width="3.2"/>')
    if arc:                                 # three quarters of the break gone, starting at 12 o'clock
        disc += (f'<path d="M32 6.5 A25.5 25.5 0 1 1 6.5 32" fill="none" stroke="{ring}" stroke-width="3.2" '
                 'stroke-linecap="round"/>')
    # the body and the tail as one curled shape: the tail leaves his rump low on the right and wraps
    # under him to the front, its tip under his chin
    curl = ("M21.6 35.5 C21.6 29.5 27.6 25 35 25 C42.4 25 48.6 29.5 48.6 35.5 C48.6 38.4 47.6 41 45.6 43 "
            "C42.4 46.4 37.2 48.4 31 48.4 C27 48.4 23.6 47.6 21.2 46.4 C19.4 45.4 19.6 42.8 21.6 42.6 "
            "C23.6 42.8 26.8 44.2 31 44.2 C34 44.2 36.4 43.8 38.2 43 C29 42.6 21.6 39.6 21.6 35.5 Z")
    body = (f'<path d="{curl}" fill="{t["coat"]}"{edge}/>'
            # the curve of his back, and the line where the tail lies along him
            f'<path d="M25 30 Q35 22.5 45.5 31" fill="none" stroke="{t["shade"]}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M45 42.6 C41.4 45.4 36 46.6 30.4 46.4" fill="none" stroke="{t["shade"]}" stroke-width="1.2" stroke-linecap="round"/>')
    return tp.svg(disc + body + tp.head(t, 23.5, 33.5, 1.12, eyes="closed", tilt=-14))


def symbolic() -> str:
    # body: an oval with a round bite where the head sits (even-odd), so head and body read apart
    body = ("M4.8 12 A7.7 5.1 0 1 0 20.2 12 A7.7 5.1 0 1 0 4.8 12 Z "
            "M12.7 11.6 A5.2 5.2 0 1 0 2.3 11.6 A5.2 5.2 0 1 0 12.7 11.6 Z")
    head = ("M3.5 11.8 C3.5 10.2 3.9 9.2 4.2 8.6 L4.6 5.4 L7 7.6 Q7.5 7.5 8 7.6 L10.4 5.4 L10.8 8.6 "
            "C11.1 9.2 11.5 10.2 11.5 11.8 C11.5 14 9.7 15.6 7.5 15.6 C5.3 15.6 3.5 14 3.5 11.8 Z")
    tail = "M20.6 12.6 C21.6 20.6 11 21.4 4.6 18.6"
    # closed eyes: two sleepy curves cut out of the face (even-odd holes)
    eyes = "".join(f"M{x - 1.15} 11.5 Q{x} 13.2 {x + 1.15} 11.5 Q{x} 12.25 {x - 1.15} 11.5 Z " for x in (5.9, 9.1))
    # whiskers out past his cheek on the open side
    whiskers = "M3.7 12.9 L0.9 12.3 M3.7 13.7 L1.1 14.5"
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">\n'
            '  <defs>\n    <style type="text/css" id="current-color-scheme">\n'
            '      .ColorScheme-Text { color:#232629; }\n    </style>\n  </defs>\n'
            f'  <path class="ColorScheme-Text" style="fill:currentColor" fill-rule="evenodd" d="{body}"/>\n'
            f'  <path class="ColorScheme-Text" style="fill:currentColor" fill-rule="evenodd" d="{head} {eyes}"/>\n'
            f'  <path class="ColorScheme-Text" style="fill:none;stroke:currentColor" stroke-width="0.7" '
            f'stroke-linecap="round" d="{whiskers}"/>\n'
            f'  <path class="ColorScheme-Text" style="fill:none;stroke:currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" d="{tail}"/>\n</svg>\n')


def main() -> int:
    out = HERE / "contents" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    (out / "lap-time.svg").write_text(colour())
    (out / "lap-time-face.svg").write_text(colour(arc=False))
    (out / "lap-time-symbolic.svg").write_text(symbolic())
    if len(sys.argv) > 1:       # the store logo's two halves, on the suite's light and dark backgrounds
        for name, back in (("light", tp.LIGHT["window"]), ("dark", tp.DARK["window"])):
            icon = colour()             # the real icon on both halves; only the background changes
            inner = icon[icon.index(">", icon.index("<svg")) + 1:icon.rindex("</svg>")]
            (pathlib.Path(sys.argv[1]) / f"logo-{name}.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="0 0 64 64">'
                f'<rect width="64" height="64" fill="{back}"/><g transform="translate(4.8 4.8) scale(0.85)">{inner}</g></svg>\n')
    print(f"wrote {out.relative_to(ROOT)}/lap-time.svg, lap-time-face.svg and lap-time-symbolic.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
