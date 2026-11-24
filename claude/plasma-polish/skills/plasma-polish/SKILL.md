---
name: plasma-polish
description: "UI/UX and look-and-feel review and polish for KDE Plasma 6 work: plasmoids (panel widgets), config pages, popups and overlays, SDDM login themes, splash screens, global themes, colour schemes, icon themes and user-facing messages. Use when asked to review, audit, polish or improve the design, usability, accessibility or theming of anything in QML/Kirigami/Plasma, or to build a new Plasma widget or theme component that should feel native. Verbs: `audit <path>` (report only), `polish <path>` (report, then fix on approval), `new <what>` (build under the same rules), `review <task-or-path>` (check work another agent did against its task and the rules)."
argument-hint: "audit <path> | polish <path> | new <what> | review <task-or-path>"
---

# Plasma Polish

Makes Plasma 6 work feel like it belongs on the desktop: native to Kirigami, readable in every colour scheme, usable by keyboard and screen reader, and honest about every state it can be in. A hard **Floor** that never ships broken, **Reflex** rules for habits that usually hurt, and **Finish** checks for craft.

The user's design is theirs. This skill finds what breaks and what feels off; it doesn't impose a style.

It is a plain Agent Skills folder, so the same copy works in Claude Code (`.claude/skills/`, or as a plugin) and in Antigravity (`.agents/skills/`). One agent can do the heavy `polish` or `new` work while another runs `review` on the result.

## 0. Before anything

1. **Read the project's own rules first** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, a component `README.md` or spec). They win over this file wherever they disagree, for example on where colours come from, what may be installed, or whether you may commit.
2. **Never change the system.** No `kpackagetool6 -i`, `plasma-apply-*`, `systemctl`, `sudo`, no writes to `~/.local/share`, `~/.config` or `/usr`. Write the exact command for the user to run instead.
3. **Find the surfaces**: every `.qml`, `metadata.json`, `contents/config/main.xml`, `.colors`, icon `index.theme`, SDDM `theme.conf`, and any code that writes user-facing messages.

## The Floor (never ships)

1. **Theme colours only.** Widget UI takes every colour from a `Kirigami.Theme` role (`textColor`, `backgroundColor`, `highlightColor`, `positiveTextColor`, `neutralTextColor`, `negativeTextColor`, `linkColor`, `disabledTextColor`) or tints of them. No `"#rrggbb"`, no `"black"`/`"white"`, no `Qt.rgba(0,0,0,a)`. SDDM and splash screens have no colour scheme at runtime: their colours come from the project's palette source (generated), never hand-copied.
2. **Readable text, 4.5:1**, in Breeze Light, Breeze Dark *and* the project's own schemes (3:1 only for text 18 pt+, or 14 pt+ bold, and for non-text marks). Faded text never goes below `opacity: 0.7`. Status colours (`positive/neutral/negative`) are **never the only carrier of meaning** and never small text on their own tint: Breeze Light's neutral and positive are about 2.5:1 on the window background. Pair them with an icon or words.
3. **User font settings respected.** No literal `font.pointSize`/`pixelSize`. Use `Kirigami.Heading { level: n }`, `Kirigami.Theme.defaultFont`, `smallFont`, `fixedWidthFont`, or `Kirigami.Theme.defaultFont.pointSize * factor` for a deliberate display number.
4. **Every control has a name.** Icon-only buttons have `text` (it becomes the accessible name and tooltip) and a tooltip. Switches and checkboxes without visible text get `Accessible.name`. Custom controls built on `MouseArea` get `Accessible.role`, `Accessible.name`, `activeFocusOnTab` and key handling, or become real buttons.
5. **Keyboard reaches everything**, in a sensible order, with the focus visible. Overlays take focus when shown and close on Esc. Return activates the default action.
6. **Every state designed:** first load, loading, empty, error (what happened and what to do), stale data, disabled, and "the helper it depends on is missing". No blank panes, no silent failure, no error hidden only in a tooltip.
7. **Plasma 6 public API only.** `metadata.json` with `"X-Plasma-API-Minimum-Version": "6.0"` for applets, unversioned Qt 6 imports, no `org.kde.plasma.private.*`. Config pages declare `cfg_<key>` **and** `cfg_<key>Default` for every `main.xml` key.
8. **Light and dark both work** with no code forking on background brightness for colours. A brightness check is acceptable only to choose between two artwork files.
9. **Nothing invented.** No made-up stats, quotes, screenshots or "AI-generated" artwork committed as real. Previews are real renders.
10. **Run the checks** before handing back (see *Checks*). Fix every FLOOR; fix or justify every REFLEX.

## Reflex rules (fix, or keep with a written reason)

