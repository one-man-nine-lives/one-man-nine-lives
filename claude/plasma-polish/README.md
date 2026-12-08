# Plasma Polish: a Claude Code skill

UI/UX and look-and-feel review and polish for KDE Plasma 6 work: panel widgets, popups, config pages, overlays, SDDM login themes, splash screens, colour schemes, icons and user-facing messages. It ships two read-only checkers (Python 3 standard library):

- `scripts/plasmalint.py` checks QML, `metadata.json` and `main.xml` for hard-coded colours, fixed font sizes, faded text, unnamed controls, Plasma 5 or private APIs, and the `cfg_<key>`/`cfg_<key>Default` contract.
- `scripts/contrast.py` measures WCAG contrast for any `.colors` scheme (Breeze Light and Dark by default), including faded text and status "pills".

## Use it

In Claude Code, ask in plain words ("review the Lap Time widget's UX") or use a verb:

```
/plasma-polish audit widgets/lap-time       # report only
/plasma-polish polish whiskers/widget       # report, then fix what you approve
/plasma-polish new "a battery widget"       # build under the same rules
/plasma-polish review tasks/ui-polish.md    # check work another agent did
```

**Split the work between agents**: give Antigravity a task ("Use the plasma-polish skill to polish findings L1–L3 in tasks/ui-polish.md"), then ask Claude Code to `review tasks/ui-polish.md`. The reviewer reads the diff, reruns the checks and says what's fixed, what isn't, and what changed that shouldn't have.

The checkers also run on their own:

```bash
python3 -I skills/plasma-polish/scripts/plasmalint.py <folder>
python3 -I skills/plasma-polish/scripts/contrast.py [scheme.colors ...]
```

## Install

**Inside this repository** it's already available to both agents:
- Claude Code: `.claude/skills/plasma-polish` links here.
- Antigravity: `.agents/skills/plasma-polish` links here (Antigravity's workspace skills folder).

If an agent doesn't follow the link (for example on a file system without symlinks), replace the link with a copy of `skills/plasma-polish/`.

**Antigravity on another computer, for all projects**: link or copy the folder into Antigravity's global skills:

```bash
mkdir -p ~/.gemini/config/skills
ln -s ~/src/one-man-nine-lives/claude/plasma-polish/skills/plasma-polish ~/.gemini/config/skills/plasma-polish
```

**Claude Code on another computer, for all projects**: install it as a plugin from this repository's marketplace:

```
/plugin marketplace add techonerd/one-man-nine-lives
/plugin install plasma-polish@one-man-nine-lives
```

Update later with `/plugin marketplace update one-man-nine-lives`. Remove with `/plugin uninstall plasma-polish@one-man-nine-lives`.

**Without the plugin system**, copy or link the skill folder into your personal skills:

```bash
git clone https://github.com/one-man-nine-lives/one-man-nine-lives.git ~/src/one-man-nine-lives
mkdir -p ~/.claude/skills
ln -s ~/src/one-man-nine-lives/claude/plasma-polish/skills/plasma-polish ~/.claude/skills/plasma-polish
```

## How it decides

A project's own rules (`AGENTS.md`, `CLAUDE.md`) always win. Then:

- **Floor**: never ships. Theme colours only, 4.5:1 text in Breeze and the project's schemes, user font settings respected, every control named, full keyboard reach, every state designed, Plasma 6 public API, light and dark, nothing invented.
- **Reflex**: fix it, or keep it with a reason (`// plasma-polish: allow <rule> <reason>`).
- **Finish**: craft details, reported but never blocking.

See `skills/plasma-polish/SKILL.md` for the full rules and `references/` for the per-surface checklist and report template.

SPDX-License-Identifier: GPL-3.0-or-later
