# Laser Pointer (cursors)

*The hand holding it / the cat chasing it.*

**Status:** ready (SVG cursors). The Xcursor files for X11 apps need `xcursorgen` at build time; see Build.

The normal cursor is a laser pointer pen whose beam ends in a red dot. Over a link, the paw print from Thumbs & Paws lands on the dot, which stays in the same place so the aim doesn't jump. The busy cursor is a paw turning after the dot, grab and grabbing are an open paw and a curled one holding the dot, and move and resize are arrowheads round it. Where there is a dot, it marks the click point (the busy chase and the pen's button are the exceptions). Black, white and greys only (Casper Mono), apart from the red.

- **laser-pointer**: dark cursor with a light outline, for light desktops (the Light global theme uses it).
- **laser-pointer-dark**: light cursor with a dark outline, for dark desktops (the Dark global theme uses it).
- Anything not drawn here falls back to Breeze (`Inherits=breeze_cursors`).

![Laser Pointer](preview.png)

## Install
`./install.sh cursors` copies both themes to `~/.local/share/icons/` and links them from `~/.icons/`, so every cursor library finds them (Debian's and Kali's only look in `~/.icons`). Pick one in System Settings → Colors & Themes → Cursors, or `plasma-apply-cursortheme laser-pointer-dark`. Undo: `./uninstall.sh`, or delete `~/.icons/laser-pointer*` and `~/.local/share/icons/laser-pointer*`.

## Build
```bash
python3 -I cursors/laser-pointer/tools/generate.py   # SVG cursors (cursors_scalable/) and, with xcursorgen, Xcursor (cursors/)
python3 -I cursors/laser-pointer/tools/preview.py    # preview.png: every cursor at 32 and 48 px, hotspot as a cyan cross
```
`kcursorgen` turns the SVG cursors into Xcursor at 24, 32, 48 and 64 px, but it calls `xcursorgen` to write the files (`sudo apt install x11-apps`). Without it the script writes the SVG cursors only and says so. KWin on Wayland uses the SVG cursors; X11 and XWayland apps use the Xcursor files and otherwise fall back to Breeze.

Colours come from `MONO_LIGHT` / `MONO_DARK` in `color-scheme/tabby-and-tweed/tools/generate.py` (`fg`, `bg` and `laser`).

## Cursors and hotspots
Drawn on a 32 × 32 canvas at nominal size 24, as Breeze does; hotspots are in canvas units.

| Cursor | Frames | Hotspot |
|---|---|---|
| `alias` | 1 | (4.6, 4.6) |
| `all-scroll` | 1 | (16, 16) |
| `cell` | 1 | (16, 16) |
| `col-resize` | 1 | (16, 16) |
| `context-menu` | 1 | (4.6, 4.6) |
| `copy` | 1 | (4.6, 4.6) |
| `crosshair` | 1 | (16, 16) |
| `default` | 1 | (4.6, 4.6) |
| `ew-resize` | 1 | (16, 16) |
| `grab` | 1 | (16, 16) |
| `grabbing` | 1 | (16, 16) |
| `help` | 1 | (4.6, 4.6) |
| `nesw-resize` | 1 | (16, 16) |
| `no-drop` | 1 | (4.6, 4.6) |
| `not-allowed` | 1 | (16, 16) |
| `ns-resize` | 1 | (16, 16) |
| `nwse-resize` | 1 | (16, 16) |
| `pointer` | 1 | (4.6, 4.6) |
| `progress` | 12 | (4.6, 4.6) |
| `row-resize` | 1 | (16, 16) |
| `text` | 1 | (16, 16) |
| `vertical-text` | 1 | (16, 16) |
| `wait` | 12 | (16, 16) |
| `zoom-in` | 1 | (13, 13) |
| `zoom-out` | 1 | (13, 13) |

`wait` and `progress` run 12 frames of 70 ms (one lap of the dot in 0.84 s).

## Legacy names (symlinks)
| Cursor | Also answers to |
|---|---|
| `alias` | `3085a0e285430894940527032f8b26df`, `640fb0e74195791501fd1ed57b41487f`, `a2a266d0498c3104214a47bd64ab0fc8`, `dnd-link`, `link` |
| `all-scroll` | `fleur`, `move`, `size_all` |
| `cell` | `plus` |
| `col-resize` | `14fef782d02440884392942c11205230`, `split_h` |
| `copy` | `1081e37283d90000800003c07f3ef6bf`, `6407b0e94181790501fd1e167b474872`, `b66166c04f8c3109214a4fbd64a50fc8`, `dnd-copy` |
| `crosshair` | `cross`, `tcross` |
| `default` | `arrow`, `left_ptr`, `top_left_arrow` |
| `ew-resize` | `028006030e0e7ebffc7f7070c0600140`, `e-resize`, `h_double_arrow`, `left_side`, `right_side`, `sb_h_double_arrow`, `size-hor`, `size_hor`, `w-resize` |
| `grab` | `openhand` |
| `grabbing` | `4498f0e0c1937ffe01fd06f973665830`, `9081237383d90e509aa00f00170e968f`, `closedhand`, `dnd-move`, `dnd-none`, `fcf21c00b30f7e3f83fe0dfd12e71cff` |
| `help` | `5c6cd98b3f3ebcb1f9c7f1c204630408`, `d9ce0ab605698f320427677b458ad60b`, `left_ptr_help`, `question_arrow`, `whats_this` |
| `nesw-resize` | `bottom_left_corner`, `fcf1c3c7cd4491d801f1e1c78f100000`, `ne-resize`, `size-bdiag`, `size_bdiag`, `sw-resize`, `top_right_corner` |
| `no-drop` | `dnd-no-drop`, `forbidden` |
| `not-allowed` | `03b6e0fcb3499374a867c041f52298f0`, `circle`, `crossed_circle` |
| `ns-resize` | `00008160000006810000408080010102`, `bottom_side`, `n-resize`, `s-resize`, `sb_v_double_arrow`, `size-ver`, `size_ver`, `top_side`, `v_double_arrow` |
| `nwse-resize` | `bottom_right_corner`, `c7088f0f3e6c8088236ef8e1e3e70000`, `nw-resize`, `se-resize`, `size-fdiag`, `size_fdiag`, `top_left_corner` |
| `pointer` | `9d800788f1b08800ae810202380a0822`, `e29285e634086352946a0e7090d73106`, `hand1`, `hand2`, `pointing_hand` |
| `progress` | `00000000000000020006000e7e9ffc3f`, `08e8e1c95fe2fc01f976f1e063a24ccd`, `3ecb610c1bf2410f44200f48c40d3599`, `half-busy`, `left_ptr_watch` |
| `row-resize` | `2870a09082c103050810ffdffffe0204`, `split_v` |
| `text` | `ibeam`, `xterm` |
| `wait` | `watch` |

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