- **Units, not pixels.** Sizes and spacing come from `Kirigami.Units` (`gridUnit`, `smallSpacing`, `largeSpacing`, `iconSizes.*`, `cornerRadius`) or implicit sizes. Fixed heights on rows that hold text clip in other fonts and languages. 1 px hairlines are fine.
- **Animation timing** from `Kirigami.Units.shortDuration`/`longDuration`/`veryLongDuration`, so "animation speed: instant" in System Settings turns them off. No literal `duration: 300`.
- **Native components before hand-built ones**: `PlasmaExtras.Representation` + `PlasmoidHeading` for popups, `PlasmaExtras.PlaceholderMessage` for empty/error states, `Kirigami.InlineMessage` for banners, `Kirigami.FormLayout` for settings, `PlasmaComponents.ToolTip` for hints. A hand-drawn `Rectangle` card, pill or badge needs a reason.
- **Don't fight the theme.** Overriding `Kirigami.Theme.textColor` on a button to the colour it already has is noise. Setting `Kirigami.Theme.inherit: false` and a colour set is for surfaces that really are a different set (a view inside a window).
- **Compact representation follows the panel.** It sizes from the panel thickness, works in horizontal and vertical panels and on the desktop, and shows state with the icon (badge, overlay) rather than text.
- **Popups are sized in grid units**, with a minimum that fits the longest translation you can imagine, and scroll when content grows.
- **Words, KDE style** (HIG): Title Case for buttons, menu items, window and dialog titles, tab names. Sentence case for labels, checkboxes, radio buttons, combo box items, tooltips, placeholders and descriptions. A trailing `…` means "more input follows". No jargon in titles; exact commands belong in a copyable field, not prose.
- **Disruption is opt-in or undoable.** Middle-click-to-close, full-screen overlays, sounds and notifications need a setting and a sensible default; destructive actions say what they will do.
- **Settings apply one way.** Either everything waits for Apply, or a clearly marked section saves immediately; don't mix silently.
- **Cheap at rest.** No polling faster than the data changes; no blur over a flat colour (it changes nothing and still costs GPU); `sourceSize` on large images; animations stop when hidden.

## Finish checks (craft; answered, never blocking)

Alignment on a single grid. Consistent corner radius and spacing rhythm. Icons from the theme by name (themed symbolic for panels, `ColorScheme-Text` class on monochrome SVGs). Copy actions give feedback ("Copied"). Times say "in 4 min" or "3 minutes ago", not raw seconds. Long titles elide in the middle or end, never overflow. Plurals use `i18np`. Each surface has one clear primary action, marked `highlighted`. Previews of every state exist in light and dark.

## Flow

1. **Scope.** Name the surfaces in reach and the user's goal in one line. If a project rule forbids something this skill recommends, the project rule wins; say so in the report.
2. **Run the checks** on the scope (below). They give the mechanical findings with file:line.
3. **Read like a user.** For each surface, walk the states (first run, loading, empty, error, normal, busy, disabled, paused) and the inputs (mouse, keyboard only, screen reader names, 200% scale, a long German translation, Breeze Light, Breeze Dark, the project's scheme). Use `references/checklist.md` for the per-surface questions.
4. **Report** with `references/report.md`: findings ranked Floor → Reflex → Finish, each with *what the user sees*, *why it matters*, *the fix* (exact code), and file:line. Mark anything you could not verify (e.g. "not rendered") as such.
5. **`audit` stops here.** **`polish`** shows the report, waits for the user to pick what to fix (or takes the list from a task brief that already says which findings to fix), then makes the smallest edits that fix it, reruns the checks and shows the before/after counts. **`new`** builds under the Floor from the start and ends with the same report on its own output. **`review`** follows its own steps below.

Never edit anything during `audit` or `review`. During `polish`, don't restyle what you weren't asked to touch.

### `review`: checking another agent's work

Use this when one agent did the work and another checks it (for example, Antigravity runs a task and Claude Code reviews it before the owner commits).

1. Read the task brief or review the work came from (e.g. `tasks/ui-polish.md`), and the agent's own `REVIEW.md` if it wrote one.
2. List what changed: `git status --short` and `git diff --stat`, then read the diff of every touched file. Don't trust the summary.
3. Rerun the checks on the touched paths and compare with the counts recorded in the task. Rerun any tests the task names.
4. For each finding in the task, mark it **fixed**, **partly fixed**, **not touched** or **made worse**, with file:line. Then list anything the diff changed that the task didn't ask for, and any new FLOOR finding.
5. End with a verdict: *ready for the owner to commit*, or *send back*, with the exact list of what to send back. Never commit, push or revert; the owner decides.

## Checks

Scripts live next to this file in `scripts/` (Python 3 standard library, read-only). Run them with `-I`:

```bash
SKILL=<this skill's folder>
python3 -I "$SKILL/scripts/plasmalint.py" <path...>          # QML, metadata.json, main.xml
python3 -I "$SKILL/scripts/contrast.py"                      # Breeze Light + Dark
python3 -I "$SKILL/scripts/contrast.py" path/to/*.colors     # the project's schemes
```

`plasmalint` exits 1 on any FLOOR. Silence a single line only with a reason:
`// plasma-polish: allow <rule> <reason>`.

Also run, where available (they need no install):

```bash
/usr/lib/qt6/bin/qmllint -I /usr/lib/x86_64-linux-gnu/qt6/qml <files>   # path varies by distro: qmllint6, /usr/lib64/qt6/bin
python3 -I -c 'import json,sys; [json.load(open(f)) for f in sys.argv[1:]]' **/metadata.json
```

To *see* a widget without installing it, use the project's own render harness if it has one. Otherwise suggest the user run `plasmoidviewer -a <folder>` (it runs from the source folder without installing) and send back a screenshot, in light and dark.

## References

- `references/checklist.md`: what to ask of each surface (panel widget, popup, config page, overlay, SDDM, splash, colour scheme, icons, messages).
- `references/report.md`: the report template.
