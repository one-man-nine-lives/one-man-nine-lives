# Task: Sunbeam (day/night wallpapers)

*Morning light / the warm spot on the floor.* Read `AGENTS.md`, `tasks/README.md`, `wallpapers/sunbeam/README.md`.

## Status: packaged
- Package `wallpapers/sunbeam/Sunbeam/` built by `tools/package.py` from the masters in `~/ai/ComfyUI/output/`: `sunbeam.png` (day) and `moonlight.png` (night, made from the day image by `tools/night.py` → `fix_frame.py` → `fix_glass.py`).
- Wired into `install.sh` (`wallpapers` component), `uninstall.sh` and `build.sh`.

## Open
- **v2: cleaner Moonlight from ComfyUI.** Image-to-image from `input/moonlight-1x.png` at 0.40 (fixed seed and randomized, runs `door_00021`–`00028`) kept adding a wall blob, a box, a second pot and a laptop logo. v1 ships the hand-made `moonlight.png`; the plant leaves and window glass flaws stay until v2.
- Logo touch-up: replace the laptop-lid and mug logos with an original One Man Nine Lives mark (before release).
