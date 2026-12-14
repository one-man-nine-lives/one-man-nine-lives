# Doorstep (SDDM Login Theme)

*Coming home / waiting at the door.*

**Status:** v0.1.0. Door scene background (day for Light, night for Dark) with Casper drawn from parts, sitting on the doormat and catching the pointer.

Qt 6 SDDM theme: Casper waiting at the front door when you come home.

## Features
- **Background:** the door scene, `background-light.jpg` (day, sunlight on the wall) and `background-dark.jpg` (night, wall lamp on). Light or dark comes from `variant=` in `theme.conf`; `background=` can point at another picture.
- **Casper:** `CasperGrabber.qml` stacks the parts in `casper/<dark|light>/` (see `art/casper-parts/README.md`) on the doormat. His eyes follow the pointer and he catches it with the paw on its side; `playfulCat=false` keeps him still.
- **Login:** clock and date, user picker or name field, password field with show/hide, Caps Lock warning, error message and a shake on a wrong password.
- **Handover:** once the password is right, the screen goes black at once and stays black until the splash starts, so it works with any splash.
- **Power:** Sleep, Hibernate (only when the system supports it), Restart, Shut Down.
- **Session and keyboard layout** sit in the bottom-left corner.

## Rebuild the art
```bash
python3 -I sddm/doorstep/tools/background.py <door-day.png> <door-night.png>   # masters at least 3840 px wide
python3 -I sddm/doorstep/tools/generate.py                                    # Casper parts, avatars, theme.conf
tools/render.sh doorstep                                                       # previews in sddm/doorstep/preview/
```
The door masters were made in ComfyUI (Z-Image Turbo, Apache-2.0) and upscaled with Real-ESRGAN x4plus (BSD-3-Clause). The picture is cropped from the left and top so the door, plant and doormat always show; the login column centres on the wall left of the door. If the door scene is replaced, update the door frame (`0.58` across) and doormat (`0.714` across, `0.926` down) positions in `Main.qml`.

## Testing & Preview in a Window (No Root Required)
```bash
sddm-greeter-qt6 --test-mode --theme ./sddm/doorstep/doorstep
```
*(Use the sun/moon button in the top right corner to toggle between Dark and Light glass styles live!)*

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
