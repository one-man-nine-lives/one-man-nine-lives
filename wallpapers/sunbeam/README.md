# Sunbeam (wallpapers)

*Morning light / the warm spot on the floor.*

**Status:** ready. Casper asleep on a sunny window seat by day; the same room by night, moonlit, with a lamp on at the desk.

![Sunbeam day and night](preview.png)

- One Plasma 6 wallpaper package with a **day/night pair**: `contents/images` (day) and `contents/images_dark` (night). Plasma shows the night image when the colour scheme is dark.
- Sizes: 1920x1080, 1920x1200, 2560x1440, 2560x1600, 3840x2160.

## Install
`./install.sh wallpapers` (installs to `~/.local/share/wallpapers/com.github.techonerd.sunbeam`), then Desktop → Configure Desktop and Wallpaper → Sunbeam. Undo: `./uninstall.sh`.

## Rebuild
The masters are 5376x3072 PNGs made in ComfyUI. The package is rebuilt from a day and a night master of the same size:
```bash
python3 -I wallpapers/sunbeam/tools/package.py <day.png> <night.png>
```
`tools/night.py <day.png> <night.png>` makes a night version from a day image by script (moonlit grade, night sky, desk lamp light), if wanted.

## Credits
Images generated with [Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) (Apache-2.0) in ComfyUI, edited by hand, and upscaled with [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) `RealESRGAN_x4plus_anime_6B` (BSD-3-Clause).

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
