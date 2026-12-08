# Casper Parts Art Contract (Doorstep SDDM Theme)

This document specifies the vector art contract for the modular Casper illustrations used by `CasperGrabber.qml` in `sddm/doorstep/doorstep/casper/`.

All parts are drawn in Inkscape (1.4+) and saved as clean SVG files into two directories:
- `sddm/doorstep/doorstep/casper/dark/` (for Dark mode)
- `sddm/doorstep/doorstep/casper/light/` (for Light mode)

The QML component loads all assets strictly from `casper/<variant>/<name>.svg`, ensuring that exporting final artwork replaces the placeholders without any QML code changes.

## Inkscape settings
- **One file per part.** Document Properties: display units `px`, scale 1, page size = the part's canvas from the table below (the `viewBox` must match it exactly).
- **Pivot points:** keep each pivot at the exact coordinates in the table; snap a temporary guide there while drawing.
- **Trace, don't embed:** import the reference from `casper-refs/` on a locked layer, draw over it with the Bezier/ellipse tools (or Path → Trace Bitmap for a rough start), then delete the reference layer. No `<image>` elements in the final file.
- **Save:** File → Save As → **Plain SVG** (no `inkscape:`/`sodipodi:` data); text, if any, converted with Path → Object to Path.
- **Light and dark:** draw the dark variant first (no outline), duplicate the file into `light/` and add the `#121212` outline per the palette below.

## Palette Rules
- **Casper's Coat**: Off-white `#F5F5F5` (MONO coat; never pure `#FFFFFF`).
- **Dark Mode**: Background `#141414`, Casper has no stroke (`outline="none"`), subtle drop shadow `rgba(0, 0, 0, 0.45)`, detail color `#222222`.
- **Light Mode**: Background `#F7F7F7`, Casper has near-black outline `#121212` (`stroke-width="2.5"` / >= 3:1 WCAG contrast), soft shadow `rgba(0, 0, 0, 0.15)`, detail color `#121212`.
- **Eyes**: iris pale yellow-green gold `#C9B860` (from a daylight photo of Casper; `eye` in `CASPER_LIGHT`/`CASPER_DARK` of `color-scheme/tabby-and-tweed/tools/generate.py`), slightly lighter ring around a black pupil, small white catch-light.
- **Inner Ear & Paw Beans**: Rose tint (`rgba(0, 0, 0, 0.08)` dark, `rgba(0, 0, 0, 0.10)` light or `#F0807A`).
- **Cursor Glyph**: Captured arrow in `paw-holding-cursor.svg` uses `#E6E6E6` fill / `#141414` stroke in dark, `#1C1C1C` fill / `#F7F7F7` stroke in light.

---

## Parts Specification Table

| Filename | Canvas / Artboard | Named Pivot Point | Description |
|---|---|---|---|
| `body.svg` | 160 × 200 px | Base `(80, 185)` | Sitting pear-shaped torso, hind legs, floor shadow. No front legs: both are `arm.svg` copies (one resting, one reaching). |
| `head.svg` | 80 × 80 px | `neck` at `(40, 68)` | Rounded head with ears, signature ear notches, muzzle, nose, whiskers. Eyeless base (eyes layer on top). |
| `eyes-open.svg` | 80 × 80 px | Centered `(40, 40)` | Open eyes (iris and rim, no pupils); layers directly over `head.svg`. |
| `pupils.svg` | 80 × 80 px | Centered `(40, 40)` | Slit pupils and catch-lights over `eyes-open.svg`; the QML slides them up to 2.5 units so the eyes follow the pointer. |
| `eyes-closed.svg` | 80 × 80 px | Centered `(40, 40)` | Smiling curled closed eye curves; layers directly over `head.svg`. |
| `arm.svg` | 60 × 80 px | `shoulder` at `(45, 10)` | Front-left reaching arm extending from shoulder to wrist. |
| `paw-open.svg` | 60 × 80 px | Wrist at `(16, 60)` | Open reaching paw with spread toe beans ready to catch the cursor. |
| `paw-closed.svg` | 60 × 80 px | Wrist at `(16, 60)` | Rounded curled batting paw with crease lines. |
| `paw-holding-cursor.svg` | 60 × 80 px | Wrist at `(16, 60)` | Clenched paw firmly holding/pinning the classic cursor arrow glyph. |
| `tail.svg` | 70 × 70 px | Tail base at `(15, 60)` | Tail curling up behind; the QML swishes it slowly around the base. |
| `arm-high.svg` | 60 × 140 px | `shoulder` at `(20, 130)`, wrist `(20, 12)` | **New.** Arm stretched straight up past the ear, for a cursor above Casper; `paw-open.svg` attaches at the wrist. |
| `body-crouch.svg` | 200 × 150 px | Base `(100, 140)` | **New.** Torso pressed low to the floor, ready to pounce, for a cursor low down; head attaches lower at `neck` `(70, 40)`. |
| `arm-low.svg` | 120 × 50 px | `shoulder` at `(110, 15)`, wrist `(12, 32)` | **New.** Front leg stretched out to the left flat along the floor; `paw-open.svg` / `paw-holding-cursor.svg` attach at the wrist. |

