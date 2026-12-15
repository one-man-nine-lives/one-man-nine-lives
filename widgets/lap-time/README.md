# Lap Time (break reminder)

*Your lap time / the cat claiming your lap.*

**Status:** v0.1.0.

A panel widget that counts how long you've been working. When it's break time, Casper strolls onto the screen and sits on your work until you take a break. It only counts real work: time spent idle or with the screen locked doesn't count.

## Breaks
| Break | Default | Based on | Overlay |
|---|---|---|---|
| **Eye break** | 20 s every 20 min | 20-20-20 rule (look about 6 m / 20 ft away) | Smaller card on the active screen that does not dim your work. Casper crouches and follows a moth with his head and eyes, turning to face you when it flies behind him, while you look far away. |
| **Stretch break** | 5 min every 50 min | Common ergonomics guidance (a short break every 30–60 min) | Dimmed full-screen glass covering every screen. Casper walks across and stops to stretch the way cats do, and you copy him: front stretch, back-leg stretch, hump up. Each is held a random time of at least 15 s, one or two at a stop. |

Both breaks are configurable: on/off, interval and length (1–240 min), plus a custom name per break.

## Idle tracking (laptime-idle helper)
Wayland does not allow ordinary desktop applications or panel widgets to poll system-wide idle time directly. Lap Time counts all unlocked time as active work unless the small `laptime-idle` helper daemon is active.

The helper connects to the compositor via the Wayland `ext-idle-notify-v1` protocol and writes an idle timestamp to `$XDG_RUNTIME_DIR/laptime-idle` when true keyboard/mouse input stops.

To compile and enable the helper:
```bash
cd widgets/lap-time/helper
cmake -B build -S .
cmake --build build
mkdir -p ~/.local/bin ~/.config/systemd/user
cp build/laptime-idle ~/.local/bin/
cp laptime-idle.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now laptime-idle.service
```

## Rules for being a good cat
- **Snooze:** 5 min by default, at most 3 times. **Skip** is always one click away, or **Esc**. Breaks are never forced.
- **Idle reset:** if the screen is locked or you're idle for longer than the break length, the break counts as taken.
- **Don't disturb:** no full-screen overlay while Plasma's Do Not Disturb is on, during presentation mode, or while a full-screen app or call is active. A quiet panel badge appears instead.
- **Pause:** pause for 1 h, or until tomorrow, from the panel popup.
- **Stats:** the popup shows today's work time, breaks taken and breaks skipped. Stats stay local, with no network.
- **Looks:** follows the system light/dark theme. Casper is white with no black outline; in light mode a thin soft grey edge keeps him apart from the pale background. His art is drawn by `tools/casper_art.py` from the Doorstep parts. The moth and the stretches hold still when Plasma's animations are turned off.

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
