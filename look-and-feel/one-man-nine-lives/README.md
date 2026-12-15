# One Man Nine Lives (global theme)

*One man, nine lives.* The suite in one click, as a **Light** and a **Dark** global theme that Plasma can switch between automatically.

| Light | Dark |
|---|---|
| ![light](light/contents/previews/preview.png) | ![dark](dark/contents/previews/preview.png) |

## What it sets
| Part | Light | Dark | Status |
|---|---|---|---|
| Colours | Tabby & Tweed Light | Tabby & Tweed Dark | ✅ suite |
| Icons | Thumbs & Paws (Breeze for icons not drawn yet) | Thumbs & Paws Dark | ✅ suite |
| Splash | Morning Stretch | same | ✅ suite |
| Window decoration | Window Perch Light (Aurorae edition) | Window Perch Dark (Aurorae edition) | ✅ suite |
| Plasma style | Night Shift (Breeze shapes, follows the colours) | same | ✅ suite |
| Cursors | Laser Pointer | Laser Pointer Dark | ✅ suite |
| Lock screen | Breeze lock screen in Tabby & Tweed colours; Catnap wallpaper offered | same | ✅ Catnap ready |

**What it never touches:** your panels and widgets (there's no layout script), and your wallpaper (Sunbeam is separate).

## Catnap (lock screen)
Plasma 6 always uses its own Breeze lock screen, so Catnap is a **lock-screen wallpaper plugin** (`catnap/`, id `com.github.techonerd.catnap`): Doorstep's door, by day or at night with your colour scheme, with Casper asleep on the doormat: he breathes, twitches the tip of his tail now and then, and z's drift up from his face (small and clear by his nose, bigger and fainter as they rise). Unlocking leads to Doorstep's login, where he is already awake. The clock, password field and buttons are Breeze's, drawn in Tabby & Tweed colours. The lock screen draws its controls in the dark Complementary colours in both Light and Dark, so there is one dark theme. The installer copies it to `~/.local/share/plasma/wallpapers/`; choose it in System Settings → Screen Locking → Appearance: Configure… → Wallpaper type: Catnap.

![Catnap](catnap/contents/screenshot.png)

### Preview
| Frames contact sheet | Animated preview loop (4s) |
|---|---|
| ![catnap-frames](preview/catnap-frames.png) | ![catnap-loop](preview/catnap.webp) |

## How Catnap is built
- `tools/generate_lockscreen_art.py` writes `catnap/contents/images/`: `background.jpg` and `background-day.jpg` (Doorstep's dark and light doors at 2560×1440) and the dark asleep parts from `sddm/doorstep/tools/casper_parts.py` (`asleep-body`, `asleep-tail`, `asleep-tail-tip`, `asleep-head`, `z`), plus `screenshot.png`. Parts contract: `catnap-parts.md`.
- One `Timer` drives everything from `clockMs`: 30 updates a second during a tail flick, 15 while z's float, 8 while he only breathes (measured 1.7 % of one core on a Radeon 680M, against 3 % before); stopped when hidden or when animations are off (`still`).
- Tests: `QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input look-and-feel/one-man-nine-lives/tools/tst_catnap.qml -import /usr/lib/x86_64-linux-gnu/qt6/qml`. Previews: `tools/preview_catnap.sh`.

## Install
```bash
./install.sh                    # installs colours, icons, splash and both global themes
./install.sh --apply dark       # ...and switches to Dark now (or: light)
./install.sh --apply dark --auto   # ...and lets Plasma switch Light/Dark by time of day
```
You can also choose it in System Settings → Colors & Themes → Global Theme, where Plasma 6 lets you pick a light and a dark theme for automatic switching.

## Remove
```bash
./uninstall.sh          # removes the global themes and restores the one you used before
./uninstall.sh --all    # also removes the colours, icons and splash
```

## For developers
Both packages are **generated** from the suite palette, so they can never drift apart:
```bash
python3 -I tools/generate.py    # writes light/, dark/ (metadata, defaults, previews) and catnap/
```
- Ids: `com.github.techonerd.onemanninelives.light` / `.dark`, version 0.1.0.
- Previews are real screenshots: `preview/desktop-light.jpg` and `preview/desktop-dark.jpg`.
- KDE Store: one listing under "Global Themes (Plasma 6)" with two files, Light and Dark. `X-KPackage-Dependencies` in `metadata.json` makes Plasma fetch the other parts from the store. It installs the first file of each listing and stops if one is missing, so every part needs a working first file with both variants in it.

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
