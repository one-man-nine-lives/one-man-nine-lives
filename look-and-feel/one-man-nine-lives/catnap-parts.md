# Catnap parts (Plasma 6 lock-screen wallpaper)

Casper asleep on the doormat of the door scene, by day or at night with the colour scheme (`z-day.svg` is the dark z for the light door), used by `catnap/contents/ui/main.qml` (`com.github.techonerd.catnap`). Everything in `catnap/contents/images/` is written by `tools/generate_lockscreen_art.py`; don't edit it by hand.

## Files
| File | Canvas | Pivot | What |
|---|---|---|---|
| `background.jpg` | 2560 × 1440 | — | Doorstep's `background-dark.jpg`, scaled. Cropped from the left and top (aligned right and bottom), so the door, mat and plant stay in view on every screen shape. |
| `asleep-body.svg` | 200 × 120 | Floor line `(112, 106)` | Curled body, folded thigh, two front paws, floor shadow. Breathing: scales up 2.5 % from the pivot, so the floor stays put. |
| `asleep-tail.svg` | 200 × 120 | — | Tail from the hip along the front; still. |
| `asleep-tail-tip.svg` | 200 × 120 | `(116, 102.5)` | Tail tip, ending at the thigh, clear of the paws. A flick every 10–18 s: 10° out over 0.8 s, back over 1.0 s; one in four gets a second 5° flick 0.4 s later. |
| `asleep-head.svg` | 200 × 120 | Chin `(73, 93)` | Head with closed eyes, resting on the paws. Rides 60 % of the back's rise, 150 ms behind it. |
| `z.svg` | 20 × 20 | Centre | One "z" in the text colour of the dark palette. |

The four `asleep-*` parts share one canvas: stack them at the same place in the order body, tail, tail tip, head. They are drawn by `asleep_parts()` in `sddm/doorstep/tools/casper_parts.py` (reference `casper-refs/asleep.png`).

## Placement
- `shownH = max(screenH, screenW × 1440 / 2560)`, `shownW = shownH × 2560 / 1440`, picture's left/top edge at `screen − shown`.
- Cat width `0.31 × shownH`, height `0.6 ×` width; centred on the mat at `0.714 × shownW` across, his floor line at `0.926 × shownH` down. That keeps him in the right half of the screen, clear of the clock and password field.

## Z's
A burst of three every 9 s, 1.1 s apart, then 3.5 s with none (so updates drop to 8 a second). Each rises steadily for 3.3 s, so they keep an even gap: from `(0.06, 0.30)` of the cat canvas, just in front of his face, up `0.48 ×` the canvas height and slightly away from him, with a small sideways sway. Its size grows from `0.045` to `0.105 ×` the cat's width and its opacity fades from 0.9 to 0. With animations off (`still`), one faint z sits by his face and nothing moves.
