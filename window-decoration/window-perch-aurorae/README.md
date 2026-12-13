# Window Perch, Aurorae edition (window decoration)

*Windows on the screen / the favourite windowsill*, the edition you can install from
**System Settings → Window Decorations → Get New**.

The same cat-head title-bar buttons as [Window Perch](../window-perch/): each head has its own
colour on the active window (red close, yellow minimise, green maximise, orange keep above, blue
keep below, violet on all desktops, teal shade) and rests as a soft grey silhouette on inactive
windows. On hover the head brightens and its eyes show what it does (`x x`, `- -`, `o o`, `^ ^`...).

Two themes: **Window Perch Light** and **Window Perch Dark**, in the Tabby & Tweed title-bar colours.

## Which edition?
| | Aurorae edition (this) | Compiled edition |
|---|---|---|
| Install | Get New, or `./install.sh window-perch` (no root) | build with CMake, `sudo` |
| Colours | fixed: pick Light or Dark | follow your colour scheme live |
| Settings page | no | yes (border size, button size...) |
| After a Plasma upgrade | keeps working | rebuild |

The global themes use this edition, so they work without compiling anything.

## Install by hand
```bash
mkdir -p ~/.local/share/aurorae/themes
cp -r window-perch-light window-perch-dark ~/.local/share/aurorae/themes/
```
Then pick it in System Settings → Window Decorations.

## Development
Everything is generated; edit the generator, not the SVGs:
```bash
python3 -I window-decoration/window-perch-aurorae/tools/generate.py
```
Colours come from `color-scheme/tabby-and-tweed` (title bar from the `.colors` files, heads from
`WINDOW_BUTTONS`); the head shape and eyes match `window-perch/src/kdecoration/breezebutton.cpp`.

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later; artwork: CC BY-SA 4.0. If you reuse or modify it, credit "One Man Nine
Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