| `asleep-body.svg` | 200 × 120 px | Breathing pivot `(112, 106)` on the floor line | Curled up asleep (from `asleep.png`): body, haunch, front paws under the chin, floor shadow. |
| `asleep-tail.svg` | 200 × 120 px | same canvas | Tail wrapped round the front. |
| `asleep-tail-tip.svg` | 200 × 120 px | Twitch pivot `(86, 102)` | Tail tip near the nose; starts inside the tail's end so no seam shows. |
| `asleep-head.svg` | 200 × 120 px | Neck `(56, 86)` | `head.svg` and `eyes-closed.svg`, smaller and tilted onto the paws. |

The four **asleep** parts share one canvas: stack them at the same place, in the order body, tail, tail tip, head. They are Catnap's (lock screen) cat: `asleep_parts()` in `casper_parts.py` writes the dark set, with `z.svg`, into `look-and-feel/one-man-nine-lives/catnap/contents/images/`; see `look-and-feel/one-man-nine-lives/catnap-parts.md`. Doorstep doesn't use them.

The three **New** parts are not wired yet: `CasperGrabber.qml` needs a small change to pick them from the cursor's height (above the head → `arm-high`, near the floor → `body-crouch` + `arm-low`). Until then they are ignored.

## One side only
Draw every arm part for Casper reaching out to **the viewer's left**. `CasperGrabber.qml` mirrors the reaching leg when the pointer is on the right, and the other front leg rests on the opposite side; the body and tail never flip.

---

## References
Picked ComfyUI references live outside the repo in `~/ai/ComfyUI/output/casper-refs/` (style and pose guides only; trace and simplify, never embed them):

| Reference | Parts |
|---|---|
| `sit.png` | `body`, `head`, `eyes-open`, `pupils`, `tail` |
| `eyes-closed.png` | `eyes-closed` |
| `reach.png`, `paws-open-curled.png` | `arm`, `paw-open` |
| `bat.png`, `paws-open-curled.png` | `paw-closed` |
| `paw-on-cursor.png`, `paws-cursor.png` | `paw-holding-cursor` |
| `reach-high.png` | `arm-high` |
| `crouch-low.png` | `body-crouch`, `arm-low` |
| `asleep.png` | `asleep-*` |
| `loaf.png`, `peek.png` | Catnap and suite poses (`art/casper.py`) |
| `photo-eye-colour.jpg` | eye colour check |

When tracing: coat `#F5F5F5` (the references are slightly cream), ears about 20% taller than in the references, muzzle a little narrower.

## Generation
The current parts are drawn in code by `sddm/doorstep/tools/casper_parts.py` (called from `sddm/doorstep/tools/generate.py`), traced by hand from the references above. Check them with:

```
python3 -I sddm/doorstep/tools/casper_parts.py
tools/render.sh doorstep    # real QML render: sddm/doorstep/preview/grab_*.png, every catch state
```

A part redrawn in Inkscape replaces the matching function: save it over `sddm/doorstep/doorstep/casper/<variant>/<name>.svg` and make that function return the file instead, so `generate.py` doesn't overwrite it.
