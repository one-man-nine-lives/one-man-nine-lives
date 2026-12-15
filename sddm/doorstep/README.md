# Doorstep (SDDM Login Theme)

*Coming home / waiting at the door.*

**Status:** v0.1.0. Door scene background (day for Light, night for Dark) with Casper drawn from parts, sitting on the doormat and catching the pointer.

Qt 6 SDDM theme: Casper waiting at the front door when you come home.

## Features
- **Background:** the door scene, `background-light.jpg` (day, sunlight on the wall) and `background-dark.jpg` (night, wall lamp on). Light or dark comes from `variant=` in `theme.conf`: `auto` (the default) follows the colour scheme the login screen gets (System Settings → Login Screen → Apply Plasma Settings copies yours), and the clock (light 07:00–19:00) when it has none; `light` or `dark` fix it. `background=` can point at another picture.
- **Casper:** `CasperGrabber.qml` sits him on the doormat from the parts in `casper/<dark|light>/` (see `art/casper-parts/README.md`); his front legs are drawn live as straight forelegs that swing from the shoulder and stretch a little to swat, the way a cat does. His eyes follow the pointer; come close and the paw on its side rises and aims, then strikes. A miss and he tries again; a hit and his toes curl round it, he pins it to the floor, then lets go. The caught pointer is a plain small arrow, so it suits any cursor theme. `playfulCat=false` keeps him still.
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
*(With `variant=auto` it follows your current colour scheme; switch it in System Settings and the greeter follows.)*

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
