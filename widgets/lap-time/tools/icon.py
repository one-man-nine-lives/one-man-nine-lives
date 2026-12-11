#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: techonerd
"""Lap Time icons: Casper curled up asleep (nose on his tail), the countdown ring running round him.

  contents/icons/lap-time.svg           colour, 64 px canvas: widget list, About page
  contents/icons/lap-time-symbolic.svg  one colour (ColorScheme-Text), 22 px grid: panel, popup header

Casper's head and colours come from the Thumbs & Paws generator (one cat, one palette).
Run: python3 -I widgets/lap-time/tools/icon.py
"""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
_spec = importlib.util.spec_from_file_location("tp_icons", ROOT / "icons" / "thumbs-and-paws" / "tools" / "generate.py")
tp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tp)


def colour() -> str:
    t = tp.cat(True)                        # on the dark disc: no outline, like the dark icon theme
    ring = tp.FRONT
    track = tp.SLATE_DEEP
    disc = (f'<circle cx="32" cy="32" r="30" fill="{tp.SCREEN}" stroke="{track}" stroke-width="1.2"/>'
            f'<circle cx="32" cy="32" r="25.5" fill="none" stroke="{track}" stroke-width="3.2"/>'
            # three quarters of the break gone, starting at 12 o'clock
            f'<path d="M32 6.5 A25.5 25.5 0 1 1 6.5 32" fill="none" stroke="{ring}" stroke-width="3.2" '
            'stroke-linecap="round"/>')
    body = (f'<ellipse cx="35" cy="35.5" rx="13.5" ry="10.5" fill="{t["coat"]}"/>'
            # the curve of his back
            f'<path d="M25 30 Q35 22.5 45.5 31" fill="none" stroke="{t["shade"]}" stroke-width="1.6" stroke-linecap="round"/>'
            # tail wrapped round the front, its tip under his chin
            f'<path d="M47.5 37 C49 47 33 49.5 21.5 44" fill="none" stroke="{t["coat"]}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M45.6 42.4 C41 46.6 31 47 23.5 44.2" fill="none" stroke="{t["shade"]}" stroke-width="1.2" stroke-linecap="round"/>')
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
    (out / "lap-time-symbolic.svg").write_text(symbolic())
    print(f"wrote {out.relative_to(ROOT)}/lap-time.svg and lap-time-symbolic.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
